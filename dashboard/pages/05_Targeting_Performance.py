"""Targeting Performance: observed geographic and technology segments."""
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from data_access import load_manifest, create_connection, reporting_fingerprint
from filters import build_filter_clause
from sidebar import load_filter_options, render_sidebar_filters
from labels import format_dimension_label
from metrics import calculate_impression_kpis, format_number, format_percentage
from styling import render_page_header, render_kpi_group, style_chart, render_chart
from styling import render_chart_row_gap

MEASURES = ('impression_count', 'click_count', 'converted_impressions', 'clicked_impressions',
            'impressions_with_user_id', 'paying_price_sum', 'cost_eligible_impressions',
            'cost_eligible_clicks', 'cost_eligible_converted_impressions')


@st.cache_data(show_spinner=False)
def load_targeting_views(filters, fingerprint):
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
    dimensions = {
        'total': '', 'region': 'region', 'city': 'region, city',
        'device': 'device_type', 'browser': 'browser_family',
        'technology': 'device_type, browser_family', 'client': 'client_type, device_type'
    }
    views = {}
    connection = create_connection(manifest)
    try:
        for name, dims in dimensions.items():
            prefix = dims + ', ' if dims else ''
            suffix = f'GROUP BY {dims} ORDER BY {dims}' if dims else ''
            views[name] = connection.execute(
                f'SELECT {prefix}{expressions} '
                f'FROM agg_impression_hourly AS f {where} {suffix}', params
            ).fetchdf()
    finally:
        connection.close()
    for name, frame in views.items():
        records = [
            {m: (None if m == 'paying_price_sum' else 0) if pd.isna(row[m]) else row[m]
             for m in MEASURES}
            for _, row in frame.iterrows()
        ]
        kpis = pd.DataFrame([
            calculate_impression_kpis(r, manifest['monetary_conventions']) for r in records
        ], index=frame.index)
        views[name] = pd.concat([frame, kpis], axis=1)
    return views


render_page_header('Targeting Performance', 'Geographic Performance · Technology Segments · Engagement')
fingerprint = reporting_fingerprint()
filters = render_sidebar_filters(load_filter_options(fingerprint), allow_impression_filters=True,
                                 key_prefix='targeting')
with st.spinner('Loading targeting performance...'):
    views = load_targeting_views(filters, fingerprint)
total = views['total'].iloc[0]
if pd.isna(total['impression_count']) or total['impression_count'] == 0:
    st.info('No impressions match the selected filters.')
    st.stop()
render_kpi_group([
    {'label': 'Impressions', 'value': format_number(total['impression_count'])},
    {'label': 'Clicks', 'value': format_number(total['click_count'])},
    {'label': 'CTR', 'value': format_percentage(total['ctr'])},
    {'label': 'CVR', 'value': format_percentage(total['cvr'])}
], 'engagement', columns=4)

teal, muted, lavender, blue = '#0D9488', '#65B5A6', '#A78BFA', '#629BF8'
palette = [muted, lavender, blue, '#F7B13C', '#C97989', '#64748B']
height = 420


def labels(frame, dimension):
    return frame[dimension].map(lambda v: format_dimension_label(dimension, v))


render_chart_row_gap()
left, right = st.columns(2, gap='small')
with left:
    frame = views['region'].nlargest(10, 'impression_count').sort_values('impression_count')
    figure = go.Figure(go.Bar(
        x=frame['impression_count'], y=labels(frame, 'region'), orientation='h',
        marker_color=muted, text=frame['impression_count'], texttemplate='%{text:,.0f}',
        textposition='outside', cliponaxis=False,
        hovertemplate='%{y}<br>Impressions: %{x:,.0f}<extra></extra>'
    ))
    style_chart(figure, title='Top 10 Regions by Impressions', height=height,
                x_title='Impressions', x_tickformat='~s')
    figure.update_xaxes(range=[0, frame['impression_count'].max() * 1.25])
    figure.update_layout(title=dict(y=.96, yanchor='top'), margin=dict(t=75))
    render_chart(figure, key='target_region')
with right:
    frame = views['city'].nlargest(10, 'impression_count').dropna(subset=['ctr', 'cpm']).copy()
    frame['label'] = labels(frame, 'city') + ' · ' + labels(frame, 'region')
    above = ('tianjin', 'suzhou', 'shanghai', 'shenzhen', 'beijing', 'unknown')
    positions = ['top center' if str(name).lower().startswith(above) else 'bottom center'
                 for name in labels(frame, 'city')]
    figure = go.Figure(go.Scatter(
        x=frame['impression_count'], y=frame['ctr'], mode='markers+text',
        text=labels(frame, 'city'), textposition=positions, cliponaxis=False,
        marker=dict(color=lavender, opacity=.8, size=frame['cpm'], sizemode='area',
                    sizeref=max(2 * frame['cpm'].max() / 32**2, 1e-9) if not frame.empty else 1,
                    sizemin=5),
        customdata=frame[['label', 'cpm', 'click_count']].values,
        hovertemplate=('%{customdata[0]}<br>Impressions: %{x:,.0f}<br>CTR: %{y:.3%}<br>'
                       'CPM: $%{customdata[1]:.4f}<br>Clicks: %{customdata[2]:,.0f}<extra></extra>')
    ))
    if pd.notna(total['ctr']):
        figure.add_hline(y=total['ctr'], line_dash='dot', line_color='#64748B',
                         annotation_text='Overall CTR', annotation_font_color='#64748B',
                         annotation_position='top left', annotation_yshift=7)
    style_chart(figure, title='CTR vs. Impressions — Top 10 Cities', height=height,
                x_title='Impressions', y_title='CTR', x_tickformat='~s', y_tickformat='.2%')
    figure.add_annotation(x=0, y=1, xref='paper', yref='paper', xanchor='left',
                          yanchor='bottom', xshift=-42, yshift=5,
                          text='Bubble size represents CPM.', showarrow=False,
                          font=dict(size=14, color='#64748B'))
    figure.update_layout(title=dict(y=.96, yanchor='top'), margin=dict(t=75))
    if not frame.empty:
        low, high = frame['impression_count'].min(), frame['impression_count'].max()
        span = max(high - low, high * .15, 1)
        figure.update_xaxes(range=[max(0, low - span * .32), high + span * .12])
        ctr_low, ctr_high = frame['ctr'].min(), frame['ctr'].max()
        if pd.notna(total['ctr']):
            ctr_low, ctr_high = min(ctr_low, total['ctr']), max(ctr_high, total['ctr'])
        ctr_span = max(ctr_high - ctr_low, .0001)
        figure.update_yaxes(range=[max(0, ctr_low - ctr_span * .22), ctr_high + ctr_span * .22])
    render_chart(figure, key='target_city')

left, right = st.columns(2, gap='small')
with left:
    frame = views['device'].sort_values('impression_count', ascending=False)
    shares = frame['impression_count'] / frame['impression_count'].sum()
    positions = ['inside' if v >= .10 else 'none' for v in shares]
    names = labels(frame, 'device_type')
    legend_labels = [f'{name} — {share:.3%}' for name, share in zip(names, shares)]
    figure = go.Figure(go.Pie(
        labels=legend_labels, values=frame['impression_count'], hole=.55,
        text=names, customdata=names, texttemplate='%{text}<br>%{percent}',
        marker=dict(colors=palette), textinfo='label+percent', textposition=positions,
        sort=False, outsidetextfont=dict(size=12, color='#475569'),
        insidetextorientation='horizontal', textfont=dict(size=14, color='#F1F5F9'),
        hovertemplate='%{customdata}<br>%{value:,.0f} impressions<br>%{percent}<extra></extra>'
    ))
    style_chart(figure, title='Impression Share by Device', height=height, show_legend=True)
    figure.update_traces(domain=dict(x=[.35, .96], y=[.03, .97]))
    figure.update_layout(legend=dict(orientation='v', x=.02, y=.5,
                                     xanchor='left', yanchor='middle'))
    render_chart(figure, key='target_device')
with right:
    frame = views['browser'].dropna(subset=['cpm']).nlargest(10, 'impression_count')
    frame = frame.sort_values('cpm')
    names = labels(frame, 'browser_family')
    figure = go.Figure()
    for name, value in zip(names, frame['cpm']):
        figure.add_scatter(x=[0, value], y=[name, name], mode='lines',
                           line=dict(color='#DDD6FE', width=4), hoverinfo='skip', showlegend=False)
    figure.add_scatter(x=frame['cpm'], y=names, mode='markers+text',
                       marker=dict(color=lavender, size=12), text=frame['cpm'],
                       texttemplate='$%{text:.4f}', textposition='middle right', cliponaxis=False,
                       hovertemplate='%{y}<br>CPM: $%{x:.4f}<extra></extra>', showlegend=False)
    style_chart(figure, title='CPM by Browser — Top 10 by Impressions', height=height,
                x_title='CPM (USD)', x_tickformat='$.3f')
    if not frame.empty:
        figure.update_xaxes(range=[0, max(frame['cpm'].max() * 1.35, .001)])
    render_chart(figure, key='target_browser')

left, right = st.columns(2, gap='small')
with left:
    frame = views['technology'].copy()
    top_browsers = views['browser'].nlargest(10, 'impression_count')['browser_family']
    frame = frame[frame['browser_family'].isin(top_browsers)]
    matrix = frame.pivot(index='device_type', columns='browser_family', values='ctr')
    counts = frame.pivot(index='device_type', columns='browser_family', values='impression_count')
    device_order = views['device'].sort_values('impression_count', ascending=False)['device_type']
    matrix = matrix.reindex(index=device_order)
    counts = counts.reindex_like(matrix)
    figure = go.Figure(go.Heatmap(
        x=matrix.columns, y=matrix.index, z=matrix.values, customdata=counts.values,
        colorscale=[[0, '#F0FDFA'], [1, muted]], colorbar=dict(tickformat='.2%'),
        texttemplate='%{z:.2%}', hoverongaps=False,
        hovertemplate='%{y} · %{x}<br>CTR: %{z:.3%}<br>Impressions: %{customdata:,.0f}<extra></extra>'
    ))
    style_chart(figure, title='CTR by Device & Browser', height=height,
                x_title='Browser', y_title='Device', y_options=dict(showgrid=False, autorange='reversed'))
    render_chart(figure, key='target_technology')
with right:
    frame = views['client'].copy()
    frame['client_label'] = labels(frame, 'client_type')
    frame['device_label'] = labels(frame, 'device_type')
    figure = go.Figure()
    devices = views['device'].sort_values('impression_count', ascending=False)
    device_colors = {name: palette[i % len(palette)]
                     for i, name in enumerate(labels(devices, 'device_type'))}
    valid = frame.dropna(subset=['cvr']).copy()
    valid = valid[valid['clicked_impressions'] > 0]
    max_converted = valid['converted_impressions'].max() if not valid.empty else 0
    size_ref = max(2 * max_converted / 36**2, 1e-9)
    for name, color in device_colors.items():
        group = valid[valid['device_label'] == name]
        if group.empty:
            continue
        figure.add_scatter(
            x=group['clicked_impressions'], y=group['cvr'], name=name,
            mode='markers+text', marker=dict(color=color, opacity=.8,
                size=group['converted_impressions'], sizemode='area', sizeref=size_ref, sizemin=5),
            text=[f'{client}<br>{name}' if count > 0 else '' for client, count in
                  zip(group['client_label'], group['converted_impressions'])],
            textposition='top center', cliponaxis=False,
            customdata=group[['client_label', 'converted_impressions']].values,
            hovertemplate=('%{customdata[0]}<br>CVR: %{y:.3%}<br>Clicked impressions: %{x:,.0f}<br>'
                           'Converted impressions: %{customdata[1]:,.0f}<extra>%{fullData.name}</extra>')
        )
    style_chart(figure, title='CVR vs. Clicked Impressions by Client & Device', height=height,
                x_title='Clicked Impressions (log scale)', y_title='CVR', y_tickformat='.2%',
                show_legend=False, x_options=dict(type='log'))
    figure.add_annotation(x=0, y=1, xref='paper', yref='paper', xanchor='left',
                          yanchor='bottom', xshift=-42, yshift=5,
                          text='Bubble size represents converted impressions.', showarrow=False,
                          font=dict(size=14, color='#64748B'))
    figure.update_layout(showlegend=False, margin=dict(t=75, b=55))
    if not valid.empty:
        figure.update_yaxes(range=[0, max(valid['cvr'].max() * 1.30, .001)])
    render_chart(figure, key='target_client')
st.caption('Segments describe observed delivery, not targeting intent. CVR uses converted impressions '
           'divided by clicked impressions. Undefined rates are omitted; small segments may be volatile.')
