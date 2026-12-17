"""Rebuild the local analysis input. This script does not change source rights."""
import csv,io,hashlib,json
from pathlib import Path
here=Path(__file__).resolve().parent
layers=here/'station_layers'
meta=json.loads((layers/'layout.json').read_text())
merged={}
for f in meta['layers']:
    with (layers/f).open(encoding='utf-8',newline='') as h:
        for row in csv.DictReader(h):
            k=int(row.pop('row_number'))
            row.pop('coordinate_source',None)
            obj=merged.setdefault(k,{})
            assert not set(row)&set(obj)
            obj.update(row)
assert sorted(merged)==list(range(1,meta['rows']+1))
out=io.StringIO(newline='')
w=csv.DictWriter(out,fieldnames=meta['columns'],lineterminator='\n')
w.writeheader()
for k in sorted(merged):
    w.writerow(merged[k])
data=out.getvalue().encode('utf8')
assert hashlib.sha256(data).hexdigest()==meta['sha256']
dest=here/'data'/'stations.csv'
dest.parent.mkdir(exist_ok=True)
if dest.exists() and dest.read_bytes()!=data:raise FileExistsError(dest)
dest.write_bytes(data)
print('Verified against original stations.csv',len(merged),'rows')

