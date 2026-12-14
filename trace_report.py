import os
import re
from time import monotonic
import sys
import tempfile
from collections import defaultdict
from copy import copy
from decimal import Decimal
from itertools import groupby
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as letter

VERSION = '4.1'


def reverse_panel(sh, styles, end):
    from openpyxl.styles import PatternFill
    sh.unmerge_cells('A1:E1')
    sh.merge_cells('A1:F1')
    sh['A1']='مجموع اقلام نیمه ساخته'
    search=sh.parent.create_sheet('ردیابی معکوس')
    search.merge_cells('A1:F1'); search['A1']._style=copy(sh['A1']._style)
    search['A1']='ردیابی معکوس | جست‌وجوی کد، نام، بهر ماده یا بهر محصول'
    headers=['کد کالا','نام نیمه‌ساخته','بهر ماده','مقدار مصرف','واحد','بهر محصول']
    for sheet,row in ((sh,2),(search,3)):
        sheet.sheet_view.rightToLeft=True; sheet.sheet_view.showGridLines=False
        from openpyxl.worksheet.views import Selection
        sheet.freeze_panes='A'+str(row+1); sheet.print_title_rows=f'1:{row}'
        active='A3' if sheet is sh else 'B2'
        sheet.sheet_view.selection=[Selection(activeCell='A1',sqref='A1'),Selection(pane='bottomLeft',activeCell='A'+str(row+1),sqref='A'+str(row+1))]
        if sheet is search:
            sheet.sheet_view.pane.activePane='topLeft'
            sheet.sheet_view.selection[0]=Selection(activeCell=active,sqref=active)
        sheet.sheet_properties.pageSetUpPr.fitToPage=True
        sheet.page_setup.fitToWidth=1; sheet.page_setup.fitToHeight=0
        sheet.sheet_view.zoomScale=85; sheet.row_dimensions[1].height=30
        sheet.row_dimensions[row].height=26
        for j,width in enumerate([16,47,24,19,17,25],1):
            sheet.column_dimensions[letter(j)].width=width
            cell=sheet.cell(row,j); cell._style=copy(styles[2][min(j,5)-1]); cell.value=headers[j-1]
    sh.auto_filter.ref=f'A2:F{end}'
    sh.print_area=f'A1:F{end}'
    search.row_dimensions[2].height=30
    for j in range(1,7): search.cell(2,j)._style=copy(styles[2][min(j,5)-1])
    search['A2']='جست‌وجو'; search['E2']='نتایج'
    search['B2']._style=copy(styles[3][1]); search['B2'].fill=PatternFill('solid',fgColor='FFE699')
    search['B2'].number_format='@'; search.merge_cells('B2:D2')
    search.column_dimensions['G'].hidden=search.column_dimensions['H'].hidden=True
    search['G3']=0; last=end+1
    search['F2']=f'=IF(B2="","عبارت را وارد کنید",IF(G{last}=0,"یافت نشد",G{last}&" مورد"))'
    src="'"+sh.title+"'!"
    for i in range(4,last+1):
        fields='&" "&'.join(f'{src}{col}{i-1}' for col in 'ABCF')
        search[f'G{i}']=f'=G{i-1}+IF(AND(ISNUMBER({src}D{i-1}),$B$2<>"",ISNUMBER(FIND(UPPER($B$2),UPPER({fields})))),1,0)'
        search[f'H{i}']=f'=IF(ROW()-3>$G${last},0,MATCH(ROW()-3,$G$4:$G${last},0))'
        search.row_dimensions[i].height=22
        for j,col in enumerate('ABCDEF',1):
            cell=search.cell(i,j); cell._style=copy(styles[3][min(j,5)-1]); cell.number_format='General'
            cell.value=f'=IF($H{i}=0,"",INDEX({src}{col}$3:{col}${end},$H{i}))'


HOME = Path(__file__).resolve().parent
DATA = Path(os.environ.get('TRACE_DATA_DIR') or HOME).expanduser().resolve()

def bar(n, msg):
    print(f'\r[{"#" * (n//4):25s}] {n:3d}%  {msg:28s}', end='\n' if n==100 else '', flush=True)

def banner():
    print(f'Trace_Report v{VERSION}')
    try:
        from pyfiglet import Figlet
        import colorama
    except ImportError:
        print('Trace_Report - Siavash Darian')
        return
    colorama.just_fix_windows_console()
    for i,line in enumerate(Figlet(font='slant',width=110).renderText('Trace_Report').splitlines()):
        print(f'\033[1;{[96,94,95,91,93,92][i%6]}m{line}\033[0m')
    print('    Siavash Darian\n')

def ident(x):
    return int(x) if x.isdecimal() and len(x)<=15 and (len(x)==1 or x[0]!='0') else x

def fmt(q):
    frac=format(q,'f').partition('.')[2].rstrip('0'); return '#,##0'+('.'+'0'*len(frac) if frac else '')

REFERENCE = DATA / 'list.xlsx'


def code_key(value):
    text = '' if value is None else str(value).strip()
    return ''.join(str(int(ch)) if ch.isdecimal() else ch for ch in text)


def load_centers():
    if not REFERENCE.is_file():
        raise FileNotFoundError('Place list.xlsx beside trace_report.py or in TRACE_DATA_DIR')
    book = load_workbook(REFERENCE, read_only=True, data_only=True)
    centers = defaultdict(set)
    try:
        rows = iter(book.worksheets[0].values)
        header = [str(x).strip() for x in next(rows, ())]
        if 'کد' not in header or 'مرکز کاری' not in header:
            raise ValueError('list.xlsx requires columns: کد | مرکز کاری')
        i, j = header.index('کد'), header.index('مرکز کاری')
        for n, row in enumerate(rows, 2):
            code = code_key(row[i])
            center = str(row[j] or '').strip()
            if not code and not center:
                continue
            if not code or not center:
                raise ValueError(f'Incomplete list.xlsx entry at row {n}')
            centers[code].add(center)
    finally:
        book.close()
    if not centers:
        raise ValueError('No work centers in list.xlsx')
    return dict(centers)


def resolve_center(centers, product, hint):
    options = centers.get(code_key(product), set())
    if len(options) == 1:
        return next(iter(options))
    if hint in options:
        return hint
    if not options:
        return f'نامشخص (کد {product or "خالی"})'
    return f'نیازمند بررسی (کد {product})'


class Skipped(Exception):
    pass


def run(path, *, batch=False, centers=None):
    started=monotonic()
    src=Path(path).expanduser().resolve(); dst=src.with_stem(src.stem+'-')
    if src.suffix.lower()!='.xlsx' or not src.is_file(): raise ValueError('Select an existing .xlsx workbook.')
    if src in (HOME/'template.xlsx', REFERENCE): raise ValueError('Select a raw workbook, not a project workbook.')
    if centers is None:
        centers = load_centers()
    if dst.exists():
        if batch:
            raise Skipped('Output already exists')
        raise ValueError('Output already exists. Existing file kept.')
    bar(4,'Opening raw workbook'); raw=load_workbook(src,read_only=True,data_only=True)
    groups=defaultdict(lambda:defaultdict(dict)); names=defaultdict(set); units={}; sums=defaultdict(lambda:defaultdict(Decimal)); total=defaultdict(Decimal); stations={}
    destinations=defaultdict(lambda:defaultdict(Decimal))
    warnings = set()
    try:
        report_tabs = ['ردیابی مصرف', 'مجموع مواد مصرفی', 'مجموع اقلام نیمه ساخته']
        if batch and raw.sheetnames in (report_tabs, report_tabs + ['ردیابی معکوس']):
            raise Skipped('Already a report')
        rows=iter(raw.worksheets[0].values); hdr=[str(h).strip() for h in next(rows,())]; need='نام محصول|کد محصول|بچ محصول|کد ماده|نام ماده|بچ ماده|شماره آزمایشگاه ماده|Quantity|uname'.split('|')
        if not set(need)<=set(hdr): raise ValueError('Missing required raw workbook columns: '+', '.join(set(need)-set(hdr)))
        bar(16,'Grouping material records')
        for n,row in enumerate(rows,2):
            d={h:str(v).strip() if v is not None else '' for h,v in zip(hdr,row)}
            if not any(d.values()): continue
            name,pc,lot,c,mat,b,lab,qty,u=[d.get(h,'') for h in need]
            hint = d.get('مرکز کاری') or d.get('ایستگاه کاری') or ''
            center = resolve_center(centers, pc, hint)
            if center not in centers.get(code_key(pc), ()):
                warnings.add(center)
            p=(name,pc,lot,center); stations[p]=center
            if not c.isdecimal() or units.setdefault(c,u)!=u: raise ValueError(f'Invalid material code or inconsistent unit at row {n}.')
            try:
                q=Decimal(qty.replace('/','.').replace('٫','.').replace(',','').replace('٬',''))
                if not q.is_finite(): raise ValueError('Non-finite quantity')
            except Exception as e: raise ValueError(f'Invalid Quantity at row {n}.') from e
            if int(c[0])==4 and b not in ('','بدون بچ','-','—'):
                destinations[c,b][lot]+=q
            rec=groups[p][c].setdefault(b,[Decimal(0),set(),set()]);rec[0]+=q;rec[1].add(mat);rec[2].add(lab);names[c].add(mat);sums[c][lot]+=q;total[c]+=q
    finally: raw.close()
    if not groups: raise ValueError('No material records found.')
    bar(38,'Loading report template')
    from public_layout import layout
    w=layout(); s,t,batch_sheet=w.worksheets
    lots=sorted({p[2] for p in groups}); annual=len(lots)>1
    s['A1']='گزارش ردیابی مصرف مواد اولیه'
    w.properties.version=str(VERSION)
    if annual:
        s.column_dimensions['F'].width=32
        s.column_dimensions['A'].width=23
        s.sheet_format.outlineLevelRow=2
        s.print_title_rows='1:2'
    def prepare(sh):
        styles={i:[copy(c._style) for c in sh[i]] for i in range(1,sh.max_row+1)}
        for rng in list(sh.merged_cells.ranges):
            if rng.min_row>=3:sh.unmerge_cells(str(rng))
        sh.delete_rows(3,sh.max_row);sh.row_dimensions.clear();return styles
    # Reuse each exact styled row when the new group fits the template block.
    blocks=sorted((rng.min_row,rng.max_row) for rng in s.merged_cells.ranges if rng.min_row>2 and rng.min_col==rng.max_col==1)
    st=prepare(s);ts=prepare(t);s.row_dimensions[1].height=s.row_dimensions[2].height=30;t.row_dimensions[1].height=27.6;t.row_dimensions[2].height=21.75
    def station(p):
        return stations[p]
    for warning in sorted(warnings):
        print(f'\nCheck list.xlsx: {warning}')
    rank={'استریل':0,'بسته بندی':1,'صافی دیالیز':2};r=3; bar(50,'Writing workstation groups')
    by_lot=defaultdict(list)
    for p in groups: by_lot[p[2]].append(p)
    previous=None
    for p in sorted(groups,key=lambda p:(p[2],rank.get(station(p),3),station(p),p)):
        if annual and previous!=p[2]:
            previous=p[2]; members=by_lot[previous]
            labels=[q[0] for q in members if q[1] not in units] or [q[0] for q in members]
            feeds=defaultdict(Decimal)
            for root in members:
                if station(root)=='استریل' and root[1] not in units:
                    for code,batches in groups[root].items():
                        if units[code]=='عدد' and resolve_center(centers,code,'')=='بسته بندی':
                            feeds[root[1],code]+=sum(v[0] for v in batches.values())
            count=next(iter(feeds.values())) if len(feeds)==1 else ('نیازمند بررسی' if feeds else 'ثبت نشده')
            banner_values=[previous or 'بدون بچ','بچ محصول','، '.join(sorted(set(labels))),None,
                           f'{len({station(q) for q in members})} مرکز',None,
                           f'{len({k for q in members for k in groups[q]})} قلم',None]
            for j,value in enumerate(banner_values,1):
                cell=s.cell(r,j,value); cell._style=copy(st[2][j-1])
                if value is not None: cell.data_type='s'
            s.cell(r,6,count).number_format=('"تعداد تولید شده "'+fmt(count).replace('#,##','')) if isinstance(count,Decimal) else 'General'
            s.merge_cells(start_row=r,end_row=r,start_column=3,end_column=4)
            s.merge_cells(start_row=r,end_row=r,start_column=7,end_column=8)
            s.row_dimensions[r].height=30; s.row_dimensions[r].collapsed=True; r+=1
        start=r;stage=rank.get(station(p),2);mats=groups[p]; codes=sorted(mats,key=int)
        block=blocks[stage] if stage<len(blocks) else None
        fits=block and block[1]-block[0]+1==sum(len(v)+(len(v)>1) for v in mats.values())
        for c in codes:
            batches=mats[c];multi=len(batches)>1;head=r; material='، '.join(sorted(set.union(*(v[1] for v in batches.values())))); summary=sum(v[0] for v in batches.values())
            lines=[]
            if multi:lines.append([ident(c),material,f'{len(batches)} مورد',None,None,units[c],summary])
            for b,(q,_,labs) in sorted(batches.items(),key=lambda z:(-z[1][0],z[0])):
                lines.append([None if multi else ident(c),None if multi else material,ident(b) if b else 'بدون بچ',ident('، '.join(sorted(labs-{''}))) or '—',q,units[c],None if multi else summary])
            for line in lines:
                proto=3 if stage==0 else 5 if stage==1 else 14 if r==start else 80 if c==codes[-1] and line is lines[-1] else 15 if multi and r!=head else 18
                if fits: proto=block[0]+r-start
                for j,v in enumerate([station(p) if r==start else None,*line],1):
                    x=s.cell(r,j,v);x._style=copy(st[proto][j-1]);
                    if isinstance(v,Decimal):x.number_format=fmt(v)
                    elif j in (2,4,5):x.number_format='0' if isinstance(v,int) else 'General'
                if annual:
                    s.row_dimensions[r].outlineLevel=1; s.row_dimensions[r].hidden=True
                s.row_dimensions[r].height=25.05;r+=1
            if multi:s.row_dimensions.group(head+1,r-1,outline_level=2 if annual else 1,hidden=True);s.row_dimensions[head].collapsed=True
        if r-start>1:s.merge_cells(start_row=start,start_column=1,end_row=r-1,end_column=1)
    bar(72,'Writing material totals');last=4+len(lots);t.unmerge_cells('A1:E1');t.merge_cells(start_row=1,start_column=1,end_row=1,end_column=last);t.column_dimensions['C'].min=3;t.column_dimensions['C'].max=last-1
    if last!=5: del t.column_dimensions['E']
    t.column_dimensions[letter(last)].width=21.5546875
    for j,v in enumerate(['کد کالا','نام کالا','واحد سنجش',*lots,'جمع کل مصرف هر قلم'],1):
        x=t.cell(2,j);x.value=v;x._style=ts[2][min(j,4)-1 if j!=last else 4]
    for i,c in enumerate(sorted(total,key=int),3):
        for j,v in enumerate([ident(c),'، '.join(sorted(names[c])),units[c],*[sums[c][b] for b in lots],total[c]],1):
            x=t.cell(i,j,v);x._style=copy(ts[31 if i==len(total)+2 else 3][min(j,4)-1 if j!=last else 4]);
            if isinstance(v,Decimal) and j!=last:x.number_format=fmt(v)
        t.row_dimensions[i].height=19.95
    table=t.tables['Table4']; original=table.tableColumns[:]; table.tableColumns=[]
    for j in range(1,last+1):
        col=copy(original[4 if j==last else min(j,4)-1]);col.id=j;col.name=str(t.cell(2,j).value);table.tableColumns.append(col)
    table.ref=table.autoFilter.ref=f'A2:{letter(last)}{len(total)+2}'
    bar(84,'Writing material batch totals')
    if annual:
        batch_sheet.sheet_properties.outlinePr.summaryBelow=False
        batch_sheet.sheet_format.outlineLevelRow=1
        batch_sheet.print_title_rows='1:2'
    footer_thick=batch_sheet.row_dimensions[batch_sheet.max_row].thickBot
    styles=prepare(batch_sheet)
    for index in (1,2): batch_sheet.row_dimensions[index].height=t.row_dimensions[index].height
    keys=sorted(destinations,key=lambda key:(int(key[0]),key[0],key[1]))
    i=3
    for c,items in groupby(keys,key=lambda key:key[0]):
        pairs=list(items); grouped=annual and sum(len(destinations[k]) for k in pairs)>1
        name='، '.join(sorted(names[c]))
        if grouped:
            # Text keeps the column summable without counting detail twice.
            subtotal=sum(sum(destinations[key].values()) for key in pairs)
            display=format(subtotal,'f')
            if '.' in display: display=display.rstrip('0').rstrip('.')
            for j,value in enumerate([ident(c),name,f'{len(pairs)} بچ','جمع: '+display,units[c]],1):
                cell=batch_sheet.cell(i,j,value); cell._style=copy(styles[2][j-1])
            batch_sheet.cell(i,6)._style=copy(styles[2][4])
            batch_sheet.row_dimensions[i].height=25.05
            i+=1
        for key in pairs:
            for lot,amount in sorted(destinations[key].items()):
                values=[ident(c),name,key[1],amount,units[c],lot or 'بدون بچ']
                final=key==keys[-1] and lot==max(destinations[key])
                for j,v in enumerate(values,1):
                    cell=batch_sheet.cell(i,j,v);cell._style=copy(styles[max(styles) if final else 3][min(j,5)-1])
                    if j==4: cell.number_format=fmt(amount)
                    elif isinstance(v,str): cell.data_type='s'
                dim=batch_sheet.row_dimensions[i]; dim.height=19.95
                if grouped: dim.outlineLevel=1
                if final: dim.thickBot=footer_thick
                i+=1
    # Input text must never become a spreadsheet formula.
    for sheet in (s, t, batch_sheet):
        for row in sheet.iter_rows():
            for cell in row:
                if cell.data_type == 'f':
                    cell.data_type = 's'
    reverse_panel(batch_sheet,styles,i-1)
    bar(90,'Saving output workbook'); fd,tmp=tempfile.mkstemp(suffix='.xlsx',dir=src.parent);os.close(fd)
    try:
        w.save(tmp)
        # Publish without replacing a file created during the report run.
        try:
            os.link(tmp, dst)
        except FileExistsError:
            if batch:
                raise Skipped('Output already exists')
            raise ValueError('Output already exists. Existing file kept.')
        except OSError as exc:
            raise OSError('Use a writable folder supporting hard links (e.g. NTFS).') from exc
    finally:Path(tmp).unlink(missing_ok=True)
    bar(100,'Complete');print(f'Output: {dst}\nElapsed: {monotonic()-started:.2f} seconds');return dst

def dropped_paths(text):
    text = text.strip()
    if not text:
        raise ValueError('No input selected.')
    if '"' not in text and Path(text).exists():
        return [text]
    if os.name == 'nt' or '"' in text:
        # Preserve Windows drive letters, UNC paths and backslashes.
        return [p.strip('"') for p in re.findall(r'"[^"]+"|[^\s"]+', text)]
    import shlex
    return shlex.split(text)


def process(paths):
    files = {}
    batch = len(paths) > 1
    failed = saved = skipped = 0
    for item in paths:
        try:
            path = Path(item).expanduser().resolve()
            if path.is_dir():
                batch = True
                candidates = sorted(path.iterdir(), key=lambda p: p.name.casefold())
                for p in candidates:
                    if p.suffix.lower() == '.xlsx' and p.is_file() and not p.name.startswith('~$'):
                        src = p.resolve()
                        if src != HOME / 'template.xlsx' and src.name.casefold() != 'list.xlsx':
                            files[src] = None
            else:
                files[path] = None
        except (OSError, RuntimeError, ValueError) as exc:
            failed += 1
            print(f'Cannot read {item}: {exc}', file=sys.stderr)
    if not files:
        print('No input workbooks found.', file=sys.stderr)
        return 1
    centers = load_centers()
    for i, src in enumerate(files, 1):
        print(f'\n[{i}/{len(files)}] {src}')
        try:
            run(src, batch=batch, centers=centers)
            saved += 1
        except Skipped as exc:
            print(f'\nSkipped: {exc}')
            skipped += 1
        except Exception as exc:
            print(f'\nReport not created for {src}: {exc}', file=sys.stderr)
            failed += 1
    print(f'\nCreated: {saved} | Skipped: {skipped} | Failed: {failed}')
    return int(bool(failed))


if __name__ == '__main__':
    try:
        if sys.argv[1:] in (['--help'], ['-h']):
            print('Usage: trace-report-xlsx [FILE.xlsx ... | DIRECTORY | --demo NEW_DIRECTORY | --version]')
            sys.exit(0)
        if sys.argv[1:] == ['--version']:
            print(f'1.0.0 (report {VERSION})')
            sys.exit(0)
        if sys.argv[1:2] == ['--demo']:
            from public_layout import demo
            if len(sys.argv) != 3: raise ValueError('Specify one new directory')
            src = demo(Path(sys.argv[2]).resolve())
            REFERENCE = src.parent / 'list.xlsx'
            sys.exit(process([src]))
        banner()
        paths = sys.argv[1:] or dropped_paths(input('Drop Excel files or a folder here, then press Enter:\n> '))
        sys.exit(process(paths))
    except (Exception, KeyboardInterrupt) as exc:
        print(f'\nStopped: {exc}', file=sys.stderr)
        sys.exit(1)
