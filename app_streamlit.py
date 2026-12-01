"""Portfolio version of the TPS × RBAC academic prototype."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import altair as alt
import pandas as pd
import streamlit as st
from crime_around_stops import load_stops, load_crime, attach_nearest_stop, aggregate, make_map, hourly_counts_by_stop
from analytics import risk_scores, event_comparison

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Toronto Transit Safety Analytics',layout='wide')
st.markdown("""
<style>
    .stApp { background-color: #eef2f6; color: #172f46; }
    [data-testid="stHeader"] { background-color: #eef2f6; }
    [data-testid="stMainBlockContainer"] { padding-top: 2rem; padding-bottom: 3rem; }
    [data-testid="stSidebar"] { background-color: #e2eaf0; }
    .dashboard-header {
        background: #142c42;
        border-radius: 12px;
        padding: 1.6rem 2rem;
        margin-bottom: 1.2rem;
    }
    .dashboard-header .eyebrow {
        color: #8dd7d1;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }
    .dashboard-header h1 {
        color: #fff;
        font-size: 2rem;
        line-height: 1.2;
        padding: 0.45rem 0;
        margin: 0;
    }
    .dashboard-header p { color: #bdcdd9; margin: 0; }
    [data-testid="stMetric"] {
        background: #fff;
        border: 1px solid #e2e9ee;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }
    [data-testid="stMetricLabel"] { color: #647a90; }
    [data-testid="stMetricValue"] { color: #172f46; }
    [data-testid="stTabs"] [role="tablist"] {
        gap: 1.5rem;
        border-bottom: 1px solid #cedae3;
    }
    [data-testid="stTabs"] [role="tab"] { color: #647a90; }
    [data-testid="stTabs"] [aria-selected="true"] { color: #12877f; }
</style>
<div class="dashboard-header">
    <div class="eyebrow">Urban analytics / research prototype</div>
    <h1>Toronto Transit Safety Observatory</h1>
    <p>Spatial intelligence &middot; Historical patterns &middot; Relative assessment</p>
</div>
""", unsafe_allow_html=True)
st.caption('Academic prototype | Historical reported incidents near transit stops, not a prediction of individual safety.')
mode = st.sidebar.radio('Data source',['Synthetic demo','Upload files'])
try:
    if mode == 'Synthetic demo':
        st.info('Synthetic demonstration only. Stop names and incident records are fictional; no actual safety findings are implied.')
        stops = load_stops(ROOT/'data/demo/stops.csv')
        crime = load_crime(ROOT/'data/demo/incidents.csv')
        events = pd.read_csv(ROOT/'data/demo/event_days.csv').date.tolist()
    else:
        a = st.sidebar.file_uploader('GTFS stops (CSV/TXT/TSV)',type=['csv','txt','tsv'])
        b = st.sidebar.file_uploader('Incident data (CSV/TXT/TSV)',type=['csv','txt','tsv'])
        c = st.sidebar.file_uploader('Optional event dates CSV (date column)',type=['csv'])
        j = st.sidebar.file_uploader('Or City events JSON',type=['json'])
        if not a or not b:
            st.stop()
        with TemporaryDirectory() as td:
            p,q=Path(td)/'stops.csv',Path(td)/'incidents.csv'
            p.write_bytes(a.getvalue());q.write_bytes(b.getvalue())
            stops,crime=load_stops(p),load_crime(q)
        events=[]
        if c:
            events=pd.read_csv(c).date.tolist()
        elif j:
            raw=json.load(j); records=raw.get('value',[]) if isinstance(raw,dict) else raw
            for record in records:
                for value in record.get('event_dates',[]) or []:
                    d=value.get('date')
                    if d is not None:
                        events.append(pd.to_datetime(d,unit='ms') if isinstance(d,(int,float)) else pd.to_datetime(d))
except Exception as e:
    st.error(f'Data loading failed: {e}');st.stop()
if crime.empty:
    st.warning('Incident file contains no records.');st.stop()
lo,hi=crime.crime_dt.min().date(),crime.crime_dt.max().date()
window=st.sidebar.date_input('Date range (inclusive)',(lo,hi),min_value=lo,max_value=hi)
if not isinstance(window,(tuple,list)) or len(window)!=2: st.stop()
start,end=window
radius=st.sidebar.slider('Distance to nearest stop (m)',50,500,250,25)
freq=st.sidebar.radio('Aggregation',['M','Y'])
divisions=st.sidebar.multiselect('Divisions',sorted(crime.division.unique()),default=sorted(crime.division.unique()))
category=next((c for c in ['MCI','crime_type','MCI_CATEGORY'] if c in crime),None)
filtered=crime[crime.crime_dt.ge(pd.Timestamp(start)) & crime.crime_dt.lt(pd.Timestamp(end)+pd.Timedelta(days=1)) & crime.division.isin(divisions)]
if category:
    types=sorted(crime[category].dropna().unique()); selected=st.sidebar.multiselect('Incident types',types,default=types)
    filtered=filtered[filtered[category].isin(selected)]
weight=st.sidebar.slider('Intensity weight',0.,1.,.7,.05)
st.sidebar.caption(f'Severity weight: {1-weight:.2f}')
linked=attach_nearest_stop(filtered,stops,radius)
if linked.empty:
    st.warning('No linked incidents for the current filters.');st.stop()
# The reference population is stops with linked incidents, not the entire transit network.
active=stops[stops.stop_id.isin(linked.nearest_stop_id)]
scores=risk_scores(linked,active,weight)
agg=aggregate(linked,freq)
metrics=st.columns(4)
metrics[0].metric('Linked incident records',len(linked))
metrics[1].metric('Stops with linked records',len(active))
metrics[2].metric('Linkage share',f'{len(linked) / len(filtered):.1%}')
metrics[3].metric('Unknown incident hours',int(linked.analysis_hour.isna().sum()))
st.caption('Counts are not ridership-adjusted. Scores are relative to the current filters; severity weights are illustrative.')
score_lookup=dict(zip(scores.stop_id,scores.baseline_risk_score))
score_lookup={k:float(v) for k,v in score_lookup.items() if pd.notna(v)}
level_lookup={k:str(v) for k,v in zip(scores.stop_id,scores.risk_level) if pd.notna(v)}
spatial_tab, time_tab, event_tab, methodology_tab = st.tabs([
    '01 Spatial overview', '02 Time patterns', '03 Event comparison', '04 Methodology'
])
with spatial_tab:
    map_column, score_column = st.columns([2, 1])
    with map_column, st.container(border=True):
        st.subheader('Spatial overview')
        st.caption('Cumulative linked records by stop. Use the map layers to explore earlier periods.')
        fmap=make_map(linked,active,freq=freq,radius_m=radius,risk_lookup=score_lookup,risk_level_lookup=level_lookup,show_incidents=False)
        st.components.v1.html(fmap.get_root().render(),height=600,scrolling=True)
    with score_column, st.container(border=True):
        st.subheader('Relative scores')
        st.caption('Top 10 scored stops in the current selection.')
        chart_scores = scores.dropna(subset=['baseline_risk_score']).head(10).copy()
        if chart_scores.empty:
            st.info('No scores are available for the current selection.')
        else:
            chart_scores['stop_label'] = chart_scores.stop_name.astype(str) + ' (' + chart_scores.stop_id.astype(str) + ')'
            score_chart = alt.Chart(chart_scores).mark_bar(cornerRadiusEnd=4, color='#12877f').encode(
                x=alt.X('baseline_risk_score:Q', title='Relative score', scale=alt.Scale(domain=[0, 1])),
                y=alt.Y('stop_label:N', title=None, sort='-x'),
                tooltip=['stop_name:N', 'stop_id:N', alt.Tooltip('baseline_risk_score:Q', format='.2f')]
            ).properties(height=max(100, 36 * len(chart_scores)))
            st.altair_chart(score_chart)
        st.caption('Scores are relative, not probabilities or ridership-adjusted rates.')
    with st.expander('Full relative score table'):
        st.dataframe(scores)
        st.download_button('Download score table',scores.to_csv(index=False),'relative_scores.csv')
with time_tab:
    st.subheader('When did linked records occur or get reported?')
    st.write('Explore records linked to stops over time, then inspect the hourly distribution for one stop. Dates use the occurrence or report source available for each record.')
    with st.container(border=True):
        period_name = 'month' if freq == 'M' else 'year'
        st.subheader(f'Linked records by {period_name}')
        st.caption(
            f'{start} to {end}, inclusive. Counts cover all linked stops and current filters. '
            'Periods without linked records are shown as zero; the first and last periods may be partial.'
        )
        periods = pd.period_range(start, end, freq=freq).to_timestamp()
        period_counts = agg.groupby('period').crime_count.sum().reindex(periods, fill_value=0)
        period_data = period_counts.rename_axis('period').reset_index(name='records')
        period_chart = alt.Chart(period_data).mark_line(point=True, color='#12877f').encode(
            x=alt.X('period:T', title=f'{period_name.capitalize()} (period start)'),
            y=alt.Y('records:Q', title='Linked incident records', axis=alt.Axis(format='d')),
            tooltip=[alt.Tooltip('period:T', title='Period starting', format='%Y-%m-%d'),
                     alt.Tooltip('records:Q', title='Linked records', format='d')]
        )
        st.altair_chart(period_chart)
        st.download_button('Download aggregate table',agg.to_csv(index=False),'aggregated_counts.csv')
    with st.container(border=True):
        st.subheader('Hourly distribution by stop')
        sid=st.selectbox('Select a stop',active.stop_id.tolist(),format_func=lambda x:f'{x} — {active.set_index("stop_id").loc[x,"stop_name"]}')
        subset=linked[linked.nearest_stop_id.eq(sid)]
        hours=hourly_counts_by_stop(linked,sid)
        known_hours=int(hours['count'].sum())
        hour_metrics=st.columns(3)
        hour_metrics[0].metric('Linked records at this stop',len(subset))
        hour_metrics[1].metric('Records with a known hour',known_hours)
        hour_metrics[2].metric('Records excluded from chart',len(subset)-known_hours)
        st.caption(
            f'Time basis: {", ".join(sorted(subset.time_source.unique()))}. '
            'Each bar covers one clock hour (00–23); date-only records and unknown hours are excluded. '
            'Verify the source timezone before interpreting the pattern.'
        )
        hour_chart = alt.Chart(hours).mark_bar(color='#12877f').encode(
            x=alt.X('hour:O', title='Hour of day'),
            y=alt.Y('count:Q', title='Linked incident records', axis=alt.Axis(format='d')),
            tooltip=[alt.Tooltip('hour:O', title='Hour'), alt.Tooltip('count:Q', title='Linked records', format='d')]
        )
        st.altair_chart(hour_chart)
with event_tab:
    st.subheader('Citywide event dates vs. other dates')
    st.write(
        'Compare the average number of linked records per day at a selected stop on citywide event '
        'dates and on dates without a recorded event. This is a descriptive comparison, not an event impact estimate.'
    )
    if events:
        st.info(
            'Before comparing, confirm that both datasets cover every date in the selected range. '
            'Otherwise, dates missing from the event calendar could be incorrectly treated as non-event dates.'
        )
        if st.checkbox('Confirm incident and event datasets cover the entire selected date range'):
            comparison=event_comparison(linked,active,start,end,events)
            event_sid=st.selectbox(
                'Select a stop for event comparison', active.stop_id.tolist(),
                format_func=lambda x:f'{x} — {active.set_index("stop_id").loc[x,"stop_name"]}'
            )
            row=comparison.set_index('stop_id').loc[event_sid]
            st.caption(
                f'{start} to {end}, inclusive. Averages include days with zero linked records. '
                'The difference is event-day average minus other-day average.'
            )
            event_metrics=st.columns(5)
            event_metrics[0].metric('Event dates',int(row.event_days))
            event_metrics[1].metric('Other dates',int(row.normal_days))
            event_metrics[2].metric('Event-date records per day',
                                    f'{row.event_avg:.2f}' if pd.notna(row.event_avg) else 'Not available')
            event_metrics[3].metric('Other-date records per day',
                                    f'{row.normal_avg:.2f}' if pd.notna(row.normal_avg) else 'Not available')
            event_metrics[4].metric('Difference in records per day',
                                    f'{row.delta:+.2f}' if pd.notna(row.delta) else 'Not available')
            groups=pd.DataFrame({
                'Date group': ['Event dates', 'Other dates'],
                'Days': [row.event_days, row.normal_days],
                'Linked records': [row.event_count, row.normal_count],
                'Records per day': [row.event_avg, row.normal_avg],
            })
            st.dataframe(groups, hide_index=True)
            available_groups=groups.dropna(subset=['Records per day'])
            if not available_groups.empty:
                event_chart=alt.Chart(available_groups).mark_bar(color='#12877f', size=60).encode(
                    x=alt.X('Date group:N', sort=['Event dates', 'Other dates'], title=None),
                    y=alt.Y('Records per day:Q', title='Average linked records per day'),
                    tooltip=['Date group:N', 'Days:Q', 'Linked records:Q',
                             alt.Tooltip('Records per day:Q', format='.2f')]
                )
                st.altair_chart(event_chart)
            if groups['Records per day'].isna().any():
                st.warning('An average and the difference are unavailable when a date group has no days in the selected range.')
            st.caption('Citywide event labels do not establish local exposure, causation, or statistical significance.')
            with st.expander('Comparison for all linked stops'):
                st.dataframe(comparison.rename(columns={
                    'stop_id': 'Stop ID', 'stop_name': 'Stop name',
                    'event_count': 'Event-date records', 'event_days': 'Event dates',
                    'event_avg': 'Event-date records per day', 'normal_count': 'Other-date records',
                    'normal_days': 'Other dates', 'normal_avg': 'Other-date records per day',
                    'delta': 'Difference per day',
                }), hide_index=True)
                st.download_button('Download event comparison',comparison.to_csv(index=False),'event_comparison.csv')
    else:
        st.info('Upload an event dates CSV or City events JSON in the sidebar to enable this comparison.')
with methodology_tab:
    st.subheader('Methodology and limitations')
    methods_column, limitations_column = st.columns([3, 2])
    with methods_column, st.container(border=True):
        st.subheader('How the analysis works')
        st.table(pd.DataFrame([
            ('Selection', 'Filter incident records by date, division and incident type.'),
            ('Stop linkage', 'Match each filtered record to its nearest stop within the selected distance. Linkage share = linked records / filtered records.'),
            ('Relative score', 'Combine normalized incident counts and mean category severity using the selected weights. Scores are relative to stops with linked records.'),
            ('Time patterns', 'Count linked records by month or year; hourly counts use known hours at the selected stop.'),
            ('Event comparison', 'Divide linked records on event and other dates by the number of dates in each group, including zero-record dates.'),
            ('Map', 'Show aggregate stop markers and cumulative period layers on OpenStreetMap.'),
        ], columns=['Step', 'Method']))
    with limitations_column, st.container(border=True):
        st.subheader('Limitations')
        st.table(pd.DataFrame([
            ('Interpretation', 'Historical records are not predictions of individual safety. Counts are not adjusted for ridership or exposure.'),
            ('Records and locations', 'A source row may not be a unique incident or an event on transit property. Source coverage and location accuracy must be checked.'),
            ('Scores', 'Severity weights and score bands are illustrative. Missing severity evidence can make a score unavailable; scores are not probabilities.'),
            ('Time', 'Unknown hours are excluded; occurrence and report times can differ. Verify timezone and source coverage.'),
            ('Events', 'Complete incident and event-calendar coverage must be confirmed. Citywide dates do not establish local exposure, causation or significance.'),
            ('Map access', 'OpenStreetMap tiles and Leaflet assets require an internet connection.'),
        ], columns=['Area', 'Limitation']))
