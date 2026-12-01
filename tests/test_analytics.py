from pathlib import Path
import pandas as pd
import pytest
from crime_around_stops import load_stops,load_crime,attach_nearest_stop,aggregate,hourly_counts_by_stop,make_map
from analytics import risk_scores,event_comparison
ROOT=Path(__file__).resolve().parents[1]/'data/demo'
@pytest.fixture
def data():
    s=load_stops(ROOT/'stops.csv');c=load_crime(ROOT/'incidents.csv');return s,c,attach_nearest_stop(c,s)
def test_link_and_aggregate(data):
    s,c,l=data
    assert s.stop_id.iloc[0]=='001'
    assert len(l)==8 and l.dist_m.max()<250
    assert aggregate(l).crime_count.sum()==len(l)
    assert attach_nearest_stop(c.iloc[:0],s).empty
def test_hours(data):
    s,c,l=data
    assert c.analysis_hour.isna().sum()==1
    h=hourly_counts_by_stop(l,'003');assert h['count'].sum()==1 and h.loc[h.hour==0,'count'].iloc[0]==1
    assert len(h)==24
def test_events(data):
    s,c,l=data
    e=event_comparison(l,s,'2025-01-01','2025-01-07',['2025-01-02','2025-01-04','2025-01-06'])
    a=e.set_index('stop_id').loc['001'];assert a.event_avg==pytest.approx(1/3) and a.normal_avg==pytest.approx(3/4)
    no=event_comparison(l,s,'2025-01-01','2025-01-07',[]);assert no.event_avg.isna().all()
def test_score_and_map(data):
    s,c,l=data
    r=risk_scores(l,s);assert r.baseline_risk_score.between(0,1).all()
    assert r.crime_count.sum()==8
    html=make_map(l,s,risk_lookup={'001':0.0},show_incidents=False).get_root().render();assert 'Risk score:</span> 0.000' in html
    assert 'tile.openstreetmap.org' in html
    assert 'OpenStreetMap' in html
def test_lfs(tmp_path):
    p=tmp_path/'x.csv';p.write_text('version https://git-lfs.github.com/spec/v1\n');
    with pytest.raises(ValueError,match='Git LFS'):load_crime(p)
def test_report_hour_not_occurrence(tmp_path):
    p=tmp_path/'x.csv';p.write_text('report_date,REPORT_HOUR,OCC_HOUR,lat,lon,division\n2025-01-01,13,5,43.65,-79.38,14\n')
    c=load_crime(p);assert c.analysis_hour.iloc[0]==13 and pd.isna(c.occ_hour.iloc[0]) and c.time_source.iloc[0]=='report'

def test_dashboard_linkage_share_and_event_comparison(monkeypatch):
    from streamlit.testing.v1 import AppTest
    import crime_around_stops

    original = crime_around_stops.attach_nearest_stop
    monkeypatch.setattr(crime_around_stops, 'attach_nearest_stop',
                        lambda *args, **kwargs: original(*args, **kwargs).iloc[:4])
    app = AppTest.from_file(str(ROOT.parents[1] / 'app_streamlit.py'), default_timeout=30).run()
    assert not app.exception
    assert {m.label: m.value for m in app.metric}['Linkage share'] == '50.0%'
    assert len(app.tabs) == 4
    app.checkbox[0].check().run()
    assert not app.exception
    assert app.dataframe[1].value['Date group'].tolist() == ['Event dates', 'Other dates']
    assert len(app.table) == 2

def test_dashboard_time_and_event_details():
    from datetime import date
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT.parents[1] / 'app_streamlit.py'), default_timeout=30).run()
    app.selectbox[0].set_value('003').run()
    metrics = {m.label: m.value for m in app.metric}
    assert metrics['Records with a known hour'] == '1'
    assert metrics['Records excluded from chart'] == '1'
    app.checkbox[0].check().run()
    metrics = {m.label: m.value for m in app.metric}
    assert metrics['Event-date records per day'] == '0.33'
    assert metrics['Other-date records per day'] == '0.75'
    assert metrics['Difference in records per day'] == '-0.42'
    app.date_input[0].set_value((date(2025, 1, 1), date(2025, 1, 1))).run()
    assert not app.exception
    metrics = {m.label: m.value for m in app.metric}
    assert metrics['Event dates'] == '0'
    assert metrics['Event-date records per day'] == 'Not available'
    assert metrics['Difference in records per day'] == 'Not available'
