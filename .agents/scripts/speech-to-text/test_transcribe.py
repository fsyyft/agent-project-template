"""通过本地 HTTP 服务验证语音转写 CLI 的请求和文件输出。"""

import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import wave
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class Gateway(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers['Content-Length']))
        mime_header = f'Content-Type: {self.headers["Content-Type"]}\r\n\r\n'.encode('ascii')
        parts = BytesParser(policy=policy.default).parsebytes(mime_header + body)
        self.server.requests.append((self.path, self.headers, list(parts.iter_parts())))
        if self.server.before_response is not None:
            self.server.before_response()
        self.send_response(self.server.status)
        self.send_header('Content-Type', self.server.content_type)
        self.end_headers()
        self.wfile.write(self.server.body)

    def log_message(self, *_):
        pass


class TranscriptionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.script = self.root / '.agents/scripts/speech-to-text/transcribe.py'
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name('transcribe.py'), self.script)
        self.audio = self.root / '原声.wav'
        with wave.open(str(self.audio), 'wb') as stream:
            stream.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            stream.writeframes(bytes(16))

        self.gateway = HTTPServer(('127.0.0.1', 0), Gateway)
        self.addCleanup(self.gateway.server_close)
        self.gateway.requests = []
        self.gateway.before_response = None
        self.gateway.status = 200
        self.gateway.content_type = 'text/plain; charset=utf-8'
        self.gateway.body = '保留原语言。\r\n'.encode()
        thread = threading.Thread(target=self.gateway.serve_forever, kwargs={'poll_interval': 0.01})
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.gateway.shutdown)
        self.base_url = f'http://127.0.0.1:{self.gateway.server_port}/gateway/v1'
        (self.root / '.env').write_text(f'BASE_URL={self.base_url}\nSTT_BASE_URL=${{BASE_URL}}/\n'
                                      'STT_MODEL=test-whisper\nSTT_API_KEY=\n', encoding='utf-8')

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(self.script), '--audio', str(self.audio), *map(str, args)],
                              cwd=self.root, capture_output=True, text=True, timeout=5)

    def test_default_text_sends_audio_and_omits_language(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        target = Path(output['transcript_path'])
        self.assertEqual(output['format'], 'txt')
        self.assertEqual(target.parent, self.root.resolve() / '.agents/cache/speech-to-text')
        self.assertEqual(target.suffix, '.txt')
        self.assertEqual(target.read_bytes(), self.gateway.body)

        [(path, headers, parts)] = self.gateway.requests
        self.assertEqual(path, '/gateway/v1/audio/transcriptions')
        self.assertIsNone(headers.get('Authorization'))
        fields = {part.get_param('name', header='content-disposition'): part for part in parts}
        self.assertEqual(set(fields), {'file', 'model', 'response_format'})
        self.assertEqual(fields['model'].get_payload(decode=True), b'test-whisper')
        self.assertEqual(fields['response_format'].get_payload(decode=True), b'text')
        self.assertEqual(fields['file'].get_filename(), 'audio.wav')
        self.assertEqual(fields['file'].get_content_type(), 'audio/wav')
        self.assertEqual(fields['file'].get_payload(decode=True), self.audio.read_bytes())

    def test_subtitles_preserve_service_timestamps(self):
        self.audio = self.root / 'source.MP3'
        self.audio.write_bytes(bytes.fromhex('fffb9064') + bytes(413))
        fixtures = {
            'srt': '1\r\n00:00:01,125 --> 00:00:02,540\r\n你好\r\n\r\n',
            'vtt': 'WEBVTT\n\n00:01.125 --> 00:02.540 align:start\n你好\n',
        }
        for fmt, content in fixtures.items():
            with self.subTest(format=fmt):
                self.gateway.body = content.encode()
                self.gateway.content_type = 'text/vtt' if fmt == 'vtt' else 'application/x-subrip'
                target = self.root / f'output.{fmt}'
                result = self.run_cli('--language', 'zh', '--output-format', fmt, '--output', target)
                self.assertEqual(result.returncode, 0, result.stderr)
                output = json.loads(result.stdout)
                self.assertEqual((Path(output['transcript_path']), output['format']), (target, fmt))
                self.assertEqual(target.read_bytes(), self.gateway.body)
                _, _, parts = self.gateway.requests[-1]
                fields = {part.get_param('name', header='content-disposition'): part for part in parts}
                self.assertEqual(fields['language'].get_payload(decode=True), b'zh')
                self.assertEqual(fields['response_format'].get_payload(decode=True), fmt.encode())
                self.assertEqual(fields['file'].get_filename(), 'audio.mp3')
                self.assertEqual(fields['file'].get_content_type(), 'audio/mpeg')

    def test_json_text_is_saved_as_plain_text(self):
        self.gateway.content_type = 'application/json'
        self.gateway.body = json.dumps({'text': '你好\n'}).encode()
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        target = Path(json.loads(result.stdout)['transcript_path'])
        self.assertEqual(target.read_bytes(), '你好\n'.encode())

    def test_gateway_failures_leave_no_output(self):
        fixtures = (
            (422, 'application/json', b'{"error":"private gateway details"}', 'txt', 'HTTP 422'),
            (200, 'application/json', b'{"error":"private gateway details"}', 'txt', 'txt'),
            (200, 'text/plain', b'{"error":"private gateway details"}', 'txt', 'txt'),
            (200, 'text/plain', b'\xff', 'txt', 'txt'),
            (200, 'text/plain', b'Only a transcript, without cues.', 'srt', 'srt'),
            (200, 'text/plain', b'Only a transcript, without cues.', 'vtt', 'vtt'),
        )
        for status, mime, body, fmt, message in fixtures:
            with self.subTest(status=status, format=fmt):
                self.gateway.status = status
                self.gateway.content_type = mime
                self.gateway.body = body
                target = self.root / 'unpublished' / f'output.{fmt}'
                result = self.run_cli('--output-format', fmt, '--output', target)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertFalse(result.stdout)
                self.assertIn(message, result.stderr)
                self.assertNotIn('private gateway details', result.stderr)
                self.assertFalse(target.parent.exists())

    def test_existing_and_concurrent_outputs_are_preserved(self):
        target = self.root / 'existing.txt'
        target.write_bytes(b'keep')
        result = self.run_cli('--output', target)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('输出位置已被占用', result.stderr)
        self.assertEqual(target.read_bytes(), b'keep')
        self.assertFalse(self.gateway.requests)

        raced = self.root / 'raced.txt'
        self.gateway.before_response = lambda: raced.write_bytes(b'concurrent')
        before_request = set(self.root.iterdir())
        result = self.run_cli('--output', raced)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('输出位置已被占用', result.stderr)
        self.assertEqual(len(self.gateway.requests), 1)
        self.assertEqual(raced.read_bytes(), b'concurrent')
        self.assertEqual(set(self.root.iterdir()), before_request | {raced})


if __name__ == '__main__':
    unittest.main()
