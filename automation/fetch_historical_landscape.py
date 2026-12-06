"""Explicitly stage eight bounded LANDFIRE windows and prepare an unapproved LCP."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile
from rasterio.shutil import copy as raster_copy
from rasterio.transform import from_origin
from burnament_data.landfire import fetch_window
from farsite_adapter.landscape import tiles

LAYERS=('Elev','SlpD','Asp','FBFM40','CC','CH','CBH','CBD')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--allow-tiled',action='store_true');p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    plan=json.loads(a.plan.read_text());epsg=plan.get('epsg',plan.get('measurement_epsg'));tr=Transformer.from_crs(4326,epsg,always_xy=True)
    if 'domain_bounds_m' in plan:bounds=plan['domain_bounds_m']
    else:
        b=tr.transform_bounds(*plan['bbox'],densify_pts=21);bounds=[math.floor(b[0]/30)*30,math.floor(b[1]/30)*30,math.ceil(b[2]/30)*30,math.ceil(b[3]/30)*30]
    windows,width,height=tiles(bounds,max_pixels=9000000 if a.allow_tiled else 1000000)
    if a.output.exists():raise FileExistsError('Preserve previous windows')
    a.output.mkdir(parents=True);receipts={k:[] for k in LAYERS};arrays={k:np.ma.masked_all((height,width),dtype='int16') for k in LAYERS};errors={}
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs={pool.submit(fetch_window,layer,window['bounds'],epsg):(layer,window) for layer in LAYERS for window in windows}
        for job in as_completed(jobs):
            layer,window=jobs[job];row,col=window['row'],window['col'];name=f'{layer}-r{row}-c{col}'
            try:
                raw,array,receipt=job.result();(a.output/(name+'.tif')).write_bytes(raw);arrays[layer][row:row+window['height'],col:col+window['width']]=array;receipts[layer].append(receipt)
                print(name,'staged',array.shape,flush=True)
            except Exception as exc:
                errors[name]={'type':type(exc).__name__,'message':str(exc)[:200]};print(layer,'failed',type(exc).__name__,flush=True)
    record={'schema_version':'1.0.0','status':'incomplete' if errors else 'staged-unreviewed','scenario_id':plan['scenario_id'],'bounds':bounds,'epsg':epsg,'layers':{k:sorted(v,key=lambda r:r['selection']['bounds']) for k,v in receipts.items()},'window_count_per_layer':len(windows),'errors':errors,'rights_review':'pending','historical_vintage_review':'pending: LF2016 circa conditions versus publication date; LF2020 terrain acquisition epoch','source_plan_sha256':hashlib.sha256(a.plan.read_bytes()).hexdigest()}
    if not errors:
        data=np.stack([arrays[k].filled(-9999) for k in LAYERS]).astype('int16')
        record['nodata_cells_by_layer']={k:int(np.ma.getmaskarray(arrays[k]).sum()) for k in LAYERS}
        with MemoryFile() as memory:
            with memory.open(driver='GTiff',height=data.shape[1],width=data.shape[2],count=8,dtype='int16',crs=f'EPSG:{epsg}',transform=from_origin(bounds[0],bounds[3],30,30)) as ds:
                ds.write(data)
                raster_copy(ds,str(a.output/'landscape.lcp'),driver='LCP',ELEVATION_UNIT='METERS',SLOPE_UNIT='DEGREES',ASPECT_UNIT='AZIMUTH_DEGREES',CANOPY_COV_UNIT='PERCENT',CANOPY_HT_UNIT='METERS_X_10',CBH_UNIT='METERS_X_10',CBD_UNIT='KG_PER_CUBIC_METER_X_100',DESCRIPTION='Unreviewed historical development landscape: LF2016 fuel/canopy and LF2020 terrain')
        record['landscape_sha256']=hashlib.sha256((a.output/'landscape.lcp').read_bytes()).hexdigest()
        record['unit_assumptions']={'Elev':'metres','SlpD':'degrees','Asp':'azimuth degrees','CH':'metres x10','CBH':'metres x10','CBD':'kg/m3 x100','review':'pending source-metadata validation before native hindcast'}
    (a.output/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    return 1 if errors else 0


if __name__=='__main__':raise SystemExit(main())
