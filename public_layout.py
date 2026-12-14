from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableColumn, TableStyleInfo
from openpyxl.worksheet.filters import AutoFilter
from openpyxl.utils import get_column_letter


def layout():
    """Construct the public style prototypes in memory, without an external file."""
    book = Workbook()
    book.remove(book.active)
    for index, (title, count, rows) in enumerate([
        ('ردیابی مصرف', 8, 80), ('مجموع مواد مصرفی', 5, 31), ('مجموع اقلام نیمه ساخته', 5, 4)
    ]):
        sheet = book.create_sheet(title)
        sheet.sheet_view.rightToLeft = True
        sheet.sheet_properties.outlinePr.summaryBelow = False
        sheet.freeze_panes = 'A3'
        sheet.merge_cells(start_row=1, end_row=1, start_column=1, end_column=count)
        sheet['A1'] = title
        for j in range(1, count+1):
            sheet.column_dimensions[get_column_letter(j)].width = 44 if j == (3 if not index else 2) else 22
        for i in range(1, rows+1):
            for j in range(1, count+1):
                cell = sheet.cell(i,j)
                cell.font = Font(name='2  Mitra' if not index else '2  Nazanin', size=14,
                                 bold=i <= 2, color='FFFFFF' if i <= 2 else '113452')
                cell.fill = PatternFill('solid', fgColor=('102C47' if i==1 else '086963') if i<=2 else ('E8F4F6' if i%2 else 'F6FAFC'))
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for j, name in enumerate('مرکز کاری|کد ماده|نام ماده|بچ ماده|شماره آزمایشگاه|مصرف|واحد|جمع ماده'.split('|'), 1):
        book.active.cell(2,j,name)
    table = Table(displayName='Table4', ref='A2:E3', autoFilter=AutoFilter(ref='A2:E3'))
    table.tableColumns = [TableColumn(id=i, name=str(i)) for i in range(1,6)]
    table.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True)
    book.worksheets[1].add_table(table)
    return book


def demo(directory, size=10):
    directory.mkdir()
    ref = Workbook()
    ref.active.append(['کد','مرکز کاری'])
    ref.active.append(['P1','نمونه'])
    ref.save(directory/'list.xlsx')
    book = Workbook()
    book.active.append('نام محصول|کد محصول|بچ محصول|کد ماده|نام ماده|بچ ماده|شماره آزمایشگاه ماده|Quantity|uname'.split('|'))
    for i in range(size):
        book.active.append(['نمونه','P1',f'L{i%5}', '40001','ماده', f'M{i}',None,2,'kg'])
    path = directory/'raw.xlsx'
    book.save(path)
    return path
