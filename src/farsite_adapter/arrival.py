"""Convert native elapsed-minute arrival grids into fixed-cadence review polygons."""
import hashlib
from datetime import datetime
import re
import json
import math
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import shapes
from shapely.geometry import mapping, shape
from shapely.ops import unary_union


def iter_extract(arrival_path, landscape_path, times_s):
    if (not times_s or times_s[0] != 0 or times_s != sorted(set(times_s))
            or any(type(t) not in (int, float) or not math.isfinite(t) or t < 0 for t in times_s)):
        raise ValueError('Declare unique increasing finite snapshot seconds beginning at zero')
    with rasterio.open(landscape_path) as landscape:
        crs = landscape.crs
        if crs is None or not crs.is_projected or crs.linear_units != 'metre' or not crs.to_epsg():
            raise ValueError('Landscape must have a verified projected metre EPSG CRS')
        bounds = landscape.bounds
        with rasterio.open(arrival_path) as raster:
            if raster.count != 1 or raster.bounds != bounds or raster.transform != landscape.transform or raster.shape != landscape.shape:
                raise ValueError('Arrival grid must match landscape extent, resolution and alignment')
            if raster.crs and raster.crs != crs:
                raise ValueError('Conflicting arrival and landscape CRS')
            data = raster.read(1, masked=True)
            valid = ~np.ma.getmaskarray(data) & np.isfinite(data.data) & (data.data >= 0)
            transform = raster.transform
    previous = None
    for stamp in times_s:
        mask = valid & (data.data * 60 <= stamp)
        if not mask.any():
            raise ValueError('Empty initial or required snapshot; no silent time-window shift')
        geometry = unary_union([shape(g) for g, value in shapes(mask.astype('uint8'), mask=mask, transform=transform, connectivity=4) if value == 1])
        if geometry.is_empty or not geometry.is_valid or geometry.geom_type not in ('Polygon','MultiPolygon'):
            raise ValueError('Invalid polygonization; no automatic repair')
        if previous is not None and previous.difference(geometry).area > 1e-8:
            raise ValueError('Noncumulative burned geometry')
        clipped = bool(mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any())
        row=dict(time_s=stamp,area_m2=geometry.area,perimeter_m=geometry.length,boundary_clipped=clipped)
        feature=dict(type='Feature',properties=dict(time_s=stamp),geometry=mapping(geometry))
        yield dict(authority='EPSG',code=crs.to_epsg(),units='metre',kind='projected'),feature,row
        previous = geometry


def extract(arrival_path,landscape_path,times_s):
    records=list(iter_extract(arrival_path,landscape_path,times_s))
    return dict(type='FeatureCollection',coordinate_reference_system=records[0][0],features=[r[1] for r in records]),[r[2] for r in records]


def file_digest(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def export(run, case_path, engine, output, track=None):
    run, output, engine = Path(run).resolve(), Path(output).resolve(), Path(engine).resolve()
    if output.exists():
        raise FileExistsError('Export destination must be new')
    case = json.loads(Path(case_path).read_text())
    receipt = json.loads((run/'native-run.json').read_text())
    case_hash = hashlib.sha256(json.dumps(case,sort_keys=True).encode()).hexdigest()
    if (receipt['model_id'] != 'farsite' or receipt['status'] != 'completed'
            or receipt['case_sha256'] != case_hash):
        raise ValueError('Completed native receipt must bind this FARSITE case')
    review = case['review'];horizon,interval=review['horizon_s'],review['interval_s']
    if track is not None:
        if track not in review.get('observation_intervals_s',{}):raise ValueError('Track cadence must be declared in the bound native case')
        interval=review['observation_intervals_s'][track]
    if type(horizon) is not int or type(interval) is not int or horizon<=0 or interval<=0 or horizon%interval:
        raise ValueError('Horizon must contain whole fixed intervals')
    text=case.get('generated_inputs',{}).get('case.input','')
    stamps=[]
    for key in ('FARSITE_START_TIME','FARSITE_END_TIME'):
        match=re.search(r'^'+key+r':\s*(\d+\s+\d+\s+\d+)',text,re.M)
        if not match:raise ValueError('Native case must declare start and end times')
        stamps.append(datetime.strptime('2000 '+match.group(1),'%Y %m %d %H%M'))
    if (stamps[1]-stamps[0]).total_seconds()!=horizon:
        raise ValueError('Declared observation horizon differs from native run window')
    paths = list(run.glob('*ArrivalTime.asc'))
    if len(paths) != 1:
        raise ValueError('Exactly one native arrival raster required')
    # Select by extension instead of assuming inventory ordering.
    landscapes = [engine/p for d in case['datasets'] for p in d['files'] if p.endswith('.lcp')]
    if len(landscapes) != 1:
        raise ValueError('Exactly one declared landscape required')
    landscape=landscapes[0].resolve()
    if not landscape.is_relative_to(engine):raise ValueError('Landscape path escapes engine root')
    digest=file_digest
    expected={a['path']:a['sha256'] for d in receipt['accounting']['data']['datasets'] for a in d['assets']}
    for name,sha in expected.items():
        p=(engine/name).resolve()
        if not p.is_relative_to(engine) or digest(p)!=sha:
            raise ValueError('Declared input changed since native execution')
    output.mkdir(parents=True)
    geometry=output/'perimeters.geojson';rows=[];coordinate_reference_system=None
    with geometry.open('w') as stream:
        stream.write('{"type":"FeatureCollection","features":[')
        for crs,feature,row in iter_extract(paths[0],landscape,list(range(0,horizon+1,interval))):
            if rows:stream.write(',')
            stream.write(json.dumps(feature,allow_nan=False));rows.append(row);coordinate_reference_system=crs
        stream.write('],"coordinate_reference_system":'+json.dumps(coordinate_reference_system)+'}\n')
    record=dict(schema_version='1.0.0',purpose='development-hindcast' if review['status']=='unranked-development-hindcast' else 'exploratory-native-idealized',model_id='farsite',candidate_id=run.name,officially_rankable=False,
                engine_commit=receipt['engine_commit'],engine_patch_sha256=receipt.get('engine_patch_sha256'),
                native_receipt_sha256=digest(run/'native-run.json'),geometry_sha256=digest(geometry),geometry_path=geometry.name,
                coordinate_reference_system=coordinate_reference_system,rows=rows,
                native_outputs=[dict(path=p.name,sha256=digest(p)) for p in paths],accounting=receipt['accounting'],
                limitations=['First-observation-initialized hindcast with unreviewed daily disaggregation and historical units/cutoff.' if review['status']=='unranked-development-hindcast' else 'Synthetic constant landscape and repeated daily-statistic forcing; not a historical prediction.',
                            'Raster cell support defines initial burned area; true ignition polygon area is separately declared.',
                            'No accepted campaign, human rights/scenario review or complete effective-parameter inventory.'],
                observation_operator={'track':track,'interval_s':interval,'id':'farsite-elapsed-minutes-raster-v1','connectivity':4,'arrival_units':'minutes','time_units':'seconds','case_sha256':case_hash,'initial_polygon_area_m2':review['ignition_area_m2']})
    (output/'diagnostic.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
    return record
