"""Build the pinned public FARSITE fork in a fresh directory; preserve existing installs."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess

COMMIT='4537d60ab013fa91d0b49d8efb385ffb1b3ddd13'
ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--destination',type=Path,required=True);p.add_argument('--compiler',default=shutil.which('g++-15') or shutil.which('g++'));p.add_argument('--jobs',type=int,default=2);a=p.parse_args()
    if not a.compiler or not 1<=a.jobs<=8:p.error('Choose a GNU C++ compiler and 1–8 jobs')
    if a.destination.exists():raise FileExistsError('Destination must be fresh')
    subprocess.run(['git','clone','--no-checkout','https://github.com/mbedward/farsite.git',str(a.destination)],check=True)
    subprocess.run(['git','-C',str(a.destination),'checkout','--detach',COMMIT],check=True)
    subprocess.run(['git','-C',str(a.destination),'apply','--ignore-whitespace',str(ROOT/'patches/farsite-portability.patch')],check=True)
    subprocess.run(['make','-B','-j'+str(a.jobs),'CC='+a.compiler,'CFLAGS=-c -std=c++11 -O2 -DUNIX -Wno-deprecated -fmax-errors=3'],cwd=a.destination/'src',check=True)
    binary=a.destination/'src/TestFARSITE'
    print('Built',COMMIT,'executable sha256',hashlib.sha256(binary.read_bytes()).hexdigest())


if __name__=='__main__':main()
