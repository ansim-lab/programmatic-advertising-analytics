"""Inventory and commercial performance: observed delivered inventory."""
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
from styling import render_page_header, render_kpi_group, style_chart, render_chart, PLOT_CONFIG
from styling import render_chart_row_gap
from styling import FONT_SIZES, FONT_FAMILY, COLORS
MEASURES = ('impression_count', 'click_count', 'converted_impressions', 'clicked_impressions',
            'impressions_with_user_id', 'paying_price_sum', 'cost_eligible_impressions',
            'cost_eligible_clicks', 'cost_eligible_converted_impressions')
@st.cache_data(show_spinner=False)
def load_inventory_views(filters, fingerprint):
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
        for name, dims in {'total': '', 'exchange': 'exchange', 'size': 'slot_size',
                           'visibility': 'slot_visibility', 'format': 'slot_format',
                           'shape': 'slot_shape', 'domain': 'domain',
                           'exchange_detail': 'exchange, advertiser, slot_size',
                           'placement': 'slot_visibility, slot_format, slot_shape'}.items():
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

render_page_header('Inventory & Commercial', 'Inventory Mix · Placement Performance · Media Efficiency')
fingerprint = reporting_fingerprint()
filters = render_sidebar_filters(load_filter_options(fingerprint), allow_impression_filters=True,
    key_prefix='inventory')
with st.spinner('Loading inventory performance...'):
    views = load_inventory_views(filters, fingerprint)
total = views['total'].iloc[0]
if pd.isna(total['impression_count']) or total['impression_count'] == 0:
    st.info('No impressions match the selected filters.')
    st.stop()
render_kpi_group([
    {'label': 'Impressions', 'value': format_number(total['impression_count'])},
    {'label': 'Media Cost', 'value': format_currency(total['media_cost'], decimals=0)},
    {'label': 'CTR', 'value': format_percentage(total['ctr'])},
    {'label': 'CPM', 'value': format_currency(total['cpm'], decimals=4)}
], 'media', columns=4)

violet, teal, lavender = '#8B5CF6', '#0D9488', '#A78BFA'
palette = ['#8285F4', '#3DA99F', '#F7B13C', '#A27CF8', '#629BF8', '#EC4899', '#64748B']
height = 420


def inventory_title(title):
    st.markdown(
        f'<div style="font-family: {FONT_FAMILY}; font-size: {FONT_SIZES["chart_title"]}px; '
        f'font-weight: 600; color: {COLORS["text"]}; line-height: 1.25; '
        f'margin: 0; padding: 0; text-align: left;">{title}</div>',
        unsafe_allow_html=True
    )


def inventory_frame(view, dimension, metric, limit=10):
    frame = views[view].dropna(subset=[metric]).copy()
    frame = frame.sort_values('impression_count', ascending=False).head(limit)
    frame['label'] = frame[dimension].map(lambda v: format_dimension_label(dimension, v))
    return frame


render_chart_row_gap()

left, right = st.columns(2, gap='small')
with left:
    inventory_title('Impression Share by Exchange')
    detail = views['exchange_detail'].copy()
    adv_col, size_col = st.columns(2)
    with adv_col:
        adv = st.selectbox(
            'Advertiser', [None] + detail['advertiser'].dropna().unique().tolist(),
            format_func=lambda v: 'All advertisers' if v is None else
            format_dimension_label('advertiser', v), key='inventory_exchange_advertiser'
        )
    if adv is not None:
        detail = detail[detail['advertiser'] == adv]
    with size_col:
        size = st.selectbox(
            'Slot size', [None] + detail['slot_size'].dropna().unique().tolist(),
            format_func=lambda v: 'All slot sizes' if v is None else
            format_dimension_label('slot_size', v), key='inventory_exchange_size'
        )
    if size is not None:
        detail = detail[detail['slot_size'] == size]
    frame = detail.groupby('exchange', dropna=False)['impression_count'].sum().reset_index()
    frame['label'] = frame['exchange'].map(lambda v: format_dimension_label('exchange', v))
    frame['label'] = frame['label'].str.replace(r' *\([0-9]+\)$', '', regex=True)
    figure = go.Figure(go.Pie(
        labels=frame['label'], values=frame['impression_count'], hole=.55,
        marker=dict(colors=palette), textinfo='label+percent', textposition='inside',
        insidetextorientation='horizontal', textfont=dict(size=14, color='#F1F5F9'),
        hovertemplate='%{label}<br>%{value:,.0f} impressions<extra></extra>'
    ))
    style_chart(figure, title='', height=height - 85)
    figure.update_layout(margin=dict(t=10))
    figure.update_layout(uniformtext_minsize=14, uniformtext_mode='hide', showlegend=True,
                         legend=dict(orientation='v', x=.02, xanchor='left', y=.5, yanchor='middle'))
    figure.update_traces(domain=dict(x=[.18, .90]))
    render_chart(figure, key='inventory_exchange_share')
with right:
    inventory_title('Top 10 Slot Sizes by Impressions')
    frame = inventory_frame('size', 'slot_size', 'impression_count')
    figure = go.Figure(go.Treemap(
        labels=[''] + frame['label'].tolist(),
        ids=['root'] + [f'slot_{i}' for i in range(len(frame))],
        parents=[''] + ['root'] * len(frame),
        values=[frame['impression_count'].sum()] + frame['impression_count'].tolist(),
        branchvalues='total', root=dict(color='#F5F3FF'),
        marker=dict(colors=['#F5F3FF'] + [
            '#A78BFA' if i < 2 else '#C4B5FD' if i < 4 else '#DDD6FE'
            for i in range(len(frame))
        ], line=dict(color='#FFFFFF', width=1)),
        pathbar=dict(visible=False),
        texttemplate=[''] + ['%{label}<br>%{value:,.0f}'] * len(frame),
        textfont=dict(color='#334155', size=14),
        hovertemplate='%{label}<br>%{value:,.0f} impressions<extra></extra>'
    ))
    style_chart(figure, title='', height=height - 35)
    figure.update_layout(margin=dict(t=10))
    figure.update_layout(paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF')
    st.plotly_chart(figure, width='stretch', theme=None, config=PLOT_CONFIG,
                    key='inventory_size_tree')

bubble_ctr = pd.concat([
    views[v].dropna(subset=['media_cost', 'ctr']).nlargest(5, 'media_cost')['ctr']
    for v in ('size', 'domain')
] + [pd.Series([total['ctr']])]).dropna()
ctr_max = bubble_ctr.max() if not bubble_ctr.empty else .001
shared_y = [0, max(ctr_max * 1.25, .0001)]


def cost_bubbles(view, dimension, title, key):
    inventory_title(title)
    st.markdown(
        '<div style="padding-left: 18px; color: #64748B; font-size: 14px;">'
        'Bubble size represents total impressions.</div>', unsafe_allow_html=True
    )
    frame = views[view].dropna(subset=['media_cost', 'ctr']).nlargest(5, 'media_cost').copy()
    frame['label'] = frame[dimension].map(lambda v: format_dimension_label(dimension, v))
    labels = [f'{name}<br>{count:,.0f}' for name, count in
              zip(frame['label'], frame['impression_count'])]
    positions = [
        'bottom center' if (view == 'size' and re.sub(r'\s+', '', name).replace('×', 'x') == '728x90')
        else 'top center' if i % 2 == 0 else 'bottom center'
        for i, name in enumerate(frame['label'])
    ]
    maximum = frame['impression_count'].max() if not frame.empty else 1
    figure = go.Figure(go.Scatter(
        x=frame['media_cost'], y=frame['ctr'], mode='markers+text', text=labels,
        textposition=positions,
        textfont=dict(size=12), cliponaxis=False,
        marker=dict(color='#A78BFA', size=frame['impression_count'], sizemode='area',
                    sizeref=max(2*maximum/35**2, 1), sizemin=5, opacity=.8),
        customdata=frame[['label', 'impression_count']].values,
        hovertemplate=('%{customdata[0]}<br>Media cost: $%{x:,.2f}<br>CTR: %{y:.2%}<br>'
                       'Impressions: %{customdata[1]:,.0f}<extra></extra>')
    ))
    if not frame.empty:
        # Mean cost of the displayed categories; overall CTR is impression-weighted.
        cost_ref, ctr_ref = frame['media_cost'].mean(), total['ctr']
        if pd.notna(ctr_ref):
            xmin, xmax = min(frame['media_cost'].min(), cost_ref), frame['media_cost'].max()
            dx = max((xmax-xmin)*.30, .01)
            xmin, xmax = max(0, xmin-dx), xmax+dx
            ymin, ymax = shared_y
            figure.add_shape(type='rect', x0=xmin, x1=cost_ref, y0=ctr_ref, y1=ymax,
                             fillcolor='#D1FAE5', line_width=0, layer='below')
            figure.add_shape(type='rect', x0=cost_ref, x1=xmax, y0=ymin, y1=ctr_ref,
                             fillcolor='#FEE2E2', line_width=0, layer='below')
            figure.add_vline(x=cost_ref, line_dash='dot', line_color='#64748B',
                             annotation_text='Mean cost', annotation_position='top right',
                             annotation_font_color='#64748B')
            figure.add_hline(y=ctr_ref, line_dash='dot', line_color='#64748B',
                             annotation_text='Overall CTR', annotation_position='bottom right',
                             annotation_font_color='#64748B')
            figure.update_xaxes(range=[xmin, xmax])
            figure.update_yaxes(range=[ymin, ymax])
    style_chart(figure, title='', height=height - 55, x_title='Media Cost (USD)', y_title='CTR',
                x_tickformat='$,.2f', y_tickformat='.2%')
    figure.update_yaxes(range=shared_y)
    figure.update_layout(margin=dict(t=15))
    render_chart(figure, key=key)

left, right = st.columns(2, gap='small')
with left:
    cost_bubbles('size', 'slot_size', 'Media Cost vs. CTR — Top 5 Slot Sizes', 'inventory_size_bubbles')
with right:
    cost_bubbles('domain', 'domain', 'Media Cost vs. CTR — Top 5 Domains', 'inventory_domain_bubbles')
left, right = st.columns(2, gap='small')
with left:
    inventory_title('CTR by Visibility and Format')
    placement = views['placement'].copy()
    shapes = placement['slot_shape'].dropna().unique().tolist()
    selected = st.selectbox(
        'Slot shape', [None] + shapes,
        format_func=lambda v: 'All shapes' if v is None else format_dimension_label('slot_shape', v),
        key='inventory_placement_shape'
    )
    if selected is not None:
        placement = placement[placement['slot_shape'] == selected]
    grouped = placement.groupby(['slot_visibility', 'slot_format'], dropna=False)[
        ['impression_count', 'click_count']
    ].sum().reset_index()
    # CTR is the raw click/impression ratio; Plotly formats it as a percentage once.
    grouped['ctr'] = grouped['click_count'].div(
        grouped['impression_count'].where(grouped['impression_count'] > 0)
    )
    for dim in ['slot_visibility', 'slot_format']:
        grouped[dim] = grouped[dim].map(lambda v: format_dimension_label(dim, v))
    matrix = grouped.pivot(index='slot_visibility', columns='slot_format', values='ctr')
    counts = grouped.pivot(index='slot_visibility', columns='slot_format', values='impression_count')
    clicks = grouped.pivot(index='slot_visibility', columns='slot_format', values='click_count')
    counts = counts.reindex_like(matrix)
    clicks = clicks.reindex_like(matrix)
    import numpy as np
    figure = go.Figure(go.Heatmap(
        x=matrix.columns, y=matrix.index, z=matrix.values,
        customdata=np.stack([counts.values, clicks.values], axis=-1),
        colorscale=['#F5F0FF', '#A78BFA'], colorbar=dict(tickformat='.2%'),
        texttemplate='%{z:.2%}',
        hovertemplate=('%{y} · %{x}<br>CTR: %{z:.2%}<br>'
                       'Impressions: %{customdata[0]:,.0f}<br>'
                       'Clicks: %{customdata[1]:,.0f}<extra></extra>')
    ))
    style_chart(figure, title='', height=height - 55,
                x_title='Slot Format', y_title='Slot Visibility')
    figure.update_layout(margin=dict(t=15))
    render_chart(figure, key='inventory_placement_heatmap')
with right:
    inventory_title('CTR vs. Impressions by Slot Shape')
    st.markdown(
        '<div style="padding-left: 18px; color: #64748B; font-size: 14px;">'
        'Bubble size represents CPM.</div>', unsafe_allow_html=True
    )
    frame = inventory_frame('shape', 'slot_shape', 'ctr')
    figure = go.Figure(go.Scatter(
        x=frame['impression_count'], y=frame['ctr'], mode='markers+text',
        text=[f'{label}<br>CPM: ${cost:,.4f}' if pd.notna(cost) else f'{label}<br>N/A'
              for label, cost in zip(frame['label'], frame['cpm'])],
        textposition='bottom center', cliponaxis=False,
        marker=dict(size=frame['cpm'].fillna(0).clip(lower=0), color=teal, opacity=.8,
                    sizemode='area', sizemin=5,
                    sizeref=max(2*frame['cpm'].max()/35**2, .000001)
                    if frame['cpm'].notna().any() else 1),
        customdata=frame['cpm'],
        hovertemplate=('%{text}<br>Impressions: %{x:,.0f}<br>CTR: %{y:.2%}<br>'
                       'CPM: $%{customdata:,.4f}<extra></extra>')
    ))
    if pd.notna(total['ctr']):
        figure.add_hline(y=total['ctr'], line_dash='dot', line_color='#64748B',
                         annotation_text=f"Overall CTR: {total['ctr']:.3%}",
                         annotation_position='top left', annotation_yshift=7,
                         annotation_font_color='#64748B')
    style_chart(figure, title='', height=height - 8,
                x_title='Impressions', y_title='CTR', x_tickformat='~s', y_tickformat='.2%')
    ctr_values = pd.concat([frame['ctr'], pd.Series([total['ctr']])]).dropna()
    if not ctr_values.empty:
        figure.update_yaxes(range=[0, max(ctr_values.max() * 1.42, .0001)])
    figure.update_layout(margin=dict(t=15))
    render_chart(figure, key='inventory_shape_ctr')

st.caption('Note: Shaded quadrants indicate relative media spend and engagement performance, '
           'not cost efficiency or causality. CTR benchmarks reflect the selected data.')
