"""用模拟网关和临时文件离线验收语音生成 CLI。"""

import argparse
import io
import json
import os
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import generate as g


MP3 = bytes.fromhex('fffb9064') + bytes(413)


def wav_fixture():
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as stream:
        stream.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
        stream.writeframes(bytes(8))
    return buffer.getvalue()


def args(**overrides):
    options = dict(text='读出这句话。', text_file=None, base_url=None, api_key_env=None, env_file=None,
                   model=None, voice=None, speed=None, output_format='mp3', output=None, timeout=300)
    return argparse.Namespace(**(options | overrides))


class SpeechTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.config = self.root / '.env'
        self.config.write_text('BASE_URL=https://gateway.test/v1\nTTS_BASE_URL=${BASE_URL}/\n'
                               'TTS_MODEL=demo/model\nTTS_VOICE=demo-voice\n', encoding='utf-8')

    def test_gateway_settings_and_key_scope(self):
        url, key, model, voice = g.configure(args(), self.root)
        self.assertEqual((url.geturl(), key, model, voice),
                         ('https://gateway.test/v1/', '', 'demo/model', 'demo-voice'))
        fixture_key = 'fixture' + '-key'
        with self.config.open('a', encoding='utf-8') as stream:
            stream.write(f'TTS_API_KEY={fixture_key}\nTTS_API_KEY_ENV=SPEECH_FIXTURE_KEY\n')
        self.assertEqual(g.configure(args(base_url='https://gateway.test/v1'), self.root)[1], fixture_key)
        other = args(base_url='https://other.test/v1', model='override', voice='override-voice')
        self.assertEqual(g.configure(other, self.root)[1:], ('', 'override', 'override-voice'))
        self.assertEqual(g.configure(args(api_key_env=''), self.root)[1], '')
        with self.assertRaisesRegex(ValueError, '无凭据'):
            g.configure(args(base_url='https://user:pass@other.test/v1'), self.root)

    def test_named_key_fallback(self):
        with self.config.open('a', encoding='utf-8') as stream:
            stream.write('TTS_API_KEY_ENV=SPEECH_FIXTURE_KEY\n')
        profile = self.root / 'profile'
        profile.mkdir()
        profile_env = profile / '.env'
        file_value = 'file' + '-fixture'
        process_value = 'process' + '-fixture'
        profile_env.write_text(f'export SPEECH_FIXTURE_KEY="{file_value}" # fixture\n', encoding='utf-8')
        with patch.dict(os.environ, {'DSH_HOME': str(profile)}, clear=True):
            self.assertEqual(g.configure(args(), self.root)[1], file_value)
            explicit = args(base_url='https://other.test/v1', api_key_env='SPEECH_FIXTURE_KEY', env_file=profile_env)
            self.assertEqual(g.configure(explicit, self.root)[1], file_value)
            os.environ['SPEECH_FIXTURE_KEY'] = process_value
            self.assertEqual(g.configure(args(), self.root)[1], process_value)

    def test_binary_request_and_default_publication(self):
        with patch.object(g, 'HTTPSConnection') as factory:
            connection = factory.return_value
            response = connection.getresponse.return_value
            response.status, response.read.return_value = 200, MP3
            result = g.generate(args(), self.root)
        factory.assert_called_once_with('gateway.test', None, timeout=300)
        method, endpoint, body, headers = connection.request.call_args.args
        self.assertEqual((method, endpoint), ('POST', '/v1/audio/speech'))
        self.assertEqual(json.loads(body), dict(model='demo/model', voice='demo-voice', input='读出这句话。',
                                                response_format='mp3'))
        self.assertEqual(headers, {'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
        connection.close.assert_called_once_with()
        audio = Path(result['audio_path'])
        self.assertEqual(audio.parent, self.root / '.agents/cache/text-to-speech')
        self.assertEqual(audio.suffix, '.mp3')
        self.assertEqual(audio.read_bytes(), MP3)
        self.assertEqual(result, dict(audio_path=str(audio), format='mp3', voice='demo-voice', bytes=len(MP3)))
        self.assertEqual(list(audio.parent.iterdir()), [audio])

    def test_gateway_http_failure_does_not_publish_or_read_body(self):
        target = self.root / 'unpublished.mp3'
        name = 'SPEECH_FIXTURE_KEY'
        token = 'mock' + '-bearer'
        with patch.dict(os.environ, {name: token}), patch.object(g, 'HTTPSConnection') as factory:
            connection = factory.return_value
            response = connection.getresponse.return_value
            response.status = 404
            with self.assertRaisesRegex(ValueError, '^语音接口返回 HTTP 404$'):
                g.generate(args(output=target, api_key_env=name), self.root)
        self.assertEqual(connection.request.call_args.args[3]['Authorization'], f'Bearer {token}')
        response.read.assert_not_called()
        connection.close.assert_called_once_with()
        self.assertFalse(target.exists())

    def test_text_file_and_wav(self):
        source = self.root / '原文.txt'
        source.write_text('第一行\n第二行', encoding='utf-8-sig')
        target = self.root / 'output.wav'
        data = wav_fixture()
        with patch.object(g, 'request_speech', return_value=data) as request:
            g.generate(args(text=None, text_file=source, output=target, output_format='wav', speed=1.2), self.root)
        self.assertEqual(request.call_args.args[2], dict(model='demo/model', voice='demo-voice', input='第一行\n第二行',
                                                         response_format='wav', speed=1.2))
        self.assertEqual(target.read_bytes(), data)
        self.assertTrue(g.is_mp3(b'ID3\x04\0\0\0\0\0\0' + MP3))
        self.assertFalse(g.is_mp3(MP3[:-1]))
        self.assertFalse(g.is_wav(data[:-1]))

    def test_invalid_formats_and_exclusive_publication(self):
        target = self.root / 'output.mp3'
        with patch.object(g, 'request_speech', return_value=b'{"error":"synthetic"}') as request:
            with self.assertRaisesRegex(ValueError, '扩展名'):
                g.generate(args(output=target, output_format='wav'), self.root)
            request.assert_not_called()
            with self.assertRaisesRegex(ValueError, '文件格式'):
                g.generate(args(output=target), self.root)
        self.assertFalse(target.exists())
        target.write_bytes(b'keep')
        with patch.object(g, 'request_speech') as request:
            with self.assertRaises(FileExistsError):
                g.generate(args(output=target), self.root)
            request.assert_not_called()
        self.assertEqual(target.read_bytes(), b'keep')
        raced = self.root / 'raced.mp3'

        def concurrent_request(*_):
            raced.write_bytes(b'concurrent')
            return MP3

        with patch.object(g, 'request_speech', side_effect=concurrent_request):
            with self.assertRaises(FileExistsError):
                g.generate(args(output=raced), self.root)
        self.assertEqual(raced.read_bytes(), b'concurrent')
        self.assertEqual(set(self.root.iterdir()), {self.config, target, raced})

    def test_cli_rejects_conflicting_inputs_and_invalid_speed(self):
        for argv in ([], ['--text', 'x', '--text-file', 'file'], ['--text', 'x', '--speed', 'nan']):
            with self.subTest(argv=argv), patch.object(sys, 'argv', ['generate.py', *argv]):
                with patch.object(sys, 'stderr', new_callable=io.StringIO), self.assertRaises(SystemExit) as error:
                    g.arguments()
                self.assertEqual(error.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
