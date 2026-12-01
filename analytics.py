"""Descriptive metrics for the academic transit analytics prototype."""
import numpy as np
import pandas as pd

SEVERITY = {'Assault':3, 'Robbery':3, 'Break and Enter':2, 'Break & Enter':2, 'Auto Theft':2, 'Theft Over':1}


def risk_scores(linked, stops, intensity_weight=.7):
    if not 0 <= intensity_weight <= 1:
        raise ValueError('Weight must be between zero and one.')
    # Relative score within current selection, not a probability.
    result = stops[['stop_id','stop_name','stop_lat','stop_lon']].copy()
    counts = linked.groupby('nearest_stop_id').size()
    result['crime_count'] = result.stop_id.map(counts).fillna(0).astype(int)
    col = next((c for c in ['MCI','crime_type','MCI_CATEGORY'] if c in linked), None)
    sev = linked[col].map(SEVERITY) if col else pd.Series(np.nan,index=linked.index)
    # Unknown categories receive no imputed severity; expose coverage.
    avg = sev.groupby(linked.nearest_stop_id).mean()
    known = sev.notna().groupby(linked.nearest_stop_id).sum()
    result['severity_raw'] = result.stop_id.map(avg)
    result['severity_known_count'] = result.stop_id.map(known).fillna(0).astype(int)
    def norm(x):
        delta = x.max()-x.min()
        return (x-x.min())/delta if pd.notna(delta) and delta>0 else x.where(x.isna(),0.)
    result['intensity_component'] = norm(result.crime_count)
    result['severity_component'] = norm(result.severity_raw)
    # With severity weight > 0, don't score a stop whose category evidence is absent.
    result['baseline_risk_score'] = (intensity_weight*result.intensity_component + (1-intensity_weight)*result.severity_component) if intensity_weight<1 else result.intensity_component
    result['risk_level'] = pd.cut(result.baseline_risk_score,[-np.inf,.25,.5,.75,np.inf],labels=['Low','Moderate','Elevated','High'])
    return result.sort_values('baseline_risk_score',ascending=False)


def event_comparison(linked, stops, start, end, event_days):
    """Assumes complete incident and event coverage for inclusive selected dates.
    Counts divided by all calendar dates, including zero-incident dates.
    No causal interpretation or local event exposure is implied.
    """
    dates = pd.date_range(start,end,freq='D')
    if dates.empty:
        raise ValueError('Start must be on or before end.')
    event_days = set(pd.to_datetime(list(event_days)).date)
    n_event = sum(d.date() in event_days for d in dates)
    n_normal = len(dates)-n_event
    df = linked[linked.crime_dt.ge(dates[0]) & linked.crime_dt.lt(dates[-1]+pd.Timedelta(days=1))].copy()
    df['is_event'] = df.crime_dt.dt.date.isin(event_days)
    result = stops[['stop_id','stop_name']].copy()
    for label,flag,n in [('event',True,n_event),('normal',False,n_normal)]:
        counts = df[df.is_event.eq(flag)].groupby('nearest_stop_id').size()
        result[f'{label}_count'] = result.stop_id.map(counts).fillna(0).astype(int)
        result[f'{label}_days'] = n
        result[f'{label}_avg'] = result[f'{label}_count']/n if n else np.nan
    result['delta'] = result.event_avg-result.normal_avg
    return result
