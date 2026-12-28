"""Keep trials registered with exactly two arm groups; split by a hash of the NCT number, before any rule is written.
Usage: 02_split.py WORKDIR. Development = hash mod 100 below 15; the rest is the evaluation set."""
import sys, json, gzip, hashlib, glob
W=sys.argv[1]; M=json.load(open(f"{W}/manifest.json")); n=dict(records=0,two_arm=0,development=0,evaluation=0)
F={k:gzip.open(f"{W}/{k}.jsonl.gz","wt",compresslevel=5) for k in("development","evaluation")}; seen=set()
for name,_,h in M["pages"]:
    b=gzip.open(f"{W}/raw/{name}").read(); assert hashlib.sha256(b).hexdigest()==h,name
    for s in json.loads(b)["studies"]:
        i=s["protocolSection"]["identificationModule"]["nctId"]
        if i in seen: continue
        seen.add(i); n["records"]+=1
        if len(s["protocolSection"].get("armsInterventionsModule",{}).get("armGroups",[]))!=2: continue
        n["two_arm"]+=1; k="development" if int(hashlib.sha256(("P20"+i).encode()).hexdigest(),16)%100<15 else "evaluation"
        n[k]+=1; F[k].write(json.dumps(s)+"\n")
for f in F.values(): f.close()
json.dump(n,open(f"{W}/split.json","w")); print(n)
