"""调用兼容 OpenAI Images 的生成或编辑接口，将结果保存到调用方指定的位置。"""

import argparse
import base64
import json
import math
import mimetypes
import os
import sys
import tempfile
import uuid
from http.client import HTTPException, HTTPConnection, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit


PROJECT = Path(__file__).resolve().parents[3]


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
    parser.add_argument('--base-url', help='API 根地址，包含网关所需的版本前缀')
    parser.add_argument('--api-key-env', help='Bearer 密钥的变量名；留空则不发送认证头')
    parser.add_argument('--env-file', type=Path, help='环境变量未设置时，从指定的 .env 文件读取同名密钥')
    parser.add_argument('--model', help='Images 接口接受的模型 ID')
    parser.add_argument('--prompt', required=True, help='生成描述或编辑指令')
    parser.add_argument('--image', type=Path, help='编辑用原图；省略时生成新图')
    parser.add_argument('--size', default='1024x1024', help='请求尺寸（默认 1024x1024）')
    parser.add_argument('--quality', default='low', help='质量档位（默认 low）')
    parser.add_argument('--n', type=int, default=1, help='请求图片数量（默认 1）')
    parser.add_argument('--output-format', choices=('png', 'jpeg', 'webp'), default='png')
    parser.add_argument('--output', type=Path, help='一张图时指定新文件，多张图时指定新目录')
    parser.add_argument('--timeout', type=float, default=300, help='网络连接及读写超时秒数（默认 300）')
    args = parser.parse_args()
    config_path = PROJECT / '.env'
    names = {'BASE_URL', 'IMAGE_BASE_URL', 'IMAGE_MODEL', 'IMAGE_API_KEY', 'IMAGE_API_KEY_ENV'}
    settings = read_settings(config_path, names) if config_path.is_file() else {}
    configured_url = settings.get('IMAGE_BASE_URL', '')
    if '${BASE_URL}' in configured_url:
        base_url = settings.get('BASE_URL', '')
        if not base_url:
            parser.error('IMAGE_BASE_URL 引用了 BASE_URL，请在项目根目录 .env 中填写 BASE_URL')
        configured_url = configured_url.replace('${BASE_URL}', base_url)
    if args.base_url is None:
        args.base_url = configured_url
    if args.model is None:
        args.model = settings.get('IMAGE_MODEL', '')
    if not args.base_url or not args.model:
        parser.error('请在项目根目录 .env 中填写 IMAGE_BASE_URL 和 IMAGE_MODEL，参见 .env.example')
    args.key = None
    if args.api_key_env is None and args.base_url.rstrip('/') == configured_url.rstrip('/'):
        args.key = settings.get('IMAGE_API_KEY')
        if not args.key:
            args.api_key_env = settings.get('IMAGE_API_KEY_ENV')
            if args.api_key_env and args.env_file is None:
                args.env_file = Path(os.environ.get('DSH_HOME') or Path.home() / '.dsh') / '.env'
    if args.output is None:
        name = uuid.uuid4().hex
        if args.n == 1:
            name += '.' + args.output_format
        args.output = PROJECT / '.agents/cache/image-generation' / name
    if args.n < 1 or not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--n 和 --timeout 必须为正数')
    if not args.prompt.strip() or not args.model.strip():
        parser.error('--prompt 和 --model 不能为空')
    return args


def edit_body(fields, image):
    mime = mimetypes.guess_type(image.name)[0]
    extensions = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp'}
    if mime not in extensions:
        raise ValueError('原图扩展名必须为 PNG、JPEG 或 WebP')
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.extend([f'--{boundary}'.encode(), f'Content-Disposition: form-data; name="{name}"'.encode(),
                      b'', str(value).encode('utf-8')])
    parts.extend([f'--{boundary}'.encode(),
                  f'Content-Disposition: form-data; name="image"; filename="image.{extensions[mime]}"'.encode(),
                  f'Content-Type: {mime}'.encode(), b'', image.read_bytes(), f'--{boundary}--'.encode(), b''])
    return f'multipart/form-data; boundary={boundary}', b'\r\n'.join(parts)


def request_images(args, key):
    url = urlsplit(args.base_url)
    if url.scheme not in ('http', 'https') or not url.hostname or url.username is not None or url.query or url.fragment:
        raise ValueError('--base-url 必须是无凭据、查询参数和片段的 HTTP(S) 地址')
    fields = dict(model=args.model, prompt=args.prompt, n=args.n, size=args.size,
                  quality=args.quality, output_format=args.output_format)
    if args.image is None:
        endpoint = 'generations'
        content_type, body = 'application/json', json.dumps(fields, ensure_ascii=False).encode('utf-8')
    else:
        endpoint = 'edits'
        content_type, body = edit_body(fields, args.image)
    connection = (HTTPSConnection if url.scheme == 'https' else HTTPConnection)(url.hostname, url.port, timeout=args.timeout)
    try:
        headers = {'Content-Type': content_type, 'Accept': 'application/json'}
        if key:
            headers['Authorization'] = f'Bearer {key}'
        connection.request('POST', f"{url.path.rstrip('/')}/images/{endpoint}", body, headers)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f'图片接口返回 HTTP {response.status}')
        return json.load(response)
    finally:
        connection.close()


def decode_image(item, fmt):
    if not isinstance(item, dict) or not isinstance(item.get('b64_json'), str):
        raise ValueError('响应缺少 b64_json 图片数据')
    data = base64.b64decode(item['b64_json'], validate=True)
    if fmt == 'png':
        matches = data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16] == b'IHDR' and data[-8:-4] == b'IEND'
    elif fmt == 'jpeg':
        matches = data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9')
    else:
        matches = data.startswith(b'RIFF') and data[8:12] == b'WEBP' and int.from_bytes(data[4:8], 'little') + 8 == len(data)
    if not matches:
        raise ValueError(f'返回数据不符合请求的 {fmt} 文件格式')
    return data


def bearer_key(name, env_file):
    if not name:
        return None
    if not name.isascii() or not name.isidentifier():
        raise ValueError('--api-key-env 应填写环境变量名')
    key = os.environ.get(name)
    if key is None and env_file is not None:
        key = read_settings(env_file.expanduser(), {name}).get(name)
    if not key:
        raise ValueError(f'未设置密钥变量 {name}')
    return key


def generate(args):
    key = args.key or bearer_key(args.api_key_env, args.env_file)
    if key and (not key.isascii() or not key.isprintable() or any(char.isspace() for char in key)):
        raise ValueError('密钥包含无法用于 Bearer 认证的字符')
    target = args.output.absolute()
    if os.path.lexists(target):
        raise FileExistsError(f'输出位置已被占用：{target}')
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        response = request_images(args, key)
        items = response.get('data') if isinstance(response, dict) else None
        if not isinstance(items, list) or len(items) != args.n:
            raise ValueError('接口返回的图片数量与 --n 不一致')
        files = []
        for index, item in enumerate(items, start=1):
            staged = Path(scratch) / f'{index}.{args.output_format}'
            staged.write_bytes(decode_image(item, args.output_format))
            files.append(staged)
        if args.n == 1:
            os.link(files[0], target)
            return [str(target)]
        target.mkdir()
        published = []
        try:
            for staged in files:
                destination = target / staged.name
                os.link(staged, destination)
                published.append(destination)
        except OSError:
            for destination in published:
                destination.unlink()
            target.rmdir()
            raise
        return [str(path) for path in published]


if __name__ == '__main__':
    try:
        paths = generate(arguments())
    except (OSError, ValueError, HTTPException) as error:
        print(f'图片请求失败：{error}', file=sys.stderr)
        sys.exit(1)
    print(json.dumps({'images': paths}, ensure_ascii=False))
