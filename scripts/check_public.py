"""Scan staged/tracked paths and text for high-signal patterns without printing values."""
from pathlib import Path
import re
import subprocess

DENY = re.compile(r'(?i)(?:^|/)(?:\.env(?!\.example$)|\.npmrc|\.pypirc|private/|dist/|node_modules/|\.venv/)|\.(?:xlsx?|xlsm|xlsb|csv|tsv|ods|zip|tgz|key|log|pfx|pem|bin|db|exe|whl)$')
PATTERN = re.compile(rb'''(?ix)
    -----BEGIN\s(?:[A-Z]+\s)*PRIVATE\sKEY-----
    |(?:gh[pousr]_|github_pat_|sk-|hf_|xox[baprs]-|AIza|AKIA|ASIA)[a-z0-9_-]{16,}
    |(?:password|passwd|api[_-]?key|access[_-]?token|secret|auth[_-]?token)["']?[ \t]*[:=][ \t]*(?!os\.environ)["']?[a-z0-9+/_.=-]{8,}
    |https?://[^/\s:@]+:[^/\s@]+@
''')


def scan():
    bad = 0
    files = subprocess.check_output(['git','ls-files','-z']).split(b'\0')[:-1]
    if not files:
        raise SystemExit('No indexed paths')
    for raw in files:
        name = raw.decode('utf8')
        path = Path(name)
        if DENY.search(name) or path.is_symlink() or not path.is_file():
            bad += 1
            print('Review blocked path:',name)
            continue
        staged = subprocess.check_output(['git','show',':'+name])
        if PATTERN.search(staged) or PATTERN.search(path.read_bytes()):
            bad += 1
            print('Review possible secret in:',name)
    print(f'{len(files)} paths; {bad} flags')
    if bad:
        raise SystemExit(1)


if __name__=='__main__':
    scan()
