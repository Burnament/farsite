"""Run the fixed three-fuel, three-seed review cohort, preserving every attempt."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import hashlib
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--shared',type=Path,required=True);p.add_argument('--campaign',default='review-v2-20261206');p.add_argument('--timeout',type=float,default=180);a=p.parse_args()
    if not a.campaign.replace('-','').isalnum():p.error('Use a simple campaign ID')
    destination=ROOT/'results'/a.campaign;destination.mkdir(parents=True,exist_ok=True)
    ledger=destination/'attempts.jsonl'
    if ledger.exists():raise FileExistsError('Use a new cohort ID; do not overwrite a ledger')
    spec=importlib.util.spec_from_file_location('prepare',ROOT/'automation/prepare_campaign.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
    from farsite_adapter.arrival import export
    from burnament_analytics.exploration import diagnostics
    engine=ROOT/'.local/engine';inventory=[]
    for fuel in (1,4,8):
        for seed in (101,102,103):
            name=f'fuel{fuel}-seed{seed}';case_dir=engine/('burnament-'+a.campaign)/name;run=destination/name
            started=time.perf_counter();cpu=time.process_time();reused=case_dir.exists()
            case_path=case_dir/'case.json' if reused else prep.prepare(case_dir,a.shared,fuel,seed)
            prep_cpu=time.process_time()-cpu;prep_wall=time.perf_counter()-started
            if not run.exists():
                result=subprocess.run([sys.executable,str(ROOT/'automation/run_native.py'),'--case',str(case_path),'--output',str(run),'--timeout',str(a.timeout)],stdout=subprocess.DEVNULL)
                code=result.returncode
            else:code=None
            receipt=json.loads((run/'native-run.json').read_text())
            case=json.loads(case_path.read_text())
            if receipt['case_sha256']!=hashlib.sha256(json.dumps(case,sort_keys=True).encode()).hexdigest():raise ValueError('Existing run does not bind prepared case')
            record={'candidate_id':name,'fuel':fuel,'seed':seed,'timestamp':datetime.now(timezone.utc).isoformat(),'status':receipt['status'],'native_exit_code':receipt['exit_code'],'cpu_seconds':receipt['accounting']['compute']['cpu_seconds'],'wall_seconds':receipt['accounting']['compute']['wall_seconds'],'preparation_cpu_seconds':None if reused else prep_cpu,'preparation_wall_seconds':None if reused else prep_wall,'reused_preparation':reused,'case_sha256':receipt['case_sha256'],'native_receipt_sha256':hashlib.sha256((run/'native-run.json').read_bytes()).hexdigest(),'metrics':None}
            if receipt['status']=='completed':
                try:
                    path=run/'review'
                    probe=json.loads((path/'diagnostic.json').read_text()) if path.exists() else export(run,case_path,engine,path)
                    record['metrics']=diagnostics(probe)
                    record['geometry_sha256']=probe['geometry_sha256']
                    inventory.append(dict(model_id='farsite',candidate_id=name,path=str((path/'diagnostic.json').relative_to(ROOT.parent))))
                except (ValueError,KeyError,OSError) as exc:record['export_error']=str(exc)
            with ledger.open('a') as f:f.write(json.dumps(record,allow_nan=False)+'\n')
            print(name,record['status'],record.get('export_error',''),flush=True)
    (destination/'inventory.json').write_text(json.dumps({'entries':inventory},indent=2)+'\n')


if __name__=='__main__':main()
