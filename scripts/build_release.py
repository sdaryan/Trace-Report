from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT/'dist'
FILES = ('trace_report.py','public_layout.py','requirements.txt','LICENSE','LICENSE-MIT',
         'Run_Report.bat','QUICKSTART.md','ai_plugins/__init__.py','ai_plugins/example_plugin.py')


def build():
    DIST.mkdir(exist_ok=True)
    if DIST.is_symlink():
        raise ValueError('Unexpected output link')
    checks = []
    for label, extra in [('Portable',()), ('Setup',('install_runtime.py',))]:
        name = f'Trace-Report-1.0.0-{label}.zip'
        path = DIST/name
        expected = {}
        for relative in FILES+extra:
            src = ROOT/relative
            if src.resolve()!=src or not src.is_file():
                raise ValueError(relative)
            data = src.read_bytes().replace(b'\r\n',b'\n')
            if relative.endswith('.bat'):
                data = data.replace(b'\n',b'\r\n')
            expected[relative] = data
        if path.is_symlink():
            raise ValueError('Unexpected archive link')
        with ZipFile(path,'w') as archive:
            for key,data in expected.items():
                info = ZipInfo(key)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(path) as archive:
            if archive.namelist()!=list(expected) or any(archive.read(k)!=v for k,v in expected.items()):
                raise ValueError('Invalid package')
        checks.append(f'{sha256(path.read_bytes()).hexdigest()}  {name}')
    manifest = DIST/'SHA256SUMS'
    if manifest.is_symlink():
        raise ValueError('Unexpected manifest link')
    manifest.write_text('\n'.join(checks)+'\n',encoding='ascii',newline='\n')
    print(*checks,sep='\n')


if __name__=='__main__':
    build()
