import os
import re
from time import monotonic
import sys
import tempfile
from collections import defaultdict
from copy import copy
from decimal import Decimal
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as letter

HOME = Path(__file__).resolve().parent

def bar(n, msg):
    print(f'\r[{"#" * (n//4):25s}] {n:3d}%  {msg:28s}', end='\n' if n==100 else '', flush=True)

def banner():
    from pyfiglet import Figlet
    import colorama
    colorama.just_fix_windows_console()
    for i,line in enumerate(Figlet(font='slant',width=110).renderText('Trace_Report').splitlines()):
        print(f'\033[1;{[96,94,95,91,93,92][i%6]}m{line}\033[0m')
    print('    Siavash Darian\n')

def ident(x):
    return int(x) if x.isdecimal() and len(x)<=15 and (len(x)==1 or x[0]!='0') else x

def fmt(q):
    frac=format(q,'f').partition('.')[2].rstrip('0'); return '#,##0'+('.'+'0'*len(frac) if frac else '')

def run(path):
    started=monotonic()
    src=Path(path).expanduser().resolve(); dst=src.with_stem(src.stem+'-')
    if src.suffix.lower()!='.xlsx' or not src.is_file(): raise ValueError('Select an existing .xlsx workbook.')
    if src == HOME/'template.xlsx': raise ValueError('Select a raw workbook, not the template.')
    if dst.exists() and input(f'Output exists: {dst}\nReplace it? [y/N] ').strip().lower()!='y': raise ValueError('Cancelled. Existing file kept.')
    bar(4,'Opening raw workbook'); raw=load_workbook(src,read_only=True,data_only=True)
    groups=defaultdict(lambda:defaultdict(dict)); names=defaultdict(set); units={}; sums=defaultdict(lambda:defaultdict(Decimal)); total=defaultdict(Decimal); stations={}
    batch_totals=defaultdict(Decimal)
    try:
        rows=iter(raw.worksheets[0].values); hdr=[str(h).strip() for h in next(rows,())]; need='نام محصول|کد محصول|بچ محصول|کد ماده|نام ماده|بچ ماده|شماره آزمایشگاه ماده|Quantity|uname'.split('|')
        if not set(need)<=set(hdr): raise ValueError('Missing required raw workbook columns: '+', '.join(set(need)-set(hdr)))
        bar(16,'Grouping material records')
        for n,row in enumerate(rows,2):
            d={h:str(v).strip() if v is not None else '' for h,v in zip(hdr,row)}
            if not any(d.values()): continue
            name,pc,lot,c,mat,b,lab,qty,u=[d.get(h,'') for h in need]; station=d.get('مرکز کاری') or d.get('ایستگاه کاری') or ''; p=(name,pc,lot,station); stations[p]=station
            if not c.isdecimal() or units.setdefault(c,u)!=u: raise ValueError(f'Invalid material code or inconsistent unit at row {n}.')
            try: q=Decimal(qty.replace('/','.').replace('٫','.').replace(',','').replace('٬','')); assert q.is_finite()
            except Exception as e: raise ValueError(f'Invalid Quantity at row {n}.') from e
            if int(c[0])==4 and b not in ('','بدون بچ','-','—'):
                batch_totals[c,b]+=q
            rec=groups[p][c].setdefault(b,[Decimal(0),set(),set()]);rec[0]+=q;rec[1].add(mat);rec[2].add(lab);names[c].add(mat);sums[c][lot]+=q;total[c]+=q
    finally: raw.close()
    if not groups: raise ValueError('No material records found.')
    bar(38,'Loading report template'); w=load_workbook(HOME/'template.xlsx');s,t,batch_sheet=w.worksheets; lots=sorted({p[2] for p in groups}); roots=[p for p in groups if p[1] not in units]; title='، '.join(dict.fromkeys(' '.join(p[0].split()) for p in (roots or groups))); s['A1']=f'گزارش ردیابی مصرف مواد اولیه {title}   -   بچ محصول: '+ '، '.join(lots)
    def prepare(sh):
        styles={i:[copy(c._style) for c in sh[i]] for i in range(1,sh.max_row+1)}
        for rng in list(sh.merged_cells.ranges):
            if rng.min_row>=3:sh.unmerge_cells(str(rng))
        sh.delete_rows(3,sh.max_row);sh.row_dimensions.clear();return styles
    # Reuse each exact styled row when the new group fits the template block.
    blocks=sorted((rng.min_row,rng.max_row) for rng in s.merged_cells.ranges if rng.min_row>2 and rng.min_col==rng.max_col==1)
    st=prepare(s);ts=prepare(t);s.row_dimensions[1].height=s.row_dimensions[2].height=30;t.row_dimensions[1].height=27.6;t.row_dimensions[2].height=21.75
    def station(p):
        if stations[p]: return stations[p]
        if 'بسته بندی' in p[0].replace('\u200c',' '): return 'بسته بندی'
        if 'مونتاژ' in p[0]:return 'مونتاژ صافی دیالیز' if 'صافی دیالیز' in p[0] else 'مونتاژ'
        if p[1]=='80227':return 'استریل'
        return p[0]
    rank={'استریل':0,'بسته بندی':1,'مونتاژ صافی دیالیز':2};r=3;seen=set(); bar(50,'Writing workstation groups')
    for p in sorted(groups,key=lambda p:(rank.get(station(p),3),station(p),p)):
        start=r;stage=rank.get(station(p),2);mats=groups[p]; codes=sorted(mats,key=int)
        block=blocks[stage] if stage<len(blocks) else None
        fits=block and block[1]-block[0]+1==sum(len(v)+(len(v)>1) for v in mats.values())
        for c in codes:
            batches=mats[c];multi=len(batches)>1;head=r; material='، '.join(sorted(set.union(*(v[1] for v in batches.values())))); summary=total[c] if c not in seen else None;seen.add(c)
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
                s.row_dimensions[r].height=25.05;r+=1
            if multi:s.row_dimensions.group(head+1,r-1,outline_level=1,hidden=True);s.row_dimensions[head].collapsed=True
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
    batch_sheet['D2']=lots[0] if len(lots)==1 else 'مقدار مصرف'
    batch_sheet.auto_filter.ref=f'A2:E{len(batch_totals)+2}'
    footer_thick=batch_sheet.row_dimensions[batch_sheet.max_row].thickBot
    styles=prepare(batch_sheet)
    for index in (1,2): batch_sheet.row_dimensions[index].height=t.row_dimensions[index].height
    for i,(c,b) in enumerate(sorted(batch_totals,key=lambda key:(int(key[0]),key[0],key[1])),3):
        amount=batch_totals[c,b]
        values=[ident(c),'، '.join(sorted(names[c])),ident(b),amount,units[c]]
        for j,v in enumerate(values,1):
            cell=batch_sheet.cell(i,j,v);cell._style=copy(styles[max(styles) if i==len(batch_totals)+2 else 3][j-1])
            if j==4: cell.number_format=fmt(amount)
        batch_sheet.row_dimensions[i].height=19.95
        if i==len(batch_totals)+2: batch_sheet.row_dimensions[i].thickBot=footer_thick
    bar(90,'Saving output workbook'); fd,tmp=tempfile.mkstemp(suffix='.xlsx',dir=src.parent);os.close(fd)
    try:w.save(tmp);os.replace(tmp,dst)
    finally:Path(tmp).unlink(missing_ok=True)
    bar(100,'Complete');print(f'Output: {dst}\nElapsed: {monotonic()-started:.2f} seconds');return dst

if __name__=='__main__':
    try:
        banner();run(sys.argv[1] if len(sys.argv)>1 else input('Drop the raw Excel file here, then press Enter:\n> ').strip().strip('"'))
    except (Exception,KeyboardInterrupt) as e: print(f'\nReport not created: {e}',file=sys.stderr);sys.exit(1)
