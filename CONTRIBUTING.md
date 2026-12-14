# Contributing
Read [the terms](LICENSE) and [engineering map](AGENTS.md). Open a small issue first for schema, rights, model or output changes. Work on a topic branch. Use `type(scope): imperative summary` (feat, fix, docs, test, chore). Explain the observable change and migration. Contribute only work you may license. Do not bring private data or real screen captures into Git.

From a clean checkout with Python 3.11+, Node 22+ and a fresh virtual environment:
```sh
python -m pip install --require-hashes -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pyflakes ./*.py ai_plugins tests tools scripts
python -m pytest -q
python -IB scripts/check_memory.py
npm ci --ignore-scripts
npm test
python scripts/build_release.py
```
Use `python scripts/check_public.py` after staging. Include a negative synthetic test and expected result. For visual changes review RTL layout, light/dark rendering and alternative text; for dependency changes refresh hashes from trusted wheels. Do not enable live cloud calls in tests. Request review and keep release commits separate.
