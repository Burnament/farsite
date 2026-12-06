"""Prepare a disclosed, first-observation-initialized development hindcast, not an eligible prediction."""
import argparse
from datetime import datetime,timedelta
import hashlib
import json
from pathlib import Path
import re
import shutil
import numpy as np
import rasterio
import shapefile
from shapely.geometry import shape,mapping
from shapely.geometry.polygon import orient

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--horizon-days',type=int);p.add_argument('--weather',type=Path,required=True);p.add_argument('--landscape',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    engine=(ROOT/'.local/engine').resolve();out=a.output.resolve();relative=out.relative_to(engine).as_posix()
    if out.exists():raise FileExistsError('Preserve existing historical cases')
    plan=json.loads((a.weather/'input-plan.json').read_text());landscape_receipt=json.loads((a.landscape/'receipt.json').read_text())
    if landscape_receipt['status']!='staged-unreviewed':raise ValueError('Landscape staging incomplete')
    first=json.loads((a.weather/'reference-perimeters.geojson').read_text())['features'][0];initial=shape(first['geometry'])
    if not initial.is_valid or initial.is_empty:raise ValueError('Invalid observed initial state')
    weather={};units={}
    for var in ('vs','th','tmmx','tmmn','rmin','rmax','pr','fm100'):
        path=a.weather/(var+'.json');record=json.loads(path.read_text())
        if hashlib.sha256(path.read_bytes()).hexdigest()!=plan['weather'][var]['sha256']:raise ValueError('Weather subset changed')
        values=[v for k,v in record['data_vars'].items() if k!='crs']
        if len(values)!=1:raise ValueError('Expected one physical variable')
        data=np.asarray(values[0]['data'],dtype=float)
        if not np.isfinite(data).all():raise ValueError('Missing historical weather values')
        if var=='th':
            radians=np.deg2rad(data);weather[var]=(np.rad2deg(np.arctan2(np.sin(radians).mean(axis=(1,2)),np.cos(radians).mean(axis=(1,2))))+360)%360
        else:weather[var]=data.mean(axis=(1,2))
        units[var]=values[0]['attrs'].get('units')
    if units['vs'] not in ('m/s','m s-1') or units['tmmx']!='K' or units['tmmn']!='K':raise ValueError('Check source weather units')
    out.mkdir(parents=True)
    for name in ('landscape.lcp','landscape.prj'):
        shutil.copy2(a.landscape/name,out/name)
    with rasterio.open(out/'landscape.lcp') as lcp:
        if lcp.crs.to_epsg()!=plan['epsg']:raise ValueError('Historical CRS mismatch')
        elevation=float(np.median(lcp.read(1,masked=True).compressed()))*3.280839895
    parts=list(initial.geoms) if initial.geom_type=='MultiPolygon' else [initial]
    with shapefile.Writer(str(out/'ignition'),shapeType=5) as writer:
        writer.field('ID','N',8,0)
        for i,part in enumerate(parts):writer.shape(mapping(orient(part,sign=-1)));writer.record(i+1)
    (out/'ignition.prj').write_text(rasterio.crs.CRS.from_epsg(plan['epsg']).to_wkt())
    start=datetime.fromisoformat(plan['date_start']);end=datetime.fromisoformat(plan['date_end']);
    if a.horizon_days is not None:
        if not 2<=a.horizon_days<=366:raise ValueError('Use a2–366-day diagnostic or long campaign')
        end=min(end,start+timedelta(days=a.horizon_days))
    horizon=int((end-start).total_seconds())
    rows=[]
    for hour in range(-1,horizon//3600+3):
        stamp=start+timedelta(hours=hour);day=max(0,min(len(weather['vs'])-1,hour//24))
        # Explicit daily-min/max sinusoid, not observed subdaily meteorology.
        phase=(1+np.cos(2*np.pi*(stamp.hour-15)/24))/2
        temp=weather['tmmn'][day]+phase*(weather['tmmx'][day]-weather['tmmn'][day])
        rh=weather['rmax'][day]-phase*(weather['rmax'][day]-weather['rmin'][day])
        rows.append(f'{stamp.year} {stamp.month} {stamp.day} {stamp.hour*100} {(temp-273.15)*9/5+32:.6f} {rh:.6f} {weather["pr"][day]/24/25.4:.6f} {weather["vs"][day]*2.2369362921:.6f} {weather["th"][day]:.6f} 25')
    (out/'weather.raws').write_text(f'RAWS_ELEVATION: {elevation:.6f}\nRAWS_UNITS: English\nRAWS: {len(rows)}\n'+'\n'.join(rows)+'\n')
    case=json.loads((ROOT/'config/native-case.json').read_text());config=case['generated_inputs']['case.input']
    config='\n'.join(x for x in config.splitlines() if not x.startswith('#'))+'\n'
    config=config.replace('04 26 1200',start.strftime('%m %d 0000')).replace('04 26 1230',end.strftime('%m %d 0000'))
    config=re.sub(r'RAWS_FILE:.*','RAWS_FILE: {engine_root}/'+relative+'/weather.raws',config)
    config=config.replace('0 3 4 6 70 100',f'0 6 6 {weather["fm100"][0]:.6f} 70 100')
    case['generated_inputs']={'case.input':config,'run.txt':'{engine_root}/'+relative+'/landscape.lcp {output}/case.input {engine_root}/'+relative+'/ignition.shp 0 {output}/native_farsite 0\n'}
    for name,value in [('commons-weather-receipt.json',plan),('commons-landscape-receipt.json',landscape_receipt)]:
        (out/name).write_text(json.dumps(value,indent=2)+'\n')
    case.update(scenario_id=plan['scenario_id']+f'-daily-forcing-initialized-{horizon//86400}d',purpose='native-smoke',expected_outputs=['*ArrivalTime.asc','*Perimeters.shp'])
    case['datasets']=[dict(dataset_id='landfire-historical-window',version='2016-fuels-2020-terrain',role='model-input',files=[relative+'/'+n for n in ('landscape.lcp','landscape.prj','commons-landscape-receipt.json')]),dict(dataset_id='gridmet-historical-weather',version=plan['date_start']+'-to-'+plan['date_end'],role='model-input',files=[relative+'/'+n for n in ('weather.raws','commons-weather-receipt.json')]),dict(dataset_id='fired-first-observation-assimilation',version=plan['event_id'],role='initial-state-observation',files=[relative+'/ignition.'+ext for ext in ('shp','shx','dbf','prj')])]
    case['review']={'status':'unranked-development-hindcast','horizon_s':horizon,'interval_s':86400,'epsg':plan['epsg'],'seed':253,'ignition_area_m2':initial.area,'information_cutoff':'First observed date with initial geometry assimilation; date treated as 00:00 local for this diagnostic. Not an independent ignition forecast.','daily_forcing':'Daily area-mean wind and circular-mean direction; sinusoidal extrema temperature/humidity; precipitation uniform hourly; source calendar/timezone alignment unreviewed.','assumptions':['Cloud cover fixed25%; 1h/10h moisture6%; live moisture70/100%; foliar100%.','Canopy unit and vintage review remains pending; no calibrated suppression model.']}
    if horizon>=60*86400:case['review']['observation_intervals_s']={'historical':86400,'scaling':600,'speed':600}
    case['parameter_inventory']['coverage']='declared-only; inherited controls plus disclosed assimilation/disaggregation assumptions; not complete-effective-configuration'
    case['data_coverage']='declared staged sources and explicit observed initial state; no future reference perimeters supplied to engine'
    (out/'case.json').write_text(json.dumps(case,indent=2)+'\n');print(out/'case.json')


if __name__=='__main__':main()
