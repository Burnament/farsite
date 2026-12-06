"""Inclusive daily request windows honoring commons' 31-day, single-year limit."""
from datetime import date,timedelta


def windows(start,end):
    first,last=date.fromisoformat(start),date.fromisoformat(end)
    if not 0<=(last-first).days<=366:raise ValueError('Weather support must be ordered and at most367 inclusive days')
    result=[]
    while first<=last:
        stop=min(last,first+timedelta(days=30),date(first.year,12,31))
        result.append((first.isoformat(),stop.isoformat()));first=stop+timedelta(days=1)
    return result
