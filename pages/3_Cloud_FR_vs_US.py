from __future__ import annotations
from io import BytesIO
import matplotlib.pyplot as plt
import streamlit as st
from so_app import cloud, cloud_charts, population
from so_app.cloud_charts import pct
from so_app.population import FRANCE, WESTERN_EUROPE
from ui import common

st.set_page_config(page_title='Axis 3 | Cloud adoption', page_icon='☁️', layout='wide')

@st.cache_data(show_spinner=False)
def load_profiles():
    return cloud.add_profile_columns(common.get_zoned_survey(2026))

try:
    survey = load_profiles()
except FileNotFoundError as error:
    st.error(f'Survey data missing: {error}')
    st.code('uv run python get_data.py --year 2026', language='bash')
    st.stop()

# Global filters are persisted separately from local view controls.
DEFAULTS = {d: [] for d in cloud.PROFILE_DIMENSIONS}
if 'axe3_filters' not in st.session_state:
    st.session_state.axe3_filters = dict(DEFAULTS)
if 'axe3_filters_version' not in st.session_state:
    st.session_state.axe3_filters_version = 0


def reset_filters():
    st.session_state.axe3_filters = dict(DEFAULTS)
    st.session_state.axe3_filters_version += 1


saved = st.session_state.axe3_filters
version = st.session_state.axe3_filters_version
with st.sidebar:
    st.header('Explore the data')
    st.caption('2026 · France vs Western Europe (11 countries, excluding France)')
    st.markdown('**Global respondent filters**')
    chosen = {}
    for dim, (_, order) in cloud.PROFILE_DIMENSIONS.items():
        chosen[dim] = st.multiselect(dim, order, default=saved.get(dim, []),
                                    key=f'axe3_v4_{dim}_{version}', placeholder='All respondents')
    st.caption('Multiple choices within a filter are combined with OR; different filters with AND. Empty = all, including unknown profiles.')
    st.button('Reset all filters', on_click=reset_filters, use_container_width=True)

st.session_state.axe3_filters = dict(chosen)
selections = {cloud.PROFILE_DIMENSIONS[d][0]: v for d, v in chosen.items()}
filtered = cloud.filter_respondents(survey, selections)
active = [f'{d}: {", ".join(v)}' for d, v in chosen.items() if v]
filter_summary = ' · '.join(active) if active else 'All respondent profiles'
counts = cloud.question_populations(filtered)
shares = cloud.platform_shares(filtered)
cooc = cloud.french_cloud_cooccurrence(filtered)
adoption = cloud.french_adoption(filtered).set_index('Zone')
intentions = cloud.have_vs_want(filtered)


def flag(n):
    return ' · small sample' if 0 < n < population.MIN_N else (' · no answers' if n == 0 else '')


def nline(column):
    return ' · '.join(f'{cloud.ZONE_LABELS_EN[z]} n = {int(counts.loc[z,column]):,}{flag(counts.loc[z,column])}' for z in population.ZONES)


with st.sidebar:
    st.divider()
    st.markdown('**Current population**')
    st.caption('Answered the past-year cloud question')
    a,b=st.columns(2)
    a.metric('France',f'{counts.loc[FRANCE,"n_have"]:,}')
    b.metric('W. Europe',f'{counts.loc[WESTERN_EUROPE,"n_have"]:,}')
    if (counts.n_have < population.MIN_N).any():
        st.warning('At least one region has no answers or a small sample.')
    with st.expander('Other question bases'):
        st.caption('Next-year interest: ' + nline('n_want'))
        st.caption('Answered both: ' + nline('n_both'))
    st.caption(f'Small sample: n < {population.MIN_N}. Counts reflect global filters only.')


def scope_note(text, *, source=False):
    # Matplotlib figures already contain the source and licence.
    prefix = 'Stack Overflow Developer Survey 2026 · ODbL 1.0 · ' if source else '2026 · '
    st.caption(f'{prefix}{filter_summary} · {text}.')


def local_choice(label, options, *, key, format_func=str):
    """Local navigation; radio fallback for older Streamlit installations."""
    options = list(options)
    if hasattr(st, 'segmented_control'):
        value = st.segmented_control(label, options, default=options[0],
                                     format_func=format_func, key=key)
        # A single-select segmented control may be deselected.
        return options[0] if value is None else value
    return st.radio(label, options, format_func=format_func, horizontal=True, key=key)


def show_fig(fig, name, draw=True):
    """Export the same filtered Matplotlib figure, including its source and active scope."""
    # Add active profile scope to downloadable figures without changing other pages.
    import textwrap
    lines = textwrap.fill('Global filters: '+filter_summary, 115)
    fig.text(.015,.99,lines,va='top',fontsize=6.5,color='#626975')
    fig.subplots_adjust(top=min(fig.subplotpars.top, max(.65, .98-.033*len(lines.splitlines()))))
    buf=BytesIO()
    fig.savefig(buf,format='png',dpi=220,bbox_inches='tight',pad_inches=.05,facecolor='white')
    if draw:
        st.image(buf.getvalue(),use_container_width=True)
    plt.close(fig)
    st.download_button('Download chart (PNG)',buf.getvalue(),f'cloud_{name}_2026.png','image/png',key=f'axe3_dl_{name}')


def card(col, title, value, detail, compare):
    with col:
        with st.container(border=True):
            st.metric(title,value)
            st.caption(detail)
            st.caption(compare)


st.caption('DINUM / DIGITAL SOVEREIGNTY / AXIS 03')
st.title('French cloud adoption and co-use')
st.markdown('**Where can French providers gain traction?** Explore reported use, coexistence and future interest.')
st.caption(f'2026 survey · {filter_summary} · Voluntary respondents, not all developers.')

if shares.empty:
    st.warning('No past-year cloud-development answers match the global filters. Future interest may still be available.')
else:
    st.caption('PAST-YEAR USE · FRANCE AT A GLANCE')
    cols=st.columns(4)
    gaps=cloud.regional_gaps(shares).set_index('platform')
    for col,p in zip(cols[:2],cloud.FRENCH_CLOUDS):
        rows=shares[shares.platform.eq(p)].set_index('Zone')
        f=rows.loc[FRANCE] if FRANCE in rows.index else None
        w=rows.loc[WESTERN_EUROPE] if WESTERN_EUROPE in rows.index else None
        gap=gaps.loc[p,'gap_pp']
        comparison=f'WE: {pct(w.share)} · {int(w.n_selecting)}/{int(w.n_answered):,}{flag(w.n_answered)}' if w is not None else 'WE: N/A'
        if f is not None and w is not None:
            comparison+=f' · {gap:+.1f} pp'
        card(col,p,pct(f.share) if f is not None else 'N/A',f'France: {int(f.n_selecting)}/{int(f.n_answered):,}{flag(f.n_answered)}' if f is not None else 'France: no answers',comparison)
    r=adoption.loc[FRANCE] if FRANCE in adoption.index else None
    card(cols[2],'Either French provider',pct(r.share) if r is not None else 'N/A',f'France: {int(r.n_french_cloud)}/{int(r.n_answered):,}{flag(r.n_answered)}' if r is not None else 'France: no answers','OVHcloud or Scaleway · counted once')
    c=cooc.set_index('Zone'); r=c.loc[FRANCE] if FRANCE in c.index else None
    card(cols[3],'Also report a US giant',pct(r.share_with_us,0) if r is not None else 'N/A',f'France: {int(r.n_with_us)}/{int(r.n_french_cloud)} French-provider users{flag(r.n_french_cloud)}' if r is not None else 'France: no answers','AWS, Azure or Google Cloud')
    st.caption('Reported past-year use, not market share or proof of sovereignty.')

# View controls are local, and all global counts/KPIs remain unaffected by them.
overview, combinations, demand, profiles, methods = st.tabs(['01 Adoption','02 Ecosystem','03 Future interest','04 Profiles','05 Methodology'])

with overview:
    st.subheader('Where do French providers stand?')
    group=local_choice('Providers to display',['All six','French providers','US hyperscalers','European benchmark'],key=f'axe3_providers_{version}')
    options={'All six':cloud.DEFAULT_PLATFORMS,'French providers':cloud.FRENCH_CLOUDS,'US hyperscalers':cloud.US_HYPERSCALERS,'European benchmark':('Hetzner Cloud',)}
    selected=shares[shares.platform.isin(options[group])]
    if selected.empty:
        st.info('No past-year data available for these filters.')
    else:
        st.markdown('**'+cloud_charts.title_platforms_by_zone(selected)+'**')
        chart,insight=st.columns([3,1])
        with chart:
            with st.container(border=True):
                show_ci=st.checkbox('Show 95% confidence intervals',value=False,key=f'axe3_ci_{version}',help='Wilson intervals; switches to a static chart. These model-based intervals do not account for volunteer sampling bias.')
                if not show_ci:
                    data,spec=cloud_charts.adoption_hover_chart(selected)
                    st.vega_lite_chart(data,spec,use_container_width=True,theme=None,key=f'axe3_hover_{version}')
                    st.caption('Hover over a bar or its label for exact counts, gaps and intervals. † = small sample. Parentheses after provider names = FR − WE in percentage points.')
                show_fig(cloud_charts.fig_adoption_compact(selected,show_ci),'adoption',draw=show_ci)
                scope_note('Past-year question · '+nline('n_have'), source=not show_ci)
        with insight:
            st.markdown('**DINUM perspective**')
            st.write('Explore whether familiarity with local providers can support pilots. Reported use is not evidence of procurement readiness.')
            st.caption('Multiple choices allowed. Missing regional answers are not zero.')

with combinations:
    st.subheader('How do French and US providers coexist?')
    view=local_choice('Population for this chart',['All question respondents','French-provider users only'],key=f'axe3_eco_{version}')
    ecosystem=cloud.ecosystem_distribution(filtered)
    if ecosystem.empty:
        st.info('No past-year answers match the global filters.')
    elif view=='French-provider users only' and not cooc.n_french_cloud.sum():
        st.info('No French-provider users match the global filters.')
    else:
        st.markdown('**'+cloud.co_use_insight(cooc)+'**')
        chart,insight=st.columns([3,1])
        with chart:
            with st.container(border=True):
                if view=='All question respondents':
                    show_fig(cloud_charts.fig_ecosystem(ecosystem),'ecosystem')
                    scope_note('Four mutually exclusive groups · '+nline('n_have'))
                else:
                    show_fig(cloud_charts.fig_cooccurrence(cooc),'co_use')
                    scope_note('OVHcloud or Scaleway users only · regional denominators on chart')
        with insight:
            st.markdown('**DINUM perspective**')
            st.write('Explore interoperability and portability pilots. Co-use cannot establish whether a provider was replaced or how workloads are distributed.')
            st.caption('French = OVHcloud or Scaleway; tracked US = AWS, Azure or Google Cloud. Other providers may be reported in every group.')
        with st.expander('Exact counts and percentages'):
            data=ecosystem if view=='All question respondents' else cooc
            display=data.copy(); display['Zone']=display.Zone.map(cloud.ZONE_LABELS_EN)
            for col in display.columns:
                if col.startswith('share'):
                    display[col]=display[col].map(pct)
            st.dataframe(display,hide_index=True,use_container_width=True)
            scope_note('Past-year question · '+view)

with demand:
    st.subheader('Where is there next-year interest?')
    zone=local_choice('Region',population.ZONES,format_func=cloud.ZONE_LABELS_EN.get,key=f'axe3_future_zone_{version}')
    zone_en=cloud.ZONE_LABELS_EN[zone]
    paired=cloud.paired_intentions(filtered,zone)
    view=local_choice('Explore',['Interest by prior use','Past use vs next-year interest'],key=f'axe3_future_view_{version}')
    chart,insight=st.columns([3,1])
    with chart:
        if view=='Interest by prior use':
            st.markdown('**'+cloud.paired_interest_insight(paired)+'**')
            if not paired.n_answered.sum():
                st.info('No respondents answered both questions in this region.')
            else:
                with st.container(border=True):
                    show_fig(cloud_charts.fig_paired_interest(paired,zone),'matched_interest')
                    scope_note(f'{zone_en} · matched answers n = {counts.loc[zone,"n_both"]:,}; group-specific counts shown on chart')
                with st.expander('Exact matched-answer counts'):
                    st.dataframe(paired.assign(share=paired.share.map(pct)),hide_index=True,use_container_width=True)
        elif intentions[intentions.Zone.eq(zone)].empty:
            st.info('No answers to either question in this region.')
        else:
            with st.container(border=True):
                show_fig(cloud_charts.fig_interest_dumbbell(intentions,zone),'future_interest')
                scope_note(f'{zone_en} · past use n = {counts.loc[zone,"n_have"]:,}; interest n = {counts.loc[zone,"n_want"]:,}')
    with insight:
        st.markdown('**DINUM perspective**')
        st.write('Identify possible audiences for pilots or training among respondents without reported past use. Stated interest does not predict actual adoption.')
        st.caption('The dumbbell connects separate question bases. The matched view uses only respondents who answered both questions.')

with profiles:
    st.subheader('Does French-provider use vary by respondent profile?')
    dimension=local_choice('Compare regions by',list(cloud.PROFILE_DIMENSIONS),key=f'axe3_dimension_{version}')
    table=cloud.profiles_by_zone(filtered,dimension)
    if table.empty:
        st.info('No past-year respondents with a known profile match the global filters.')
    else:
        st.markdown('**'+cloud.profile_insight(table)+'**')
        chart,insight=st.columns([3,1])
        with chart:
            with st.container(border=True):
                show_fig(cloud_charts.fig_profiles_heatmap(table,dimension),'profiles')
                scope_note(f'France / Western Europe · known {dimension.lower()} · cell denominators shown')
        with insight:
            st.markdown('**DINUM perspective**')
            st.write('Explore cloud-specific audiences for outreach. Profile differences may reflect other characteristics, not causal effects.')
            st.caption('Fixed 0–100% colour scale across filters; darker = higher share. Grey hatching = small sample; N/A = no answers.')
        st.caption('Cloud-specific comparison; axis 6 covers the broader organizational adoption question.')

with methods:
    st.subheader('Data and definitions')
    st.markdown('''- **Source:** [Stack Overflow Developer Survey 2026](https://survey.stackoverflow.co/2026/), Stack Exchange Inc., ODbL 1.0.
- **Past use:** `CloudPlatHaveWorkedWith`. **Future interest:** `CloudPlatWantToWorkWith`. Both are multiple-selection questions covering cloud platforms and related development tools.
- **Population:** non-empty answers to the relevant question with active global filters. Western Europe excludes France and follows decision 0004 (11 countries); all employment statuses retained.
- **Counting:** exact semicolon-delimited option membership; each respondent counted once per provider or union. Multiple selections need not total 100%.
- **Scope:** online survey volunteers, not a representative sample of all developers. Co-use does not demonstrate substitution, migration or sovereignty compliance.
- **Uncertainty:** Wilson 95% intervals are model-based and descriptive; overlap is not a significance test. Small groups are flagged, and zero answers mean N/A.
- **Filters:** sidebar filters change all views and KPIs. Local controls only change their own chart. Profile views exclude unknown values of the displayed dimension.
- **Ecosystem:** four mutually exclusive categories for the five tracked providers; other providers may be selected in every category.
- **2025:** omitted; cross-year comparisons require explicit harmonization.''')
    st.caption('Western Europe: '+', '.join(population.WESTERN_EUROPE_COUNTRIES))
    with st.expander('Why these visualizations?'):
        st.markdown('Grouped bars support precise regional comparisons. Stacked bars compare compositions. The dumbbell connects two distinct question-level shares without implying a trend. Matched-answer bars distinguish existing and potential users; the fixed-scale heatmap supports consistent comparisons across groups and filters. Local controls reduce scrolling and preserve the global comparison scope.')
    if not shares.empty:
        st.dataframe(shares,hide_index=True,use_container_width=True)
        scope_note('Past-year selections · '+nline('n_have'), source=True)
        st.download_button('Download filtered adoption table (CSV)',shares.to_csv(index=False).encode('utf-8'),'cloud_adoption_2026.csv','text/csv')

st.caption('STACK OVERFLOW DEVELOPER SURVEY 2026 · DINUM · Exploratory analysis of voluntary responses.')
