"""Build the downloadable source bundle using an explicit public file list."""
import hashlib
import re
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
FILES = ('README.md', 'LICENSE', 'PROJECT_SUMMARY.md', 'trace_report.py', 'template.xlsx', 'Run_Report.bat',
         'requirements.txt', 'docs/RELEASE.md', 'docs/images/workflow.svg',
         'tests/test_report.py', 'scripts/build_release.py')

if __name__ == '__main__':
    if len(sys.argv) != 2 or not re.fullmatch(r'v\d+\.\d+\.\d+(?:-rc\.\d+)?', sys.argv[1]):
        sys.exit('Usage: python scripts/build_release.py vX.Y.Z (or vX.Y.Z-rc.N)')
    name = 'Trace_Report-' + sys.argv[1]
    out = ROOT / 'dist' / (name + '.zip')
    out.parent.mkdir(exist_ok=True)
    with ZipFile(out, 'w', ZIP_DEFLATED) as z:
        for filename in FILES:
            z.write(ROOT / filename, name + '/' + filename)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_suffix('.zip.sha256').write_text(f'{digest}  {out.name}\n', encoding='ascii')
    print(out.name, digest)
