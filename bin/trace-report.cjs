#!/usr/bin/env node
'use strict';
const {spawnSync} = require('node:child_process');
const {mkdtempSync, rmSync} = require('node:fs');
const {tmpdir} = require('node:os');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const py = process.env.TRACE_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
function run(args, quiet = false) {
  const r = spawnSync(py, ['-I', '-B', ...args], {stdio:quiet?'ignore':'inherit',
    env:{...process.env, TRACE_DATA_DIR:process.env.TRACE_DATA_DIR || process.cwd()}});
  if (r.error) throw new Error('Python 3.11+ with pip required. Set TRACE_PYTHON.');
  return r.status ?? 1;
}
const args = process.argv.slice(2);
const check = `import sys, importlib.metadata as m
sys.exit(0 if all(m.version(k)==v for k,v in [('openpyxl','3.1.5'),('et-xmlfile','2.0.0'),('defusedxml','0.7.1')]) else 1)`;
const launch = `import runpy,sys
root,deps=sys.argv[1:3]
sys.path[:0]=[root]+([deps] if deps else [])
sys.argv=sys.argv[3:]
runpy.run_path(sys.argv[0],run_name='__main__')`;
let deps = '';
try {
  if (run(['-c','import sys;sys.exit(sys.version_info < (3,11))'])) throw new Error('Python 3.11+ required');
  if (run(['-c',check],true)) {
    deps = mkdtempSync(path.join(tmpdir(),'trace-'));
    console.error('Fetching hash-locked runtime wheels into a temporary directory.');
    if (run(['-m','pip','install','--disable-pip-version-check','--only-binary=:all:','--require-hashes','--no-deps','--target',deps,'-r',path.join(root,'requirements.txt')])) throw new Error('Install the locked requirements in a venv for offline use.');
  }
  process.exitCode=run(['-X','utf8','-c',launch,root,deps,path.join(root,'trace_report.py'),...args]);
} catch (err) {
  console.error(err.message); process.exitCode=1;
} finally {
  if (deps) rmSync(deps,{recursive:true,force:true});
}
