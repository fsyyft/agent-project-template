"""调用兼容 OpenAI Videos 的网关，生成、查询或下载视频。"""

import argparse
import json
import math
import os
import re
import signal
import sys
import tempfile
import time
import uuid
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


PROJECT = Path(__file__).resolve().parents[3]
ASPECTS = ('16:9', '9:16', '1:1', '4:3', '3:4', '3:2', '2:3')
RESOLUTIONS = ('480p', '720p', '1080p')
TASK_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9._~-]{0,511}')
PENDING = {'queued', 'pending', 'processing', 'running', 'in_progress'}
COMPLETE = {'completed', 'done', 'succeeded', 'success'}
FAILED = {'failed', 'error', 'expired', 'cancelled', 'canceled'}
MAX_IMAGE = 32 * 1024 * 1024
MAX_VIDEO = 512 * 1024 * 1024
MAX_JSON = 2 * 1024 * 1024


class Failure(Exception):
    """只向调用方输出固定错误码。"""


def read_settings(path, names):
    values = {}
    try:
        with path.open(encoding='utf-8-sig') as stream:
            for line in stream:
                field, separator, value = line.strip().removeprefix('export ').partition('=')
                field = field.strip()
                if not separator or field not in names:
                    continue
                value = value.strip()
                if value.startswith(('"', "'")):
                    value, closing, tail = value[1:].partition(value[0])
                    if not closing or (tail.strip() and not tail.lstrip().startswith('#')):
                        raise Failure('invalid_env_file')
                else:
                    value = value.split(' #', 1)[0].strip()
                values[field] = value
    except (OSError, UnicodeError):
        raise Failure('unreadable_env_file') from None
    return values


def configure(args, project=PROJECT):
    path = project / '.env'
    names = {'BASE_URL', 'VIDEO_BASE_URL', 'VIDEO_MODEL', 'VIDEO_API_KEY', 'VIDEO_API_KEY_ENV'}
    settings = read_settings(path, names) if path.is_file() else {}
    configured_url = settings.get('VIDEO_BASE_URL', '')
    if '${BASE_URL}' in configured_url:
        base_url = settings.get('BASE_URL')
        configured_url = configured_url.replace('${BASE_URL}', base_url) if base_url else ''
    base_url = args.base_url if args.base_url is not None else configured_url
    model = args.model if args.model is not None else settings.get('VIDEO_MODEL', '')
    if not base_url or (args.prompt is not None and not model.strip()):
        raise Failure('video_base_url_or_model_missing')
    try:
        url = urlsplit(base_url)
        port = url.port
    except ValueError:
        raise Failure('invalid_base_url') from None
    if (url.scheme not in ('http', 'https') or not url.hostname or url.username is not None
            or port == 0 or any(c in base_url for c in '?#\\') or not base_url.isascii()
            or any(c.isspace() or not c.isprintable() for c in base_url)):
        raise Failure('invalid_base_url')
    base_url = base_url.rstrip('/')
    key, key_env, env_file = '', args.api_key_env, args.env_file
    if key_env is None and base_url == configured_url.rstrip('/'):
        key = settings.get('VIDEO_API_KEY', '')
        if not key:
            key_env = settings.get('VIDEO_API_KEY_ENV', '')
            if key_env and env_file is None:
                env_file = Path(os.environ.get('DSH_HOME') or Path.home() / '.dsh') / '.env'
    if env_file is not None and not key_env:
        raise Failure('env_file_requires_api_key_env')
    if key_env:
        if not key_env.isascii() or not key_env.isidentifier():
            raise Failure('invalid_api_key_env')
        key = os.environ.get(key_env)
        if key is None and env_file is not None:
            key = read_settings(env_file.expanduser(), {key_env}).get(key_env)
        if not key:
            raise Failure('missing_api_key')
    if any(ord(char) < 33 or ord(char) > 126 for char in key):
        raise Failure('invalid_credentials')
    return base_url, key, model


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prompt', help='视频生成描述')
    mode.add_argument('--task-id', help='查询或下载已有视频任务')
    parser.add_argument('--image', type=Path, help='图生视频的原图（PNG、JPEG、WebP）')
    parser.add_argument('--duration', type=int, help='视频秒数（1–15，默认 15）')
    parser.add_argument('--resolution', choices=RESOLUTIONS, help='请求分辨率（默认 720p）')
    parser.add_argument('--aspect-ratio', choices=ASPECTS, help='请求画幅（文生默认 9:16）')
    parser.add_argument('--model', help='生成模型 ID，默认使用项目 .env 的 VIDEO_MODEL')
    parser.add_argument('--base-url', help='API 根地址，包含网关所需的版本前缀')
    parser.add_argument('--api-key-env', help='Bearer 密钥的变量名，传空值可禁用认证')
    parser.add_argument('--env-file', type=Path, help='环境变量未设置时，从此文件读取指定的密钥变量')
    parser.add_argument('--submit-only', action='store_true', help='提交后立即返回任务 ID')
    parser.add_argument('--wait', action='store_true', help='等待已有任务完成并下载')
    parser.add_argument('--output', type=Path, help='新 MP4 路径；配合 --task-id 时下载已完成的视频')
    parser.add_argument('--timeout', type=float, default=1200, help='等待任务的超时秒数（默认 1200）')
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--timeout 必须为正数')
    if args.prompt is not None:
        if not args.prompt.strip() or len(args.prompt) > 4096:
            parser.error('--prompt 需要 1–4096 个字符')
        if args.duration is not None and not 1 <= args.duration <= 15:
            parser.error('--duration 必须在 1–15 之间')
        if args.wait or (args.submit_only and args.output is not None):
            parser.error('生成默认等待并下载，--submit-only 只返回任务 ID')
    elif (args.submit_only or any(value is not None for value in
                                  (args.image, args.duration, args.resolution, args.aspect_ratio, args.model))):
        parser.error('生成参数需要 --prompt')
    return args


def image_input(path):
    try:
        with path.expanduser().open('rb') as stream:
            raw = stream.read(MAX_IMAGE + 1)
    except OSError:
        raise Failure('unreadable_image') from None
    if len(raw) > MAX_IMAGE:
        raise Failure('image_too_large')
    if raw.startswith(b'\x89PNG\r\n\x1a\n') and raw[12:16] == b'IHDR' and raw[-8:-4] == b'IEND':
        return 'png', raw
    if raw.startswith(b'\xff\xd8\xff') and raw.endswith(b'\xff\xd9'):
        return 'jpeg', raw
    if (raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            and int.from_bytes(raw[4:8], 'little') + 8 == len(raw)):
        return 'webp', raw
    raise Failure('unsupported_image')


def video_size(resolution, aspect):
    short = int(resolution[:-1])
    width, height = map(int, aspect.split(':'))
    long = 2 * round(short * max(width, height) / (2 * min(width, height)))
    return f'{long}x{short}' if width >= height else f'{short}x{long}'


def generation_body(args, model):
    fields = dict(model=model, prompt=args.prompt, seconds=str(args.duration or 15))
    if args.image is None or args.resolution is not None or args.aspect_ratio is not None:
        fields['size'] = video_size(args.resolution or '720p', args.aspect_ratio or '9:16')
    if args.image is None:
        return 'application/json', json.dumps(fields, ensure_ascii=False).encode('utf-8')
    fmt, raw = image_input(args.image)
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.extend([f'--{boundary}'.encode(), f'Content-Disposition: form-data; name="{name}"'.encode(),
                      b'', value.encode('utf-8')])
    parts.extend([f'--{boundary}'.encode(),
                  f'Content-Disposition: form-data; name="input_reference"; filename="image.{fmt}"'.encode(),
                  f'Content-Type: image/{fmt}'.encode(), b'', raw, f'--{boundary}--'.encode(), b''])
    return f'multipart/form-data; boundary={boundary}', b'\r\n'.join(parts)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Failure('redirect_rejected')


class Gateway:
    def __init__(self, base_url, key):
        self.base_url = base_url
        self.headers = {'Authorization': f'Bearer {key}'} if key else {}
        self.opener = build_opener(ProxyHandler({}), NoRedirect())

    def open(self, path, body=None, content_type=None, accept='application/json', timeout=60):
        headers = {**self.headers, 'Accept': accept}
        if content_type is not None:
            headers['Content-Type'] = content_type
        request = Request(self.base_url + path, data=body, headers=headers,
                          method='POST' if body is not None else 'GET')
        try:
            return self.opener.open(request, timeout=timeout)
        except HTTPError as error:
            status = error.code
            error.close()
            raise Failure(f'http_{status}') from None
        except (OSError, HTTPException, ValueError):
            raise Failure('transport_error') from None

    def json(self, path, body=None, content_type=None, timeout=60):
        with self.open(path, body, content_type, timeout=timeout) as response:
            raw = response.read(MAX_JSON + 1)
        if len(raw) > MAX_JSON:
            raise Failure('response_too_large')
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeError):
            raise Failure('invalid_response') from None
        if not isinstance(result, dict):
            raise Failure('invalid_response')
        return result

    def download(self, task, path):
        with self.open(f'/videos/{task}/content', accept='video/mp4') as response:
            length = response.headers.get('Content-Length')
            if length is not None and (not length.isascii() or not length.isdecimal() or int(length) > MAX_VIDEO):
                raise Failure('download_too_large')
            total = 0
            with path.open('xb') as output:
                while block := response.read(1024 * 1024):
                    total += len(block)
                    if total > MAX_VIDEO:
                        raise Failure('download_too_large')
                    output.write(block)
            if not total or (length is not None and total != int(length)):
                raise Failure('incomplete_download')


def check_mp4(path):
    length = path.stat().st_size
    with path.open('rb') as stream:
        header = stream.read(16)
    size = int.from_bytes(header[:4], 'big')
    brands = {b'isom', b'iso2', b'iso3', b'iso4', b'iso5', b'iso6', b'iso7', b'iso8', b'iso9',
              b'mp41', b'mp42', b'avc1', b'dash', b'M4V ', b'MSNV'}
    if header[4:8] != b'ftyp' or size < 16 or size >= length or header[8:12] not in brands:
        raise Failure('not_mp4_container')
    return length


def receipt(response, task):
    status = response.get('status')
    if not isinstance(status, str) or status not in (PENDING | COMPLETE | FAILED):
        raise Failure('unknown_remote_status')
    result = {'task_id': task, 'status': status}
    progress = response.get('progress')
    if type(progress) in (int, float) and 0 <= progress <= 100:
        result['progress'] = progress
    return result


def run(args, state):
    if args.task_id is not None:
        if not TASK_ID.fullmatch(args.task_id):
            raise Failure('invalid_task_id')
        state['task_id'] = args.task_id
    base_url, key, model = configure(args)
    gateway = Gateway(base_url, key)
    download = args.wait or args.output is not None or (args.prompt is not None and not args.submit_only)
    if download:
        target = (args.output or PROJECT / '.agents/cache/video-generation' / f'{uuid.uuid4().hex}.mp4')
        target = target.expanduser().absolute()
        if os.path.lexists(target):
            raise Failure('output_already_exists')
        target.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + args.timeout
    if args.prompt is not None:
        content_type, body = generation_body(args, model)
        state['submission_unknown'] = True
        try:
            response = gateway.json('/videos', body, content_type)
        except Failure as error:
            if str(error) in ('http_400', 'http_401', 'http_403', 'http_404', 'http_422'):
                state['submission_unknown'] = False
            raise
        task = response.get('id')
        if not isinstance(task, str) or not TASK_ID.fullmatch(task):
            raise Failure('missing_or_invalid_task_id')
        state.update(task_id=task, submission_unknown=False)
    else:
        task = args.task_id
        response = gateway.json(f'/videos/{task}', timeout=min(60, args.timeout))
    result = receipt(response, task)
    if not download:
        return result
    if args.wait or args.prompt is not None:
        while result['status'] in PENDING:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise Failure('poll_timeout')
            time.sleep(min(7, remaining))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise Failure('poll_timeout')
            result = receipt(gateway.json(f'/videos/{task}', timeout=min(60, remaining)), task)
    if result['status'] not in COMPLETE:
        raise Failure('remote_task_failed' if result['status'] in FAILED else 'video_not_ready')
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        staged = Path(directory) / 'video.mp4'
        gateway.download(task, staged)
        length = check_mp4(staged)
        try:
            os.link(staged, target)
        except FileExistsError:
            raise Failure('output_already_exists') from None
    return {**result, 'video_path': str(target), 'bytes': length}


def interrupted(*_):
    raise KeyboardInterrupt


def main():
    args = arguments()
    signal.signal(signal.SIGTERM, interrupted)
    state = {'task_id': None, 'submission_unknown': False}
    try:
        result = run(args, state)
    except Failure as error:
        print(json.dumps({'status': 'failed', 'error': str(error), **state}))
        return 1
    except KeyboardInterrupt:
        print(json.dumps({'status': 'failed', 'error': 'cancelled', **state}))
        return 130
    except (OSError, ValueError, HTTPException):
        print(json.dumps({'status': 'failed', 'error': 'execution_failed', **state}))
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
