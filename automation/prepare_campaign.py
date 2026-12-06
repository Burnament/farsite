"""Prepare a bounded, synthetic 24-hour FARSITE review cohort; never a hindcast."""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.shutil import copy as raster_copy
from rasterio.transform import from_origin
import shapefile

ROOT = Path(__file__).resolve().parents[1]


def prepare(output, shared_path, fuel=1, seed=101):
    if fuel not in (1, 4, 8) or not 0 <= seed <= 2**31-1:
        raise ValueError('Supported declared fuels are 1, 4 and 8; use a nonnegative 31-bit seed')
    output = Path(output).resolve()
    engine = (ROOT / '.local/engine').resolve()
    relative = output.relative_to(engine).as_posix()
    if output.exists():
        raise FileExistsError('Preserve prior prepared cases')
    shared = json.loads(Path(shared_path).read_text())
    if shared['metadata']['vs']['units'] not in ('m/s', 'm s-1'):
        raise ValueError('Wind units must be m/s')
    output.mkdir(parents=True)
    # Native LCP authored from declared constants, not copied from upstream sample data.
    arrays = np.zeros((5,2000,2000), dtype='int16')
    arrays[0] = 500
    arrays[2] = 180
    arrays[3] = fuel
    transform = from_origin(470000,4430000,30,30)
    with MemoryFile() as memory:
        with memory.open(driver='GTiff',height=2000,width=2000,count=5,dtype='int16',crs='EPSG:32613',transform=transform) as src:
            src.write(arrays)
            raster_copy(src,str(output/'landscape.lcp'),driver='LCP',LATITUDE=40,LINEAR_UNIT='METER',DESCRIPTION='Burnament synthetic constant-fuel flat landscape; not real geographic fuels')
    # Entire 20m square lies within one 30m evaluation cell (900m2 raster support).
    ring=[(500005,4400005),(500005,4400025),(500025,4400025),(500025,4400005),(500005,4400005)]
    with shapefile.Writer(str(output/'ignition'),shapeType=5) as writer:
        writer.field('ID','N',8,0);writer.poly([ring]);writer.record(1)
    (output/'ignition.prj').write_text(rasterio.crs.CRS.from_epsg(32613).to_wkt())
    # One sampled day supplies all variables; fixed daily extrema are deliberate idealization.
    wind=float(shared['values']['vs'][0])*2.2369362921
    temp=(float(shared['values']['tmmx'][0])-273.15)*9/5+32
    humidity=float(shared['values']['rmin'][0]);fm100=float(shared['values']['fm100'][0])
    start=datetime(2020,8,14,12)
    rows=[]
    for hour in range(-1,27):
        stamp=start+timedelta(hours=hour)
        rows.append(f'{stamp.year} {stamp.month} {stamp.day} {stamp.hour*100} {temp:.6f} {humidity:.6f} 0 {wind:.6f} 0 25')
    (output/'weather.raws').write_text('RAWS_ELEVATION: 1640.419948\nRAWS_UNITS: English\nRAWS: '+str(len(rows))+'\n'+'\n'.join(rows)+'\n')
    text=(ROOT/'config/native-case.json').read_text();case=json.loads(text)
    config=case['generated_inputs']['case.input']
    config=config.replace('04 26 1200','08 14 1200').replace('04 26 1230','08 15 1200')
    config='\n'.join(line for line in config.splitlines() if not line.startswith('#'))+'\n'
    config=re.sub(r'RAWS_FILE:.*', 'RAWS_FILE: {engine_root}/'+relative+'/weather.raws',config)
    config=config.replace('FARSITE_MIN_IGNITION_VERTEX_DISTANCE: 15.0','FARSITE_MIN_IGNITION_VERTEX_DISTANCE: 2.0')
    config=config.replace('FARSITE_PERIMETER_RES: 60.0','FARSITE_PERIMETER_RES: 30.0')
    config=config.replace('SPOTTING_SEED: 253',f'SPOTTING_SEED: {seed}')
    config=config.replace('0 3 4 6 70 100',f'0 6 6 {fm100:.6f} 70 100')
    case['generated_inputs']={'case.input':config,'run.txt':'{engine_root}/'+relative+'/landscape.lcp {output}/case.input {engine_root}/'+relative+'/ignition.shp 0 {output}/native_farsite 0\n'}
    case.update(scenario_id=f'farsite-review-flat-fuel-{fuel}',purpose='native-smoke',expected_outputs=['*ArrivalTime.asc','*Perimeters.shp'])
    case['datasets']=[dict(dataset_id='burnament-generated-flatland',version='farsite-review-v2',role='model-input',files=[relative+'/'+p.name for p in output.iterdir() if p.suffix in ('.lcp','.prj','.shp','.shx','.dbf')]),dict(dataset_id='gridmet-idealized-weather',version='2020-08-14',role='model-input',files=[relative+'/weather.raws',relative+'/commons-input-receipt.json'])]
    (output/'commons-input-receipt.json').write_text(json.dumps(shared['receipt'],indent=2)+'\n')
    keys=[]
    for line in config.splitlines():
        if ':' in line and line.split(':',1)[1].strip():
            key,value=line.split(':',1)
            keys.append(dict(name=key,kind='fixed',dimensions=max(1,len(value.split()))))
    case['parameter_inventory']={'coverage':'declared-input-fields; internal defaults, fuel coefficients and moisture algorithm constants not fully enumerated','entries':keys}
    case['data_coverage']='all explicitly staged case files; native implicit reads not system-call traced'
    case['review']={'status':'unranked','horizon_s':86400,'interval_s':600,'epsg':32613,'fuel':fuel,'seed':seed,'ignition_area_m2':400,'domain_area_m2':3600000000,'landscape':'generated constants; coordinate placement does not assert real fuels','forcing':'sampled daily maximum temperature, minimum humidity, daily wind and 100h moisture repeated hourly; not an observed hourly reconstruction','shared_input_sha256':hashlib.sha256(Path(shared_path).read_bytes()).hexdigest()}
    (output/'case.json').write_text(json.dumps(case,indent=2)+'\n')
    return output/'case.json'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--shared',type=Path,required=True);p.add_argument('--fuel',type=int,choices=[1,4,8],default=1);p.add_argument('--seed',type=int,default=101);a=p.parse_args();print(prepare(a.output,a.shared,a.fuel,a.seed))
