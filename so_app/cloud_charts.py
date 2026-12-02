from __future__ import annotations
import textwrap
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from so_app import cloud, population

from so_app import style
from so_app.style import CONTEXT, CONTEXT_DARK, HIGHLIGHT  # shared colours (decision 0014)

TEXT = '#253142'
SOURCE = 'Source: Stack Overflow Developer Survey 2026 · ODbL 1.0.'


def pct(x, digits=1):
    """Shared percentage format, one decimal by default on this axis; N/A when there is no answer."""
    return 'N/A' if pd.isna(x) else style.pct(x, digits)


def _figure(size):
    fig, ax = plt.subplots(figsize=size, dpi=145, facecolor='white')
    ax.set_facecolor('white')
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, labelcolor=TEXT, labelsize=10)
    ax.set_xticks([])
    return fig, ax


def _finish(fig, ax, title, note, fragile=False):
    ax.set_title(textwrap.fill(title, 82), loc='left', fontsize=13, fontweight='bold', color=TEXT, pad=15)
    if fragile:
        note += f' Hatched = fewer than {population.MIN_N} respondents; interpret cautiously.'
    footer = textwrap.fill(f'{SOURCE} {note}', 112)
    fig.text(.025, .018, footer, fontsize=8, color=CONTEXT_DARK, va='bottom')
    bottom = max(.13, (len(footer.splitlines()) * .15 + .12) / fig.get_figheight())
    fig.tight_layout(rect=(0.015, bottom, .985, .99))
    return fig


def title_platforms_by_zone(shares):
    ovh = shares[shares.platform.eq('OVHcloud')].set_index('Zone')
    if ovh.empty:
        return 'Reported use of selected cloud providers'
    if not set(population.ZONES).issubset(ovh.index):
        return 'OVHcloud: comparison unavailable for one region'
    fr, we = (ovh.loc[z] for z in population.ZONES)
    if not (fr.reliable and we.reliable):
        return f'OVHcloud: {pct(fr.share)} vs {pct(we.share)} — small sample'
    if we.share > 0 and fr.share / we.share >= 2:
        return f'OVHcloud is reported {fr.share / we.share:.1f}× as often in France'
    return f'OVHcloud: {pct(fr.share)} in France vs {pct(we.share)} in Western Europe'


def _bar(ax, y, value, color, reliable, height=.32, ci=None, label=None):
    if pd.isna(value):
        ax.text(.008, y, 'N/A', va='center', color=CONTEXT_DARK, fontsize=9)
        return
    ax.barh(y, value, height=height, color=color, hatch=None if reliable else '///', edgecolor='white')
    end = value
    if ci is not None:
        low, high = ci
        ax.errorbar(value, y, xerr=[[max(0,value-low)], [max(0,high-value)]], fmt='none', ecolor=TEXT, capsize=2, lw=.85)
        end = high
    ax.text(end+.012, y, label or pct(value), va='center', color=TEXT, fontsize=9)


def fig_platforms_by_zone(shares, show_ci=False):
    fig, ax = _figure((9.4, 5.3))
    ordered = list(cloud.DEFAULT_PLATFORMS)
    fragile = False
    maxval = 0
    for z, offset, color in [(population.FRANCE,-.18,HIGHLIGHT),(population.WESTERN_EUROPE,.18,CONTEXT)]:
        sub = shares[shares.Zone.eq(z)].set_index('platform')
        for i,p in enumerate(ordered):
            if p not in sub.index: continue
            r = sub.loc[p]
            fragile |= not bool(r.reliable)
            ci = (r.ci_low,r.ci_high) if show_ci else None
            maxval = max(maxval,r.ci_high if show_ci else r.share)
            _bar(ax,i+offset,r.share,color,r.reliable,ci=ci)
    ax.set_yticks(range(len(ordered)),[cloud.SHORT_LABELS[p] for p in ordered])
    ax.invert_yaxis(); ax.set_xlim(0,max(.25,maxval+.12))
    n=shares.groupby('Zone').n_answered.first()
    ax.legend(handles=[Patch(color=c,label=f'{cloud.ZONE_LABELS_EN[z]} · n = {int(n.get(z,0)):,}') for z,c in zip(population.ZONES,[HIGHLIGHT,CONTEXT])],loc='upper center',bbox_to_anchor=(.5,-.025),ncol=2,frameon=False,fontsize=9)
    note='Past-year question respondents by zone; selected options only, multiple answers allowed.'
    if show_ci: note+=' Whiskers: Wilson 95% intervals (model-based, not population representativeness).'
    return _finish(fig,ax,title_platforms_by_zone(shares),note,fragile)


def fig_cooccurrence(cooc):
    fig,ax=_figure((9.4,3.3)); fragile=False
    rows=cooc.set_index('Zone'); labels=[]
    for i,z in enumerate(population.ZONES):
        r=rows.loc[z] if z in rows.index else None
        n=int(r.n_french_cloud) if r is not None else 0
        labels.append(f'{cloud.ZONE_LABELS_EN[z]}\nn = {n:,}')
        if not n:
            ax.text(.02,i,'No French-provider users',va='center',color=CONTEXT_DARK); continue
        fragile |= not bool(r.reliable)
        a=float(r.share_with_us); b=1-a
        for x,w,c,k in [(0,a,HIGHLIGHT,int(r.n_with_us)),(a,b,CONTEXT,int(r.n_only_french))]:
            ax.barh(i,w,left=x,height=.48,color=c,edgecolor='white',hatch=None if r.reliable else '///')
            if w>=.16: ax.text(x+w/2,i,f'{pct(w,0)} · {k}',ha='center',va='center',color='white' if c==HIGHLIGHT else TEXT,fontsize=10,fontweight='bold')
            elif w>0: ax.text(x+w/2,i+.33,f'{pct(w,0)} ({k})',ha='center',va='center',fontsize=8,color=TEXT)
    ax.set_yticks(range(2),labels); ax.invert_yaxis(); ax.set_xlim(0,1.02)
    ax.legend(handles=[Patch(color=HIGHLIGHT,label='Also report AWS / Azure / Google Cloud'),Patch(color=CONTEXT,label='None of those three reported')],loc='upper center',bbox_to_anchor=(.5,-.08),frameon=False,fontsize=9)
    fr=rows.loc[population.FRANCE] if population.FRANCE in rows.index else None
    title=f'{pct(fr.share_with_us,0)} of French-provider users in France also report a US hyperscaler' if fr is not None and fr.n_french_cloud else 'Co-use of selected US hyperscalers'
    if fr is not None and 0<fr.n_french_cloud<population.MIN_N: title+=' (small sample)'
    return _finish(fig,ax,title,'Among past-year OVHcloud or Scaleway users in each zone. Other providers may also be used.',fragile)


def fig_have_vs_want(merged,zone):
    sub=merged[merged.Zone.eq(zone)].set_index('platform')
    fig,ax=_figure((9.4,5.1)); maxval=0; fragile=False
    for i,p in enumerate(cloud.DEFAULT_PLATFORMS):
        if p not in sub.index: continue
        r=sub.loc[p]
        for suffix,offset,color in [('have',-.18,CONTEXT_DARK),('want',.18,HIGHLIGHT)]:
            v=r[f'share_{suffix}']; rel=r[f'reliable_{suffix}']; rel=bool(rel) if pd.notna(rel) else False
            if pd.notna(v): maxval=max(maxval,v); fragile |= not rel
            _bar(ax,i+offset,v,color,rel)
    ax.set_yticks(range(len(cloud.DEFAULT_PLATFORMS)),[cloud.SHORT_LABELS[p] for p in cloud.DEFAULT_PLATFORMS]); ax.invert_yaxis(); ax.set_xlim(0,max(.25,maxval+.12))
    def n(suffix):
        vals=sub[f'n_answered_{suffix}'].dropna(); return int(vals.iloc[0]) if len(vals) else 0
    ax.legend(handles=[Patch(color=CONTEXT_DARK,label=f'Past year · n = {n("have"):,}'),Patch(color=HIGHLIGHT,label=f'Next-year interest · n = {n("want"):,}')],loc='upper center',bbox_to_anchor=(.5,-.025),ncol=2,frameon=False,fontsize=9)
    return _finish(fig,ax,f'Past use vs stated next-year interest · {cloud.ZONE_LABELS_EN[zone]}','Separate question denominators; interest is not a forecast. N/A means no answers.',fragile)


def fig_french_cloud_by_profile(table,dimension,zone):
    fig,ax=_figure((9.4,max(3.2,1.5+len(table)*.48)))
    good=table[table.reliable]; top=good.loc[good.share.idxmax(),'group'] if not good.empty else None
    for i,r in enumerate(table.itertuples()):
        _bar(ax,i,r.share,HIGHLIGHT if r.group==top else CONTEXT,r.reliable,height=.58,label=f'{pct(r.share)} · n = {r.n_answered}')
    ax.set_yticks(range(len(table)),[textwrap.fill(str(g),28) for g in table.group]); ax.invert_yaxis(); ax.set_xlim(0,max(.32,float(table.share.max())+.26))
    title=f'French-provider use by {dimension.lower()} · {cloud.ZONE_LABELS_EN[zone]}'
    return _finish(fig,ax,title,'Past-year question respondents with known profile. Highest observed share highlighted; not a significance claim.',bool((~table.reliable).any()))

# Compact V3 figures. Streamlit supplies the section heading and scope caption.
from matplotlib.colors import LinearSegmentedColormap, PowerNorm
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import Rectangle


def _compact(size):
    fig, ax = _figure(size)
    fig.set_dpi(220)
    ax.tick_params(labelsize=9)
    return fig, ax


def _footer(fig, text, bottom=.13):
    fig.text(.015,.018, textwrap.fill(SOURCE+' '+text, 112), fontsize=7,
             color=CONTEXT_DARK, va='bottom')
    fig.tight_layout(rect=(0,min(bottom,.13),1,1))
    return fig


def fig_adoption_compact(shares, show_ci=False):
    ordered = [p for p in cloud.DEFAULT_PLATFORMS if p in set(shares.platform)]
    fig,ax=_compact((8.5,max(2.2,1.20+.36*len(ordered))))
    n=shares.groupby('Zone').n_answered.first()
    maxval=0
    for i,p in enumerate(ordered):
        sub=shares[shares.platform.eq(p)].set_index('Zone')
        for z,off,c in [(population.FRANCE,-.18,HIGHLIGHT),(population.WESTERN_EUROPE,.18,CONTEXT)]:
            if z not in sub.index:
                ax.text(.005,i+off,'N/A',fontsize=8,va='center',color=CONTEXT_DARK); continue
            r=sub.loc[z]; ci=(r.ci_low,r.ci_high) if show_ci else None
            _bar(ax,i+off,r.share,c,r.reliable,height=.30,ci=ci)
            maxval=max(maxval,r.ci_high if show_ci else r.share)
        if set(population.ZONES).issubset(sub.index):
            gap=(sub.loc[population.FRANCE,'share']-sub.loc[population.WESTERN_EUROPE,'share'])*100
            ax.text(1.015,i,f'{gap:+.1f} pp',transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=9,color=TEXT)
    ax.set_yticks(range(len(ordered)),[cloud.SHORT_LABELS[p] for p in ordered]); ax.invert_yaxis()
    ax.set_xlim(0,max(.16,maxval+.09))
    ax.text(1.015,1.02,'FR − WE',transform=ax.transAxes,fontsize=8,color=CONTEXT_DARK)
    ax.legend(handles=[Patch(color=c,label=f'{cloud.ZONE_LABELS_EN[z]} · n = {int(n.get(z,0)):,}') for z,c in zip(population.ZONES,[HIGHLIGHT,CONTEXT])],loc='upper center',bbox_to_anchor=(.5,-.025),ncol=2,frameon=False,fontsize=8)
    return _footer(fig,'Past-year question respondents; multiple choices. Hatched / N/A: small sample / no answers.' + (' Whiskers: Wilson 95% intervals.' if show_ci else ''),.23)


def fig_ecosystem(table):
    fig,ax=_compact((8.5,2.7))
    colors=[HIGHLIGHT,'#E7A47A','#717780','#DADDE0']
    labels=[]
    for i,z in enumerate(population.ZONES):
        rows=table[table.Zone.eq(z)].set_index('group')
        n=int(rows.n_answered.iloc[0]) if not rows.empty else 0
        labels.append(f'{cloud.ZONE_LABELS_EN[z]}\nn = {n:,}')
        if not n:
            ax.text(.01,i,'No answers',va='center'); continue
        start=0
        for g,c in zip(cloud.ECOSYSTEM_GROUPS,colors):
            r=rows.loc[g]; w=float(r.share)
            ax.barh(i,w,left=start,height=.48,color=c,edgecolor='white',hatch=None if r.reliable else '///')
            if w>=.09:
                ax.text(start+w/2,i,pct(w,1),ha='center',va='center',fontsize=9,fontweight='bold',color='white' if c in [HIGHLIGHT,'#717780'] else TEXT)
            start+=w
    ax.set_yticks(range(2),labels); ax.invert_yaxis(); ax.set_xlim(0,1)
    ax.legend(handles=[Patch(color=c,label=g) for g,c in zip(cloud.ECOSYSTEM_GROUPS,colors)],loc='upper center',bbox_to_anchor=(.5,-.10),ncol=2,frameon=False,fontsize=8)
    return _footer(fig,'All past-year question respondents by region. Five tracked providers only; other technologies may be reported. Hatched: small sample.',.25)


def fig_interest_dumbbell(merged,zone):
    fig,ax=_compact((8.5,3.9)); sub=merged[merged.Zone.eq(zone)].set_index('platform'); maxv=0
    for i,p in enumerate(cloud.DEFAULT_PLATFORMS):
        if p not in sub.index: continue
        r=sub.loc[p]; a,b=r.share_have,r.share_want
        if pd.notna(a) and pd.notna(b): ax.plot([a,b],[i,i],color='#C3C7CC',lw=2,zorder=1)
        for v,c,dy,rel in [(a,CONTEXT_DARK,-.15,r.reliable_have),(b,HIGHLIGHT,.19,r.reliable_want)]:
            if pd.isna(v):
                ax.text(.002,i+dy,'N/A',fontsize=8,color=CONTEXT_DARK,va='center'); continue
            maxv=max(maxv,v)
            good=pd.notna(rel) and bool(rel)
            ax.scatter(v,i,s=48 if dy<0 else 22,marker='o' if dy<0 else 'D',facecolor=c if good else 'white',edgecolor=c,zorder=3)
            ax.annotate(pct(v), (v,i), xytext=(0,5 if dy<0 else -5), textcoords='offset points', ha='center', va='bottom' if dy<0 else 'top', fontsize=8, color=c)
    ax.set_yticks(range(len(cloud.DEFAULT_PLATFORMS)),[cloud.SHORT_LABELS[p] for p in cloud.DEFAULT_PLATFORMS]); ax.set_ylim(len(cloud.DEFAULT_PLATFORMS)-.45,-.5)
    ax.set_xlim(-.025,max(.15,maxv+.06)); ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.xaxis.set_major_locator(plt.MaxNLocator(5)); ax.grid(axis='x',alpha=.15)
    def n(s):
        x=sub[f'n_answered_{s}'].dropna(); return int(x.iloc[0]) if len(x) else 0
    ax.legend(handles=[Line2D([0],[0],marker='o' if s=='have' else 'D',color='none',markerfacecolor=c,markeredgecolor=c,label=f'{l} · n = {n(s):,}') for c,l,s in [(CONTEXT_DARK,'Past year','have'),(HIGHLIGHT,'Next-year interest','want')]],loc='upper center',bbox_to_anchor=(.5,-.14),ncol=2,frameon=False,fontsize=8)
    return _footer(fig,f'{cloud.ZONE_LABELS_EN[zone]} · Separate question bases, not a forecast. Hollow markers: small sample; N/A: no answers.',.23)


def fig_profiles_heatmap(table,dimension):
    groups=[g for g in cloud.PROFILE_DIMENSIONS[dimension][1] if g in set(table.group)]
    fig,ax=_compact((7.2,max(2.5,1.4+len(groups)*.43)))
    cmap=LinearSegmentedColormap.from_list('cloud_orange',['#FFF5EB','#D9480F'])
    norm=PowerNorm(gamma=.65, vmin=0, vmax=1)
    for i,g in enumerate(groups):
        for j,z in enumerate(population.ZONES):
            rows=table[table.group.eq(g)&table.Zone.eq(z)]
            if rows.empty:
                color='#F1F2F4'; label='N/A'; hatch=None; txt=TEXT
            else:
                r=rows.iloc[0]; color=cmap(norm(r.share)) if r.reliable else '#F1F2F4'
                label=f'{pct(r.share)}  ·  n = {int(r.n_answered):,}'; hatch=None if r.reliable else '///'
                txt='white' if r.reliable and norm(r.share)>.65 else TEXT
            ax.add_patch(Rectangle((j-.48,i-.44),.96,.88,facecolor=color,edgecolor='#D4D4D4' if hatch else 'white',hatch=hatch))
            ax.text(j,i,label,ha='center',va='center',fontsize=9,color=txt)
    ax.set_xlim(-.5,1.5); ax.set_ylim(len(groups)-.5,-.5); ax.set_yticks(range(len(groups)),groups)
    ax.set_xticks([0,1],[cloud.ZONE_LABELS_EN[z] for z in population.ZONES]); ax.xaxis.tick_top()
    from matplotlib.cm import ScalarMappable
    scale = fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation='vertical',fraction=.035,pad=.035,ticks=[0,.25,.5,.75,1])
    scale.ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    scale.ax.tick_params(labelsize=7,length=0); scale.outline.set_visible(False)
    return _footer(fig,'Past-year question respondents with known profile. Fixed 0–100% colour scale; grey hatching = small sample; N/A = no answers.',.17)


def adoption_hover_chart(shares):
    """Return data and Vega-Lite spec for Streamlit's native renderer; no UI imports."""
    data = shares.merge(cloud.regional_gaps(shares)[['platform','gap_pp']], on='platform', how='left')
    data['provider'] = [f'{r.label}  ({r.gap_pp:+.1f} pp)' if pd.notna(r.gap_pp) else r.label for r in data.itertuples()]
    data['sample'] = data.reliable.map({True:'At least threshold',False:'Small sample'})
    data['value_label'] = [pct(r.share)+(' †' if not r.reliable else '') for r in data.itertuples()]
    ordered = [data.loc[data.platform.eq(p),'provider'].iloc[0] for p in cloud.DEFAULT_PLATFORMS if p in set(data.platform)]
    regions = [cloud.ZONE_LABELS_EN[z] for z in population.ZONES]
    enc = {'y':{'field':'provider','type':'nominal','sort':ordered,'axis':{'title':None,'labelLimit':240,'labelFontSize':12,'ticks':False,'domain':False}},
           'yOffset':{'field':'zone_en','type':'nominal','sort':regions},
           'x':{'field':'share','type':'quantitative','scale':{'domain':[0,max(.12,float(data.share.max())+.13)],'nice':False},'axis':None},
           'tooltip':[{'field':'label','title':'Provider','type':'nominal'}, {'field':'zone_en','title':'Region','type':'nominal'},
                      {'field':'share','title':'Share','type':'quantitative','format':'.1%'},{'field':'n_selecting','title':'Selected (k)','type':'quantitative','format':',d'},
                      {'field':'n_answered','title':'Question respondents (n)','type':'quantitative','format':',d'}, {'field':'gap_pp','title':'FR − WE (pp)','type':'quantitative','format':'+.1f'},
                      {'field':'ci_low','title':'Wilson lower','type':'quantitative','format':'.1%'},{'field':'ci_high','title':'Wilson upper','type':'quantitative','format':'.1%'},
                      {'field':'sample','title':'Sample','type':'nominal'}]}
    spec={'height':{'step':44},'padding':{'top':8,'right':8,'bottom':8,'left':8},'encoding':enc,
          'layer':[{'mark':{'type':'bar','cornerRadiusEnd':2},'encoding':{'color':{'field':'zone_en','type':'nominal','scale':{'domain':regions,'range':[HIGHLIGHT,CONTEXT]},'legend':{'title':None,'orient':'bottom'}},'opacity':{'condition':{'test':'datum.reliable','value':1},'value':.48}}},
                   {'mark':{'type':'text','align':'left','dx':6,'fontSize':12,'color':TEXT},'encoding':{'text':{'field':'value_label','type':'nominal'}}}],
          'config':{'view':{'stroke':None},'background':'white'}}
    return data,spec


def fig_paired_interest(paired, zone):
    """Matched-response rates on one fixed 0–100% baseline; N/A is not zero."""
    fig,ax=_compact((8.5,2.7))
    for i,p in enumerate(cloud.FRENCH_CLOUDS):
        sub=paired[paired.platform.eq(p)].set_index('group')
        for group,offset,color in [('Past users',-.18,HIGHLIGHT),('No reported past use',.18,CONTEXT_DARK)]:
            if group not in sub.index: continue
            r=sub.loc[group]
            label=f'{pct(r.share)} · {int(r.n_selecting)}/{int(r.n_answered)}'
            _bar(ax,i+offset,r.share,color,r.reliable,height=.30,label=label)
    ax.set_yticks(range(2),cloud.FRENCH_CLOUDS); ax.invert_yaxis(); ax.set_xlim(0,1.23)
    ax.legend(handles=[Patch(color=HIGHLIGHT,label='Past users'),Patch(color=CONTEXT_DARK,label='No reported past use')],loc='upper center',bbox_to_anchor=(.5,-.05),ncol=2,frameon=False,fontsize=8)
    return _footer(fig,f'{cloud.ZONE_LABELS_EN[zone]} · Matched answers to both questions. Hatched: small sample; N/A: no answers. Stated interest, not a forecast.',.23)
