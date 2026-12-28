"""Shared loading for P14."""
import ast, os
import numpy as np, pandas as pd
RAW=os.environ.get('P14_RAW','/tmp/claude-0/s/577935697293/scratchpad/raw/s3')
TMP=os.environ.get('P14_TMP','/tmp/claude-0/s/577935697293/scratchpad/p14')
SC=['NORM','MI','STTC','CD','HYP']
def load_meta():
    d=pd.read_csv(f'{RAW}/ptbxl/ptbxl_database.csv',parse_dates=['recording_date'])
    s=pd.read_csv(f'{RAW}/ptbxl/scp_statements.csv',index_col=0)
    dg=s[s.diagnostic==1].diagnostic_class
    d['codes']=d.scp_codes.map(ast.literal_eval)
    d['pattern']=d.codes.map(lambda c:'+'.join(sorted({dg[k] for k in c if k in dg})) or 'none')
    d['n_super']=d.pattern.map(lambda p:0 if p=='none' else p.count('+')+1)
    for c in SC: d[c]=d.pattern.map(lambda p:int(c in p.split('+')))
    d['y']=(d.pattern!='NORM').astype(int)
    d['patient_id']=d.patient_id.astype(int)
    return d.sort_values('ecg_id').reset_index(drop=True)
