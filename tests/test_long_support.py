from datetime import date,timedelta
import pytest
from farsite_adapter.weather import windows
from farsite_adapter.landscape import tiles


def test_sixty_days_and_year_boundary_have_no_gaps():
    for start,end in [('2020-08-15','2020-10-14'),('2020-12-15','2021-02-13')]:
        pieces=windows(start,end);days=[]
        for first,last in pieces:
            a,b=date.fromisoformat(first),date.fromisoformat(last)
            assert a.year==b.year and (b-a).days<=30
            days.extend(a+timedelta(days=i) for i in range((b-a).days+1))
        assert days==[date.fromisoformat(start)+timedelta(days=i) for i in range(61)]


def test_nine_tiles_exactly_cover_long_domain():
    result,w,h=tiles([481200,4352520,571200,4442520])
    assert (w,h)==(3000,3000) and len(result)==9
    assert sum(t['width']*t['height'] for t in result)==9000000
    assert all(t['width']*t['height']<=1000000 for t in result)
    assert len({(t['row'],t['col']) for t in result})==9


@pytest.mark.parametrize('bounds',[[0,0,31,30],[0,0,1000000,1000000],[0,0,-30,30]])
def test_tile_limit_and_alignment_reject_expansion(bounds):
    with pytest.raises(ValueError):tiles(bounds)


def test_bad_weather_window_rejected():
    with pytest.raises(ValueError):windows('2021-01-01','2020-01-01')
