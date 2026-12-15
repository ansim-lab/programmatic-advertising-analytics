"""Historical optimization scenarios; approach-specific baselines."""
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data_access import load_manifest, create_connection, reporting_fingerprint
from labels import format_dimension_label
from styling import render_page_header, render_kpi_group, style_chart, render_chart, render_chart_row_gap


@st.cache_data(show_spinner=False)
def load_scenarios(fingerprint):
    connection = create_connection(load_manifest())
    try:
        return [connection.execute('SELECT * FROM ' + table).fetchdf() for table in
                ('report_exposure', 'report_bid_scenario', 'report_inventory_scenario')]
    finally:
        connection.close()


def ratio(a, b):
    return a / b if pd.notna(b) and b > 0 else np.nan


def summarize(frame):
    return frame.select_dtypes(include='number').sum(min_count=1)


def scenario(retained, base):
    cost = ratio(retained['paying_price_sum'], base['paying_price_sum'])
    result = {'savings': 1 - cost, 'usd': (base['paying_price_sum'] - retained['paying_price_sum']) / divisor}
    for name, col in [('Clicks', 'click_count'), ('Conversions', 'converted_impressions'),
                      ('Impressions', 'impression_count')]:
        result[name] = ratio(retained[col], base[col])
        eligible = 'cost_eligible_' + ('clicks' if name == 'Clicks' else col)
        if eligible in base.index:
            result['eligible_' + name] = ratio(retained[eligible], base[eligible])
    return result


render_page_header('Optimization Simulator', 'Historical Scenarios · Cost Reduction · Outcome Retention')
exposure, bid, inventory = load_scenarios(reporting_fingerprint())
divisor = load_manifest()['monetary_conventions']['source_price_to_usd_divisor']
accounts = sorted(set(exposure['advertiser']) - {'All'})
accounts = ['All'] + accounts


def label(value):
    return 'Overall' if value == 'All' else format_dimension_label('advertiser', value).rsplit(' (', 1)[0]


def population(frame, account):
    if account == 'All' and 'All' not in frame['advertiser'].values:
        return frame
    return frame[frame['advertiser'].eq(account)]


st.sidebar.header('Dashboard Filters')
account = st.sidebar.selectbox('Advertiser', accounts, format_func=label, key='optimization_advertiser')
st.sidebar.caption('Full observation period: June 6–12, 2013. Matrix always shows all advertisers.')
objective = st.sidebar.radio('Outcome', ['Clicks', 'Conversions'])
bid_tab, exposure_tab, inventory_tab = st.tabs(['Bid Price Optimization', 'Ad Exposure Optimization',
                                                'Inventory Optimization'])


def cards(row):
    def pct(value):
        return f'{value:.2%}' if pd.notna(value) else '—'
    render_kpi_group([
        {'label': 'Media Cost Saved', 'value': pct(row['savings'])},
        {'label': 'Potential Savings', 'value': f"${row['usd']:,.2f}"},
        {'label': objective + ' Retained', 'value': pct(row[objective])},
        {'label': 'Impressions Retained', 'value': pct(row['Impressions'])}
    ], 'optimization', columns=4)
    render_chart_row_gap()


def curves(data, title, axis, key, selected):
    figure = make_subplots(specs=[[{'secondary_y': True}]])
    for metric, color, secondary in [(objective, '#629BF8', False), ('savings', '#3DA99F', True)]:
        figure.add_trace(go.Scatter(x=data.index, y=data[metric], mode='lines+markers',
                                   name='Media Cost Saved' if secondary else objective + ' Retained',
                                   line=dict(color=color, width=3)), secondary_y=secondary)
    figure.add_vline(x=selected, line_dash='dot', line_color='#64748B')
    axis_options = dict(tickmode='linear', tick0=1, dtick=1) if key == 'opt_exposure' else None
    style_chart(figure, title=title, height=420, show_legend=True, x_title=axis,
                y_title=objective + ' Retained', y_tickformat='.1%', x_options=axis_options,
                secondary_y_options=dict(title=dict(text='Media Cost Saved'), tickformat='.1%'),
                layout_options=dict(legend=dict(orientation='h', x=0, y=1.02), margin=dict(t=85)))
    render_chart(figure, key=key)


with exposure_tab:
    with st.expander('How to interpret this analysis'):
        st.markdown(
            'Choose the maximum number of impressions to keep for each advertiser and User ID. '
            'We remove later impressions and their historical costs and outcomes. The matrix lets you '
            'choose the minimum savings and the minimum share of clicks or conversions to keep. '
            'Green means both targets are met, including outcomes with valid cost data, at least '
            'one cent is saved, and the share of cost-eligible outcomes kept exceeds the share of cost kept. '
            'The border marks the qualifying option with the largest savings. Results are historical.'
        )
    groups = {}
    for name in accounts:
        frame = population(exposure, name)
        base = summarize(frame)
        groups[name] = pd.DataFrame([scenario(summarize(frame[frame['exposure_number'].le(cap)]), base)
                                     for cap in range(1, 11)], index=range(1, 11))
    cap = st.slider('Number of impressions served before stopping', 1, 10, 1)
    data = groups[account]
    cards(data.loc[cap])
    curves(data, 'Ad Exposure Saturation Explorer', 'Impression Stopping Threshold', 'opt_exposure', cap)
    st.markdown(
        '<style>.st-key-opt_threshold_panel {background: #F5F7FA; border-radius: 8px; '
        'padding: 16px;} .st-key-opt_threshold_panel .js-plotly-plot {background: transparent;}</style>',
        unsafe_allow_html=True
    )
    with st.container(key='opt_threshold_panel'):
        heading = go.Figure()
        transparent = 'rgba(0,0,0,0)'
        style_chart(heading, title='Ad Exposure Saturation — Qualifying Stopping Thresholds', height=42,
                    layout_options=dict(margin=dict(l=0, r=0, t=35, b=0),
                                        title=dict(y=.9, yanchor='top'),
                                        paper_bgcolor=transparent, plot_bgcolor=transparent),
                    x_options=dict(visible=False), y_options=dict(visible=False))
        render_chart(heading, key='opt_matrix_heading')
        left, right = st.columns(2)
        with left:
            minimum_savings = st.selectbox('Minimum media cost savings (%)', [.5, 1, 2, 3, 5, 7, 10], index=4)
        with right:
            minimum_retention = st.selectbox('Minimum outcome retention (%)', [90, 93, 95, 97, 99, 99.5, 100],
                                             index=1)
        colors = ['#F8FAFC', '#E9C7C4', '#E5E7EB', '#EAE0C4', '#B5D6C1']
        reasons = ['Unavailable', 'Insufficient outcome capture', 'Insufficient savings',
                   'No efficiency advantage', 'Qualifies']
        scores, texts, details, borders = [], [], [], []
        for i, (name, data) in enumerate(groups.items()):
            eligible = data['eligible_' + objective]
            available = data[['savings', 'usd', objective]].notna().all(axis=1) & eligible.notna()
            retention = data[objective].ge(minimum_retention / 100) & eligible.ge(minimum_retention / 100)
            savings = data['savings'].ge(minimum_savings / 100) & data['usd'].ge(.01)
            advantage = eligible.gt(1 - data['savings'])
            score = np.select([~available, ~retention, ~savings, ~advantage], [0, 1, 2, 3], default=4)
            scores.append(score)
            texts.append([f'<b>{s:.2%}</b><br>{r:.2%}' if ok else '—'
                          for s, r, ok in zip(data['savings'], data[objective], available)])
            details.append([[reasons[v], f'{e:.2%}', f'${u:,.2f}']
                            for v, e, u in zip(score, eligible, data['usd'])])
            if (score == 4).any():
                best = data.loc[score == 4, 'usd'].idxmax()
                borders.append((best, i))
        scale = [[v, color] for i, color in enumerate(colors) for v in (i / 5, (i + 1) / 5)]
        figure = go.Figure(go.Heatmap(x=list(range(1, 11)), y=[label(a) for a in accounts], z=scores,
                                     zmin=-.5, zmax=4.5, colorscale=scale, showscale=False,
                                     text=texts, texttemplate='%{text}', xgap=3, ygap=3, customdata=details,
                                     hovertemplate='%{y} · Cap %{x}<br>%{text}<br>%{customdata[0]}<br>'
                                     'Eligible retention: %{customdata[1]}<br>'
                                     '%{customdata[2]}<extra></extra>'))
        for cap_value, i in borders:
            figure.add_shape(type='rect', x0=cap_value-.46, x1=cap_value+.46, y0=i-.44, y1=i+.44,
                             line=dict(color='#478564', width=3))
        style_chart(figure, title='', height=420, x_title='Impression Stopping Threshold',
                    y_options=dict(autorange='reversed', showgrid=False))
        figure.update_xaxes(dtick=1)
        figure.update_layout(margin=dict(t=15))
        render_chart(figure, key='opt_matrix')
        st.caption('Bold: cost saved; second line: outcomes retained. Green: qualifies; red: insufficient '
                   'retention; gray: insufficient savings; beige: no efficiency advantage; '
                   'white: unavailable. '
                   'Border: highest qualifying savings.')

with bid_tab:
    with st.expander('How to interpret this analysis'):
        st.markdown(
            'Choose how much to lower the original bid. An impression is kept only if its historical '
            'paying price is covered by the new bid. We keep its original cost, not a discounted cost. '
            'Savings are the costs of impressions that would no longer qualify. All KPIs compare with '
            'the 0% reduction scenario, so savings start at zero. Historical wins whose paying price '
            'already exceeds the original bid are excluded from that baseline. This is a historical '
            'price test, not a forecast of auction wins.'
        )
    frame = population(bid, account)
    historical = summarize(frame[frame['reduction_pct'].eq(-1)])
    base = summarize(frame[frame['reduction_pct'].eq(0)])
    levels = sorted(frame.loc[frame['reduction_pct'].ge(0), 'reduction_pct'].unique())
    data = pd.DataFrame([scenario(summarize(frame[frame['reduction_pct'].eq(v)]), base)
                         for v in levels], index=levels)
    selected = st.select_slider('Bid price reduction (%)', options=levels)
    cards(data.loc[selected])
    curves(data, 'Bid Price Reduction — Historical Retention', 'Bid Reduction (%)', 'opt_bid', selected)
    adjustment = scenario(base, historical)
    st.caption(f"Historical baseline adjustment: {adjustment['savings']:.2%} "
               f"(${adjustment['usd']:,.2f}). Excluded from the incremental savings above.")
    st.markdown('**How a lower bid changes impression eligibility**')
    st.caption('Illustrative example: original bid CPM $0.50. Historical paying prices stay unchanged.')
    prices = [.15, .25, .35, .42, .48]
    reduced = .50 * (1 - selected / 100)
    example = go.Figure(go.Bar(x=prices, y=[f'Impression {i}' for i in range(1, 6)],
                              orientation='h', text=[f'${v:.2f}' for v in prices],
                              textposition='outside', marker_color=[
                                  '#3DA99F' if v <= reduced else '#CF8888' for v in prices]))
    example.add_vline(x=.50, line_dash='dot', line_color='#64748B',
                      annotation_text='Original bid', annotation_position='top right')
    example.add_vline(x=reduced, line_dash='dash', line_color='#8285F4',
                      annotation_text='Reduced bid', annotation_position='bottom right')
    style_chart(example, title='Illustrative Bid Eligibility', height=330, x_title='CPM (USD)',
                x_tickformat='$.2f')
    example.update_xaxes(range=[0, .65])
    render_chart(example, key='opt_bid_example')
    st.caption('Green: retained at historical price. Red: excluded. No discount is applied to retained wins.')

with inventory_tab:
    with st.expander('How to interpret this analysis'):
        st.markdown(
            'Choose which inventory review candidates to exclude: domains, placements or creatives. '
            'We remove their historical impressions and costs. Retention shows the share of original '
            'clicks or conversions that remains. If an impression belongs to more than one category, '
            'its cost is counted only once. These candidates need further validation before exclusion.'
        )
    frame = population(inventory, account)
    base = summarize(frame)
    names = {1: 'Domain', 2: 'Placement', 3: 'Domain + Placement', 4: 'Creative',
             5: 'Domain + Creative', 6: 'Placement + Creative', 7: 'All three'}
    data = pd.DataFrame([scenario(summarize(frame[(frame['membership_code'] & v).eq(0)]), base)
                         for v in names], index=list(names))
    selected = st.selectbox('Inventory exclusion', list(names), format_func=names.get)
    cards(data.loc[selected])
    figure = go.Figure()
    for metric, color in [('savings', '#8285F4'), (objective, '#3DA99F')]:
        legend_name = 'Media Cost Saved' if metric == 'savings' else objective + ' Retained'
        figure.add_bar(x=[names[v] for v in data.index], y=data[metric], name=legend_name,
                       marker_color=color,
                       marker_opacity=[1 if v == selected else .30 for v in data.index],
                       text=data[metric], texttemplate='%{text:.2%}', textposition='outside')
    style_chart(figure, title='Inventory Exclusion — Cost and Outcome Retention', height=420,
                y_tickformat='.0%', show_legend=True)
    figure.update_layout(barmode='group', legend=dict(orientation='h', x=0, y=1.02,
                         yanchor='bottom'), margin=dict(t=90), title=dict(y=.98, yanchor='top'))
    render_chart(figure, key='opt_inventory')
    st.caption('Full-color bars identify the selected scenario: ' + names[selected] + '.')
    st.markdown('### Why investigate these inventory candidates?')
    st.markdown(
        'Media buyers want to reduce spending that generates relatively little engagement without '
        'losing valuable campaign outcomes. A website, ad placement or creative can consume a large '
        'share of the budget yet deliver fewer clicks per impression and higher costs per click. '
        'The simulator above tests what would have happened if selected high-spend, inefficient '
        'inventory had been excluded during the historical observation period.'
    )
    st.markdown('**How candidates were selected**')
    st.markdown(
        'First, rank positive-spend inventory by media cost, including ties at the cutoff. '
        'Then flag candidates with both lower CTR and higher CPC than the relevant benchmark, '
        'or with zero clicks on impressions with valid media costs. CTR measures clicks per '
        'impression; CPC measures media cost per cost-eligible click.'
    )
    st.markdown(
        '| Inventory type | Screening population | Benchmark | Candidates | Reason for selection |\n'
        '| --- | --- | --- | ---: | --- |\n'
        '| Domain (website) | Top 10 known domains by cost | Overall | 3 | '
        'CTR below and CPC above overall benchmarks |\n'
        '| Placement (ad space) | Top 10 placements by cost | Overall | 6 | '
        'CTR below and CPC above overall benchmarks |\n'
        '| Creative (ad asset) | Top 3 creatives by cost per advertiser | Advertiser | 4 | '
        'CTR below and CPC above advertiser benchmarks |'
    )
    st.caption('Overall benchmarks use all advertisers; creative benchmarks use the respective '
               'advertiser. CTR is total clicks divided by impressions; CPC is media cost divided '
               'by cost-eligible clicks.')
    st.caption('These 13 candidates are fixed across the simulator. CPA is not a selection criterion. '
               'The advertiser filter changes the evaluated impressions, not the candidate list.')
    st.markdown('**Why these categories matter — historical cost versus conversion share**')
    evidence = go.Figure()
    for values, name, color in [([.1306, .3125, .1516], 'Media cost share', '#8285F4'),
                                ([.0256, .1458, .0051], 'Cost-eligible conversion share', '#3DA99F')]:
        evidence.add_bar(x=values, y=['Domains', 'Placements', 'Creatives'], orientation='h',
                         name=name, marker_color=color, text=values,
                         texttemplate='%{text:.2%}', textposition='outside')
    style_chart(evidence, title='Candidate Cost vs Conversion Share — Overall Historical Analysis',
                height=300, show_legend=True, x_tickformat='.0%')
    evidence.update_layout(barmode='group', legend=dict(x=0, y=1.02, yanchor='bottom'),
                           margin=dict(t=85))
    evidence.update_xaxes(range=[0, .40])
    evidence.update_yaxes(autorange='reversed')
    render_chart(evidence, key='opt_inventory_evidence')
    st.caption('Fixed overall historical reference, independent of sidebar filters. Categories overlap. '
               'Conversion share is supporting evidence, not a candidate selection criterion.')
    st.markdown('### What does the selected scenario mean?')
    row = data.loc[selected]
    if pd.notna(row['savings']) and pd.notna(row[objective]):
        retained = 1 - row['savings']
        outcome = row[objective]
        st.markdown(f'For **{label(account)}**, excluding **{names[selected]}** would have removed '
                    f'**{row["savings"]:.2%}** of historical media cost (${row["usd"]:,.2f}) '
                    f'and **{1-outcome:.2%}** of observed {objective.lower()}.')
        tradeoff = go.Figure()
        for name, values, color in [('Retained', [retained, outcome], '#3DA99F'),
                                    ('Removed', [1-retained, 1-outcome], '#CBD5E1')]:
            tradeoff.add_bar(x=values, y=['Media cost', objective], orientation='h', name=name,
                             marker_color=color, text=values, texttemplate='%{text:.2%}',
                             textposition='auto')
        style_chart(tradeoff, title='Selected Scenario — Retained vs Removed', height=230,
                    show_legend=True, x_tickformat='.0%')
        tradeoff.update_layout(barmode='stack', legend=dict(x=0, y=1.02, yanchor='bottom'),
                               margin=dict(t=80))
        tradeoff.update_xaxes(range=[0, 1])
        tradeoff.update_yaxes(autorange='reversed')
        render_chart(tradeoff, key='opt_inventory_tradeoff')
        if outcome > retained:
            st.caption('A larger share of outcomes than cost is retained: a potential efficiency gain. '
                       'Check cost-eligible outcome retention and test before implementing exclusions.')
        else:
            st.caption('The outcome share retained does not exceed the cost share retained. '
                       'This scenario does not demonstrate an improvement on this measure.')
    else:
        st.caption('The selected population has no valid baseline for this cost or outcome comparison.')
    st.markdown('### Why savings cannot simply be added together')
    st.markdown(
        'One impression can appear on a flagged website, in a flagged placement and use a flagged '
        'creative. The upper chart removes impressions matching **any** selected category. '
        'The lower cost chart instead splits flagged impressions into mutually exclusive groups '
        'so that every dollar appears in exactly one bar.'
    )
    left, right = st.columns(2)
    with left:
        diagram = go.Figure()
        circles = [(1.12, 1.62, '#8285F4', 'rgba(130,133,244,0.24)'),
                   (2.28, 1.62, '#3DA99F', 'rgba(61,169,159,0.24)'),
                   (1.70, .65, '#E2A83B', 'rgba(247,177,60,0.23)')]
        for x, y, color, fill in circles:
            diagram.add_shape(type='circle', x0=x-.94, x1=x+.94, y0=y-.94, y1=y+.94,
                              fillcolor=fill, line=dict(color=color, width=2))
        for x, y, name, color in [(.77, 1.94, 'Domain', '#5155B5'),
                                  (2.63, 1.94, 'Placement', '#247D73'),
                                  (1.70, .17, 'Creative', '#946510')]:
            diagram.add_annotation(x=x, y=y, text='<b>'+name+'</b>', showarrow=False,
                                   font=dict(size=15, color=color))
        diagram.add_annotation(x=1.70, y=1.29, text='<b>Shared impressions</b><br>Counted once',
                               showarrow=False, font=dict(size=12, color='#334155'),
                               bgcolor='rgba(255,255,255,0.92)', borderpad=5,
                               bordercolor='#CBD5E1', borderwidth=1)
        style_chart(diagram, title='Overlapping Inventory Candidates', height=350)
        diagram.update_xaxes(visible=False, range=[-.05, 3.45], constrain='domain')
        diagram.update_yaxes(visible=False, range=[-.42, 2.70], scaleanchor='x', scaleratio=1)
        diagram.update_layout(margin=dict(l=10, r=10, t=55, b=12))
        render_chart(diagram, key='opt_inventory_overlap')
        st.caption('Conceptual diagram: circle areas do not represent actual inventory volumes.')
    with right:
        overlap = frame.groupby('membership_code')['paying_price_sum'].sum(min_count=1)
        overlap = overlap.reindex(list(names), fill_value=0) / divisor
        exclusive_names = ['Domain only', 'Placement only', 'Domain & Placement only',
                           'Creative only', 'Domain & Creative only', 'Placement & Creative only',
                           'All three criteria']
        breakdown = go.Figure(go.Bar(x=overlap.values, y=exclusive_names, orientation='h',
                                    marker_color='#8285F4', text=overlap.values,
                                    texttemplate='$%{text:,.2f}', textposition='outside'))
        style_chart(breakdown, title='Media Cost by Non-Overlapping Inventory Groups', height=350,
                    x_title='Media Cost (USD)', x_tickformat='$,.2f')
        breakdown.update_yaxes(autorange='reversed', automargin=True)
        if overlap.max() > 0:
            breakdown.update_xaxes(range=[0, overlap.max() * 1.35])
        render_chart(breakdown, key='opt_inventory_membership')
        st.caption('Each bar represents an exact combination of flags, not a combined exclusion scenario. '
                   'Each impression is counted once; non-candidates are omitted.')
    st.markdown('**How to read the cost bars:** Placement only means flagged by placement but not '
                'domain or creative. Domain & Placement only means flagged by both, but not creative. '
                'To calculate the combined Domain + Placement scenario, include every bar containing '
                'either flag, including the all-three group, exactly once.')
    st.caption('These are historical what-if estimates, not guaranteed future savings. '
               'Validate inventory quality, campaign objectives and outcome retention in controlled tests.')

st.caption('Historical estimates, not guaranteed savings. Approaches use different eligible baselines; '
           'savings must not be added across approaches.')
