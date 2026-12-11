import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook, load_workbook

ROOT = Path(__file__).resolve().parents[1]
HEAD = 'نام محصول|کد محصول|بچ محصول|کد ماده|نام ماده|بچ ماده|شماره آزمایشگاه ماده|Quantity|uname|مرکز کاری'.split('|')


class ReportCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name) / 'demo input.xlsx'
        self.dst = self.src.with_stem('demo input-')

    def make_input(self, records, headers=HEAD):
        w = Workbook(); s = w.active; s.append(headers)
        for lot, code, batch, qty, unit in records:
            s.append(['پروژه نمونه', 'P1', lot, code, 'ماده ' + code, batch, None, qty, unit, 'مرکز نمونه'])
        w.save(self.src)

    def cli(self, answer=''):
        return subprocess.run([sys.executable, str(ROOT / 'trace_report.py'), str(self.src)],
                              input=answer, capture_output=True, encoding='utf-8', timeout=30,
                              env={**os.environ, 'PYTHONUTF8': '1'})

    def test_totals_and_no_overwrite(self):
        self.make_input([('L1','40001','DEMO-A',1.5,'عدد'), ('L2','40001','DEMO-A',2,'عدد'),
                         ('L1','40001',None,1,'عدد'), ('L1','10001','DEMO-B',4,'گرم')])
        before = self.src.read_bytes(); r = self.cli(); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.src.read_bytes(), before)
        w = load_workbook(self.dst); self.addCleanup(w.close)
        self.assertEqual(w.sheetnames, ['ردیابی مصرف', 'مجموع مواد مصرفی', 'مجموع اقلام نیمه ساخته'])
        self.assertEqual(list(w.worksheets[2].values)[2:], [(40001,'ماده 40001','DEMO-A',3.5,'عدد')])
        self.assertEqual(list(w.worksheets[1].values)[-1], (40001,'ماده 40001','عدد',2.5,2,4.5))
        self.assertTrue(any(d.hidden and d.outlineLevel for d in w.worksheets[0].row_dimensions.values()))
        w.close(); saved = self.dst.read_bytes(); r = self.cli('n\n'); self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.dst.read_bytes(), saved)

    def test_bad_unit(self):
        self.make_input([('L1','40001','A',1,'عدد'), ('L1','40001','A',1,'گرم')]); r = self.cli()
        self.assertNotEqual(r.returncode, 0); self.assertIn('inconsistent unit', r.stderr); self.assertFalse(self.dst.exists())

    def test_missing_columns(self):
        self.make_input([], ['Quantity']); r = self.cli()
        self.assertNotEqual(r.returncode, 0); self.assertIn('Missing required', r.stderr); self.assertFalse(self.dst.exists())
