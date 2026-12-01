import math
import pandas as pd
from so_app import cloud, population


def sample():
    fr, we = population.ZONES
    return cloud.add_profile_columns(pd.DataFrame({
        'Zone': [fr]*6+[we]*3,
        'WorkExp': [1,3,7,12,25,2,1,7,12],
        'OrgSize': ['20 to 99 employees']*9,
        'Role': ['Developer, back-end']*9,
        cloud.HAVE_COL: ['OVHcloud;Scaleway;Amazon Web Services (AWS)', 'OVHcloud;Hetzner Cloud',
                         'Docker / Docker Compose', 'Scaleway; Scaleway', None, '  ',
                         'Google Cloud', 'OVHcloud;Microsoft Azure', 'OVHcloudX'],
        cloud.WANT_COL: ['OVHcloud', 'Scaleway', 'OVHcloud', None, 'OVHcloud', None,
                         'Google Cloud', 'OVHcloud', 'Scaleway'],
    }))


def test_exact_membership_and_denominator():
    df = sample()
    s = cloud.platform_shares(df).set_index(['Zone','platform'])
    assert s.loc[(population.FRANCE,'OVHcloud'),'n_answered']==4
    assert s.loc[(population.FRANCE,'OVHcloud'),'n_selecting']==2
    assert s.loc[(population.FRANCE,'Scaleway'),'n_selecting']==2
    assert s.loc[(population.WESTERN_EUROPE,'OVHcloud'),'n_selecting']==1
    assert s.loc[(population.FRANCE,'Google Cloud'),'share']==0


def test_union_and_co_use():
    df=sample(); a=cloud.french_adoption(df).set_index('Zone'); c=cloud.french_cloud_cooccurrence(df).set_index('Zone')
    assert a.loc[population.FRANCE,'n_french_cloud']==3
    assert a.loc[population.FRANCE,'share']==.75
    assert c.loc[population.FRANCE,'n_with_us']==1
    assert c.loc[population.FRANCE,'n_only_french']==2  # includes Hetzner user
    assert c.loc[population.FRANCE,'share_with_us']==1/3


def test_separate_and_matched_question_bases():
    df=sample(); h=cloud.have_vs_want(df).set_index(['Zone','platform'])
    r=h.loc[(population.FRANCE,'OVHcloud')]
    assert r.n_answered_have==4 and r.n_answered_want==4
    p=cloud.paired_intentions(df,population.FRANCE).set_index(['platform','group'])
    assert p.loc[('OVHcloud','Past users'),'n_answered']==2
    assert p.loc[('OVHcloud','No reported past use'),'n_answered']==1
    assert p.loc[('OVHcloud','No reported past use'),'share']==1


def test_empty_and_want_only():
    df=sample(); empty=df.iloc[:0]; assert cloud.platform_shares(empty).empty
    assert cloud.french_cloud_cooccurrence(empty).empty
    assert cloud.have_vs_want(empty).empty
    assert cloud.french_adoption(empty).empty
    assert cloud.paired_intentions(empty,population.FRANCE).share.isna().all()
    only=df.copy(); only[cloud.HAVE_COL]=None
    h=cloud.have_vs_want(only)
    assert h.share_have.isna().all() and h.share_want.notna().all()
    assert h.label.notna().all()


def test_no_french_users_and_profile():
    df=sample(); subset=df[df[cloud.HAVE_COL].eq('Docker / Docker Compose')]
    r=cloud.french_cloud_cooccurrence(subset).iloc[0]
    assert r.n_french_cloud==0 and math.isnan(r.share_with_us)
    table=cloud.french_cloud_by_profile(df[df.Zone.eq(population.FRANCE)],'Work experience')
    assert table.n_answered.sum()==4 and table.n_french_cloud.sum()==3


def test_wilson_and_small_sample():
    lo,hi=cloud.wilson_interval(0,30)
    assert lo==0 and 0<hi<1
    assert not cloud.gap_is_clear(cloud.platform_shares(sample()),'OVHcloud')


def test_charts_render():
    import matplotlib
    matplotlib.use('Agg')
    from so_app import cloud_charts as charts
    import matplotlib.pyplot as plt
    df=sample(); fr=population.FRANCE
    figs=[charts.fig_platforms_by_zone(cloud.platform_shares(df),True),
          charts.fig_cooccurrence(cloud.french_cloud_cooccurrence(df)),
          charts.fig_have_vs_want(cloud.have_vs_want(df),fr),
          charts.fig_french_cloud_by_profile(cloud.french_cloud_by_profile(df[df.Zone.eq(fr)],'Role'),'Role',fr)]
    for fig in figs:
        fig.canvas.draw(); plt.close(fig)


def test_different_denominators():
    df=sample(); df.loc[0,cloud.WANT_COL]=None
    h=cloud.have_vs_want(df).set_index(['Zone','platform']).loc[(population.FRANCE,'OVHcloud')]
    assert h.n_answered_have==4 and h.n_answered_want==3
    assert h.share_have==.5 and h.share_want==2/3


def test_ecosystem_partition():
    d=cloud.ecosystem_distribution(sample()); fr=d[d.Zone.eq(population.FRANCE)]
    assert fr.n_selecting.tolist()==[2,1,0,1]
    assert fr.n_answered.tolist()==[4]*4
    assert fr.share.sum()==1
    assert cloud.ecosystem_distribution(sample().iloc[:0]).empty


def test_v3_charts_and_profiles():
    from so_app import cloud_charts as charts
    import matplotlib.pyplot as plt
    df=sample(); t=cloud.profiles_by_zone(df,'Work experience')
    assert t.n_answered.sum()==7
    for f in [charts.fig_adoption_compact(cloud.platform_shares(df),True),
              charts.fig_ecosystem(cloud.ecosystem_distribution(df)),
              charts.fig_interest_dumbbell(cloud.have_vs_want(df),population.FRANCE),
              charts.fig_profiles_heatmap(t,'Work experience')]:
        f.canvas.draw(); plt.close(f)


def test_v4_live_counts_and_gaps():
    df=sample(); c=cloud.question_populations(df)
    assert tuple(c.loc[population.FRANCE])==(4,4,3)
    assert cloud.question_populations(df.iloc[:0]).to_numpy().sum()==0
    g=cloud.regional_gaps(cloud.platform_shares(df)).set_index('platform')
    assert math.isclose(g.loc['OVHcloud','gap_pp'],100*(.5-1/3))
    one=cloud.regional_gaps(cloud.platform_shares(df[df.Zone.eq(population.FRANCE)]))
    assert one.gap_pp.isna().all()


def test_v4_hover_spec_and_filtered_export():
    from so_app import cloud_charts as charts
    import matplotlib.pyplot as plt
    df=sample(); shares=cloud.platform_shares(df,platforms=cloud.FRENCH_CLOUDS)
    data,spec=charts.adoption_hover_chart(shares)
    assert len(data)==4 and len(spec['layer'])==2
    assert 'n_answered' in [t['field'] for t in spec['encoding']['tooltip']]
    assert data.value_label.str.contains('†').all()
    for f in [charts.fig_adoption_compact(shares,True),charts.fig_paired_interest(cloud.paired_intentions(df,population.FRANCE),population.FRANCE),charts.fig_paired_interest(cloud.paired_intentions(df.iloc[:0],population.FRANCE),population.FRANCE)]:
        f.canvas.draw(); plt.close(f)


def test_v4_insights_empty_and_small_samples():
    df=sample()
    assert 'Small sample' in cloud.co_use_insight(cloud.french_cloud_cooccurrence(df))
    assert 'No French-provider users' in cloud.co_use_insight(cloud.french_cloud_cooccurrence(df.iloc[:0]))
    assert 'small sample' in cloud.paired_interest_insight(cloud.paired_intentions(df,population.FRANCE))
    assert 'No displayed profile' in cloud.profile_insight(cloud.profiles_by_zone(df,'Work experience'))


def test_hover_padding_is_mapping():
    from so_app import cloud_charts as charts
    _, spec = charts.adoption_hover_chart(cloud.platform_shares(sample()))
    assert spec['padding'] == dict(top=8, right=8, bottom=8, left=8)
