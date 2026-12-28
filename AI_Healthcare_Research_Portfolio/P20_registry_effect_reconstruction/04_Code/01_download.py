"""Download the dated ClinicalTrials.gov snapshot (API v2). Usage: 01_download.py WORKDIR
Pages are stored gzipped as received; SHA-256 of each page body goes to manifest.json. One request per second at most."""
import sys, os, json, gzip, hashlib, time, urllib.request, urllib.parse, datetime
W=sys.argv[1]; R=f"{W}/raw"; os.makedirs(R,exist_ok=True); B="https://clinicaltrials.gov/api/v2/"
FILTER=("AREA[StudyType]INTERVENTIONAL AND AREA[OverallStatus]COMPLETED AND AREA[HasResults]true "
        "AND AREA[DesignAllocation]RANDOMIZED AND AREA[DesignInterventionModel]PARALLEL")
FIELDS="|".join(["protocolSection.identificationModule","protocolSection.statusModule","protocolSection.sponsorCollaboratorsModule.leadSponsor.class",
 "protocolSection.conditionsModule","protocolSection.designModule","protocolSection.armsInterventionsModule","protocolSection.outcomesModule",
 "resultsSection.participantFlowModule","resultsSection.outcomeMeasuresModule","resultsSection.moreInfoModule.limitationsAndCaveats","hasResults"])
def get(u):
    for k in range(6):
        try:
            q=urllib.request.Request(u,headers={"User-Agent":"research-client/1.0","Accept-Encoding":"gzip"}); r=urllib.request.urlopen(q,timeout=180); b=r.read()
            return gzip.decompress(b) if r.headers.get("Content-Encoding")=="gzip" else b
        except Exception as e: err=e; time.sleep(5*(k+1))
    raise SystemExit(f"{u}: {err}")
v0=json.loads(get(B+"version")); M=dict(version_start=v0,started=datetime.datetime.now(datetime.timezone.utc).isoformat(),filter=FILTER,fields=FIELDS,pages=[])
tok=None; n=0; i=0
while True:
    q={"filter.advanced":FILTER,"fields":FIELDS,"pageSize":250,"countTotal":"true"}
    if tok: q["pageToken"]=tok
    t=time.time(); b=get(B+"studies?"+urllib.parse.urlencode(q)); d=json.loads(b)
    if i==0: M["total"]=d["totalCount"]
    gzip.open(f"{R}/p{i:04d}.json.gz","wb",6).write(b); n+=len(d["studies"]); M["pages"].append([f"p{i:04d}.json.gz",len(d["studies"]),hashlib.sha256(b).hexdigest()])
    print(i,n,len(b)>>20,flush=True); tok=d.get("nextPageToken"); i+=1
    if not tok: break
    time.sleep(max(0,1.1-(time.time()-t)))
M.update(version_end=json.loads(get(B+"version")),finished=datetime.datetime.now(datetime.timezone.utc).isoformat(),records=n)
json.dump(M,open(f"{W}/manifest.json","w"),indent=1); print("done",n)
