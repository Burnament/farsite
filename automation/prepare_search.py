"""Prepare an idealized, weather-conditioned candidate. Not a historical prediction."""
import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil


def change(text,name,value):
    return re.sub(r'(?m)^(\s*'+re.escape(name)+r'\s*=)[^!\n]*',lambda m:m.group(1)+' '+str(value)+', ',text)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--shared',type=Path,required=True);p.add_argument('--candidate',required=True);p.add_argument('--objective',choices=['half','two_thirds','largest','fastest','compute'],required=True);p.add_argument('--variant',type=int,choices=[0,1],required=True);a=p.parse_args()
    root=Path(__file__).resolve().parents[1];engine=root/'.local/engine';shared=json.loads(a.shared.read_text())
    if shared['metadata']['vs']['units'] not in ('m/s','m s-1'):raise ValueError('Confirm wind-speed units before conversion')
    candidate=engine/'burnament-search'/a.candidate
    if candidate.exists():raise FileExistsError('Preserve candidate inputs')
    candidate.mkdir(parents=True);base=json.loads((root/'config/native-case.json').read_text());case=copy.deepcopy(base)
    case['scenario_id']='explore-'+a.objective+'-'+str(a.variant);case['purpose']='native-smoke'
    weather_index=0 if a.objective=='compute' else a.variant
    wind=shared['values']['vs'][weather_index if a.objective in ('half','compute') else a.variant+1]
    moisture=6. if a.objective=='compute' else ([6.,10.][a.variant] if a.objective=='half' else [3.,6.][a.variant])
    relative='burnament-search/'+a.candidate
    # Native conventions and sampling decisions are documented in docs/optimization.md.
    # Preserve the source sample's English RAWS convention; replace only declared forcing.
    source=engine/'examples/flatland/Inputs/d_weatherFiles/flatland_3mph0deg7hr.raws'
    lines=source.read_text().splitlines();rows=[]
    for line in lines[3:]:
        cols=line.split()
        if not cols:continue
        if len(cols)!=10:raise ValueError('Unexpected upstream RAWS columns')
        cols[:3]=['2020','8','14'];cols[4]=str((shared['values']['tmmx'][weather_index]-273.15)*9/5+32);cols[5]=str(shared['values']['rmin'][weather_index]);cols[7]=str(wind*2.2369362921)
        cols[8]=str([0,90][a.variant] if a.objective=='two_thirds' else 0);rows.append(' '.join(cols))
    raw=candidate/'weather.raws';raw.write_text('\n'.join(lines[:3]+rows)+'\n')
    text=case['generated_inputs']['case.input'].replace('04 26 1200','08 14 1200').replace('04 26 1230','08 14 1400')
    text=text.replace('{engine_root}/examples/flatland/Inputs/d_weatherFiles/flatland_3mph0deg7hr.raws','{engine_root}/'+relative+'/weather.raws')
    text=text.replace('0 3 4 6 70 100',f'0 {moisture} {moisture} {shared["values"]["fm100"][weather_index]} 70 100')
    if a.objective=='compute':text=text.replace('FARSITE_TIMESTEP: 10','FARSITE_TIMESTEP: '+str([5,15][a.variant]))
    case['generated_inputs']['case.input']=text
    case['datasets'][0]['files']=[f for f in case['datasets'][0]['files'] if not f.endswith('.raws')]+[relative+'/weather.raws']
    case['parameter_inventory']['coverage']='declared-only; not a complete effective inventory'
    case['data_coverage']='declared-only'
    receipt=candidate/'commons-input-receipt.json';receipt.write_text(json.dumps(shared['receipt'],indent=2)+'\n')
    case['datasets'].append(dict(dataset_id='gridmet-exploration-weather',version='2020-08-14-to-16',role='model-input',files=[relative+'/commons-input-receipt.json']))
    case['exploration']=dict(objective=a.objective,variant=a.variant,wind_m_s=wind,moisture_percent=moisture,shared_input_sha256=hashlib.sha256(a.shared.read_bytes()).hexdigest(),officially_rankable=False)
    (candidate/'case.json').write_text(json.dumps(case,indent=2)+'\n');print(candidate/'case.json')


if __name__=='__main__':main()
