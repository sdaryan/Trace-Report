import os
import shutil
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
        self.app = Path(tmp.name) / 'app'
        self.app.mkdir()
        for name in ('public_layout.py', 'trace_report.py'):
            shutil.copy(ROOT / name, self.app)
        ref = Workbook()
        for row in [('کد','مرکز کاری'), ('P1','مرکز فهرست'), (123,'الف'), (123,'ب')]:
            ref.active.append(row)
        ref.save(self.app / 'list.xlsx')

    def make_input(self, records, headers=HEAD):
        w = Workbook(); s = w.active; s.append(headers)
        for lot, code, batch, qty, unit in records:
            s.append(['پروژه نمونه', 'P1', lot, code, 'ماده ' + code, batch, None, qty, unit, 'مرکز نمونه'])
        w.save(self.src)

    def cli(self, answer='', paths=None):
        args = [self.src] if paths is None else paths
        return subprocess.run([sys.executable, str(self.app / 'trace_report.py'), *map(str, args)],
                              input=answer, capture_output=True, encoding='utf-8', timeout=30,
                              env={**os.environ, 'TRACE_DATA_DIR': str(self.app), 'PYTHONUTF8': '1'})

    def test_literal(self):
        self.make_input([('=1+1','40001','=2+2',1,'kg')])
        book = load_workbook(self.src)
        for key in ('C2','F2'):
            book.active[key].data_type = 's'
        book.save(self.src)
        book.close()
        self.assertEqual(self.cli().returncode, 0)
        w = load_workbook(self.dst)
        self.addCleanup(w.close)
        self.assertEqual(w.active['D3'].value, '=2+2')
        self.assertEqual(w.active['D3'].data_type, 's')
        self.assertEqual(w.worksheets[1]['D2'].data_type, 's')

    def test_totals_and_no_overwrite(self):
        self.make_input([('L1','40001','DEMO-A',1.5,'عدد'), ('L2','40001','DEMO-A',2,'عدد'),
                         ('L1','40001',None,1,'عدد'), ('L1','10001','DEMO-B',4,'گرم')])
        before = self.src.read_bytes(); r = self.cli(); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.src.read_bytes(), before)
        w = load_workbook(self.dst); self.addCleanup(w.close)
        self.assertEqual(w.sheetnames, ['ردیابی مصرف', 'مجموع مواد مصرفی', 'مجموع اقلام نیمه ساخته', 'ردیابی معکوس'])
        self.assertEqual([row[:6] for row in list(w.worksheets[2].values)[3:]],
                         [(40001,'ماده 40001','DEMO-A',1.5,'عدد','L1'),(40001,'ماده 40001','DEMO-A',2,'عدد','L2')])
        self.assertEqual(list(w.worksheets[1].values)[-1], (40001,'ماده 40001','عدد',2.5,2,4.5))
        self.assertEqual(w.worksheets[0]['A3'].value, 'L1')
        self.assertEqual(w.worksheets[0]['A4'].value, 'مرکز فهرست')
        self.assertTrue(any(d.hidden and d.outlineLevel for d in w.worksheets[0].row_dimensions.values()))
        w.close(); saved = self.dst.read_bytes(); r = self.cli('n\n'); self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.dst.read_bytes(), saved)
        r = self.cli('y\n')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Existing file kept', r.stderr)
        self.assertEqual(self.dst.read_bytes(), saved)

    def test_annual_outline(self):
        self.make_input([('L2','40001','07',2,'kg'), ('L1','40001','07','1/5','kg'),
                         ('L1','40001','B',4,'kg'), ('L1','40001','-',10,'kg'),
                         ('L2','10001','X',8,'kg'), ('L2','40002','C',1,'kg')])
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        book = load_workbook(self.dst); self.addCleanup(book.close)
        first, second, third, search = book.worksheets
        visible = lambda s: [row[0].value for row in s.iter_rows(min_row=3) if not s.row_dimensions[row[0].row].hidden]
        self.assertEqual(visible(first), ['L1', 'L2'])
        self.assertEqual({d.outlineLevel for d in first.row_dimensions.values()}, {0,1,2})
        self.assertEqual(sum(c.value or 0 for c in first['F'][2:] if first.row_dimensions[c.row].hidden), 26.5)
        self.assertEqual([x[7] for x in list(first.values) if x[1]==40001], [15.5,2])
        self.assertEqual(list(second.values)[3][3:], (15.5,2,17.5))
        self.assertEqual(visible(third), [40001]*4+[40002])
        self.assertEqual(third['D3'].value, 'جمع: 7.5')
        self.assertEqual([(x[2],x[3],x[5]) for x in list(third.values)[3:]], [('07',1.5,'L1'),('07',2,'L2'),('B',4,'L1'),('C',1,'L2')])
        self.assertEqual(third.auto_filter.ref,'A2:F7')
        self.assertEqual(first['F3'].value,'ثبت نشده')
        self.assertEqual(search['B2'].number_format,'@')
        self.assertIn('MATCH(',search['H4'].value)
        self.assertIn('INDEX(',search['F8'].value)
        self.assertIn('B2:D2',str(search.merged_cells))
        self.assertFalse(third.sheet_properties.outlinePr.summaryBelow)
        self.assertEqual(third['B4'].font.name,'2  Nazanin')
        self.assertEqual(first['C4'].font.name,'2  Mitra')

    def test_sterile_root(self):
        ref=load_workbook(self.app/'list.xlsx'); ref.active['B2']='استریل'
        ref.active.append(['45001','بسته بندی']); ref.save(self.app/'list.xlsx'); ref.close()
        self.make_input([('L1','45001','۰۷',3,'عدد'),('L1','45001','۰۷',5,'عدد'),
                         ('L1','45001','۷',4,'عدد'),('L1','10001','G',50,'کیلوگرم'),('L2','10002','A',11,'عدد')])
        self.assertEqual(self.cli().returncode,0)
        w=load_workbook(self.dst); self.addCleanup(w.close)
        self.assertEqual(w.active['A1'].value,'گزارش ردیابی مصرف مواد اولیه')
        self.assertEqual(w.active['F3'].value,12)
        self.assertEqual(w.active['F3'].number_format,'"تعداد تولید شده "0')
        self.assertIsNone(w.active['F3'].comment)
        self.assertEqual([x[2:4] for x in list(w.worksheets[2].values)[3:]], [('۰۷',8),('۷',4)])

    def test_drop_and_folder(self):
        self.make_input([('L1','40001','A',1,'عدد')])
        folder = self.src.parent
        other = folder / 'ورودی دوم-.xlsx'
        other.write_bytes(self.src.read_bytes())
        r = self.cli(f'"{self.src}" "{other}"\n', [])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(other.with_stem(other.stem+'-').exists())
        original = self.dst.read_bytes()
        (folder / '~$lock.xlsx').write_bytes(b'lock')
        (folder / 'nested').mkdir()
        (folder / 'nested' / 'bad.xlsx').write_bytes(b'bad')
        new = folder / 'new.xlsx'
        new.write_bytes(self.src.read_bytes())
        r = self.cli(paths=[folder])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('Created: 1 | Skipped: 4 | Failed: 0', r.stdout)
        self.assertEqual(self.dst.read_bytes(), original)
        self.assertTrue((folder / 'new-.xlsx').exists())

    def test_batch_continues_on_error(self):
        self.make_input([('L1','40001','A',1,'عدد')])
        bad = self.src.parent / 'broken.xlsx'
        bad.write_bytes(b'bad')
        r = self.cli(paths=[bad, self.src, self.src])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Created: 1 | Skipped: 0 | Failed: 1', r.stdout)
        self.assertTrue(self.dst.exists())

    def test_ambiguous_and_unknown(self):
        self.make_input([('L1','40001','A',1,'عدد')]*3)
        w = load_workbook(self.src)
        for i, (code, hint) in enumerate([('۱۲۳','الف'), ('123',''), ('999','ب')], 2):
            w.active.cell(i,2).value = code
            w.active.cell(i,10).value = hint
        w.save(self.src)
        w.close()
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        w = load_workbook(self.dst)
        self.addCleanup(w.close)
        self.assertEqual({x.value for x in w.worksheets[0]['A'][2:]},
                         {'الف','نیازمند بررسی (کد 123)','نامشخص (کد 999)'})

    def test_bad_unit(self):
        self.make_input([('L1','40001','A',1,'عدد'), ('L1','40001','A',1,'گرم')]); r = self.cli()
        self.assertNotEqual(r.returncode, 0); self.assertIn('inconsistent unit', r.stderr); self.assertFalse(self.dst.exists())

    def test_missing_columns(self):
        self.make_input([], ['Quantity']); r = self.cli()
        self.assertNotEqual(r.returncode, 0); self.assertIn('Missing required', r.stderr); self.assertFalse(self.dst.exists())
