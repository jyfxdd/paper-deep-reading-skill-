"""A structural check. The reader still verifies meaning, numbers and image content."""
from pathlib import Path
import re,sys
from urllib.parse import unquote, urlsplit
from PIL import Image

FORMATS={'.png':'PNG','.jpg':'JPEG','.jpeg':'JPEG','.webp':'WEBP'}

def image_issue(folder, link):
    """Resolve portable inline image URLs before opening local raster files."""
    try:
        url=urlsplit(link.strip().removeprefix('<').removesuffix('>'))
        path=unquote(url.path,errors='strict').replace('\\','/')
        if url.scheme or url.netloc or path.startswith('/') or ':' in path:
            return '需要相对路径'
        root=folder.resolve()
        target=(root/path).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            return '图片不存在或超出报告目录'
        expected=FORMATS.get(target.suffix.lower())
        if expected:
            with Image.open(target, formats=[expected]) as im:
                im.verify()
            # Pillow requires reopening after verify() to actually decode pixels.
            with Image.open(target, formats=[expected]) as im:
                im.load()
    except (OSError, ValueError, SyntaxError, RuntimeError, Image.DecompressionBombError):
        return '图片路径、格式或数据异常'


def check(file):
    doc=file.read_text(encoding='utf8')
    for tag in ('覆盖','证据','局限'):
        if tag not in doc: yield f'缺少 {tag}'
    images=re.findall(r'!\[[^\]]*\]\(([^)]*)\)',doc)
    for img in images:
        issue=image_issue(file.parent,img)
        if issue: yield f'检查图片 {img} · {issue}'
    if not images and '缺图' not in doc: yield '缺少插图或缺图原因'
    if re.search(r'(?i)(?:(?<![A-Za-z0-9_])[A-Z]:[\\/]|/Users/|/home/|file://|<TODO>)',doc):yield '检查本机路径或占位符'
    if '架构' in doc and '不适用' not in doc:
        for tag in ('形状','训练','推理'):
            if tag not in doc:yield f'架构缺少 {tag}'

if __name__=='__main__':
    if len(sys.argv)<2:sys.exit('check.py report.md ...')
    errors=[f'{p} {e}' for p in sys.argv[1:] for e in check(Path(p))]
    if errors: sys.exit('\n'.join(errors))
    print('OK',len(sys.argv)-1)
