"""A structural check. The reader still verifies meaning, numbers and image content."""
from pathlib import Path
import re,sys

def check(file):
    doc=file.read_text(encoding='utf8')
    for tag in ('覆盖','证据','局限'):
        if tag not in doc: yield f'缺少 {tag}'
    for img in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',doc):
        target=(file.parent/img).resolve()
        if not target.is_relative_to(file.parent.resolve()) or not target.is_file():
            yield '检查图片 '+img
    if '![' not in doc and '缺图' not in doc: yield '缺少插图或缺图原因'
    if re.search(r'(?i)(?:(?<![A-Za-z0-9_])[A-Z]:[\\/]|/Users/|/home/|file://|<TODO>)',doc):yield '检查本机路径或占位符'
    if '架构' in doc and '不适用' not in doc:
        for tag in ('形状','训练','推理'):
            if tag not in doc:yield f'架构缺少 {tag}'

if __name__=='__main__':
    if len(sys.argv)<2:sys.exit('check.py report.md ...')
    errors=[f'{p} {e}' for p in sys.argv[1:] for e in check(Path(p))]
    if errors: sys.exit('\n'.join(errors))
    print('OK',len(sys.argv)-1)
