"""Figures and tables, drawn only from 05_Results/results.json."""
import json, os, csv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/..'; R=json.load(open(H+'/05_Results/results.json')); E=R['estimates']
B,O,G,INK='#257de0','#f47230','#8a8a8a','#333333'
plt.rcParams.update({'font.size':8,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':G,'axes.labelcolor':INK,'text.color':INK,'xtick.color':INK,'ytick.color':INK,'pdf.fonttype':42,'legend.frameon':False})
def save(f,n):
    f.savefig(f'{H}/07_Figures/{n}.pdf',bbox_inches='tight'); f.savefig(f'{H}/07_Figures/{n}.svg',bbox_inches='tight'); f.savefig(f'{H}/07_Figures/{n}.tiff',dpi=300,bbox_inches='tight',pil_kwargs={'compression':'tiff_lzw'}); f.savefig(f'{H}/07_Figures/{n}.png',dpi=300,bbox_inches='tight'); plt.close(f)
v=lambda k:100*np.array([E[k]['est'],E[k]['lo'],E[k]['hi']])
def pt(ax,x,y,k,c,mk='o',horiz=False,lab=None):
    e,l,h=v(k); a=dict(color=c,marker=mk,ms=5.5,lw=1.4,label=lab,ls='none')
    ax.errorbar(*((e,y) if horiz else (x,e)),**{('xerr' if horiz else 'yerr'):[[max(e-l,0)],[max(h-e,0)]]},**a)
lab=lambda ax,s:ax.text(-.02,1.06,s,transform=ax.transAxes,fontweight='bold',fontsize=10,ha='right')
# Figure 1
f,(a,b)=plt.subplots(1,2,figsize=(8,3),gridspec_kw=dict(width_ratios=[1.35,1.2],wspace=.85))
o,x=R['n2_distribution']['observed'],R['n2_distribution']['expected']; q=np.arange(3)
b1=a.bar(q-.2,x,.36,color=G,label='Random referral (expected)'); b2=a.bar(q+.2,o,.36,color=B,label='Model referral (observed)')
for bb in (b1,b2):
    for z in bb: a.text(z.get_x()+z.get_width()/2,z.get_height()+15,f'{z.get_height():,.0f}',ha='center',fontsize=6.5)
a.set_xticks(q,['Neither','One','Both']); a.set_xlabel('ECGs referred, of two'); a.set_ylabel('Patients with exactly two ECGs'); a.legend(fontsize=7,loc='upper right',bbox_to_anchor=(1.03,1.03)); a.set_ylim(0,1450); lab(a,'a')
rows=[('margin|0.2|obs','Observed, model referral'),('margin|0.2|exp','Random, same overall rate'),('margin|0.2|S1_recording_count|exp','+ number of ECGs'),('margin|0.2|S2_true_label|exp','+ normal or not'),('margin|0.2|S3_superclass_combination|exp','+ diagnostic combination'),('margin|0.2|S4_age|exp','+ age band'),('margin|0.2|S5_all_recorded|exp','All recorded variables (model)')]
for i,(k,l) in enumerate(rows): pt(b,0,-i-(i>0)*.4,k,B if i==0 else G,'o' if i==0 else 's',True)
b.set_yticks([-i-(i>0)*.4 for i in range(7)],[l for _,l in rows]); b.set_xlim(0,9); b.set_xlabel('Patients with every ECG referred, %'); b.grid(axis='x',color='#e6e6e6',lw=.6); b.set_axisbelow(True); lab(b,'b')
save(f,'figure1_concentration')
# Figure 2
f,(a,b)=plt.subplots(1,2,figsize=(7.2,2.9),gridspec_kw=dict(wspace=.35)); rt=[.05,.1,.2,.3,.4]
for j,(k,n,c,m) in enumerate([('margin','Margin',B,'o'),('ensemble','Ensemble disagreement',O,'^'),('conformal','Conformal',INK,'D')]):
    for i,r in enumerate(rt): pt(a,100*r+(j-1)*.9,0,f'{k}|{r}|obs',c,m,lab=n if i==0 else None)
a.plot([100*r for r in rt],[100*E[f'margin|{r}|exp']['est'] for r in rt],color=G,lw=2,ls='--',label='Random referral'); a.set_xlabel('ECGs referred overall, %'); a.set_ylabel('Patients with every ECG referred, %'); a.legend(fontsize=7,loc='upper left'); a.set_ylim(0); a.set_xticks([5,10,20,30,40]); lab(a,'a')
g=['<1 day','1-7 days','8-30 days','31-365 days','>365 days']
for i,k in enumerate(g):
    pt(b,i-.1,0,f'pair|{k}|p_given_ref',B,'o',lab='First ECG referred' if i==0 else None); pt(b,i+.1,0,f'pair|{k}|p_given_not',G,'s',lab='First ECG not referred' if i==0 else None)
b.set_xticks(range(5),[k.replace(' days','\ndays').replace(' day','\nday').replace('-','–')+f"\n(n={R['counts']['pairs'][k]})" for k in g],fontsize=7); b.set_ylim(0,85); b.set_xlabel('Time from first to second ECG'); b.set_ylabel('Second ECG referred, %'); b.legend(fontsize=7,loc='upper left'); lab(b,'b')
save(f,'figure2_rates_and_time')
# Figure 3
f,(a,b)=plt.subplots(1,2,figsize=(7.6,2.9),gridspec_kw=dict(wspace=.85))
for i,k in enumerate(['never','sometimes','always']):
    e,l,h=v(f'group|{k}|error'); a.bar(i,e,.5,color=B); a.errorbar(i,e,yerr=[[e-l],[h-e]],color=INK,lw=1.2); a.text(i,h+1,f'{e:.1f}%',ha='center',fontsize=7.5)
a.set_xticks(range(3),[f"{n}\n({v(f'group|{k}|share')[0]:.1f}%)" for k,n in zip(['never','sometimes','always'],['Never','Sometimes','Every time'])]); a.set_xlim(-.5,2.75); a.set_xlabel('Patient referred (% of repeat patients)'); a.set_ylabel('ECGs the model would misclassify, %'); lab(a,'a')
names={'A':'Standard','B0':'+ earlier model output','B':'+ earlier clinician label','C':'One referral per patient'}
for i,(k,n) in enumerate(names.items()): pt(b,0,-i,f'policy|{k}|resid_error_repeat',INK if k=='C' else B,'D' if k=='C' else 'o',True)
b.set_yticks([0,-1,-2,-3],[f"{n}\n({v(f'policy|{k}|always')[0]:.1f}% referred every time)" for k,n in names.items()],fontsize=7.5); b.set_ylim(-3.5,.5); b.set_xlim(0,6); b.grid(axis='x',color='#e6e6e6',lw=.6); b.set_axisbelow(True); b.set_xlabel('Errors left unreferred, % of repeat patients\' ECGs'); lab(b,'b')
save(f,'figure3_errors_and_policies')
# tables
def w(n,h,rr): csv.writer(open(f'{H}/08_Tables/{n}.csv','w',newline='')).writerows([h]+rr)
c=lambda k,d=1:'{:.{d}f} ({:.{d}f} to {:.{d}f})'.format(*v(k),d=d)
sc=[('margin','Margin (primary)'),('ensemble','Ensemble disagreement'),('conformal','Conformal'),('logistic_margin','Margin, logistic regression'),('multilabel_set_size','Multi-label set size')]
w('table1_scores',['Score','Observed %','Expected %','Excess, pp','Ratio','Excess after case mix, pp'],[[n]+[c(f'{k}|0.2|{m}') for m in('obs','exp','excess')]+['{est:.2f} ({lo:.2f} to {hi:.2f})'.format(**E[f'{k}|0.2|ratio'])]+[c(f'{k}|0.2|S4_age|resid')] for k,n in sc])
w('table2_policies',['Policy','Every ECG referred, %','Unreferred error in repeat patients, %','Unreferred error in all ECGs, %','ECGs of repeat patients referred, %'],[[names[k]]+[c(f'policy|{k}|{m}',2 if 'resid' in m else 1) for m in('always','resid_error_repeat','resid_error_all','referral_rate_repeat')] for k in names])
w('tableS1_decomposition',['Comparator','Expected %','Residual excess, pp','Share explained vs primary excess, %','Share explained vs S1 residual (post hoc), %'],[[k]+[c(f'margin|0.2|{k}|{m}') for m in('exp','resid','explained')]+([c(f'margin|0.2|{k}|explained_vs_S1')] if k[1]!='1' else ['reference']) for k in ['S1_recording_count','S2_true_label','S3_superclass_combination','S4_age','S5_all_recorded']])
w('tableS2_subgroups',['Group','Observed %','Expected %','Excess, pp'],[[k.split('|')[1]]+[c(f"sub|{k.split('|')[1]}|{m}") for m in('obs','exp','excess')] for k in E if k.startswith('sub|') and k.endswith('|obs')])
w('tableS3_pairs',['Pairs','P(second|first referred) %','P(second|first not) %','Difference, pp'],[[k.split('|')[1]]+[c(f"pair|{k.split('|')[1]}|{m}") for m in('p_given_ref','p_given_not','diff')] for k in E if k.startswith('pair|') and k.endswith('|diff')])
