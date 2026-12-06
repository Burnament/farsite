import json
from pathlib import Path
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from farsite_adapter.arrival import extract,export


def grids(tmp_path, *, epsg=32613):
    landscape=tmp_path/'landscape.tif';arrival=tmp_path/'arrival.tif'
    profile=dict(driver='GTiff',width=5,height=5,count=1,dtype='float32',transform=from_origin(500000,4400000,30,30),crs=f'EPSG:{epsg}',nodata=-9999)
    for path in (landscape,arrival):
        data=np.full((5,5),-9999,dtype='float32')
        data[2,2]=0;data[2,3]=1
        with rasterio.open(path,'w',**profile) as dst:dst.write(data,1)
    return arrival,landscape


def test_minutes_fixed_cadence_and_initial_cell_support(tmp_path):
    a,l=grids(tmp_path)
    collection,rows=extract(a,l,[0,30,60])
    assert [r['area_m2'] for r in rows]==[900,900,1800]
    assert not any(r['boundary_clipped'] for r in rows)
    assert collection['coordinate_reference_system']['code']==32613


@pytest.mark.parametrize('times',[[60],[0,0],[0,-1],[0,float('nan')]])
def test_invalid_clock_rejected(tmp_path,times):
    a,l=grids(tmp_path)
    with pytest.raises(ValueError,match='snapshot'):extract(a,l,times)


def test_geographic_crs_and_empty_initial_rejected(tmp_path):
    a,l=grids(tmp_path,epsg=4326)
    with pytest.raises(ValueError,match='projected'):extract(a,l,[0,60])
    a,l=grids(tmp_path)
    with rasterio.open(a,'r+') as d:
        data=d.read(1);data[2,2]=1;d.write(data,1)
    with pytest.raises(ValueError,match='Empty'):extract(a,l,[0,60])


def test_boundary_clipping_is_visible(tmp_path):
    a,l=grids(tmp_path)
    with rasterio.open(a,'r+') as d:
        data=d.read(1);data[0,2]=2;d.write(data,1)
    _,rows=extract(a,l,[0,120])
    assert rows[-1]['boundary_clipped']


def test_export_rejects_receipt_case_mismatch(tmp_path):
    run=tmp_path/'run';run.mkdir();case=tmp_path/'case.json';case.write_text('{}')
    (run/'native-run.json').write_text(json.dumps(dict(model_id='farsite',status='completed',case_sha256='0'*64)))
    with pytest.raises(ValueError,match='bind'):export(run,case,tmp_path,tmp_path/'out')


def export_fixture(tmp_path,status='unranked'):
    import hashlib
    engine=tmp_path/'engine';engine.mkdir();run=tmp_path/'run';run.mkdir()
    a,l=grids(engine)
    a.rename(run/'native_ArrivalTime.asc');l.rename(engine/'landscape.lcp')
    case={'generated_inputs':{'case.input':'FARSITE_START_TIME: 01 01 0000\nFARSITE_END_TIME: 01 01 0001\n'},'datasets':[{'files':['landscape.lcp']}],'review':{'horizon_s':60,'interval_s':60,'ignition_area_m2':400,'status':status}}
    case_path=tmp_path/'case.json';case_path.write_text(json.dumps(case))
    receipt=dict(model_id='farsite',status='completed',case_sha256=hashlib.sha256(json.dumps(case,sort_keys=True).encode()).hexdigest(),engine_commit='a'*40,accounting={'data':{'datasets':[{'assets':[{'path':'landscape.lcp','sha256':hashlib.sha256((engine/'landscape.lcp').read_bytes()).hexdigest()}]}]}})
    (run/'native-run.json').write_text(json.dumps(receipt))
    return engine,run,case_path


@pytest.mark.parametrize('status',['unranked','unranked-development-hindcast'])
def test_export_binds_source_inputs_geometry_and_purpose(tmp_path,status):
    engine,run,case=export_fixture(tmp_path,status)
    output=tmp_path/'export'
    record=export(run,case,engine,output)
    assert record['rows'][0]['area_m2']==900 and not record['officially_rankable']
    assert record['purpose']==('development-hindcast' if status.endswith('hindcast') else 'exploratory-native-idealized')
    assert len(record['geometry_sha256'])==64 and (output/'perimeters.geojson').is_file()
    with pytest.raises(FileExistsError):export(run,case,engine,output)


def test_tampered_input_and_grid_mismatch_rejected(tmp_path):
    engine,run,case=export_fixture(tmp_path)
    with (engine/'landscape.lcp').open('ab') as stream:stream.write(b'tampered')
    with pytest.raises(ValueError,match='changed'):export(run,case,engine,tmp_path/'export')
    with rasterio.open(run/'native_ArrivalTime.asc','r+') as ds:ds.transform=from_origin(500030,4400000,30,30)
    with pytest.raises(ValueError,match='match landscape'):extract(run/'native_ArrivalTime.asc',engine/'landscape.lcp',[0,60])


def test_native_horizon_cannot_be_silently_extended(tmp_path):
    import hashlib
    engine,run,path=export_fixture(tmp_path)
    case=json.loads(path.read_text());case['review']['horizon_s']=120;path.write_text(json.dumps(case))
    receipt=json.loads((run/'native-run.json').read_text());receipt['case_sha256']=hashlib.sha256(json.dumps(case,sort_keys=True).encode()).hexdigest();(run/'native-run.json').write_text(json.dumps(receipt))
    with pytest.raises(ValueError,match='native run window'):export(run,path,engine,tmp_path/'out')


def test_js2_bridge_rejects_corrupt_completion_marker(tmp_path):
    import importlib.util
    root=Path(__file__).parents[1]
    spec=importlib.util.spec_from_file_location('export_js2',root/'automation/export_js2.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    staging=tmp_path/'staged';run=tmp_path/'remote-run';staging.mkdir();run.mkdir()
    for p in [staging/'job.json',staging/'case.json',run/'job-result.json']:p.write_text('{}')
    (run/'COMPLETE').write_text('corrupt')
    with pytest.raises(ValueError,match='completion'):module.convert(staging,run,tmp_path/'review')


def test_js2_bridge_normalizes_hash_bound_fixture(tmp_path):
    # Synthetic transport fixture only; this test does not establish native 60-day execution.
    import importlib.util
    import hashlib
    root=Path(__file__).parents[1]
    spec=importlib.util.spec_from_file_location('export_js2',root/'automation/export_js2.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    staging=tmp_path/'staged';inputs=staging/'inputs';inputs.mkdir(parents=True)
    run=tmp_path/'remote-run';run.mkdir();a,l=grids(inputs);a.rename(run/'native_ArrivalTime.asc');l.rename(inputs/'landscape.lcp')
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    case={'model_id':'farsite','scenario_id':'transport-fixture','datasets':[{'dataset_id':'fixture','version':'test-only','role':'model-input','files':['landscape.lcp']}],'parameter_inventory':{'coverage':'declared-only','entries':[]},'data_coverage':'test-only','review':{'horizon_s':5184000,'interval_s':86400,'ignition_area_m2':400,'status':'unranked-development-hindcast'},'generated_inputs':{'case.input':'FARSITE_START_TIME: 01 01 0000\nFARSITE_END_TIME: 03 01 0000\n'}}
    (staging/'case.json').write_text(json.dumps(case))
    (staging/'input-inventory.json').write_text(json.dumps([{'path':'landscape.lcp','sha256':digest(inputs/'landscape.lcp'),'bytes':(inputs/'landscape.lcp').stat().st_size}]))
    job={'case_sha256':digest(staging/'case.json'),'input_inventory_sha256':digest(staging/'input-inventory.json'),'engine_commit':'4537d60ab013fa91d0b49d8efb385ffb1b3ddd13'};(staging/'job.json').write_text(json.dumps(job))
    native={'status':'completed','exit_code':0,'timed_out':False,'cpu_seconds':1,'wall_seconds':1,'peak_process_rss_bytes':1,'scope':'synthetic-test','executable_sha256':'a'*64}
    (run/'native-process.json').write_text(json.dumps(native))
    result={'status':'completed','job_sha256':digest(staging/'job.json'),'native':native,'timestamp':'2026-12-06T00:00:00Z','local_image_config_digest':'sha256:'+'b'*64};(run/'job-result.json').write_text(json.dumps(result));(run/'COMPLETE').write_text(digest(run/'job-result.json'))
    record=module.convert(staging,run,tmp_path/'review')
    assert len(record['rows'])==61 and record['purpose']=='development-hindcast' and record['officially_rankable'] is False


def test_track_cadences_are_predeclared_and_share_native_horizon(tmp_path):
    import hashlib
    engine,run,p=export_fixture(tmp_path)
    case=json.loads(p.read_text());case['review']['observation_intervals_s']={'historical':60,'scaling':30};p.write_text(json.dumps(case))
    receipt=json.loads((run/'native-run.json').read_text());receipt['case_sha256']=hashlib.sha256(json.dumps(case,sort_keys=True).encode()).hexdigest();(run/'native-run.json').write_text(json.dumps(receipt))
    daily=export(run,p,engine,tmp_path/'daily',track='historical');fine=export(run,p,engine,tmp_path/'fine',track='scaling')
    assert len(daily['rows'])==2 and len(fine['rows'])==3
    assert daily['native_receipt_sha256']==fine['native_receipt_sha256']
    assert daily['rows'][-1]['area_m2']==fine['rows'][-1]['area_m2']
    with pytest.raises(ValueError,match='declared'):export(run,p,engine,tmp_path/'bad',track='speed')
