from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import public_layout
import trace_report


if __name__ == '__main__':
    for size in (100, 1000):
        samples = []
        for _ in range(3):
            with TemporaryDirectory() as tmp:
                src = public_layout.demo(Path(tmp)/'sample', size)
                trace_report.REFERENCE = src.parent/'list.xlsx'
                start = perf_counter()
                with redirect_stdout(StringIO()):
                    trace_report.run(src)
                samples.append(perf_counter()-start)
        print(size, 'rows, median seconds:', round(median(samples),3))
