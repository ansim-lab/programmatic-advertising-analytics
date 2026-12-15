"""Media Cost Efficiency: observed media acquisition and outcome costs."""
import pandas as pd
import re
from plotly.subplots import make_subplots
import streamlit as st
import plotly.graph_objects as go
from data_access import load_manifest, create_connection, reporting_fingerprint
from filters import build_filter_clause
from sidebar import load_filter_options, render_sidebar_filters
from labels import format_dimension_label
from metrics import calculate_impression_kpis, format_currency, format_number, format_percentage
from styling import render_page_header, render_kpi_group, style_chart, render_chart
MEASURES = ('impression_count', 'click_count', 'converted_impressions', 'clicked_impressions',
            'impressions_with_user_id', 'paying_price_sum', 'cost_eligible_impressions',
            'cost_eligible_clicks', 'cost_eligible_converted_impressions')
@st.cache_data(show_spinner=False)
def load_cost_views(filters, fingerprint):
    manifest = load_manifest()
    where, params = build_filter_clause(filters, 'impression')
    expressions = """SUM(impression_count) AS impression_count,
            SUM(click_count) AS click_count,
            SUM(clicked_impressions) AS clicked_impressions,
            SUM(converted_impressions) AS converted_impressions,
            SUM(bid_price::BIGINT * impression_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * impression_count) AS floor_price_sum,
            SUM(paying_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS paying_price_sum,
            SUM(bid_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS cost_eligible_bid_price_sum,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_impressions,
            COALESCE(SUM(click_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicks,
            COALESCE(SUM(clicked_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicked_impressions,
            COALESCE(SUM(converted_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_converted_impressions,
            SUM(impressions_with_user_id) AS impressions_with_user_id,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NULL), 0) AS missing_paying_price_count,
            SUM(reconstructed_impressions) AS reconstructed_impressions"""
    views = {}
    connection = create_connection(manifest)
    try:
        for name, dims in {'total': '', 'daily': 'date', 'exchange': 'advertiser, exchange',
                           'daypart': 'hour', 'advertiser': 'advertiser',
                           'daily_advertiser': 'date, advertiser'}.items():
            prefix = dims + ', ' if dims else ''
            suffix = f'GROUP BY {dims} ORDER BY {dims}' if dims else ''
            views[name] = connection.execute(
                f'SELECT {prefix}{expressions} '
                f'FROM agg_impression_hourly AS f {where} {suffix}',
                params
            ).fetchdf()
    finally:
        connection.close()
    monetary = manifest['monetary_conventions']
    for name, frame in views.items():
        records = [
            {
                m: (None if m == 'paying_price_sum' else 0)
                if pd.isna(row[m]) else row[m]
                for m in MEASURES
            }
            for _, row in frame.iterrows()
        ]
        kpis = pd.DataFrame([calculate_impression_kpis(r, monetary) for r in records], index=frame.index)
        views[name] = pd.concat([frame, kpis], axis=1)
    return views
render_page_header('Media Cost Efficiency', 'Media Investment · Cost Efficiency · Performance Optimization')
fingerprint = reporting_fingerprint()
filters = render_sidebar_filters(load_filter_options(fingerprint), allow_impression_filters=True,
    key_prefix='media_cost')
with st.spinner('Loading media cost performance...'):
    views = load_cost_views(filters, fingerprint)
total = views['total'].iloc[0]
if pd.isna(total['impression_count']) or total['impression_count'] == 0:
    st.info('No impressions match the selected filters.')
    st.stop()
blue, light_blue, teal = '#2563EB', '#BFDBFE', '#0D9488'
palette = ['#8285F4', '#3DA99F', '#F7B13C', '#A27CF8', '#629BF8']
height = 420
render_kpi_group([
    {'label': label, 'value': format_currency(total[key], decimals=decimals)}
    for label, key, decimals in [
        ('Media Cost', 'media_cost', 0), ('CPM', 'cpm', 4),
        ('CPC', 'cpc', 4), ('CPA', 'cpa', 3)
    ]
], 'media', columns=4)

def short_label(value):
    label = format_dimension_label('advertiser', value)
    label = re.sub(r' *[(][0-9]+[)]$', '', label)
    return label.replace('Chinese vertical e-commerce', 'Chinese vertical').replace(
        'International e-commerce', 'International')

advertiser = views['advertiser'].copy()
advertiser['label'] = advertiser['advertiser'].map(short_label)
colors = {v: palette[i % len(palette)] for i, v in enumerate(advertiser['advertiser'])}
left, right = st.columns(2, gap='small')
with left:
    daily = views['daily_advertiser'].copy()
    figure = go.Figure()
    for adv, group in daily.groupby('advertiser'):
        figure.add_bar(x=group['date'], y=group['media_cost'], name=short_label(adv),
                       marker_color=colors[adv], text=group['media_cost'],
                       texttemplate='$%{text:,.2f}', textposition='inside',
                       insidetextfont=dict(color='#F1F5F9'),
                       hovertemplate='%{x}<br>$%{y:,.2f}<extra></extra>')
    totals = daily.groupby('date')['media_cost'].sum(min_count=1)
    label_offset = totals.max() * .025 if totals.notna().any() else 0
    figure.add_scatter(x=totals.index, y=totals.values + label_offset, mode='text',
                       text=[f'<b>${v:,.2f}</b>' if pd.notna(v) else '' for v in totals.values],
                       textfont=dict(color='#64748B', size=16),
                       textposition='top center', showlegend=False, hoverinfo='skip',
                       cliponaxis=False)
    style_chart(figure, title='Media Cost Trends by Advertiser', y_title='Media Cost (USD)',
                height=height, show_legend=True, y_tickformat='$,.2f',
                x_options=dict(type='date', dtick=86400000, tickformat='%b %d'),
                layout_options=dict(barmode='stack'))
    figure.update_layout(legend=dict(y=-0.18, x=0, xanchor='left', yanchor='top'),
                         margin=dict(b=95), uniformtext_minsize=9, uniformtext_mode='hide')
    if not totals.empty and totals.max() > 0:
        figure.update_yaxes(range=[0, totals.max()*1.20])
    render_chart(figure, key='media_daily')
with right:
    share = advertiser.dropna(subset=['media_cost'])
    figure = go.Figure(go.Pie(labels=share['label'], values=share['media_cost'], hole=.55,
        sort=False, marker=dict(colors=[colors[v] for v in share['advertiser']]),
        text=share['label'].map(lambda v: 'Chinese<br>vertical' if v == 'Chinese vertical' else v),
        texttemplate='%{text}<br>%{percent}', textposition='inside',
        insidetextorientation='horizontal',
        textfont=dict(size=14, color='#F1F5F9'),
        hovertemplate='%{label}<br>$%{value:,.2f}<br>%{percent}<extra></extra>'))
    style_chart(figure, title='Media Cost Share by Advertiser', height=height, show_legend=False)
    figure.update_layout(showlegend=False, margin=dict(b=45),
                         uniformtext_minsize=14, uniformtext_mode='show')
    render_chart(figure, key='media_share')
left, right = st.columns(2, gap='small')
with left:
    exchange = views['exchange'].copy()
    exchange['advertiser'] = exchange['advertiser'].map(lambda v: format_dimension_label('advertiser',v))
    exchange['exchange'] = exchange['exchange'].map(lambda v: format_dimension_label('exchange',
        v).split(' (')[0])
    matrix = exchange.pivot(index='advertiser',columns='exchange',values='cpm')
    volume = exchange.pivot(index='advertiser',columns='exchange',
        values='cost_eligible_impressions').reindex_like(matrix)
    figure = go.Figure(go.Heatmap(x=matrix.columns,y=matrix.index,z=matrix.values,customdata=volume.values,
        colorscale=[[0,'#EFF6FF'],[1,blue]],colorbar=dict(tickformat='$.3f'),texttemplate='$%{z:.4f}',
        hovertemplate=(
            '%{y} · %{x}<br>CPM: $%{z:.4f}<br>Cost-eligible impressions: %{cus'
            'tomdata:,.0f}<extra></extra>'
        )))
    style_chart(figure,title='CPM by Advertiser & Exchange',height=height,y_options=dict(autorange='reversed',
        showgrid=False))
    render_chart(figure,key='media_exchange')
with right:
    daypart = views['daypart'].set_index('hour').reindex(range(24)).reset_index()
    figure = go.Figure([
        go.Bar(x=daypart['hour'], y=daypart['impression_count'], name='Impressions',
               marker_color=light_blue, hovertemplate='Hour %{x}:00<br>%{y:,.0f}<extra></extra>'),
        go.Scatter(x=daypart['hour'], y=daypart['cpm'], name='CPM', mode='lines+markers',
                   yaxis='y2', line=dict(color=blue, width=2.5), marker=dict(size=5),
                   hovertemplate='Hour %{x}:00<br>CPM: $%{y:.4f}<extra></extra>')
    ])
    style_chart(figure, title='Impressions & CPM by Hour of Day', x_title='Hour of Day',
                y_title='Impressions', height=height, show_legend=True, y_tickformat='~s',
                x_options=dict(dtick=2), y_options=dict(rangemode='tozero'),
                secondary_y_options=dict(title_text='CPM (USD)', overlaying='y', side='right',
                    tickformat='$.4f', showgrid=False, rangemode='tozero', tickfont=dict(color=blue)))
    render_chart(figure, key='media_daypart')
left, right = st.columns(2, gap='small')
with left:
    points = advertiser.dropna(subset=['cpm', 'ctr']).copy()
    figure = go.Figure(go.Scatter(x=points['cpm'], y=points['ctr'], mode='markers+text',
        text=points['label'], textposition=['top center' if i % 2 == 0 else 'bottom center'
                                           for i in range(len(points))], textfont=dict(size=13),
        cliponaxis=False,
        marker=dict(color=blue, size=points['impression_count'], sizemode='area',
                    sizeref=max(2 * points['impression_count'].max() / 35**2, 1)
                    if not points.empty else 1, sizemin=5, opacity=.7),
        customdata=points[['label', 'impression_count']].values,
        hovertemplate=('%{customdata[0]}<br>CPM: $%{x:.4f}<br>CTR: %{y:.2%}<br>'
                       'Impressions: %{customdata[1]:,.0f}<extra></extra>')))
    if not points.empty and pd.notna(total['cpm']) and pd.notna(total['ctr']):
        xmin, xmax = min(points['cpm'].min(), total['cpm']), max(points['cpm'].max(), total['cpm'])
        ymin, ymax = min(points['ctr'].min(), total['ctr']), max(points['ctr'].max(), total['ctr'])
        dx, dy = max((xmax-xmin)*.28, .001), max((ymax-ymin)*.28, .0001)
        xmin, xmax, ymin, ymax = max(0, xmin-dx), xmax+dx, max(0, ymin-dy), ymax+dy
        figure.add_shape(type='rect', x0=xmin, x1=total['cpm'], y0=total['ctr'], y1=ymax,
                         fillcolor='#D1FAE5', line_width=0, layer='below')
        figure.add_shape(type='rect', x0=total['cpm'], x1=xmax, y0=ymin, y1=total['ctr'],
                         fillcolor='#FEE2E2', line_width=0, layer='below')
        figure.add_vline(x=total['cpm'], line_dash='dot', line_color='#64748B')
        figure.add_hline(y=total['ctr'], line_dash='dot', line_color='#64748B')
        figure.update_xaxes(range=[xmin, xmax])
        figure.update_yaxes(range=[ymin, ymax])
    style_chart(figure, title='CPM vs. CTR by Advertiser', x_title='CPM (USD)', y_title='CTR',
                height=height, x_tickformat='$.3f', y_tickformat='.2%')
    figure.add_annotation(
        x=-0.10, y=1.04, xref='paper', yref='paper', xanchor='left', yanchor='bottom',
        text='Bubble size represents total impressions.', showarrow=False,
        font=dict(size=14, color='#64748B')
    )
    figure.update_layout(margin=dict(t=85))
    render_chart(figure, key='media_cpm_ctr')
with right:
    comparison = advertiser.sort_values('label').reset_index(drop=True)
    rows = list(range(len(comparison)))
    figure = make_subplots(rows=1, cols=3, column_widths=[.41, .18, .41], horizontal_spacing=.005)
    for metric, color, offset in [('cpm', '#93B5F5', -.20), ('cpc', blue, .20),
                                  ('cpa', '#7C3AED', 0)]:
        col = 3 if metric == 'cpa' else 1
        figure.add_trace(go.Bar(x=comparison[metric], y=[v+offset for v in rows],
            orientation='h', width=.38 if col == 1 else .72, name=metric.upper(), marker_color=color,
            text=comparison[metric],
            texttemplate='$%{text:.2f}' if col == 3 else '$%{text:.3f}',
            textposition='outside',
            cliponaxis=False, customdata=comparison['label'],
            hovertemplate='%{customdata}<br>'+metric.upper()+': $%{x:.4f}<extra></extra>'), row=1, col=col)
    figure.add_trace(go.Scatter(x=[.5]*len(rows), y=rows,
        text=[f'<b>{label}</b>' for label in comparison['label']],
        mode='text', textfont=dict(size=14), showlegend=False, hoverinfo='skip'), row=1, col=2)
    style_chart(figure, title='<b>Cost Efficiency by Advertiser</b>', height=height, show_legend=True,
                layout_options=dict(barmode='overlay'), y_options=dict(showgrid=False, showticklabels=False))
    for col, metrics in [(1, ['cpm', 'cpc']), (3, ['cpa'])]:
        maximum = comparison[metrics].max().max()
        limit = float(maximum)*1.5 if pd.notna(maximum) and maximum > 0 else 1
        figure.update_xaxes(range=[limit, 0] if col == 1 else [0, limit],
                            tickformat='$.3f' if col == 1 else '$.2f',
                            title_text='CPM / CPC (USD)' if col == 1 else 'CPA (USD)', row=1, col=col)
    for row_index in comparison.index[comparison['cpa'].isna()]:
        figure.add_annotation(x=0, y=row_index, text='N/A', showarrow=False,
                              xanchor='left', xshift=4, row=1, col=3)
    figure.update_xaxes(visible=False, range=[0, 1], row=1, col=2)
    figure.update_yaxes(range=[len(rows)-.5, -.5], showticklabels=False, showgrid=False)
    render_chart(figure, key='media_advertiser_cost')
st.caption(
    'Cost metrics use matched cost-eligible populations. Undefined costs are omitted. '
    'CTR and impression volumes use all selected impressions. All monetary values are USD. '
    'Quadrant benchmarks use the overall selected CPM and CTR; associations are not causal. '
    'Butterfly chart sides use independent dollar scales.'
)
