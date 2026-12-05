"""Reproduce v2/v3 fixed-horizon refinements from a prepared v0 seed; no official ranking."""
import argparse
from pathlib import Path
import json,shutil,struct


def main():
    root=Path(__file__).resolve().parents[1]
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--objective',choices=['half','two_thirds','largest','fastest'],required=True);p.add_argument('--variant',type=int,choices=[2,3,4,5],required=True);p.add_argument('--reproduce-failed',action='store_true');a=p.parse_args();objective,variant=a.objective,a.variant
    if variant==4 and not a.reproduce_failed:p.error('Variant 4 is a preserved rejected proposal; use --reproduce-failed only to reproduce that failure')
    engine=root/'.local/engine'
    seed='half-v2' if variant>=4 else ('half-v0' if objective in ('half','largest','fastest') else 'two_thirds-v0')
    previous=engine/'burnament-search'/seed;target=engine/'burnament-search'/f'{objective}-v{variant}'
    if target.exists():raise FileExistsError('Preserve prior candidates')
    shutil.copytree(previous,target);case=json.loads((previous/'case.json').read_text());old='burnament-search/'+seed;new='burnament-search/'+target.name
    case=json.loads(json.dumps(case).replace(old,new));case['scenario_id']='explore-'+target.name;case['exploration'].update(objective=objective,variant=variant)
    if variant in (2,3):
        # Author a true point ignition in the sample landscape's documented metre projection.
        x=y=21500.;bounds=(x,y,x,y,0.,0.,0.,0.)
        def header(words):return struct.pack('>7i',9994,0,0,0,0,0,words)+struct.pack('<2i8d',1000,1,*bounds)
        (target/'point.shp').write_bytes(header(64)+struct.pack('>2i',1,10)+struct.pack('<i2d',1,x,y));(target/'point.shx').write_bytes(header(54)+struct.pack('>2i',50,10))
        dbf=bytearray(65);dbf[0]=3;dbf[1:4]=bytes([126,12,5]);struct.pack_into('<IHH',dbf,4,1,65,2);dbf[32:34]=b'ID';dbf[43]=ord('N');dbf[48]=1;dbf[64]=13;(target/'point.dbf').write_bytes(dbf+b' 1\x1a')
        with __import__('rasterio').open(engine/'examples/flatland/Inputs/a_lcpFiles/flatland.lcp') as d:(target/'point.prj').write_text(d.crs.to_wkt())
        oldign='{engine_root}/examples/flatland/Inputs/b_ignitionFiles/flatland_centerIgnit.shp';case['generated_inputs']['run.txt']=case['generated_inputs']['run.txt'].replace(oldign,'{engine_root}/'+new+'/point.shp')
        raw=(target/'weather.raws').read_text().splitlines();out=raw[:3]
        for line in raw[3:]:
         cols=line.split();cols[8]=str([0,45][variant-2]);out.append(' '.join(cols))
        (target/'weather.raws').write_text('\n'.join(out)+'\n')
        case['datasets'][0]['files']=[f for f in case['datasets'][0]['files'] if 'b_ignitionFiles/' not in f]+[new+'/point.'+ext for ext in ['shp','shx','dbf','prj']]
    else:
        points=[(21490.,21490.),(21510.,21490.),(21510.,21510.),(21490.,21510.),(21490.,21490.)];bounds=(21490.,21490.,21510.,21510.,0.,0.,0.,0.)
        def header(words):return struct.pack('>7i',9994,0,0,0,0,0,words)+struct.pack('<2i8d',1000,5,*bounds)
        content=struct.pack('<i4d3i',5,*bounds[:4],1,len(points),0)+b''.join(struct.pack('<2d',*p) for p in points)
        (target/'point.shp').write_bytes(header((108+len(content))//2)+struct.pack('>2i',1,len(content)//2)+content)
        (target/'point.shx').write_bytes(header(54)+struct.pack('>2i',50,len(content)//2))
        case['generated_inputs']['case.input']=case['generated_inputs']['case.input'].replace('FARSITE_MIN_IGNITION_VERTEX_DISTANCE: 15.0','FARSITE_MIN_IGNITION_VERTEX_DISTANCE: 2.0').replace('FARSITE_PERIMETER_RES: 60.0','FARSITE_PERIMETER_RES: '+('5.0' if variant==4 else '30.0'))
        case['exploration']['ignition']='20m square polygon; 400m2'
    (target/'case.json').write_text(json.dumps(case,indent=2)+'\n')


if __name__=='__main__':main()
