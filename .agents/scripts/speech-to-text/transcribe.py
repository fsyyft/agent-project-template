"""调用兼容 OpenAI Audio 的语音转写接口，将原语言转写保存为新文件。"""

import argparse
import json
import math
import os
import re
import sys
import tempfile
import uuid
from http.client import HTTPConnection, HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit


PROJECT = Path(__file__).resolve().parents[3]
AUDIO_TYPES = {
    'flac': 'audio/flac', 'mp3': 'audio/mpeg', 'mp4': 'video/mp4', 'mpeg': 'audio/mpeg',
    'mpga': 'audio/mpeg', 'm4a': 'audio/mp4', 'ogg': 'audio/ogg', 'wav': 'audio/wav', 'webm': 'audio/webm',
}
FORMATS = {'txt': 'text', 'srt': 'srt', 'vtt': 'vtt'}
MAX_AUDIO_BYTES = 25 * 1024 * 1024


def read_settings(path, names):
    values = {}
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
                    raise ValueError(f'{field} 需要单行配置值')
            else:
                value = value.split(' #', 1)[0].strip()
            values[field] = value
    return values


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audio', type=Path, required=True, help='要转写的音频文件')
    parser.add_argument('--language', help='音频的原语言代码（如 zh、en），省略时自动识别')
    parser.add_argument('--base-url', help='API 根地址，包含网关所需的版本前缀')
    parser.add_argument('--api-key-env', help='Bearer 密钥的变量名，传空值可禁用认证')
    parser.add_argument('--env-file', type=Path, help='环境变量未设置时，从此文件读取指定的密钥变量')
    parser.add_argument('--model', help='转写模型 ID，默认使用项目 .env 的 STT_MODEL')
    parser.add_argument('--output-format', choices=FORMATS, default='txt', help='转写文件格式（默认 txt）')
    parser.add_argument('--output', type=Path, help='新转写文件路径，默认保存在项目缓存目录')
    parser.add_argument('--timeout', type=float, default=300, help='网络连接及读写超时秒数（默认 300）')
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--timeout 必须为正数')
    if args.language is not None and not args.language.strip():
        parser.error('--language 不能为空，自动识别请省略此参数')
    return args


def configure(args, project):
    path = project / '.env'
    names = {'BASE_URL', 'STT_BASE_URL', 'STT_MODEL', 'STT_API_KEY', 'STT_API_KEY_ENV'}
    settings = read_settings(path, names) if path.is_file() else {}
    configured_url = settings.get('STT_BASE_URL', '')
    if '${BASE_URL}' in configured_url:
        base = settings.get('BASE_URL', '')
        configured_url = configured_url.replace('${BASE_URL}', base) if base else ''
    base_url = args.base_url if args.base_url is not None else configured_url
    model = args.model if args.model is not None else settings.get('STT_MODEL', '')
    if not base_url or not model.strip():
        raise ValueError('请在项目根目录 .env 中填写 STT_BASE_URL 和 STT_MODEL，或传入对应参数')
    try:
        url = urlsplit(base_url)
        port = url.port
    except ValueError:
        raise ValueError('--base-url 必须是无凭据、查询参数和片段的 HTTP(S) 地址') from None
    if (url.scheme not in ('http', 'https') or not url.hostname or url.username is not None or port == 0
            or any(char in base_url for char in '?#\\') or not base_url.isascii()
            or any(char.isspace() or not char.isprintable() for char in base_url)):
        raise ValueError('--base-url 必须是无凭据、查询参数和片段的 HTTP(S) 地址')
    key, key_env, env_file = '', args.api_key_env, args.env_file
    if key_env is None and base_url.rstrip('/') == configured_url.rstrip('/'):
        key = settings.get('STT_API_KEY', '')
        if not key:
            key_env = settings.get('STT_API_KEY_ENV', '')
            if key_env and env_file is None:
                env_file = Path(os.environ.get('DSH_HOME') or Path.home() / '.dsh') / '.env'
    if env_file is not None and not key_env:
        raise ValueError('--env-file 需要指定密钥变量名')
    if key_env:
        if not key_env.isascii() or not key_env.isidentifier():
            raise ValueError('--api-key-env 应填写环境变量名')
        key = os.environ.get(key_env)
        if key is None and env_file is not None:
            key = read_settings(env_file.expanduser(), {key_env}).get(key_env)
        if not key:
            raise ValueError('未设置指定的密钥变量')
    if any(ord(char) < 33 or ord(char) > 126 for char in key):
        raise ValueError('密钥包含无法用于 Bearer 认证的字符')
    return url, key, model


def multipart_body(fields, audio):
    extension = audio.suffix.lstrip('.').lower()
    if extension not in AUDIO_TYPES or not audio.is_file():
        raise ValueError('请指定受支持的音频文件（FLAC、MP3、MP4、MPEG、MPGA、M4A、OGG、WAV、WebM）')
    with audio.open('rb') as stream:
        data = stream.read(MAX_AUDIO_BYTES + 1)
    if len(data) > MAX_AUDIO_BYTES:
        raise ValueError('待转写的音频文件不能超过 25 MB')
    if not data:
        raise ValueError('待转写的音频文件不能为空')
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.extend([f'--{boundary}'.encode(), f'Content-Disposition: form-data; name="{name}"'.encode(),
                      b'', value.encode('utf-8')])
    parts.extend([f'--{boundary}'.encode(),
                  f'Content-Disposition: form-data; name="file"; filename="audio.{extension}"'.encode(),
                  f'Content-Type: {AUDIO_TYPES[extension]}'.encode(), b'', data, f'--{boundary}--'.encode(), b''])
    return f'multipart/form-data; boundary={boundary}', b'\r\n'.join(parts)


def request_transcription(url, key, fields, audio, timeout):
    content_type, body = multipart_body(fields, audio)
    headers = {'Content-Type': content_type}
    if key:
        headers['Authorization'] = f'Bearer {key}'
    connection = (HTTPSConnection if url.scheme == 'https' else HTTPConnection)(url.hostname, url.port,
                                                                                 timeout=timeout)
    try:
        connection.request('POST', f"{url.path.rstrip('/')}/audio/transcriptions", body, headers)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f'语音转写接口返回 HTTP {response.status}')
        return response.read(), response.headers.get_content_type()
    except (OSError, HTTPException):
        raise ValueError('语音转写接口连接或读取失败') from None
    finally:
        connection.close()


def transcript_data(data, content_type, fmt):
    error = f'返回数据不符合请求的 {fmt} 文件格式'
    try:
        text = data.decode('utf-8-sig')
    except UnicodeError:
        raise ValueError(error) from None
    is_json = content_type == 'application/json' or content_type.endswith('+json')
    if is_json or text.lstrip().startswith('{'):
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            if 'error' in payload:
                raise ValueError(error)
            if fmt == 'txt' and isinstance(payload.get('text'), str):
                try:
                    return payload['text'].encode('utf-8')
                except UnicodeError:
                    raise ValueError(error) from None
        if is_json:
            raise ValueError(error)
    if content_type in ('text/html', 'application/xhtml+xml') or '\x00' in text:
        raise ValueError(error)
    if fmt == 'vtt' and not re.match(r'\AWEBVTT(?:[ \t][^\r\n]*)?(?:\r\n|\r|\n|\Z)', text):
        raise ValueError(error)
    if fmt == 'srt' and text.strip():
        timestamp = r'[0-9]{2,}:[0-9]{2}:[0-9]{2},[0-9]{3}'
        lines = '\n'.join(text.splitlines())
        if not re.search(rf'^[0-9]+[ \t]*\n{timestamp}[ \t]+-->[ \t]+{timestamp}(?=[ \t]|$)',
                         lines, re.MULTILINE):
            raise ValueError(error)
    return data


def transcribe(args, project=PROJECT):
    url, key, model = configure(args, project)
    fmt = args.output_format
    target = args.output or project / '.agents/cache/speech-to-text' / f'{uuid.uuid4().hex}.{fmt}'
    target = target.expanduser().absolute()
    if target.suffix and target.suffix.lower() != f'.{fmt}':
        raise ValueError('输出文件扩展名与 --output-format 不一致')
    if os.path.lexists(target):
        raise FileExistsError(f'输出位置已被占用：{target}')
    fields = dict(model=model, response_format=FORMATS[fmt])
    if args.language is not None:
        fields['language'] = args.language.strip()
    data, content_type = request_transcription(url, key, fields, args.audio.expanduser(), args.timeout)
    data = transcript_data(data, content_type, fmt)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        staged = Path(scratch) / f'transcript.{fmt}'
        staged.write_bytes(data)
        try:
            os.link(staged, target)
        except FileExistsError:
            raise FileExistsError(f'输出位置已被占用：{target}') from None
    return {'transcript_path': str(target), 'format': fmt, 'bytes': len(data)}


if __name__ == '__main__':
    try:
        result = transcribe(arguments())
    except UnicodeError:
        print('语音转写失败：配置或输入包含无效字符', file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError) as error:
        print(f'语音转写失败：{error}', file=sys.stderr)
        sys.exit(1)
    print(json.dumps(result, ensure_ascii=False))
