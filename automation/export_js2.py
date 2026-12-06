"""Bridge a completed hash-bound JS2 job into the model-owned review exporter."""
import argparse
import hashlib
import json
from pathlib import Path
from farsite_adapter.arrival import export,file_digest


def convert(staging,run,output,engine_commit='4537d60ab013fa91d0b49d8efb385ffb1b3ddd13',track=None):
    staging,run=Path(staging),Path(run)
    result=json.loads((run/'job-result.json').read_text());job=json.loads((staging/'job.json').read_text());case=json.loads((staging/'case.json').read_text())
    if ((run/'COMPLETE').read_text().strip()!=file_digest(run/'job-result.json') or result['status']!='completed'
            or result['job_sha256']!=file_digest(staging/'job.json') or file_digest(staging/'case.json')!=job['case_sha256']
            or file_digest(staging/'input-inventory.json')!=job['input_inventory_sha256'] or job['engine_commit']!=engine_commit):
        raise ValueError('JS2 completion or staged identity mismatch')
    inventory=json.loads((staging/'input-inventory.json').read_text());assets={a['path']:a for a in inventory}
    for path,record in assets.items():
        target=(staging/'inputs'/path).resolve()
        if not target.is_relative_to((staging/'inputs').resolve()) or file_digest(target)!=record['sha256']:raise ValueError('JS2 input changed')
    if {p for d in case['datasets'] for p in d['files']}!=set(assets):raise ValueError('JS2 inventory differs from native case')
    native=result['native']
    if json.loads((run/'native-process.json').read_text())!=native or native.get('status')!='completed' or native.get('exit_code')!=0 or native.get('timed_out'):raise ValueError('JS2 native measurement differs or failed')
    parameters=case['parameter_inventory']
    accounting={'schema_version':'1.0.0','review_status':'pending','parameters':{'coverage':parameters['coverage'],'active_scalar_count':None,'calibrated_scalar_count':None,'declared_scalar_count':sum(p['dimensions'] for p in parameters['entries']),'entries':parameters['entries']},'data':{'coverage':case['data_coverage'],'logical_dataset_count':len(case['datasets']),'staged_input_bytes':sum(a['bytes'] for a in inventory),'transferred_bytes':None,'datasets':[{'dataset_id':d['dataset_id'],'version':d['version'],'role':d['role'],'assets':[{'path':p,'sha256':assets[p]['sha256'],'size_bytes':assets[p]['bytes']} for p in d['files']]} for d in case['datasets']]},'compute':{'cpu_seconds':native['cpu_seconds'],'wall_seconds':native['wall_seconds'],'peak_process_rss_bytes':native['peak_process_rss_bytes'],'scope':native['scope'],'hardware_id':None,'architecture':native.get('architecture'),'os':native.get('os'),'device':'cpu','cache_state':'uncontrolled','preparation_cpu_seconds':None,'training_cpu_seconds':None,'compute_usd':None}}
    receipt={'schema_version':'1.0.0','model_id':'farsite','purpose':'native-smoke','scenario_id':case['scenario_id'],'status':'completed','timestamp':result['timestamp'],'engine_commit':engine_commit,'engine_patch_sha256':None,'engine_source_file_sha256':native.get('engine_source_file_sha256'),'executable_sha256':native['executable_sha256'],'case_sha256':hashlib.sha256(json.dumps(case,sort_keys=True).encode()).hexdigest(),'accounting':accounting,'eligible_for_benchmark':False,'scientific_accuracy_validated':False,'transport':'JS2','local_image_config_digest':result['local_image_config_digest']}
    path=run/'native-run.json'
    if path.exists():
        if json.loads(path.read_text())!=receipt:raise ValueError('Existing native receipt differs; do not replace it')
    else:path.write_text(json.dumps(receipt,indent=2)+'\n')
    return export(run,staging/'case.json',staging/'inputs',output,track=track)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--track',choices=['historical','scaling','speed']);p.add_argument('--staging',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=convert(a.staging,a.run,a.output,track=a.track);print('Exported',len(r['rows']),'unranked snapshots')
