"""Fill the manuscript template from results.json, so no result is typed by hand where a placeholder exists."""
import json,re,os,csv
H=os.path.dirname(os.path.abspath(__file__))+'/..'; R=json.load(open(H+'/05_Results/results.json')); E=R['estimates']; refs={r['key']:r for r in json.load(open(H+'/01_Literature/references.json'))}
s=open(H+'/09_Manuscript/manuscript_template.md').read()
def md(n):
    r=list(csv.reader(open(f'{H}/08_Tables/{n}.csv'))); return '\n'.join('| '+' | '.join(x)+' |' for x in [r[0],['---']*len(r[0])]+r[1:])
def z(x,d): t=f'{x:.{d}f}'; return t[1:] if float(t)==0 and t[0]=='-' else t
A=[]
def f(m):
    o=f0(m); k=m[1]
    if k not in('TABLE1','TABLE2','REFS'): A.append([f'line {s.count(chr(10),0,m.start())+1}',re.sub(r'\s+',' ',re.sub(r'\{\{.*?\}\}','#',s[max(0,m.start()-60):m.start()]))[-50:],o,'05_Results/results.json',k,''])
    return o
def f0(m):
    k=m[1]
    if k in('TABLE1','TABLE2'): return md({'TABLE1':'table1_scores','TABLE2':'table2_policies'}[k])
    if k=='REFS': return m[0]
    if k[:2]=='m:': return z(100*R['model'][k[2:]],1)
    if k[:2]=='s:': q=R['sensitivity'][k[2:]]; return f"{z(100*q['excess'],1)} points ({z(100*q['lo'],1)} to {z(100*q['hi'],1)})"
    k,_,o=k.partition(':'); d=int(o[-1]) if o and o[-1].isdigit() else 1; c=1 if o.startswith('raw') else 100; e=E[k]
    return f"{z(c*e['lo'],d)} to {z(c*e['hi'],d)}" if 'ci' in o else z(c*e['est'],d)
s=re.sub(r'\{\{(.+?)\}\}',f,s)
order=[]
def cite(m):
    n=[]
    for k in re.findall(r'@(\w+)',m[1]):
        if k not in order: order.append(k)
        n.append(order.index(k)+1)
    return '['+', '.join(map(str,sorted(n)))+']'
s=re.sub(r'\[(@[^\]]+)\]',cite,s)
def ref(k):
    r=refs[k]; a=r['authors']
    if r['doi_or_arxiv'].startswith('arXiv'): a=[f"{x.split()[-1]} {''.join(q[0] for q in x.split()[:-1])}" for x in a]
    a=', '.join(a[:6])+(', et al' if len(a)>6 else ''); loc=''.join([f" {r['year']}",f";{r['volume']}" if r['volume'] else '',f":{r['pages']}" if r['pages'] else ''])
    d=r['doi_or_arxiv']; return f"{a}. {r['title'].rstrip('.')}{'' if r['title'].endswith('?') else '.'} {r['journal'].replace('&amp;','&')}.{loc}. {d if d.startswith('arXiv') else 'doi:'+d}"
s=s.replace('{{REFS}}','\n'.join(f'{i+1}. {ref(k)}' for i,k in enumerate(order)))
open(H+'/09_Manuscript/manuscript.md','w').write(s)
body=s[s.index('## Introduction'):s.index('## Data and code')]; ab=s[s.index('## Abstract')+11:s.index('## Introduction')]
print('abstract',len(ab.split()),'body',len(body.split()),'refs',len(order),'uncited',set(refs)-set(order))

# numbers typed in the text, each checked against saved output
D,C,G=R['data'],R['counts'],R['descriptive_posthoc']; BN={int(r['n']):r for r in csv.DictReader(open(H+'/05_Results/by_recording_count.csv'))}
T=[('repeat patients',2111,D['repeat_patients']),('patients',18869,D['patients']),('ECGs',21799,D['ecgs']),('repeat ECGs',5041,D['repeat_ecgs']),('exactly two ECGs',1590,D['repeat_two_ecgs']),('referred ECGs',4360,R['model']['referred_n']),
('area under curve',.961,round(R['model']['auroc_gb'],3)),('case-mix model AUROC',.733,round(R['model']['rich_model_auroc'],3)),('always referred',155,C['always_referred_repeat_patients']),('expected always referred',67,round(E['margin|0.2|exp']['est']*D['repeat_patients'])),
('always referred, 4 or more ECGs',0,sum(int(BN[n]['all_referred']) for n in BN if n>3)),('patients with 4 or more ECGs',171,sum(int(BN[n]['patients']) for n in BN if n>3)),('two ECGs, both referred',140,int(BN[2]['all_referred'])),('two ECGs, both expected',64,round(float(BN[2]['expected']))),
('two ECGs, one referred',307,R['n2_distribution']['observed'][1]),('two ECGs, one expected',509,round(R['n2_distribution']['expected'][1])),('always referred, no error',63,G['always_referred_no_error']),('all wrong',49,C['all_wrong']),('all wrong and always referred',25,G['all_wrong_and_always_referred']),
('predictions changed',545,G['policy_B_predictions_changed']),('referrals changed',64,G['policy_B_referrals_changed'])]
for n,a,b in T: assert a==b,(n,a,b); A.append(['typed in text',n,a,'05_Results/results.json or by_recording_count.csv','checked by assertion',b])
csv.writer(open(H+'/NUMERICAL_AUDIT.csv','w')).writerows([['location','context','reported','source_file','source_path','raw_value']]+A)
s=re.sub(r'\*\*Figure (\d)\. (.*?)\*\*(.*)',lambda m:f"![**Figure {m[1]}. {m[2]}**{m[3]}](../07_Figures/{dict(zip('123',('figure1_concentration','figure2_rates_and_time','figure3_errors_and_policies')))[m[1]]}.png)",s)
open(H+'/09_Manuscript/manuscript.md','w').write(s); print('audited',len(A))
import subprocess; subprocess.run(['pandoc','manuscript.md','-o','manuscript.docx','--resource-path','.:..'],cwd=H+'/09_Manuscript',check=True)
