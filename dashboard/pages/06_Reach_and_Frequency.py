"""Reach and frequency: full-period identified audience and exposure performance."""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from data_access import load_manifest, create_connection, reporting_fingerprint
from labels import format_dimension_label
from metrics import safe_divide, format_number, format_percentage
from styling import render_page_header, render_kpi_group, style_chart, render_chart, render_chart_row_gap


@st.cache_data(show_spinner=False)
def load_reach_views(advertiser, fingerprint):
    connection = create_connection(load_manifest())
    try:
        reach = connection.execute('SELECT * FROM report_reach WHERE advertiser = ?',
                                   [advertiser]).fetchdf()
        frequency = connection.execute(
            'SELECT * FROM report_frequency ORDER BY advertiser, frequency').fetchdf()
        where = '' if advertiser == 'All' else 'WHERE advertiser = ?'
        params = [] if advertiser == 'All' else [advertiser]
        exposure = connection.execute(f"""
            SELECT advertiser, LEAST(exposure_number, 11) AS bucket,
                SUM(impression_count) AS impressions, SUM(click_count) AS clicks,
                SUM(clicked_impressions) AS clicked, SUM(converted_impressions) AS converted,
                SUM(paying_price_sum) AS paying, SUM(cost_eligible_clicks) AS eligible_clicks
            FROM report_exposure {where} GROUP BY 1, 2 ORDER BY 1, 2
        """, params).fetchdf()
        options = connection.execute('SELECT DISTINCT advertiser FROM report_reach '
                                     'ORDER BY advertiser').fetchdf()
    finally:
        connection.close()
    return reach, frequency, exposure, options


render_page_header('Reach & Frequency', 'Audience Reach · Exposure Distribution · Engagement')
fingerprint = reporting_fingerprint()
_, _, _, options = load_reach_views('All', fingerprint)
st.sidebar.header('Dashboard Filters')
advertiser = st.sidebar.selectbox('Advertiser', options['advertiser'].tolist(),
    format_func=lambda v: 'All advertisers' if v == 'All' else format_dimension_label('advertiser', v),
    index=options['advertiser'].tolist().index('All'), key='reach_page_advertiser')
st.sidebar.caption('Full observation period: June 6–12, 2013. Only advertiser filtering is supported.')
reach, frequency, exposure, _ = load_reach_views(advertiser, fingerprint)
all_frequency = frequency.copy()
frequency = frequency.loc[frequency['advertiser'].eq(advertiser)].copy()
if reach.empty or frequency.empty:
    st.info('No identified audience observations for this advertiser.')
    st.stop()
r = reach.iloc[0]
render_kpi_group([
    {'label': 'Distinct User IDs', 'value': format_number(r['distinct_user_ids'])},
    {'label': 'User ID Coverage', 'value': format_percentage(
        safe_divide(r['identified_impressions'], r['total_impressions']))},
    {'label': 'Avg. Frequency', 'value': format_number(
        safe_divide(r['identified_impressions'], r['distinct_user_ids']), decimals=2)},
    {'label': 'Max. Frequency', 'value': format_number(frequency['frequency'].max())}
], 'reach', columns=4)
render_chart_row_gap()
teal, lavender, blue = '#65B5A6', '#A78BFA', '#629BF8'
height = 420
order = [str(i) for i in range(1, 11)] + ['11+']

def bucket_label(v):
    return '11+' if v == 11 else str(int(v))


bands = ['1', '2', '3', '4–5', '6–10', '11–20', '21–50', '51+']
measures = ['user_count', 'impression_count', 'click_count', 'paying_price_sum',
            'cost_eligible_clicks', 'cost_eligible_converted_impressions']
divisor = load_manifest()['monetary_conventions']['source_price_to_usd_divisor']


def band_summary(frame, keys):
    frame = frame.copy()
    frame['band'] = pd.cut(frame['frequency'], [0, 1, 2, 3, 5, 10, 20, 50, np.inf], labels=bands)
    return frame.groupby(keys, observed=True)[measures].sum(min_count=1).reset_index()


freq = band_summary(frequency, ['band'])
exposure['label'] = exposure['bucket'].map(bucket_label)
exposure['ctr'] = exposure['clicks'] / exposure['impressions'].replace(0, np.nan)
exposure['cvr'] = exposure['converted'] / exposure['clicked'].replace(0, np.nan)
exposure['cost'] = exposure['paying'] / divisor
x_options = dict(type='category', categoryorder='array', categoryarray=order)
concentration_bands = bands[:5] + ['11+']
concentration = freq.copy()
concentration['band'] = concentration['band'].astype(str).replace(
    {'11–20': '11+', '21–50': '11+', '51+': '11+'})
concentration = concentration.groupby('band')[measures].sum(min_count=1)
concentration = concentration.reindex(concentration_bands).reset_index()
figure = go.Figure()
for col, name, color in [
    ('user_count', 'Reach', '#818CF8'), ('impression_count', 'Impressions', teal),
    ('paying_price_sum', 'Media Cost', '#F7B13C'),
    ('cost_eligible_converted_impressions', 'Eligible Conversions', lavender)
]:
    values = concentration[col]
    share = values / values.sum() if values.sum() > 0 else values * np.nan
    figure.add_bar(x=concentration['band'], y=share, name=name, marker_color=color,
                   text=[f'{v:.1%}' if v >= .01 else '' for v in share], textposition='outside',
                   hovertemplate='%{x}<br>%{y:.4%}<extra>%{fullData.name}</extra>')
style_chart(figure, title='Audience Exposure Concentration', height=height,
            x_title='Total Exposure Frequency', y_title='Identified Population Share', y_tickformat='.0%',
            x_options=dict(type='category', categoryorder='array', categoryarray=concentration_bands),
            y_options=dict(range=[0, 1.12]), show_legend=True, layout_options=dict(barmode='group'))
figure.update_layout(legend=dict(x=0, y=1.02, xanchor='left', yanchor='bottom',
                                 orientation='h'), margin=dict(l=20, r=20, t=90, b=45),
                     xaxis=dict(domain=[0, 1]), title=dict(y=.98, yanchor='top'))
render_chart(figure, key='reach_distribution')
left, right = st.columns(2, gap='small')
def middle_title(title, key):
    heading = go.Figure()
    style_chart(heading, title=title, height=32)
    heading.update_layout(margin=dict(l=20, r=20, t=0, b=0),
                          title=dict(y=.98, yanchor='top'))
    heading.update_xaxes(visible=False)
    heading.update_yaxes(visible=False)
    st.plotly_chart(heading, width='stretch', key=key,
                    config=dict(displayModeBar=False, staticPlot=True))

with left:
    middle_title('Audience Reach and Cumulative Frequency Distribution', 'reach_cumulative_title')
    distribution = freq.sort_values('band').copy()
    distribution['label'] = distribution['band'].astype(str)
    figure = go.Figure(go.Bar(x=distribution['label'], y=distribution['user_count'],
                             name='Reached User IDs', marker_color='#A5B4FC'))
    for col, name, color, dash in [('paying_price_sum', 'Cumulative Media Cost', '#0D9488', 'solid'),
                                   ('impression_count', 'Cumulative Impressions', '#D97706', 'dot')]:
        values = distribution[col].fillna(0)
        cumulative = values.cumsum() / values.sum() if values.sum() > 0 else values * np.nan
        figure.add_scatter(x=distribution['label'], y=cumulative,
                           name=name, yaxis='y2', mode='lines+markers', line=dict(color=color, dash=dash))
    style_chart(figure, title='', height=height + 55,
                x_title='Total Exposure Frequency', y_title='User IDs (Log Scale)', show_legend=True,
                x_options=dict(type='category', categoryorder='array', categoryarray=bands),
                y_options=dict(type='log'),
                secondary_y_options=dict(title_text='Cumulative Share', overlaying='y', side='right',
                                         tickformat='.0%', range=[0, 1], dtick=.25, showgrid=False))
    figure.update_layout(legend=dict(x=0, y=1.02, xanchor='left', yanchor='bottom',
                                     orientation='h'), margin=dict(l=20, r=20, t=45, b=45),
                         xaxis=dict(domain=[0, 1]))
    render_chart(figure, key='reach_cumulative')
with right:
    middle_title('Advertiser Frequency Efficiency Matrix', 'reach_matrix_title')
    metric = st.selectbox('Efficiency metric', ['CTR', 'CPC', 'CPA'], index=1, key='reach_efficiency_metric')
    detail = all_frequency.loc[all_frequency['advertiser'].ne('All')].copy()
    if advertiser != 'All':
        detail = detail.loc[detail['advertiser'].eq(advertiser)]
    grouped = band_summary(detail, ['advertiser', 'band'])
    def metric_values(frame):
        if metric == 'CTR':
            return frame['click_count'] / frame['impression_count'].replace(0, np.nan)
        denominator = 'cost_eligible_clicks' if metric == 'CPC' else 'cost_eligible_converted_impressions'
        return frame['paying_price_sum'] / divisor / frame[denominator].replace(0, np.nan)

    grouped['actual'] = metric_values(grouped)
    grouped['name'] = grouped['advertiser'].map(
        lambda v: format_dimension_label('advertiser', v).rsplit(' (', 1)[0])
    matrix = grouped.pivot(index='name', columns='band', values='actual').reindex(columns=bands)
    users = grouped.pivot(index='name', columns='band', values='user_count').reindex_like(matrix)
    fmt = {'CTR': '.3%', 'CPC': '$.4f', 'CPA': '$.3f'}[metric]
    labels = matrix.apply(lambda col: col.map(lambda v: format(v, fmt.lstrip('$'))
        if pd.notna(v) else ''))
    if metric != 'CTR':
        labels = labels.apply(lambda col: col.map(lambda v: '$' + v if v else ''))
    colors = ['#77B69A', '#C5E3D4', '#F8FAFC', '#F2CDCD', '#CF8888']
    if metric == 'CTR':
        colors = colors[::-1]
    finite = matrix.to_numpy(dtype=float)
    finite = finite[np.isfinite(finite)]
    scale = {}
    if finite.size and finite.min() != finite.max():
        scale = dict(zmin=float(finite.min()), zmax=float(finite.max()))
    figure = go.Figure(go.Heatmap(x=bands, y=matrix.index, z=matrix.values,
        colorscale=list(zip([0, .25, .5, .75, 1], colors)), **scale,
        text=labels.values, texttemplate='%{text}', customdata=users.values, hoverongaps=False,
        xgap=2, ygap=2, colorbar=dict(tickformat=fmt, title=metric, thickness=12),
        hovertemplate='%{y} · %{x}<br>' + metric + ': %{z:' + fmt + '}'
        + '<br>User IDs: %{customdata:,.0f}<extra></extra>'))
    for row, name in enumerate(matrix.index):
        for col, band in enumerate(bands):
            if pd.isna(matrix.iloc[row, col]):
                figure.add_annotation(x=band, y=name, text='—',
                                      showarrow=False, font=dict(color='#64748B', size=11))
    style_chart(figure, title='', height=height - 20,
                x_title='Total Exposure Frequency', y_options=dict(autorange='reversed', showgrid=False))
    figure.update_layout(margin=dict(l=20, r=20, t=15, b=45))
    figure.update_traces(textfont=dict(size=12))
    render_chart(figure, key='reach_efficiency')
left, right = st.columns(2, gap='small')
comparison = all_frequency.loc[all_frequency['advertiser'].ne('All')].copy()
if advertiser != 'All':
    comparison = comparison.loc[comparison['advertiser'].eq(advertiser)].copy()
comparison['cohort'] = np.where(comparison['frequency'].eq(1), 'Single Exposure', 'Repeat Exposure')
comparison = comparison.groupby(['advertiser', 'cohort'])[measures].sum(min_count=1).reset_index()
comparison['ctr'] = comparison['click_count'] / comparison['impression_count'].replace(0, np.nan)
comparison['cpc'] = (comparison['paying_price_sum'] / divisor
                     / comparison['cost_eligible_clicks'].replace(0, np.nan))
comparison['name'] = comparison['advertiser'].map(
    lambda v: format_dimension_label('advertiser', v).rsplit(' (', 1)[0])


def comparison_chart(metric, title, fmt, axis_title):
    figure = go.Figure()
    names = sorted(comparison['name'].unique())
    for cohort, color in [('Single Exposure', '#8285F4'), ('Repeat Exposure', '#3DA99F')]:
        group = comparison.loc[comparison['cohort'].eq(cohort)].set_index('name').reindex(names)
        values = group[metric]
        figure.add_bar(x=values, y=names, orientation='h', name=cohort, marker_color=color,
                       text=[format(v, fmt) if pd.notna(v) else '' for v in values],
                       textposition='outside', cliponaxis=False,
                       customdata=group[['user_count', 'impression_count']].values,
                       hovertemplate='%{y}<br>' + metric.upper() + ': %{x:' + fmt + '}<br>'
                       + 'User IDs: %{customdata[0]:,.0f}<br>Impressions: %{customdata[1]:,.0f}'
                       + '<extra>%{fullData.name}</extra>')
    style_chart(figure, title=title, height=height, x_title=axis_title,
                x_tickformat=fmt, show_legend=True, layout_options=dict(barmode='group'),
                y_options=dict(categoryorder='array', categoryarray=names, autorange='reversed',
                               showgrid=False, automargin=True))
    maximum = comparison[metric].max()
    if pd.notna(maximum) and maximum > 0:
        figure.update_xaxes(range=[0, maximum * 1.30])
    figure.update_layout(legend=dict(x=0, y=1.02, xanchor='left', yanchor='bottom',
                                     orientation='h'), margin=dict(t=90, b=45),
                         title=dict(y=.98, yanchor='top'))
    return figure


with left:
    render_chart(comparison_chart('ctr', 'Single vs. Repeat Exposure — CTR', '.4%', 'CTR'),
                 key='reach_ctr')
with right:
    render_chart(comparison_chart('cpc', 'Single vs. Repeat Exposure — CPC', '.4f', 'CPC (USD)'),
                 key='reach_cpc')
st.caption('User IDs are not necessarily individuals. All-advertiser reach is deduplicated. '
           'Single and repeat cohorts use total frequency within each advertiser. '
           'CPC uses cost-eligible clicks. Undefined rates are omitted. '
           'Associations are not causal.')
