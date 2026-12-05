"""调用兼容 OpenAI Audio 的语音合成接口，将音频保存为新文件。"""

import argparse
import json
import math
import os
import sys
import tempfile
import uuid
from http.client import HTTPConnection, HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit


PROJECT = Path(__file__).resolve().parents[3]
FORMATS = {'mp3': 'audio/mpeg', 'wav': 'audio/wav'}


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
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--text', help='要合成的文字')
    source.add_argument('--text-file', type=Path, help='读取 UTF-8 文本文件')
    parser.add_argument('--base-url', help='API 根地址，包含网关所需的版本前缀')
    parser.add_argument('--api-key-env', help='Bearer 密钥的变量名，传空值可禁用认证')
    parser.add_argument('--env-file', type=Path, help='环境变量未设置时，从此文件读取指定的密钥变量')
    parser.add_argument('--model', help='语音模型 ID，默认使用项目 .env 的 TTS_MODEL')
    parser.add_argument('--voice', help='音色 ID，默认使用项目 .env 的 TTS_VOICE')
    parser.add_argument('--speed', type=float, help='语速（0.25–4.0），省略时由接口决定')
    parser.add_argument('--output-format', choices=FORMATS, default='mp3', help='音频格式（默认 mp3）')
    parser.add_argument('--output', type=Path, help='新音频文件路径，默认保存在项目缓存目录')
    parser.add_argument('--timeout', type=float, default=300, help='网络连接及读写超时秒数（默认 300）')
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--timeout 必须为正数')
    if args.speed is not None and not 0.25 <= args.speed <= 4:
        parser.error('--speed 必须在 0.25–4.0 之间')
    return args


def configure(args, project):
    path = project / '.env'
    names = {'BASE_URL', 'TTS_BASE_URL', 'TTS_MODEL', 'TTS_VOICE', 'TTS_API_KEY', 'TTS_API_KEY_ENV'}
    settings = read_settings(path, names) if path.is_file() else {}
    configured_url = settings.get('TTS_BASE_URL', '')
    if '${BASE_URL}' in configured_url:
        base = settings.get('BASE_URL', '')
        configured_url = configured_url.replace('${BASE_URL}', base) if base else ''
    base_url = args.base_url if args.base_url is not None else configured_url
    model = args.model if args.model is not None else settings.get('TTS_MODEL', '')
    voice = args.voice if args.voice is not None else settings.get('TTS_VOICE', '')
    if not base_url or not model.strip() or not voice.strip():
        raise ValueError('请在项目根目录 .env 中填写 TTS_BASE_URL、TTS_MODEL 和 TTS_VOICE，或传入对应参数')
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
        key = settings.get('TTS_API_KEY', '')
        if not key:
            key_env = settings.get('TTS_API_KEY_ENV', '')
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
    return url, key, model, voice


def request_speech(url, key, fields, timeout):
    headers = {'Content-Type': 'application/json', 'Accept': FORMATS[fields['response_format']]}
    if key:
        headers['Authorization'] = f'Bearer {key}'
    body = json.dumps(fields, ensure_ascii=False).encode('utf-8')
    connection = (HTTPSConnection if url.scheme == 'https' else HTTPConnection)(url.hostname, url.port,
                                                                                 timeout=timeout)
    try:
        connection.request('POST', f"{url.path.rstrip('/')}/audio/speech", body, headers)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f'语音接口返回 HTTP {response.status}')
        return response.read()
    except (OSError, HTTPException):
        raise ValueError('语音接口连接或读取失败') from None
    finally:
        connection.close()


def is_mp3(data):
    offset = 0
    if data.startswith(b'ID3'):
        size = data[6:10]
        if len(size) != 4 or any(byte & 0x80 for byte in size):
            return False
        offset = 10 + sum(byte << (7 * index) for index, byte in enumerate(reversed(size)))
        if data[3] == 4 and data[5] & 0x10:
            offset += 10
    header = data[offset:offset + 4]
    if len(header) != 4 or header[0] != 0xFF or header[1] & 0xE0 != 0xE0:
        return False
    version, layer = (header[1] >> 3) & 3, (header[1] >> 1) & 3
    bitrate_index, rate_index = header[2] >> 4, (header[2] >> 2) & 3
    if version == 1 or layer != 1 or not 1 <= bitrate_index <= 14 or rate_index == 3:
        return False
    bitrates = ((32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320)
                if version == 3 else (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160))
    rate = (44100, 48000, 32000)[rate_index] >> {3: 0, 2: 1, 0: 2}[version]
    frame_size = (144000 if version == 3 else 72000) * bitrates[bitrate_index - 1] // rate
    frame_size += (header[2] >> 1) & 1
    return len(data) >= offset + frame_size


def is_wav(data):
    if (data[:4] != b'RIFF' or data[8:12] != b'WAVE'
            or int.from_bytes(data[4:8], 'little') + 8 != len(data)):
        return False
    offset, has_format, has_samples = 12, False, False
    while offset + 8 <= len(data):
        chunk = data[offset:offset + 4]
        size = int.from_bytes(data[offset + 4:offset + 8], 'little')
        offset += 8 + size + size % 2
        if chunk == b'fmt ' and size >= 16:
            has_format = True
        if chunk == b'data' and size > 0 and has_format:
            has_samples = True
    return offset == len(data) and has_format and has_samples


def generate(args, project=PROJECT):
    url, key, model, voice = configure(args, project)
    text = args.text
    if args.text_file is not None:
        try:
            text = args.text_file.expanduser().read_text(encoding='utf-8-sig')
        except (OSError, UnicodeError):
            raise ValueError('无法读取 UTF-8 文本文件') from None
    if not text.strip():
        raise ValueError('待合成的文本不能为空')
    fmt = args.output_format
    target = args.output or project / '.agents/cache/text-to-speech' / f'{uuid.uuid4().hex}.{fmt}'
    target = target.expanduser().absolute()
    if target.suffix and target.suffix.lower() != f'.{fmt}':
        raise ValueError('输出文件扩展名与 --output-format 不一致')
    if os.path.lexists(target):
        raise FileExistsError(f'输出位置已被占用：{target}')
    fields = dict(model=model, voice=voice, input=text, response_format=fmt)
    if args.speed is not None:
        fields['speed'] = args.speed
    data = request_speech(url, key, fields, args.timeout)
    if not (is_mp3(data) if fmt == 'mp3' else is_wav(data)):
        raise ValueError(f'返回数据不符合请求的 {fmt} 文件格式')
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        staged = Path(scratch) / f'audio.{fmt}'
        staged.write_bytes(data)
        try:
            os.link(staged, target)
        except FileExistsError:
            raise FileExistsError(f'输出位置已被占用：{target}') from None
    return {'audio_path': str(target), 'format': fmt, 'voice': voice, 'bytes': len(data)}


if __name__ == '__main__':
    try:
        result = generate(arguments())
    except UnicodeError:
        print('语音合成失败：配置或输入包含无效字符', file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError) as error:
        print(f'语音合成失败：{error}', file=sys.stderr)
        sys.exit(1)
    print(json.dumps(result, ensure_ascii=False))
