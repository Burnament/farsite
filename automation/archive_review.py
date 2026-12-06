"""Package local review evidence explicitly; never upload or assert redistribution rights."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    if a.output.exists():raise FileExistsError('Preserve prior review archives')
    selected=[]
    for candidate in sorted((root/'results/review-v2-20261206').glob('fuel*-seed*')):
        selected += list((candidate/'review').glob('*.json'))+list((candidate/'review').glob('*.geojson'))
        selected += list(candidate.glob('*ArrivalTime.asc'))+[candidate/'native-run.json']
    selected+=list((root/'results/hindcast-20261206').glob('*/native-run.json'))
    selected+=list((root/'results/hindcast-20261206/fired-427976-2d/review').glob('*'))
    selected+=list((root/'results/historical-20261206/fired-427976-ready-weather').glob('*.json'))
    selected+=list((root/'results/historical-20261206/fired-427976-ready-weather').glob('*.geojson'))
    selected+=list((root/'results/historical-20261206/fired-427976-landscape').glob('*'))
    selected+=list((root/'evidence/competition-20261206').glob('*.json'))
    selected+=list((root/'automation').glob('*.py'))+list((root/'src/farsite_adapter').glob('*.py'))
    selected+=[root/'patches/farsite-portability.patch',root/'.local/engine/LICENSE',root/'containers/native/Dockerfile']
    selected += [root/'results/review-v2-20261206/commons-shared-inputs.json']
    for pattern in ['.local/engine/burnament-review-v2-20261206/*/*','.local/engine/burnament-historical-20261206/*/*']:
        selected+=list(root.glob(pattern))
    paths=sorted(set(p.resolve() for p in selected if p.is_file()))
    records=[]
    with tarfile.open(a.output,'w:gz',compresslevel=6) as archive:
        for path in paths:
            if not path.is_relative_to(root):raise ValueError('Artifact escapes repository')
            name=path.relative_to(root).as_posix();archive.add(path,arcname=name,recursive=False)
            records.append({'path':name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
    receipt={'schema_version':'1.0.0','purpose':'local-review-package','archive_name':a.output.name,'sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),'bytes':a.output.stat().st_size,'public_redistribution':'not-approved','uploaded':False,'contents':records,'limits':'Selected native arrival/evaluation evidence, exact staged scenario inputs and historical subsets; auxiliary native output fields are not all included. Not an accepted bundle.'}
    a.output.with_suffix(a.output.suffix+'.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Archived',len(records),'files;',receipt['bytes'],'bytes; no upload')


if __name__=='__main__':main()
