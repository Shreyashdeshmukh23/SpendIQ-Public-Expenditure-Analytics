"""Run the checked-in Python notebook cells. Database writes are separate."""
from pathlib import Path
import subprocess
import sys
import os
import nbformat

root = Path(__file__).resolve().parent
for path in sorted((root/'notebooks').glob('0[1-6]_*.ipynb')):
    print(path.name, flush=True)
    nb = nbformat.read(path, as_version=4)
    nbformat.validate(nb)
    code = '\n\n'.join(cell.source for cell in nb.cells if cell.cell_type=='code')
    subprocess.run([sys.executable,'-X','utf8','-'], input=code.encode('utf-8'),
                   cwd=path.parent, check=True, env={**os.environ,'MPLBACKEND':'Agg'})
