# MIT, Tristan Hotham. Private replication only. No network access.
import argparse, csv, math
from pathlib import Path
p=argparse.ArgumentParser(description='Join a separately obtained parlitools export locally.')
p.add_argument('export',type=Path,help='CSV of leave_votes_west, original field names and fractions')
p.add_argument('directory',type=Path,help='New private directory outside this study')
a=p.parse_args()
root=Path(__file__).resolve().parent
out=a.directory.resolve()
if root==out or root in out.parents or out.exists():
    p.error('Choose a new private folder outside this study.')
def read(file):
    with file.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
votes=read(a.export)
lookup={r['ons_const_id']:r for r in votes}
if len(lookup)!=len(votes):
    p.error('Duplicate constituency code in export')
rows=read(root/'data'/'constituencies.csv')
def pct(s):
    f=float(s)
    if not math.isfinite(f) or not 0<=f<=1:
        p.error('Expected a fraction from zero to one')
    return format(100*f,'.6g')
for r in rows:
    v=lookup.get(r['code'])
    if not v or v['known_leave_vote'] not in ['Yes','No']:
        p.error('Missing code or unexpected flag at '+r['code'])
    r.update(leave=pct(v['figure_to_use']),leave_ch=pct(v['ch_leave_vote']),
             leave_known=v['known_leave_vote']=='Yes',party_2016=v['party_2016'])
out.mkdir(parents=True,exist_ok=False)
with (out/'constituencies.csv').open('x',encoding='utf-8',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(len(rows),'seats. Keep this local file outside version control.')
