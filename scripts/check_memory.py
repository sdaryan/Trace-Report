"""Read-only checks for the source tree, not the runtime ZIP."""
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def check(root):
    index = root / 'AGENTS.md'
    guides = {root / 'README.md'}
    for area in ('docs', 'scripts', 'tests', '.github', 'tools', 'bin', 'ai_plugins'):
        folder = root / area
        guides.add(folder / 'README.md')
        if not folder.is_symlink():
            guides.update(p / 'README.md' for p in folder.rglob('*')
                          if not p.is_symlink() and p.is_dir() and '__pycache__' not in p.parts)
    records = {root / 'docs' / f'{name}.md': prefix for name, prefix in
               [('ERRORS', 'R'), ('LEARNINGS', 'L'), ('DECISIONS', 'D')]}
    links = {}
    ids = set()
    for path in sorted(guides | set(records) | {index} | set(root.glob('*.md')) | set((root/'docs/i18n').glob('*.md'))):
        if path.resolve() != path or not path.is_file() or path.stat().st_size > 2000000:
            raise ValueError(path.relative_to(root))
        text = path.read_text(encoding='utf-8')
        if not text.strip():
            raise ValueError(path.name)
        links[path] = set()
        for name in re.findall(r'\]\(([^)]+)\)', text):
            if name.startswith(('https://', 'http://', '#')):
                continue
            target = (path.parent / unquote(name.split('#')[0])).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                raise ValueError(f'Broken link in {path.name}: {name}')
            links[path].add(target)
        if path in records:
            entries = re.split(r'^### ', text, flags=re.M)[1:]
            if not entries:
                raise ValueError(path.name)
            for entry in entries:
                key = entry.partition(' | ')[0]
                if not re.fullmatch(records[path] + r'\d{3,}', key) or key in ids:
                    raise ValueError(key)
                if not re.search(r'\]\((?:\.\./|[\w-]+\.)', entry):
                    raise ValueError('Missing evidence: ' + key)
                ids.add(key)
    for guide in guides | set(records):
        if guide not in links[index]:
            raise ValueError('Missing route: ' + str(guide.relative_to(root)))
        if guide in guides and guide.parent != root and index not in links[guide]:
            raise ValueError('No return link: ' + str(guide.relative_to(root)))
    print(f'OK: {len(guides)} guides, {len(ids)} records')


if __name__ == '__main__':
    check(ROOT)
