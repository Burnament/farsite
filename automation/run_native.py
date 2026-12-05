"""Model-owned entry point into admin-owned native resource measurement."""
import argparse
import importlib.util
import json
import os
from pathlib import Path


def main():
    root=Path(__file__).resolve().parents[1]
    config=json.loads((root/'config/native.json').read_text())
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--status',action='store_true');p.add_argument('--engine-root',type=Path,default=root/'.local/engine')
    p.add_argument('--case',type=Path,default=root/'config/native-case.json')
    p.add_argument('--output',type=Path);p.add_argument('--timeout',type=float,default=300)
    a=p.parse_args()
    if a.status:print(json.dumps(config,indent=2));return 0
    if config['status']=='deferred-licensed':p.error('Engine access is deferred by investigator instruction; install an approved release before enabling a native case')
    if not a.case.is_file():p.error('No reviewed native case is configured; see docs/native.md')
    if a.output is None:p.error('--output is required and must name a fresh run directory')
    admin=Path(os.environ.get('BURNAMENT_ADMIN_ROOT',str(root.parent/'administration-')))
    module=admin/'automation/measure_native.py'
    if not module.is_file():p.error('Install a reviewed administration checkout or set BURNAMENT_ADMIN_ROOT')
    spec=importlib.util.spec_from_file_location('burnament_native_measure',module)
    runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(runtime)
    case=json.loads(a.case.read_text())
    if case['model_id']!=config['model_id']:p.error('Native case identity differs from this repository')
    result=runtime.measure(case,a.engine_root,a.output,timeout=a.timeout)
    print(json.dumps(result,indent=2))
    return 0 if result['status']=='completed' else 1


if __name__=='__main__':raise SystemExit(main())
