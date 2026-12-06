"""Export a native campaign case to a hash-bound, explicitly unranked review record."""
import argparse
from pathlib import Path
from farsite_adapter.arrival import export

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--track',choices=['historical','scaling','speed']);p.add_argument('--run',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--engine-root',type=Path,default=root/'.local/engine');a=p.parse_args()
    r=export(a.run,a.case,a.engine_root,a.output,track=a.track)
    print('Exported',len(r['rows']),'snapshots; initial area',r['rows'][0]['area_m2'],'m2; officially rankable: false')
