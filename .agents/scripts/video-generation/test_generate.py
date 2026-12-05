"""使用本地临时文件和模拟网关验证视频 CLI，测试不会联网。"""

import argparse
import base64
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import generate as g


MP4 = b'\0\0\0\x14ftypisom\0\0\0\0isom\0\0\0\x0cmdatdata'
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/ZhQAAAAASUVORK5CYII=')


def args(**overrides):
    fields = dict(prompt=None, task_id=None, image=None, duration=None, resolution=None, aspect_ratio=None,
                  model=None, base_url=None, api_key_env=None, env_file=None, output=None, wait=False,
                  submit_only=False, timeout=1200)
    return argparse.Namespace(**{**fields, **overrides})


class VideoTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.target = self.root / 'movie.mp4'
        self.state = {'task_id': None, 'submission_unknown': False}
        self.gateway = Mock()
        self.gateway.download.side_effect = lambda _, staged: staged.write_bytes(MP4)

    def run_offline(self, **options):
        with patch.object(g, 'configure', return_value=('http://gateway.test/v1', '', 'grok/fixture')) as configure:
            with patch.object(g, 'Gateway', return_value=self.gateway), patch.object(g.time, 'sleep'):
                result = g.run(args(**options), self.state)
        configure.assert_called_once()
        return result

    def test_gateway_configuration_and_credentials(self):
        config = self.root / '.env'
        config.write_text('BASE_URL=http://gateway.test/v1\nVIDEO_BASE_URL=${BASE_URL}/\nVIDEO_MODEL=grok/test\n'
                          'VIDEO_API_KEY=project-test-key\nVIDEO_API_KEY_ENV=VIDEO_TEST_KEY\n')
        self.assertEqual(g.configure(args(prompt='fixture'), self.root),
                         ('http://gateway.test/v1', 'project-test-key', 'grok/test'))
        other = 'https://other.test/v1'
        self.assertEqual(g.configure(args(prompt='fixture', model='override', base_url=other), self.root),
                         (other, '', 'override'))
        self.assertEqual(g.configure(args(prompt='fixture', api_key_env=''), self.root)[1], '')
        env = self.root / 'profile'
        env.mkdir()
        config.write_text('VIDEO_BASE_URL=https://gateway.test/v1\nVIDEO_API_KEY_ENV=VIDEO_TEST_KEY\n')
        (env / '.env').write_text('export VIDEO_TEST_KEY="profile-test-key" # fixture\n')
        with patch.dict(os.environ, {'DSH_HOME': str(env)}, clear=True):
            self.assertEqual(g.configure(args(task_id='task-1'), self.root)[1], 'profile-test-key')
            os.environ['VIDEO_TEST_KEY'] = 'process-test-key'
            self.assertEqual(g.configure(args(task_id='task-1'), self.root)[1], 'process-test-key')
            self.assertEqual(g.configure(args(base_url=other, task_id='task-1'), self.root)[1], '')
            explicit = args(base_url=other, task_id='task-1', api_key_env='VIDEO_TEST_KEY', env_file=env / '.env')
            self.assertEqual(g.configure(explicit, self.root)[1], 'process-test-key')

    def test_generate_post_then_queries_and_download(self):
        task = 'video_grok.9f48fd9d-f292-4df0-a792-fd884901759f.1796816835.abcdef'
        self.gateway.json.side_effect = [{'id': task, 'status': 'queued'}, {'status': 'in_progress'},
                                         {'status': 'completed', 'progress': 100}]
        result = self.run_offline(prompt='一只狐狸', resolution='480p', aspect_ratio='16:9', duration=3,
                                  output=self.target)
        self.assertEqual(result, dict(task_id=task, status='completed', progress=100,
                                      video_path=str(self.target.absolute()), bytes=len(MP4)))
        create, first, second = [call.args for call in self.gateway.json.call_args_list]
        self.assertEqual(create[0], '/videos')
        self.assertEqual(create[2], 'application/json')
        self.assertEqual(json.loads(create[1]), dict(model='grok/fixture', prompt='一只狐狸',
                                                    seconds='3', size='854x480'))
        self.assertEqual(first, (f'/videos/{task}',))
        self.assertEqual(second, first)
        self.assertEqual(self.target.read_bytes(), MP4)
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_image_generation_multipart(self):
        image = self.root / '原图.png'
        image.write_bytes(PNG)
        self.gateway.json.return_value = {'id': 'task-1', 'status': 'queued'}
        self.assertEqual(self.run_offline(prompt='input image', image=image, submit_only=True)['task_id'], 'task-1')
        _, data, content_type = self.gateway.json.call_args.args
        self.assertTrue(content_type.startswith('multipart/form-data; boundary='))
        self.assertIn(b'name="input_reference"; filename="image.png"', data)
        self.assertIn(PNG, data)
        self.assertNotIn(b'name="size"', data)
        _, data = g.generation_body(args(prompt='fixture', image=image, resolution='480p', aspect_ratio='1:1'), 'test')
        self.assertIn(b'name="size"\r\n\r\n480x480', data)
        image.write_bytes(b'bad image')
        with self.assertRaisesRegex(g.Failure, 'unsupported_image'):
            self.run_offline(prompt='input image', image=image, submit_only=True)
        self.gateway.json.assert_called_once()

    def test_query_and_resume_use_get_only(self):
        self.gateway.json.return_value = {'status': 'queued', 'progress': 5, 'prompt': 'fixture-private'}
        self.assertEqual(self.run_offline(task_id='task-1'), dict(task_id='task-1', status='queued', progress=5))
        self.gateway.download.assert_not_called()
        self.gateway.json.side_effect = [{'status': 'queued'}, {'status': 'completed', 'video': 'https://other.test'}]
        result = self.run_offline(task_id='task-1', wait=True, output=self.target)
        self.assertEqual(result['video_path'], str(self.target.absolute()))
        self.assertEqual([call.args for call in self.gateway.json.call_args_list], [('/videos/task-1',)] * 3)
        self.gateway.download.assert_called_once()

    def test_uncertain_submit_is_not_retried(self):
        self.gateway.json.side_effect = g.Failure('transport_error')
        with self.assertRaisesRegex(g.Failure, 'transport_error'):
            self.run_offline(prompt='fixture', submit_only=True)
        self.assertEqual(self.state, {'task_id': None, 'submission_unknown': True})
        self.gateway.json.assert_called_once()

    def test_download_failure_reports_task_and_preserves_output(self):
        self.gateway.json.return_value = {'id': 'task-1', 'status': 'completed'}
        self.gateway.download.side_effect = lambda _, staged: staged.write_bytes(b'not mp4')
        with self.assertRaisesRegex(g.Failure, 'not_mp4_container'):
            self.run_offline(prompt='fixture', output=self.target)
        self.assertEqual(self.state, {'task_id': 'task-1', 'submission_unknown': False})
        self.assertEqual(list(self.root.iterdir()), [])

        def competing_output(_, staged):
            staged.write_bytes(MP4)
            self.target.write_bytes(b'keep')

        self.gateway.download.side_effect = competing_output
        with self.assertRaisesRegex(g.Failure, 'output_already_exists'):
            self.run_offline(task_id='task-1', output=self.target)
        self.assertEqual(self.target.read_bytes(), b'keep')
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_transport_auth_redirect_and_truncated_download(self):
        class Response(io.BytesIO):
            headers = {'Content-Length': str(len(MP4) + 1)}

        for key in ('', 'test-key'):
            gateway = g.Gateway('http://gateway.test/v1', key)
            with patch.object(gateway.opener, 'open', return_value=Response(MP4)) as opener:
                with self.assertRaisesRegex(g.Failure, 'incomplete_download'):
                    gateway.download('task-1', self.root / (key or 'anonymous'))
                request = opener.call_args.args[0]
                self.assertEqual(request.full_url, 'http://gateway.test/v1/videos/task-1/content')
                self.assertEqual(request.get_method(), 'GET')
                self.assertEqual(request.get_header('Authorization'), 'Bearer ' + key if key else None)
        with self.assertRaisesRegex(g.Failure, 'redirect_rejected'):
            g.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://other.test')

    def test_invalid_task_cannot_reach_gateway(self):
        for task in ('.', '..', '../other', 'task?q=x', 'task/content', 'task%2Fcontent'):
            with patch.object(g, 'configure') as configure, self.assertRaisesRegex(g.Failure, 'invalid_task_id'):
                g.run(args(task_id=task), self.state)
            configure.assert_not_called()


if __name__ == '__main__':
    unittest.main()
