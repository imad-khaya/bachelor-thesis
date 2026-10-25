"""Presentation only: read approved results, render figures, preserve research files."""
from pathlib import Path
import base64, csv, hashlib, html, io, json, os, sys
from collections import Counter
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'.cache/preliminary_plot_dependencies'))
os.environ['MPLCONFIGDIR'] = str(OUT/'.matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

TEAL, ORANGE, NAVY, GREY = '#087f83', '#c85830', '#162c40', '#607080'
METRICS = {'population_sd':'Population SD','range':'Range','mean_absolute_change':'Mean absolute change','maximum_shift':'Maximum shift'}
EXAMPLES = ['11590681.121810.121810','118488229.39633.39633']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':NAVY,
 'axes.labelcolor':NAVY,'axes.edgecolor':'#cad4da','axes.spines.top':False,'axes.spines.right':False,
 'xtick.color':GREY,'ytick.color':GREY,'figure.facecolor':'white','axes.facecolor':'white',
 'svg.fonttype':'path','savefig.facecolor':'white'})
csv.field_size_limit(10000000)
def read(p):
    with (ROOT/p).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def load(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def main():
    if (OUT/'index.html').exists(): raise SystemExit('Presentation exists; refusing to overwrite.')
    protected = [p for folder in ('data','reports','scripts','.docs') for p in (ROOT/folder).rglob('*') if p.is_file()]
    before = {str(p.relative_to(ROOT)):sha(p) for p in protected}
    print('Source hashes recorded.',flush=True)
    vol = read('data/processed/cga_volatility.csv')
    sums = read('reports/step_8a/group_summaries.csv')
    q2 = read('reports/step_8b/rq2_clustered_mean_comparisons.csv')
    q3 = read('reports/step_8b/rq3_descriptive_discrimination.csv')
    audit = read('.docs/step_2a_ordering_quality.csv')
    m6,m7 = load('.docs/step_6_run.json'),load('.docs/step_7_run.json')
    assert sha(ROOT/'data/processed/cga_scored.csv') == m6['output_sha256']
    assert sha(ROOT/'data/processed/cga_volatility.csv') == m7['output_sha256']
    m8=load('reports/step_8b/run.json')
    for name in ('rq2_clustered_mean_comparisons.csv','rq3_descriptive_discrimination.csv'):
        assert sha(ROOT/'reports/step_8b'/name)==m8['output_sha256'][name]
    assert len(audit)==4188 and len(vol)==3342
    assert Counter(r['label'] for r in vol)=={'stable':1665,'derailed':1677}
    assert (m6['scored_turns'],m6['empty_turns'],m6['truncated_turns'])==(20677,173,332)
    assert len(q2)==len(q3)==8 and all(r['reject_holm_0_05']=='True' and float(r['p_holm'])<.05 for r in q2)
    best=max(q3,key=lambda r:float(r['roc_auc']))
    assert (best['signal'],best['measure'])==('anger','range')
    summary={(r['signal'],r['measure'],r['label']):r for r in sums}
    selected={i:[] for i in EXAMPLES}
    with (ROOT/'data/processed/cga_scored.csv').open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f):
            if r['conversation_id'] in selected: selected[r['conversation_id']].append(r)
    assert [len(selected[i]) for i in EXAMPLES]==[7,5]
    assert all(r['is_empty']=='False' and r['truncated']=='False' for rs in selected.values() for r in rs)
    (OUT/'figures').mkdir(exist_ok=True)
    figures={}; sources={}; checks=[]
    def save(fig,name,source,method):
        fig.text(.045,.035,source+'\n'+method,fontsize=8.5,color=GREY,va='bottom')
        fig.savefig(OUT/'figures'/f'{name}.png',dpi=200)
        buf=io.BytesIO(); fig.savefig(buf,format='svg')
        figures[name]='data:image/svg+xml;base64,'+base64.b64encode(buf.getvalue()).decode()
        sources[name]={'source':source,'method':method}
        plt.close(fig)
    # Pipeline: quantities retain their units; arrows do not imply equal denominators.
    fig,ax=plt.subplots(figsize=(14,4.2)); ax.axis('off')
    stages=[('4,188','Original conversations'),('3,342','Ordering audit retained'),('20,677','Comments scored'),('8','Measures / conversation'),('RQ2 + RQ3','Comparison & evaluation')]
    for j,(v,t) in enumerate(stages):
        x=.095+j*.20
        ax.text(x,.66,v,ha='center',fontsize=24,fontweight='bold',color=TEAL)
        ax.text(x,.42,t,ha='center',fontsize=10)
        if j<4: ax.text(x+.10,.61,'→',ha='center',fontsize=20,color=GREY)
    ax.text(.5,.16,'Two signals × four measures  •  Descriptive summaries → page-clustered tests + Holm → pooled AUC',ha='center',fontsize=11)
    fig.subplots_adjust(left=.04,right=.98,bottom=.23,top=.95)
    save(fig,'01_pipeline','Source: .docs/step_1_cga_inspection.md; Steps 2B, 6, 7 and 8B reports.','Counts refer to conversations or comments as labelled. No new analysis.')
    fig,axes=plt.subplots(1,2,figsize=(13,5.2))
    for ax,title,labels,values,colors,limit in [(axes[0],'Ordering audit',['Retained','Excluded'],[3342,846],[TEAL,'#8a969f'],4188),(axes[1],'Retained groups',['Stable','Derailed'],[1665,1677],[TEAL,ORANGE],2000)]:
        ax.barh(labels,values,color=colors,height=.48); ax.invert_yaxis(); ax.set_xlim(0,limit)
        ax.set_title(title,loc='left',fontweight='bold',pad=18); ax.set_xlabel('Conversations'); ax.grid(axis='x',alpha=.15); ax.set_axisbelow(True)
        for k,v in enumerate(values): ax.text(v+limit*.018,k,f'{v:,}',va='center',fontweight='bold')
    fig.subplots_adjust(left=.10,right=.95,wspace=.42,bottom=.27,top=.83)
    save(fig,'02_dataset','Source: .docs/step_2a_ordering_quality.md; .docs/step_2b_clean_cga.md.','All 846 exclusions occurred at the ordering filter; no later conversation exclusions.')
    fig,axes=plt.subplots(2,2,figsize=(14,8.6))
    for c,cid in enumerate(EXAMPLES):
        rs=selected[cid]; label=rs[0]['label']; color=TEAL if label=='stable' else ORANGE
        vr=next(r for r in vol if r['conversation_id']==cid)
        for row,(signal,field,ylim) in enumerate([('sentiment','polarity',(-1,1)),('anger','anger_score',(0,1))]):
            ax=axes[row,c]; x=[int(r['turn_number']) for r in rs]; y=[float(r[field]) for r in rs]
            ax.plot(x,y,'o-',color=color,lw=2,ms=5,label='Observed score')
            for xx,yy,r in zip(x,y,rs):
                if r['comment_has_personal_attack']=='True': ax.scatter(xx,yy,s=115,marker='D',facecolors='none',edgecolors=NAVY,lw=1.7,label='Annotated attack')
            ax.set_ylim(*ylim); ax.set_xticks(x); ax.set_xlabel('Original turn number'); ax.set_ylabel('Polarity' if row==0 else 'Anger intensity')
            ax.grid(alpha=.15); ax.set_title(f'{label.title()} · {signal.title()}',loc='left',fontweight='bold')
            vals=[float(vr[f'{signal}_{m}']) for m in METRICS]
            ax.text(0,-.31,'SD %.4f   |   Range %.4f   |   MAC %.4f   |   Max shift %.4f'%tuple(vals),transform=ax.transAxes,fontsize=9)
            if c==1 and row==0: ax.legend(loc='lower left',fontsize=8)
    fig.subplots_adjust(left=.08,right=.97,top=.92,bottom=.19,hspace=.85,wspace=.24)
    save(fig,'03_trajectories','Source: data/processed/cga_scored.csv and cga_volatility.csv; example IDs: 11590681.121810.121810 / 118488229.39633.39633.','Selection: first stable and first derailed examples in Step 5. Illustrative, not representative or a matched pair; no smoothing.')
    for signal in ('sentiment','anger'):
        fig,axes=plt.subplots(2,2,figsize=(14,9))
        for ax,(metric,title) in zip(axes.flat,METRICS.items()):
            all_values=[]; stats=[]
            for label,color,style in [('stable',TEAL,'-'),('derailed',ORANGE,'--')]:
                values=np.array([float(r[f'{signal}_{metric}']) for r in vol if r['label']==label])
                x,c=np.unique(values,return_counts=True); y=np.cumsum(c)/len(values)
                assert len(values)==(1665 if label=='stable' else 1677) and y[-1]==1
                assert all(int(n)==int(np.count_nonzero(values<=v)) for v,n in zip(x,np.cumsum(c)))
                ax.step(np.r_[0,x],np.r_[0,y],where='post',color=color,ls=style,lw=1.8,label=label.title())
                all_values.extend(x); s=summary[signal,metric,label]
                stats.append(f"{label.title()}: mean {float(s['mean']):.4f} · median {float(s['median']):.4f}")
                checks.append({'signal':signal,'measure':metric,'label':label,'ecdf_all_values_checked':True,'n':len(values)})
            ax.set_xlim(0,max(all_values)*1.03); ax.set_ylim(0,1.02); ax.set_title(title,loc='left',fontweight='bold')
            ax.set_xlabel(f'{signal.title()} volatility (original units)'); ax.set_ylabel('Fraction at or below value')
            ax.set_yticks([0,.25,.5,.75,1]); ax.grid(alpha=.16); ax.legend(loc='lower right',fontsize=9)
            ax.text(0,-.32,'\n'.join(stats),transform=ax.transAxes,fontsize=9,linespacing=1.6)
        fig.suptitle(f'{signal.title()} volatility · full distributions',x=.07,ha='left',fontsize=18,fontweight='bold')
        fig.subplots_adjust(left=.07,right=.97,top=.91,bottom=.19,hspace=.82,wspace=.23)
        save(fig,f'04_{signal}_ecdf','Source: data/processed/cga_volatility.csv; reports/step_8a/group_summaries.csv.','Step 8A ECDF convention; all observations, no bins or smoothing. Shared group axes within panels; panel scales differ.')
    fig,ax=plt.subplots(figsize=(13,7)); names=[]
    for i,r in enumerate(q3):
        v=float(r['roc_auc']); isbest=r is best
        color=TEAL if r['signal']=='sentiment' else ORANGE
        ax.scatter(v,i,s=115 if isbest else 65,color=color,edgecolor=NAVY if isbest else color,zorder=3)
        ax.text(v-.018 if isbest else v+.018,i,f'{v:.4f}'+(' · highest observed' if isbest else ''),ha='right' if isbest else 'left',va='center',fontsize=10,fontweight='bold' if isbest else 'normal')
        names.append(r['signal'].title()+' · '+METRICS[r['measure']])
    ax.set_yticks(range(8),names); ax.invert_yaxis(); ax.set_xlim(0,1); ax.set_xticks(np.arange(0,1.01,.1)); ax.axvline(.5,color=GREY,ls='--',lw=1)
    ax.grid(axis='x',alpha=.15); ax.set_xlabel('Pooled ROC AUC · higher original volatility indicates derailment')
    ax.set_title('Anger range has the highest observed AUC',loc='left',fontsize=17,fontweight='bold',pad=22)
    fig.subplots_adjust(left=.30,right=.97,top=.85,bottom=.22)
    save(fig,'06_auc','Source: reports/step_8b/rq3_descriptive_discrimination.csv.','0.5 = no ranking advantage. Ties count as half. No AUC comparison tests or intervals; not accuracy or prospective prediction.')
    cols=['Signal / measure','Mean Δ','Cluster SE','Raw p','Holm p','Rank-biserial']
    cells=[]
    for a,b in zip(q2,q3):
        assert (a['signal'],a['measure'])==(b['signal'],b['measure'])
        cells.append([a['signal'].title()+' / '+METRICS[a['measure']],f"{float(a['mean_difference']):+.6f}",f"{float(a['clustered_standard_error']):.6f}",f"{float(a['p_raw']):.4e}",f"{float(a['p_holm']):.4e}",f"{float(b['rank_biserial']):+.6f}"])
    fig,ax=plt.subplots(figsize=(15,6)); ax.axis('off')
    table=ax.table(cellText=cells,colLabels=cols,cellLoc='left',colLoc='left',colWidths=[.34,.12,.12,.14,.14,.14],bbox=[0,.04,1,.85]); table.auto_set_font_size(False); table.set_fontsize(10)
    for (r,c),cell in table.get_celld().items():
        cell.set_edgecolor('white'); cell.set_facecolor(NAVY if r==0 else ('#eef5f5' if r%2 else '#f6f7f8'))
        if r==0: cell.get_text().set_color('white')
    ax.set_title('All eight mean differences pass Holm correction',loc='left',fontsize=18,fontweight='bold')
    fig.subplots_adjust(left=.035,right=.965,top=.87,bottom=.23)
    save(fig,'05_statistics','Source: reports/step_8b/rq2_clustered_mean_comparisons.csv and rq3_descriptive_discrimination.csv.','Δ = derailed − stable. Page-clustered SE; t(df=1,700), two-sided; Holm over 8 tests, α=0.05. Rank-biserial is descriptive.')
    print('Seven figures rendered; creating standalone dashboard.',flush=True)
    def image(name,alt):
        return f'<figure><button class="chart" aria-label="Enlarge {html.escape(alt)}"><img src="{figures[name]}" alt="{html.escape(alt)}"></button><figcaption>{html.escape(sources[name]["source"])}<br>{html.escape(sources[name]["method"])}</figcaption></figure>'
    def section(i,title,lead,body):
        return f'<section id="s{i}"><div class="eyebrow">{i:02d} / RESEARCH WALKTHROUGH</div><h2>{title}</h2><p class="lead">{lead}</p>{body}</section>'
    sections=[]
    sections.append(section(1,'From discussions to measurable variation','One conversation is the unit of comparison. Every retained conversation contributes equally.',image('01_pipeline','Research pipeline')+'<div class="note">Retrospective analysis · Full conversations, including personal-attack turns · No classifier trained</div>'))
    sections.append(section(2,'What entered the analysis?','The ordering audit removed uncertain sequences before emotion scoring.',image('02_dataset','Retained, excluded and outcome group counts')+'''<div class="cards"><article><b>20,850</b><span>comments retained</span></article><article><b>20,677</b><span>comments scored</span></article><article><b>173</b><span>empty comments kept, unscored</span></article><article><b>332</b><span>scored inputs truncated to 512 tokens</span></article></div><p class="small">Source: Step 6 report and run metadata. Truncated inputs are included among scored comments; they are not exclusions.</p><details><summary>Why were 846 conversations excluded?</summary><p>The approved audit found missing reply targets (588 conversations), ambiguous timestamp ties (249), or self-replies (78). Reasons overlap and must not be added together. Section headings were omitted from comment trajectories. No further conversations were excluded in Steps 6–8B.</p><p>Source: .docs/step_2a_ordering_quality.md and step_2b_clean_cga.md.</p></details>'''))
    sections.append(section(3,'Two signals. Four views of variation.','Emotion level and emotion variability answer different questions.', '''<div class="two"><article class="panel"><h3>Sentiment polarity</h3><p>P(positive) − P(negative), from −1 to +1.<br>Estimates positive–negative tone.</p></article><article class="panel"><h3>Anger intensity</h3><p>Raw regression output; intended scale 0–1.<br>Estimates anger intensity, not its probability.</p></article></div>'''+image('03_trajectories','Actual stable and derailed sentiment and anger trajectories')+'''<div class="cards formulas"><article><h3>SD</h3><code>√[Σ(x − μ)² / n]</code><p>Spread around the mean.</p></article><article><h3>Range</h3><code>max(x) − min(x)</code><p>Distance between extremes.</p></article><article><h3>MAC</h3><code>Σ|xᵢ − xᵢ₋₁| / (n−1)</code><p>Mean absolute consecutive change.</p></article><article><h3>Maximum shift</h3><code>max|xᵢ − xᵢ₋₁|</code><p>Largest absolute consecutive change.</p></article></div><p class="small">Formulas: Step 7. μ = mean score; n = scored turns. SD/range ignore order; MAC/max shift use consecutive scored turns. Absolute changes do not indicate direction.</p><details><summary>Example selection and scoring rules</summary><p>Approved selection: first stable and first derailed examples already shown in Step 5. IDs: 11590681.121810.121810 (7 turns) and 118488229.39633.39633 (5 turns). These are illustrative, not representative or a matched pair. Neither has empty or truncated turns. Diamond markers indicate existing personal-attack annotations.</p><p>Model scores and displayed volatility values are read from the full Step 6 and Step 7 outputs. Full-dataset trajectories omit unscored turns and bridge 134 gaps. No interpolation, rescaling or speaker separation was used. Pinned model identities are listed in the methods section below.</p></details>'''))
    sections.append(section(4,'Higher averages, overlapping distributions','Derailed conversations have higher means and medians on all eight measures.', '<div class="note">How to read an ECDF: at y = 0.75, 75% of the group is at or below x. A curve farther right at the same fraction indicates higher values.</div>'+image('04_sentiment_ecdf','Four sentiment ECDF comparisons')+image('04_anger_ecdf','Four anger ECDF comparisons')+'<p>The middle 50% intervals overlap for every measure. A higher average does not mean every derailed conversation is more volatile than every stable conversation.</p>'))
    rows=''.join('<tr>'+''.join(f'<td>{html.escape(v)}</td>' for v in row)+'</tr>' for row in cells)
    tablehtml='<div class="tablewrap"><table><caption>Existing Step 8B results · values rounded for display</caption><thead><tr>'+''.join(f'<th>{c}</th>' for c in cols)+'</tr></thead><tbody>'+rows+'</tbody></table></div>'
    sections.append(section(5,'Mean differences survive multiple-testing correction','All eight comparisons meet the approved Holm-adjusted threshold of 0.05.', tablehtml+'''<p class="small">Source: reports/step_8b/rq2_clustered_mean_comparisons.csv and rq3_descriptive_discrimination.csv. Mean Δ = derailed − stable, in original units. Full-precision source values are embedded in this HTML.</p><div class="two"><article class="panel"><h3>Inference about means</h3><p>Intercept + label OLS. Standard errors clustered by 1,701 pages. Finite-sample correction; two-sided t tests with 1,700 degrees of freedom. Holm correction across eight tests.</p></article><article class="panel"><h3>Effect size is a separate quantity</h3><p>Rank-biserial describes rank separation. Raw p evaluates the mean contrast; Holm p adjusts for eight tests. Neither p-value measures the size or usefulness of a difference.</p></article></div><div class="note">Sentiment MAC: Holm p = 0.0455, but AUC = 0.5232. A significant mean difference can coexist with little ranking separation.</div><details><summary>Exact statistical convention</summary><p>All 3,342 conversations retain equal weight. Cluster covariance multiplier: G/(G−1) × (N−1)/(N−k), with G=1,701, N=3,342 and k=2. No additional predictors. Rank-biserial = 2 × AUC − 1; these two statistics convey the same ordering.</p></details>'''))
    sections.append(section(6,'Anger range leads the observed AUC comparison','An ordering of point estimates, not a test of superiority.',image('06_auc','Eight observed ROC AUC values')+f'''<div class="cards"><article><b>{float(best['roc_auc']):.4f}</b><span>anger range · observed AUC</span></article><article><b>{float(best['rank_biserial']):.4f}</b><span>unpaired rank-biserial</span></article></div><p>AUC compares all derailed–stable combinations, giving ties half credit. Higher original volatility points toward derailment.</p><div class="note warning">AUC is not classification accuracy. No AUC difference tests or confidence intervals were calculated. This does not demonstrate out-of-sample performance or prediction before an attack.</div>'''))
    sections.append(section(7,'What can we conclude?','Measured variation is associated with outcome labels in this retained corpus.', '''<div class="rq"><article><span>RQ1 · DEFINITION</span><h3>Variation across ordered emotion scores</h3><p>Two trajectories and four complementary measures provide a reproducible operational definition.</p></article><article><span>RQ2 · GROUP DIFFERENCES</span><h3>Higher average volatility in derailed discussions</h3><p>All eight mean contrasts remain significant with page clustering and Holm correction. Distributions still overlap.</p></article><article><span>RQ3 · DISCRIMINATION</span><h3>Anger range has the highest observed AUC</h3><p>AUC ≈ 0.794 in this dataset. Statistical superiority and future prediction remain unestablished.</p></article></div><div class="two"><article class="panel"><h3>Supported finding</h3><p>All four anger measures have higher observed AUCs than all four sentiment measures.</p></article><article class="panel"><h3>Possible interpretation</h3><p>Anger variation may relate more directly to personal attacks than broad sentiment. Attack inclusion and model behavior could also contribute. These explanations were not tested.</p></article></div><h3>Limits to carry into the thesis discussion</h3><div class="limits"><p><strong>Attack turns included.</strong> Retrospective association, not an early-warning evaluation or causal result.</p><p><strong>Model domain.</strong> Tweet-trained models applied to Wikipedia. Sarcasm errors and anger calibration remain concerns.</p><p><strong>Ordering filter.</strong> 846 exclusions; random loss is not established. Results concern the retained corpus.</p><p><strong>Conversation length.</strong> More turns can create more opportunities for extremes. No length adjustment was applied.</p><p><strong>Matched conversations.</strong> 1,394 complete pairs; 554 unmatched. This is not a within-pair or within-page effect estimate.</p><p><strong>Page dependence.</strong> Clustering covers known pair links but assumes independent pages. Cross-page speakers were not assessed.</p><p><strong>Missing and shortened inputs.</strong> 173 empty turns, 134 bridged gaps, 332 truncated inputs.</p><p><strong>Different scales.</strong> Raw sentiment and anger variation are not interchangeable amounts of emotion.</p></div><p class="small">Sources: .docs/step_9_interpretation.md; step_8b_dependence_review.md; Steps 5–8B reports.</p>'''))
    css='''*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:85px}body{margin:0;background:#f4f5f2;color:#162c40;font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}header{background:#162c40;color:white;padding:65px max(6vw,24px) 52px}header .eyebrow{color:#99d2d0}h1{font-size:clamp(34px,4.2vw,62px);line-height:1.08;letter-spacing:-2px;max-width:1050px;margin:18px 0}header p{max-width:830px;color:#c4d3dd;font-size:20px}nav{position:sticky;top:0;z-index:5;background:#fffffff5;border-bottom:1px solid #dce3e5;display:flex;gap:22px;padding:15px 5vw;overflow:auto;align-items:center}nav a{color:#354b5d;text-decoration:none;font-size:13px;white-space:nowrap;font-weight:650}nav a:hover{color:#087f83}main{max-width:1250px;margin:auto;padding:0 24px}section{padding:64px 0 50px;border-bottom:1px solid #d9e1e4}.eyebrow{font-size:12px;letter-spacing:2px;font-weight:750;color:#087f83}h2{font-size:clamp(26px,3vw,39px);line-height:1.18;letter-spacing:-1px;margin:13px 0}h3{font-size:19px;line-height:1.35;margin:0 0 10px}.lead{font-size:20px;color:#607080;max-width:950px;margin:0 0 28px}figure{margin:25px 0;background:white;border:1px solid #e1e6e8;border-radius:14px;padding:12px 12px 16px}.chart{display:block;width:100%;background:white;border:0;cursor:zoom-in;padding:0}.chart img{display:block;width:100%;height:auto}figcaption{font-size:11px;color:#607080;padding:0 16px;overflow-wrap:anywhere}.cards{display:flex;gap:14px;margin:22px 0;flex-wrap:wrap}.cards article{flex:1;min-width:190px;background:white;border:1px solid #dce5e6;padding:23px;border-radius:10px}.cards b{font-size:35px;display:block;color:#087f83;line-height:1.3}.cards span{font-size:13px;display:block;color:#607080}.two{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:24px 0}.panel{background:#eaf0f1;padding:25px;border-radius:10px}.panel p{margin:0;font-size:16px}.note{padding:18px 23px;background:#e4f0ed;border-left:4px solid #087f83;border-radius:0 8px 8px 0;font-size:16px}.warning{background:#fff0e8;border-color:#c85830}.small{font-size:12px;color:#607080}details{border:1px solid #d5dfe2;border-radius:8px;padding:16px 22px;margin:20px 0}summary{cursor:pointer;font-size:15px;font-weight:650}details p{font-size:14px}.formulas p{font-size:14px}.formulas code{font-size:13px}.tablewrap{overflow:auto;background:white;padding:16px;border-radius:12px}table{border-collapse:collapse;width:100%;font-size:12px;white-space:nowrap;font-variant-numeric:tabular-nums}caption{text-align:left;padding:5px 0 15px;color:#607080}th{background:#162c40;color:white;text-align:left;font-size:12px}td,th{padding:13px 11px}tbody tr:nth-child(even){background:#edf3f3}td:first-child{font-weight:650}.rq{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:28px 0}.rq article{background:#162c40;color:white;border-radius:12px;padding:25px}.rq span{font-size:11px;letter-spacing:1px;color:#9bd2cf}.rq h3{margin-top:16px}.rq p{font-size:15px;color:#d5e1e6}.limits{display:grid;grid-template-columns:1fr 1fr;gap:4px 35px}.limits p{font-size:15px}footer{padding:36px 0 60px;color:#607080;font-size:13px}dialog{max-width:96vw;max-height:96vh;padding:15px;border:0;border-radius:12px}dialog::backdrop{background:#102438c9}dialog img{display:block;max-width:90vw;max-height:82vh}dialog button{padding:8px 18px;border:1px solid #cad4da;background:white;border-radius:5px;cursor:pointer}a{color:#087f83}button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #c85830;outline-offset:3px}@media(max-width:760px){.two,.rq,.limits{grid-template-columns:1fr}header{padding-top:40px}nav{gap:16px}section{padding:40px 0}.cards article{min-width:140px}main{padding:0 16px}}@media print{nav,dialog{display:none}body{background:white;font-size:12px}header{padding:20px;background:white;color:#162c40}header p{color:#607080}section{break-before:page;padding:20px 0}figure{break-inside:avoid}details{display:none}.lead{font-size:15px}h1{font-size:32px}}'''
    nav=''.join(f'<a href="#s{i}">{i:02d} {label}</a>' for i,label in enumerate(['Pipeline','Dataset','Measures','Distributions','Statistics','AUC','Conclusions'],1))
    methods=f'''<details><summary>Source register & pinned model details</summary><p>Every figure includes a source and methods note. Full source hashes, presentation validation and PNGs accompany this file. The HTML itself embeds all chart images and the saved numerical results; it needs no network or server.</p><p>Sentiment: {m6['sentiment_model']}<br>Revision: {m6['sentiment_revision']}<br>Anger: {m6['anger_model']}<br>Revision: {m6['anger_revision']}</p><p>Thesis proposal: .docs/bachelor_thesis-1.pdf, Sections 1.4 and 1.7–1.9. Statistical settings and limitations: .docs/step_8b_statistical_evaluation.md. Interpretation: .docs/step_9_interpretation.md.</p></details>'''
    script='''document.querySelectorAll('.chart').forEach(b=>b.addEventListener('click',()=>{const img=b.querySelector('img');document.querySelector('#zoom img').src=img.src;document.querySelector('#zoom img').alt=img.alt;document.querySelector('#zoom').showModal()}));document.querySelector('#close').onclick=()=>document.querySelector('#zoom').close();'''
    doc='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Emotional Volatility · Thesis Results</title><style>'+css+'</style></head><body><header><div class="eyebrow">BACHELOR THESIS / SUPERVISOR WALKTHROUGH</div><h1>Emotional Volatility<br>& Conversational Stability</h1><p>A Comparative Analysis of Variability Metrics</p><p style="font-size:14px">Imad Khaya · Completed CGA analysis · 5–10 minute walkthrough</p></header><nav aria-label="Sections">'+nav+'</nav><main>'+''.join(sections)+methods+'<footer>Existing results, presented visually. No new inferential analyses.<br>Click a chart to enlarge it. Escape closes the enlarged view. Browser print is supported.</footer></main><dialog id="zoom"><button id="close">Close</button><img alt="Enlarged chart"></dialog><script type="application/json" id="saved-results">'+json.dumps({'rq2':q2,'rq3':q3,'group_summaries':sums})+'</script><script>'+script+'</script></body></html>'
    (OUT/'index.html').write_text(doc,encoding='utf-8')
    # Verify serialization and visible numeric values against the existing outputs.
    for row in cells:
        assert all(html.escape(v) in doc for v in row)
    assert json.loads(doc.split('id="saved-results">')[1].split('</script>')[0])['rq3']==q3
    assert 'https://' not in doc and 'http://' not in doc
    after={str(p.relative_to(ROOT)):sha(p) for p in protected}
    assert before==after,'A protected research file changed.'
    validation={'status':'PASS','scope':'Presentation validation only; no new inferential analyses',
      'examples':EXAMPLES,'selection_rule':'First stable and first derailed examples in Step 5, explicitly approved',
      'counts_and_input_hashes_match':True,'statistics_display_matches_saved_csvs':True,'embedded_results_roundtrip':True,
      'ecdf_checks':checks,'protected_files_before':before,'protected_files_after':after,
      'figure_sources':sources,'versions':{'python':sys.version,'matplotlib':matplotlib.__version__,'numpy':np.__version__},
      'output_sha256':{str(p.relative_to(OUT)):sha(p) for p in [OUT/'index.html',*sorted((OUT/'figures').glob('*.png'))]},
      'visual_review':'Recorded separately in .docs/supervisor_presentation.md after rendering review'}
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2),encoding='utf-8')
    (OUT/'README.md').write_text('''# Supervisor presentation

Double-click `index.html`, or open it in Edge, Chrome or Firefox. No server, installation or internet connection is needed. The HTML embeds every chart and can be copied on its own.

Follow the seven numbered sections for a 5–10-minute walkthrough. Click a chart to enlarge it; press Escape or Close to return. Expand method notes if questions arise. Browser printing is supported.

`figures/` contains seven presentation-ready PNGs (200 dpi), including a standalone statistical table. Each includes source and methods notes. The two ECDF figures show all observations with the approved Step 8A convention. Example trajectories reuse the first stable and first derailed examples from Step 5, as approved; they are not representative or matched examples.

`validation.json` records source hashes, count checks, all 16 ECDF checks, and numeric display checks. The presentation adds no statistical tests, estimates or confidence intervals. All original research files are preserved.

`build_dashboard.py` is presentation-only code, separate from the research scripts. From the project root, run `.\\.venv\\Scripts\\python.exe -B presentation/supervisor_dashboard/build_dashboard.py` in the existing environment with `.cache/preliminary_plot_dependencies` available. It refuses to overwrite an existing `index.html`. No rerun is needed to view the dashboard.
''',encoding='utf-8')
    print('Dashboard complete; all presentation checks passed.',flush=True)
if __name__=='__main__': main()
