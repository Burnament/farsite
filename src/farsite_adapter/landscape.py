"""Partition declared aligned landscapes without expanding the requested domain."""
import math


def tiles(bounds,resolution=30,tile_cells=1000,max_pixels=9000000):
    if len(bounds)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in bounds):raise ValueError('Finite bounds required')
    x0,y0,x1,y1=bounds
    width=(x1-x0)/resolution;height=(y1-y0)/resolution
    if min(width,height)<=0 or width!=int(width) or height!=int(height) or width*height>max_pixels:raise ValueError('Unaligned or excessive landscape domain')
    result=[]
    for row in range(0,int(height),tile_cells):
        for col in range(0,int(width),tile_cells):
            h=min(tile_cells,int(height)-row);w=min(tile_cells,int(width)-col)
            result.append(dict(row=row,col=col,height=h,width=w,bounds=[x0+col*resolution,y1-(row+h)*resolution,x0+(col+w)*resolution,y1-row*resolution]))
    return result,int(width),int(height)
