"""Bind README CI status offline to an owner-approved GitHub slug."""
import argparse
from pathlib import Path
import re


def bind(text, slug):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9-]*/[a-zA-Z0-9_][a-zA-Z0-9_.-]*', slug):
        raise ValueError('Use OWNER/REPOSITORY')
    url = f'https://github.com/{slug}/actions/workflows/ci.yml'
    result, count = re.subn(r'^\[!\[CI\]\(.*?\)\]\(.*?\)$',
                            f'[![CI]({url}/badge.svg)]({url})',text,flags=re.M)
    if count!=1:
        raise ValueError('Expected exactly one CI badge')
    return result


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slug')
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1]/'README.md'
    path.write_text(bind(path.read_text(encoding='utf8'),args.slug),encoding='utf8')
