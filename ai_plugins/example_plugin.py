"""Read only the third sheet of a trusted generated report. Print advice separately."""
import argparse
from openpyxl import load_workbook
from . import Counts, ENDPOINTS, enrich


def summarize(path):
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        sheet = book.worksheets[2]
        if sheet.title != 'مجموع اقلام نیمه ساخته':
            raise ValueError('Expected a Trace Report workbook')
        paths, lots = 0, set()
        for row in sheet.iter_rows(min_row=3, max_col=6, values_only=True):
            if type(row[3]) in (int,float):
                paths += 1
                lots.add(row[5])
        return Counts(paths,len(lots))
    finally:
        book.close()


def density(counts):
    return f'{counts.paths/counts.lots:.2f} paths per represented lot' if counts.lots else 'No routes'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('report')
    parser.add_argument('--provider',choices=['offline','density',*ENDPOINTS],default='offline')
    parser.add_argument('--allow-cloud',action='store_true')
    args = parser.parse_args()
    counts = summarize(args.report)
    print(enrich(counts, density if args.provider=='density' else args.provider, allow_cloud=args.allow_cloud))
