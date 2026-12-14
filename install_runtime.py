"""Create a new project-local runtime. Never upgrade or remove an existing one."""
import os
from pathlib import Path
import subprocess
import sys
import venv

if __name__ == '__main__':
    if sys.version_info < (3,11):
        raise SystemExit('Python 3.11+ with venv required')
    root = Path(__file__).resolve().parent
    target = root/'.venv'
    target.mkdir(mode=0o700)
    venv.create(target,with_pip=True,symlinks=os.name=='posix')
    python = target/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    subprocess.run([str(python),'-I','-m','pip','install','--require-hashes',
                    '--only-binary=:all:','-r',str(root/'requirements.txt')],check=True)
    print(f'"{python}" "{root / "trace_report.py"}" --help')
