"""Stage one FIRED development reference and bounded historical weather; no inferred ignition/fuels."""
import argparse
from datetime import datetime,timezone,timedelta
import hashlib
import json
from pathlib import Path
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
from farsite_adapter.weather import windows
from burnament_data import fired_sequence,open_weather,discover_terrain,read_terrain


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--domain-plan',type=Path);p.add_argument('--horizon-days',type=int);p.add_argument('--event',required=True);p.add_argument('--epsg',type=int,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--fetch-weather',action='store_true');p.add_argument('--discover-terrain',action='store_true');a=p.parse_args()
    if a.output.exists():raise FileExistsError('Use a fresh historical input directory')
    a.output.mkdir(parents=True)
    r=fired_sequence(a.event,epsg=a.epsg)
    features=r['collection']['features'];start=features[0]['properties']['observed_date'];end=features[-1]['properties']['observed_date']
    if a.horizon_days is not None:
        if a.horizon_days<60 or a.horizon_days>366:raise ValueError('Long campaign horizon must be60–366 simulation days')
        requested=(datetime.fromisoformat(start)+timedelta(days=a.horizon_days)).date().isoformat()
        if requested>end:raise ValueError('Selected reference event does not cover the requested horizon')
        end=requested
    c=transform(Transformer.from_crs(a.epsg,4326,always_xy=True).transform,shape(features[0]['geometry']).centroid)
    bbox=[round(c.x-.1,5),round(c.y-.1,5),round(c.x+.1,5),round(c.y+.1,5)]
    domain_note='0.2-degree fixed region centered on first observed geometry centroid; development only, not an independent ignition or hidden evaluation case.'
    if a.domain_plan:
        domain=json.loads(a.domain_plan.read_text())
        if domain['event_id']!=a.event or domain['measurement_epsg']!=a.epsg:raise ValueError('Domain plan identity differs')
        bbox=list(Transformer.from_crs(a.epsg,4326,always_xy=True).transform_bounds(*domain['domain_bounds_m'],densify_pts=21))
        domain_note=domain['domain_selection']
    for name,value in [('reference-perimeters.geojson',r['collection']),('reference-receipt.json',r['receipt'])]:
        (a.output/name).write_text(json.dumps(value,indent=2)+'\n')
    plan={'schema_version':'1.0.0','scenario_id':'fired-'+a.event+'-historical-development','status':'incomplete-development-only','event_id':a.event,'epsg':a.epsg,'date_start':start,'date_end':end,'bbox':bbox,'domain_selection':domain_note,'reference_receipt':r['receipt'],'reference_snapshots':len(features),'weather':{},'terrain':{},'remaining':['Prefire fuels and canopy with documented vintage','Independent ignition location/time or explicitly reviewed initial-state assimilation','Subdaily wind/direction and weather disaggregation validation','Source-specific rights and scenario review','Suppression/merger and boundary-censoring policy'],'created_at':datetime.now(timezone.utc).isoformat()}
    if a.fetch_weather:
        for var in ('vs','th','tmmx','tmmn','rmin','rmax','pr','fm100'):
            try:
                import xarray as xr
                pieces=[];urls=[];requests=windows(start,end)
                for low,high in requests:
                    with open_weather(var,low,high,bbox,max_cells=100000) as dataset:
                        dataset.load();variables=[k for k in dataset.data_vars if k!='crs']
                        pieces.append(dataset[variables]);urls.append(dataset.attrs.get('burnament_source_url'))
                data=xr.concat(pieces,dim='day').sortby('day')
                expected=(datetime.fromisoformat(end)-datetime.fromisoformat(start)).days+1
                if data.sizes['day']!=expected or len(set(str(d) for d in data.day.values))!=expected:raise ValueError('Missing or duplicate weather dates')
                path=a.output/(var+'.json')
                path.write_text(json.dumps(data.to_dict(data='list'),default=lambda v:v.tolist() if hasattr(v,'tolist') else str(v),allow_nan=False)+'\n')
                plan['weather'][var]={'status':'staged-bounded-subset','sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'units':{k:data[k].attrs.get('units') for k in variables},'source_urls':sorted(set(urls)),'requests':requests,'sizes':dict(data.sizes)}
            except Exception as exc:plan['weather'][var]={'status':'unavailable','error':type(exc).__name__}
            (a.output/'input-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    if a.discover_terrain:
        try:
            items=discover_terrain(bbox,limit=3)
            (a.output/'terrain-items.json').write_text(json.dumps(items,indent=2)+'\n')
            plan['terrain']={'status':'metadata-discovered','item_ids':[i['id'] for i in items],'note':'Tile coverage and acquisition vintage require review; no historical terrain correctness inferred.'}
        except Exception as exc:plan['terrain']={'status':'unavailable','error':type(exc).__name__}
    (a.output/'input-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    print(json.dumps({'event':a.event,'reference_snapshots':len(features),'weather':{k:v['status'] for k,v in plan['weather'].items()},'terrain':plan['terrain']},indent=2))


if __name__=='__main__':main()
