"""Independent Trans PULSE Canada verification. Reads public exports only.

Run with build/venv/Scripts/python.exe -B tests/verify_canada.py. No workbench
module, network, participant records or model service are required.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from docx import Document
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
from scipy.stats import binomtest, chi2_contingency, norm, pearsonr
from scipy.stats.contingency import odds_ratio, relative_risk

out = Path(__file__).resolve().parents[1]/"validation"/"canada"
src = out/"PMC8979617.xml"
checks = []


def read(name):
    return json.loads((out/name).read_text("utf-8-sig"))


def sheet(name):
    with (out/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, context):
    if not ok:
        raise AssertionError(context)


def check(label, got, expected, rel=5.2e-5):
    value, reference = float(got), float(expected)
    require(math.isclose(value, reference, rel_tol=rel, abs_tol=1e-14), (label, got, reference))
    checks.append([label, got, reference, abs(value-reference), rel, "PASS"])


def line(label, actual, expected, rel=5.2e-5):
    for i,(got,ref) in enumerate(zip(actual, expected, strict=True), 1):
        check(f"{label} / {i}", got, ref, rel)


def prop(y,n,level=.95):
    bounds = binomtest(int(y), int(n)).proportion_ci(level, method="wilson")
    return np.array([y/n, *bounds])


def difference(a,n,b,m,level):
    pa,la,ha = prop(a,n,level)
    pb,lb,hb = prop(b,m,level)
    return np.array([pa-pb, pa-pb-np.linalg.norm([pa-la,hb-pb]),
                     pa-pb+np.linalg.norm([ha-pa,pb-lb])])


def rank_model(y, n):
    # Solve two profiled likelihood equations in uncentred, cumulative-rank
    # coordinates. Differentiate endpoint contrasts numerically.
    rank = (np.cumsum(n)-n/2)/sum(n)
    def intercept(slope):
        return brentq(lambda b: np.dot(n,expit(b+slope*rank))-y.sum(), -60.,60.,xtol=1e-14)
    def residual(slope):
        return rank@(y-n*expit(intercept(slope)+slope*rank))
    slope = brentq(residual,-30.,30.,xtol=1e-14)
    beta = np.array([intercept(slope),slope])
    prob = expit(beta[0]+beta[1]*rank)
    design = np.c_[np.ones(len(n)),rank]
    cov = np.linalg.inv(design.T@np.diag(n*prob*(1-prob))@design)
    def outputs(b):
        low,high = b[0],b.sum()
        p,q = expit([low,high])
        return np.array([low, high, 100*(q-p), math.log(q/p)])
    estimate = outputs(beta)
    h = 2e-5*np.eye(2)
    jac = np.column_stack([(outputs(beta+v)-outputs(beta-v))/4e-5 for v in h])
    se = np.sqrt(np.diag(jac@cov@jac.T))
    intervals = np.column_stack([estimate,*norm.interval(.95,loc=estimate,scale=se)])
    intervals[:2] = expit(intervals[:2])
    intervals[3] = np.exp(intervals[3])
    return intervals


def cell_text(c):
    return "".join(c.itertext())


xml = ET.parse(src)
doi = xml.findtext(".//article-id[@pub-id-type='doi']")
pmcid = xml.findtext(".//article-id[@pub-id-type='pmcid']")
require((doi,pmcid)==("10.1016/j.pmedr.2022.101789","PMC8979617"),"Article identity")
tabs = xml.findall(".//table-wrap")
require([t.get("id") for t in tabs]==["t0005","t0010"],"Article tables")
foot = cell_text(tabs[0].find("table-wrap-foot"))
require("Frequencies (N) are unweighted" in foot and "proportions (%) are weighted" in foot, "Count scale")
t = {i:[cell_text(c).strip() for c in tr] for i,tr in enumerate(tabs[0].findall("./table/tbody/tr"),1)}
headers = tabs[0].findall("./table/thead/tr")
margin = [int(re.search(r"N\s*=\s*(\d+)",cell_text(c))[1]) for c in headers[0]]
require(margin==[689,185,504] and t[45][1]=="185" and t[44][1]=="504", "Cohort totals")
require([cell_text(headers[1][k]) for k in [1,3,5]]==["N"]*3, "Use unweighted counts")
conflicts = []
for i,row in t.items():
    if len(row)==7 and all(row[k].isdigit() for k in [1,3,5]):
        total,yes,no = [int(row[k]) for k in [1,3,5]]
        if total != yes+no:
            conflicts.append(dict(table=1,row=i,printed_total=total,parts=[yes,no],sum_of_parts=yes+no,
                                  difference=total-yes-no,used=False))
require([(x["row"],x["difference"]) for x in conflicts]==[(12,9),(13,-9)],"Inconsistent row margins")
education = [21,22,23]
mental = [42,41]
require(t[20][0]=="Education Level" and t[40][0]=="Self-Rated Mental Health","Source sections")
require([t[i][0] for i in education]==["High school or less","Some college, university, CEGEPb",
                                        "College, university, CEGEPb degree"],"Education coding")
require([t[i][0] for i in mental]==["Fair-poor","Excellent-good"],"Mental health coding")
for rows in [education,mental]:
    require([sum(int(t[i][k]) for i in rows) for k in [1,3,5]]==margin, "Group margins")
labels = ["High school or less","Some postsecondary","Postsecondary degree"]
y,n = np.array([[int(t[i][3]),int(t[i][1])] for i in education]).T
(a,na),(b,nb) = [(int(t[i][3]),int(t[i][1])) for i in mental]
N,Y,_ = margin
overall = prop(Y,N)
equity = rank_model(y,n)
info = read("analysis.json")
runs = info["runs"]
require((info["doi"],info["pmcid"])==(doi,pmcid),"Workspace source")
data = sheet("source-cells.csv")
cells = [dict(zip(data[0],r,strict=True)) for r in data[1:]]
raw = []
for j,tab in enumerate(tabs,1):
    head_n = len(tab.findall("./table/thead/tr"))
    for i,tr in enumerate(tab.findall("./table/tbody/tr"),1):
        col = 1
        for c in tr:
            span = int(c.get("colspan","1"))
            raw.append((pmcid,doi,j,tab.get("id"),1,i,i+head_n,col,int(c.get("rowspan","1")),span,cell_text(c)))
            col += span
require(len(raw)==304,"Physical body cell count")
for pos,(source,r) in enumerate(zip(raw,cells,strict=True),1):
    text = r["raw_text"]
    if "raw_text" in r["escaped_fields"].split():
        text = text.removeprefix("'")
    actual = (r["pmcid"],r["doi"],int(r["table"]),r["table_id"],int(r["grid"]),int(r["row"]),
              int(r["source_row"]),int(r["column"]),int(r["rowspan"]),int(r["colspan"]),text)
    require(source==actual, ("Physical XML cell",pos,source,actual))

sample = info["sample"]
for label,row,events,total in zip(labels,sample["table"][1:],y,n,strict=True):
    require(row[0]==label,"Education group label")
    line("Sample "+label,row[1:],[total,events,*prop(events,total)],1e-12)
for label,point,events,total in zip(labels,sample["points"],y,n,strict=True):
    require(point[0]==label,"Chart group label")
    line("Chart "+label,point[1:],prop(events,total),1e-12)


def table(k):
    return runs[k]["table"][1:]


# Construct binary scores by class counts only. No participant records are used.
score = np.repeat(np.arange(1.,4.),n)
response = np.concatenate([np.repeat([1.,0.],[j,k-j]) for j,k in zip(y,n)])
z = math.sqrt(N-1)*pearsonr(score,response).statistic
trend = table("trend")
line("Trend score",[trend[0][1],trend[0][4],trend[1][1]],[z,2*norm.cdf(-abs(z)),z*z])
design = np.c_[np.ones(N),score]
slope_weights = np.linalg.pinv(design)[1]
slope = 100*(slope_weights@response)
centred = response-np.repeat(y/n,n)
slope_se = 100*np.linalg.norm(slope_weights*centred*np.repeat(np.sqrt(n/(n-1)),n))
line("Change per step (pp)",trend[2][1:4],[slope,*norm.interval(.95,slope,slope_se)])
for row,expected in zip(table("equity_index"),equity,strict=True):
    line("Rank gradient "+row[0],row[1:],expected)
obs = np.c_[y,n-y]
X,p,df,E = chi2_contingency(obs,correction=False)
V = math.sqrt(X/N)
for key,val in dict(chi2=X,p=p,df=df,n=N,events=Y,v=V).items():
    check("Omnibus "+key,runs["omnibus"]["metrics"][key],val,1e-11)
residual = (y-E[:,0])/np.sqrt(E[:,0]*(1-n/N)*(1-Y/N))
ps = 2*norm.cdf(-abs(residual))
order = np.argsort(ps)
holm = np.minimum(1,np.maximum.accumulate(ps[order]*[3,2,1]))[np.argsort(order)]
for j,row in enumerate(table("omnibus")):
    line(f"Omnibus row {j+1}",row,[j+1,y[j],n[j],y[j]/n[j],E[j,0],residual[j],holm[j]])
equiv = difference(y[0],n[0],y[-1],n[-1],.90)
eqrow, = table("agreement_limits")
line("Equivalence difference",eqrow[:1],equiv[:1])
line("Equivalence bounds and margin",eqrow[1:4],[*equiv[1:],.05],1e-12)
left,right = equiv[1]>-.05,equiv[2]<.05
require(eqrow[-3:]==["Yes" if left else "No","Yes" if right else "No",
                     "Yes" if left and right else "Not established"],"Equivalence decision")

pair = [[a,na-a],[b,nb-b]]
rr = relative_risk(a,na,b,nb)
odds = odds_ratio(pair,kind="sample")
binary = table("binary")
line("Unweighted risk difference",binary[0][1:],difference(a,na,b,nb,.95))
line("Unweighted risk ratio",binary[1][1:],[rr.relative_risk,*rr.confidence_interval()])
line("Unweighted odds ratio",binary[2][1:],[odds.statistic,*odds.confidence_interval()])
exact = table("fisher")
for row,u,v in [(exact[0],a,na),(exact[1],b,nb)]:
    line("Exact "+row[0],row[1:4],100*prop(u,v))
check("Difference in percentage points",exact[2][1],100*(a/na-b/nb))
conditional = odds_ratio(pair,kind="conditional")
line("Conditional odds ratio",exact[3][1:4],[conditional.statistic,*conditional.confidence_interval()])
# Probability-ordered two-sided Fisher test by integer enumeration of all feasible tables.
weights = {j:math.comb(na,j)*math.comb(nb,Y-j) for j in range(max(0,Y-nb),min(Y,na)+1)}
fisher_p = sum(w for w in weights.values() if w<=weights[a])/sum(weights.values())
check("Fisher two-sided",exact[4][4],fisher_p)
line("2 x 2 Pearson",[exact[5][1],exact[5][4]],chi2_contingency(pair,correction=False)[:2])

line("Overall count",[info["overall"]["events"],info["overall"]["total"],info["overall"]["unweighted"]],
     [Y,N,Y/N],1e-12)
require(info["overall"]["weighted"]==t[45][2],"Published weighted percentage and limits")
line("Combined Wilson",info["combined"]["table"][1][1:],[N,Y,*overall],1e-12)
require("30 matched" in info["reconciliation"] and "2 differed" in info["reconciliation"],
        "Workspace row reconciliation")
require(sheet("groups.csv")[1:]==[[group,str(s),str(m)] for group,s,m in zip(labels,y,n)],"Group file")
for key,file in [("sample","grouped.csv"),("combined","combined.csv")]:
    exported = sheet(file)
    for u,v in zip(exported[1:],info[key]["table"][1:],strict=True):
        require(u[0]==v[0],"Export label")
        line(file+" "+u[0],u[1:],v[1:])
expected_params = {
    k:{"text":"\n".join(f"{s},{m}" for s,m in zip(y,n))} for k in ("trend","equity_index","omnibus")}
expected_params.update(agreement_limits={"text":f"{y[0]},{n[0]},{y[2]},{n[2]},0.05"},
                       binary=dict(events_a=a,total_a=na,events_b=b,total_b=nb),
                       fisher={"text":f"{a},{na}\n{b},{nb}"})
require(set(runs)==set(expected_params),"Six methods")
manifest = read("manifest.json")
project = read("Canada-public.prism")["project"]
source = next(l for l in project["library"] if l["doi"]==doi)
require(source["pmcid"]==pmcid,"Project citation")
require(len(manifest["toolkit"])==len(runs)==6,"Manifest toolkit")
require(project["quant"]["data"]["table"]==sample["table"],"Project grouped calculation")
require(sample["digest"]==info["combined"]["digest"]==digest(out/"groups.csv")==
        manifest["analyses"][0]["digest"],"Group file digest")
doc = Document(out/"Canada-analysis.docx")
public = Document(out/"Canada-community.docx")
word = [[[c.text for c in row.cells] for row in t.rows] for t in doc.tables]
require(len(doc.inline_shapes)==1 and not public.tables and not public.inline_shapes,"Report scopes")
sample_table = next(w for w in word if w[0]==sample["table"][0])
for r,v in zip(sample_table[1:],sample["table"][1:],strict=True):
    require(r[0]==v[0],"Word sample group")
    line("Word "+r[0],r[1:],v[1:])
for k,r in runs.items():
    require(r["params"]==expected_params[k],k+" exact unweighted source counts")
    payload = json.dumps([k,{a:str(val) for a,val in r["params"].items()}],separators=(",",":")).encode()
    sha = hashlib.sha256(payload).hexdigest()
    note, = [q for q in project["notes"] if q.get("analysis",{}).get("method")==k]
    require(note["reviewed"] and source["id"] in note["refs"] and note["rows"]==r["table"],k+" project")
    require(note["analysis"]["inputSHA256"]==sha,k+" project input hash")
    entry, = [m for m in manifest["toolkit"] if m["method"]==k]
    require(entry["inputSHA256"]==sha and entry["reviewed"] and source["id"] in entry["sources"]
            and entry["finding"]==note["id"],k+" manifest")
    expected = [list(map(str,row)) for row in r["table"]]
    require(expected in word,k+" Word table")
    require(sheet(k+".csv")==expected,k+" CSV export")
plain = "\n".join(p.text for p in public.paragraphs)
require(f"{N} respondents with a primary care provider, {Y} reported" in plain and f"{100*Y/N:.2f}%" in plain,"Community count and proportion")
require("weighted estimate was 25.7% (95% confidence interval 22.3% to 29.2%)" in plain,"Community weighted estimate")
require("How to read the figures" in plain and "Questions and corrections" in plain and "private" in plain,"Community context")
require("what pattern is visible across education groups" not in plain,"Separate broad question from returned result")
require(all(n["reviewed"] and source["id"] in n["refs"] for n in project["notes"]),"Review and source links")
summary = dict(status="PASS",article=doi,pmcid=pmcid,sha256=digest(src),version=manifest["version"],numerical_inputs_version=info["version"],
               browser=info["channel"],cells_matched=len(raw),numeric_checks=len(checks),
               method_files_checked=len(runs),word_tables=len(word),figures=len(doc.inline_shapes),
               reviewed_notes=len(project["notes"]),excluded_rows=conflicts,
               weighted_percent_as_published=t[45][2],unweighted_sample=N,unweighted_events=Y,
               unweighted_proportion_and_wilson_95=overall.tolist(),
               education_proportions=(y/n).tolist(),pearson_chi2=float(X),p=float(p),
               cramers_v=V,trend_z=float(z),trend_p=float(2*norm.cdf(-abs(z))),
               sii_pp_95=equity[2].tolist(),rii_95=equity[3].tolist(),
               risk_difference_90=equiv.tolist(),equivalent_005=bool(left and right),
               unweighted_prevalence_ratio=float(rr.relative_risk),
               unweighted_odds_ratio=float(odds.statistic),fisher_p=fisher_p)
with (out/"numeric-check.csv").open("w",encoding="utf-8-sig",newline="") as f:
    csv.writer(f).writerows([["measure","workspace","reference","absolute_error","relative_tolerance","status"],*checks])
(out/"verified.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf8")
print(json.dumps(summary))
