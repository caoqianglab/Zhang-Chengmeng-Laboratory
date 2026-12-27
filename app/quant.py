"""Stateless local analysis for de-identified tables and independent study summaries."""
from __future__ import annotations
import base64, csv, hashlib, io, math, re, zipfile
from collections import Counter, defaultdict
from contextlib import closing
from decimal import Decimal, localcontext
import numpy as np
from scipy import stats
from scipy.optimize import brentq

MAX_BYTES = 16*1024*1024
MAX_ROWS, MAX_COLS, MAX_CELLS = 100000, 300, 1500000
Z = 1.959963984540054
NUMBER = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")


def finite(v):
    if len(v)>256 or not NUMBER.fullmatch(v):
        return None
    x=float(v)
    if x==0:return None if re.search("[1-9]",v.lower().split("e")[0]) else x
    return x if math.isfinite(x) and 1e-50<=abs(x)<=1e50 else None


def read_rows(items,workbook=False):
    head=None
    rows=[]
    for i,fields in enumerate(items,1):
        # A sparse worksheet can omit trailing cells. Charge the padded width
        # too, even if the workbook's dimension metadata is stale.
        if i > MAX_ROWS+1 or len(fields)>MAX_COLS or max(len(fields),len(head or []))*i>MAX_CELLS:
            raise ValueError("Use up to 100,000 rows, 300 columns and 1.5 million cells.")
        if any(getattr(c,"data_type",None) in ("f","e") for c in fields):
            raise ValueError("The sheet has formulas or error cells. Export a copy with values only.")
        row=[str(v).strip() if v is not None else "" for v in (getattr(c,"value",c) for c in fields)]
        if not any(row):
            continue
        if workbook and not head:
            while row and not row[-1]:row.pop()
        if workbook and head and not any(row[len(head):]):
            row=row[:len(head)]+[""]*max(0,len(head)-len(row))
        if any(len(v)>32000 or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",v) for v in row):
            raise ValueError("A cell is unusually long or contains a control character. Check the table encoding.")
        if head is None:
            head=row
            if not all(head) or len(set(head))!=len(head) or any(len(x)>128 for x in head):
                raise ValueError("Use unique, non-empty column names up to 128 characters.")
        elif len(row)!=len(head):
            raise ValueError(f"Record {i} has {len(row)} columns. The header has {len(head)}. Check quotes and separator.")
        else:
            rows.append(row)
    if not head or not rows:
        raise ValueError("Please include a header and at least one populated data row.")
    return head,rows


def delimiter(text):
    """Check row widths with CSV quoting before using a header guess."""
    possible=[]
    for sep in (",",";","\t"):
        if sep not in text:continue
        width=seen=0
        try:
            for cells in csv.reader(io.StringIO(text,newline=""),delimiter=sep,strict=True):
                if not any(c.strip() for c in cells):continue
                if not width:width=len(cells)
                if width<2 or len(cells)!=width:break
                seen+=1
                if seen==32:
                    possible.append(sep)
                    break
            else:
                if seen>=2:possible.append(sep)
        except csv.Error:
            continue
    if len(possible)>1:
        raise ValueError("More than one separator fits this table. Choose the text separator explicitly.")
    if possible:return possible[0]
    first=next((v for v in text.splitlines() if v.strip()),"")
    try:return csv.Sniffer().sniff(first,delimiters=",;\t").delimiter
    except csv.Error:return ","


def load(d):
    text=d.get("text")
    if isinstance(text,str):
        raw=text.encode()
    elif isinstance(d.get("b64"),str):
        try:
            raw=base64.b64decode(d["b64"],validate=True)
        except ValueError:
            raise ValueError("Could not read that file. Try importing it again.") from None
    else:
        raise ValueError("Choose a table or paste data first.")
    if len(raw)>MAX_BYTES:
        raise ValueError("Files can be up to 16 MB.")
    info={"digest":hashlib.sha256(raw).hexdigest(),"sheets":[],"sheet":"","delimiter":""}
    if raw[:4]==b"PK\x03\x04" or str(d.get("name","")).lower().endswith(".xlsx"):
        try:
            import openpyxl
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if len(z.infolist())>2500 or sum(x.file_size for x in z.infolist())>60*1024*1024:
                    raise ValueError("Expanded workbook exceeds the safety limit. Export a smaller sheet as CSV.")
                for p in z.namelist():
                    if p.lower().endswith((".xml",".rels")) and b'<!DOCTYPE' in z.read(p).replace(b"\x00",b""):
                        raise ValueError("Workbook contains unsupported XML. Export this sheet as CSV.")
            with closing(openpyxl.load_workbook(io.BytesIO(raw),read_only=True,keep_links=False)) as book:
                sheets=[w.title for w in book.worksheets if w.sheet_state=="visible"]
                if not sheets:
                    raise ValueError("No visible worksheet was found.")
                name=d.get("sheet") or sheets[0]
                if name not in sheets:
                    raise ValueError("Select a visible worksheet.")
                sh=book[name]
                if (sh.max_row or 0)>MAX_ROWS+1 or (sh.max_column or 0)>MAX_COLS or (sh.max_row or 0)*(sh.max_column or 0)>MAX_CELLS:
                    raise ValueError("Trim unused rows and columns, or export a smaller table.")
                # Ignore stale metadata that would silently truncate observations.
                sh.reset_dimensions()
                try:
                    head,rows=read_rows(sh.iter_rows(),workbook=True)
                except ValueError as exc:
                    if d.get("sheet") or len(sheets)==1 or d.get("spec") is not None:
                        raise
                    return [],[],dict(info,n=0,sheets=sheets,sheet=name,delimiter="xlsx",issue=str(exc))
                info.update(sheets=sheets,sheet=name,delimiter="xlsx")
        except ValueError:
            raise
        except Exception:
            raise ValueError("Could not read the workbook. Save an unencrypted XLSX or UTF-8 CSV.") from None
    else:
        try:
            text=raw.decode("utf-16" if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else "utf-8-sig")
        except UnicodeError:
            raise ValueError("Use UTF-8 CSV, UTF-8 or UTF-16 TSV, or XLSX.") from None
        sep=d.get("delimiter","auto")
        if sep=="auto":
            sep=delimiter(text)
        if sep not in (",",";","\t"):
            raise ValueError("Choose comma, tab or semicolon as the separator.")
        try:
            head,rows=read_rows(csv.reader(io.StringIO(text,newline=""),delimiter=sep,strict=True))
        except csv.Error:
            raise ValueError("Malformed text table. Inspect quote marks and line breaks.") from None
        info["delimiter"]=sep
    info["n"]=len(rows)
    return head,rows,info


def profile(head,rows,info):
    fields=[]
    for i,name in enumerate(head):
        obs=Counter(r[i] for r in rows if r[i])
        n=sum(obs.values())
        numeric=sum(c for v,c in obs.items() if finite(v) is not None)
        levels=sorted(x for x,count in obs.items() if count>=3) if len(obs)<=60 and all(len(x)<=130 for x in obs) else []
        fields.append(dict(name=name,n=n,missing=len(rows)-n,distinct=len(obs),numeric=numeric,levels=levels))
    return dict(**info,fields=fields)


def col(head,s,key):
    v=s.get(key)
    if v not in head:
        raise ValueError(f"Select a valid {key} column.")
    return head.index(v)


def number(v,r,c):
    x=finite(v)
    if x is None:
        raise ValueError(f"Expected a number in {c} at data row {r}. Check decimal points and missing codes.")
    return x


def column_labels(names,reserved,suffix="group"):
    """Disambiguate source labels in exported tables and rendered plots."""
    used={v.casefold() for v in reserved}
    original={v.casefold() for v in names}
    result=[]
    for value in names:
        name=value
        if name.casefold() in used:
            name=f"{value} ({suffix})"
            j=2
            while name.casefold() in used|original:
                name=f"{value} ({suffix} {j})"
                j+=1
        used.add(name.casefold())
        result.append(name)
    return result


def fmt(v):
    if v==0:
        return "0"
    return f"{v:.5g}"


def tband(y,se,df):
    half=stats.t.ppf(.975,df)*se
    return [float(y-half),float(y+half)]


def wilson(x,n):
    p=x/n
    center=(p+Z*Z/(2*n))/(1+Z*Z/n)
    dist=Z*math.sqrt(p*(1-p)/n+Z*Z/(4*n*n))/(1+Z*Z/n)
    return max(0,center-dist),min(1,center+dist)


def mask(count,k):
    return f"<{k}" if 0<count<k else count


def result(info,s,title,summary,methods,table,**extra):
    return dict(title=title,summary=summary,methods=methods,table=table,
                digest=info["digest"],sheet=info["sheet"],delimiter=info["delimiter"],spec=s,**extra)


def regression(head,rows,info,s,k,out,missing):
    cols=s.get("predictors")
    if not isinstance(cols,list) or not (1<=len(cols)<=12) or not all(p in head for p in cols):
        raise ValueError("Select 1–12 numeric predictors.")
    if s["outcome"] in cols or len(set(cols))!=len(cols):
        raise ValueError("Use distinct variables for the outcome and predictors.")
    idx=[out]+[head.index(p) for p in cols]
    data=[[number(r[j],i,head[j]) for j in idx] for i,r in enumerate(rows,1) if all(r[j] not in missing for j in idx)]
    n=len(data)
    if n<max(k,len(cols)+4):
        raise ValueError("Too few complete observations for this model. Check missing values and predictor count.")
    a=np.array(data,float)
    if np.any(np.ptp(a,axis=0)==0):
        raise ValueError("Remove constant predictors or choose an outcome that varies.")
    for v in a.T:
        count=Counter(v)
        if len(count)<=5 and len(count)<n and min(count.values())<k:
            raise ValueError("A variable with few response levels has a small category. Check the coding and sample size.")
    # Center before the QR solve and back-transform HC3 to source units.
    offset=a[0,0]
    y=a[:,0]-offset
    x=a[:,1:]
    center=x[0]+(x-x[0]).mean(axis=0)
    scales=np.max(np.abs(x-center),axis=0)
    X=np.column_stack((np.ones(n),(x-center)/scales))
    if np.linalg.cond(X)>1e9:
        raise ValueError("This model is ill-conditioned. Center or rescale predictors and remove redundant fields.")
    q,r=np.linalg.qr(X,mode='reduced')
    leverage=(q**2).sum(axis=1)
    if leverage.max()>=1-1e-9:
        raise ValueError("An observation has unit leverage. Remove sparse or redundant predictors.")
    inv=np.linalg.solve(r,q.T)
    beta=inv@y
    resid=y-X@beta
    rss=float(resid@resid)
    tss=float(np.sum((y-y.mean())**2))
    if rss<=np.finfo(float).eps*tss:
        raise ValueError("The fit is numerically exact. Check for derived outcomes or duplicated predictors.")
    inv[1:]/=scales[:,None]
    inv[0]-=center@inv[1:]
    beta[1:]/=scales
    beta[0]+=offset-center@beta[1:]
    se=np.linalg.norm(inv*(resid/(1-leverage)),axis=1)
    df=n-len(beta)
    r2=1-rss/tss
    adjusted=1-(1-r2)*(n-1)/df
    table=[["Term","Coefficient","HC3 SE","Lower 95%","Upper 95%"]]
    points=[]
    for name,b,e in zip(["Intercept"]+column_labels(cols,["Intercept"],"predictor"),beta,se):
        l,h=tband(b,e,df)
        table.append([name,float(b),float(e),l,h])
        points.append([name,float(b),l,h])
    summary=f"{n:,} complete rows · R² {r2:.4f} · adjusted R² {adjusted:.4f} · {mask(len(rows)-n,k)} incomplete"
    methods=f"Ordinary least squares for {s['outcome']} with an intercept, HC3 standard errors and two-sided 95% t intervals ({df} residual degrees of freedom). Each row is treated as independent. Interpret coefficients as conditional associations. Maximum leverage {leverage.max():.3f}."
    return result(info,s,"Linear model · "+s["outcome"],summary,methods,table,points=points,axis="Coefficient",zero=0)


def counts(head,rows,info,s,k,out):
    """Wilson estimates from independent summary rows, without expanding participants."""
    den=col(head,s,"total")
    label=col(head,s,"group") if s.get("group") else None
    if len({out,den,label})!=3:
        raise ValueError("Choose distinct event, total and group columns.")
    if s.get("missing") or s.get("second") or s.get("reference"):
        raise ValueError("Use complete summary counts with at most one group label and no reference.")
    if label is not None and len(rows)>200:
        raise ValueError("Use up to 200 independent groups.")
    seen=set()
    packed=[]
    for i,row in enumerate(rows,1):
        key=row[label] if label is not None else "All rows"
        if label is not None:
            if not key or len(key)>130 or key.casefold() in seen:
                raise ValueError("Use a unique, nonblank group label up to 130 characters for every row.")
            seen.add(key.casefold())
        pair=[]
        for col_idx in (out,den):
            value=row[col_idx]
            if len(value)>32 or not re.fullmatch(r"[+]?\d+(?:\.0+)?",value) or Decimal(value)>10**12:
                raise ValueError(f"Use nonnegative whole counts up to 10¹² in data row {i}. Do not enter percentages or missing values.")
            pair.append(int(Decimal(value)))
        x,n=pair
        if not n or x>n:
            raise ValueError(f"Use a positive total at least as large as the event count in data row {i}.")
        packed.append((key,x,n))
    limit=lambda row:min(row[1],row[2]-row[1])>=k
    if label is None:
        if not all(map(limit,packed)):
            raise ValueError("An input row falls below the cell minimum. Review the source strata before calculating a combined estimate.")
        total=sum(p[2] for p in packed)
        if total>2**53-1:
            raise ValueError("Combined counts exceed exact whole-number precision. Use separate groups.")
        packed=[("All rows",sum(p[1] for p in packed),total)]
    groupname=head[label] if label is not None else "Sample"
    headers=["Valid n","Events","Proportion","Lower 95%","Upper 95%"]
    table=[column_labels([groupname],headers)+headers]
    points=[]
    for key,x,n in filter(limit,packed):
        lo,hi=wilson(x,n)
        table.append([key,n,x,x/n,lo,hi])
        points.append([key,x/n,lo,hi])
    if not points:
        raise ValueError(f"No reportable groups. Both event and non-event counts must reach {k}.")
    methods="Wilson 95% intervals from event counts and denominators. Each row represents a disjoint sample under the same event definition."
    if label is None:
        methods+=" The overall proportion divides the sum of events by the sum of totals."
    summary=f"{len(points)} of {len(packed)} groups shown · cell minimum {k}"
    if len(points)==1:
        _,n,x,p,lo,hi=table[1]
        summary+=f" · {x:,}/{n:,} = {fmt(p)} (95% CI {fmt(lo)} to {fmt(hi)})"
    if len(points)<len(packed):
        methods+=" Groups below the minimum are omitted, including their labels."
    return result(info,s,"Event counts · "+head[out]+" / "+head[den],summary,methods,table,
                  points=points,axis="Proportion",zero=None,contrast=[])


def _distribution(values):
    """Retain recorded decimal differences before converting centered values."""
    n=len(values)
    with localcontext() as ctx:
        ctx.prec=400
        mean=sum(values)/n
        sd=math.hypot(*(float(x-mean) for x in values))/math.sqrt(n-1)
        half=float(stats.t.ppf(.975,n-1))*sd/math.sqrt(n)
        bound=Decimal(str(half))
        values.sort()
        def quartile(j):
            i,r=divmod((n-1)*j,4)
            return values[i]+(values[i+1]-values[i])*r/4 if r else values[i]
        locations=[mean,mean-bound,mean+bound,*map(quartile,(1,2,3))]
        # In this regime the reported location or interval loses visible digits.
        detail=(sd and abs(float(mean))*1e-8>=sd) or (not sd and Decimal(str(float(mean)))!=mean)
        if detail:
            places=min(390,max(16,mean.adjusted()-bound.adjusted()+6)) if sd else ctx.prec
            locations=[format(x.normalize(),f".{places}g") for x in locations]
        else:
            locations=list(map(float,locations))
        return mean,sd,[*locations[:3],sd,*locations[3:]],bool(detail)


def analyze(head,rows,info,s):
    kind=s.get("kind","mean")
    if kind not in ("binary","mean","change","ols","counts"):
        raise ValueError("Choose a supported analysis.")
    k=s.get("threshold",5)
    if isinstance(k,bool) or not isinstance(k,int) or not 3<=k<=500:
        raise ValueError("Set the minimum cell size between 3 and 500.")
    out=col(head,s,"outcome")
    if kind=="counts":return counts(head,rows,info,s,k,out)
    codes=s.get("missing","")
    if not isinstance(codes,str) or len(codes)>1024:
        raise ValueError("Enter missing codes as comma-separated text.")
    missing={v.strip() for v in codes.split(",")}|{""}
    if kind=="ols":
        return regression(head,rows,info,s,k,out,missing)
    if s.get("second") and not s.get("group"):
        raise ValueError("Select the first grouping variable.")
    strat=[col(head,s,f) for f in ("group","second") if s.get(f)]
    baseline=col(head,s,"baseline") if kind=="change" else None
    ids=strat+[out]+([baseline] if baseline is not None else [])
    if len(set(ids))!=len(ids):
        raise ValueError("Choose a different column for each role.")
    binary=kind=="binary"
    event=s.get("event")
    if binary:
        outcomes={row[out] for row in rows if row[out] not in missing}
        if len(outcomes)!=2 or event not in outcomes:
            raise ValueError("Select the event in a two-level field. Define any non-response codes separately.")
    grouped=defaultdict(list)
    incomplete=Counter()
    omitted=0
    for i,row in enumerate(rows,1):
        g=tuple(row[j] for j in strat)
        if any(t in missing for t in g):
            omitted+=1
            continue
        if any(len(t)>130 for t in g):
            raise ValueError("Group values are too long. Use short, reviewed labels.")
        values=grouped[g]
        if len(grouped)>200:
            raise ValueError("Over 200 strata detected. Avoid identifiers and use reviewed grouping fields.")
        if row[out] in missing or (baseline is not None and row[baseline] in missing):
            incomplete[g]+=1
            continue
        if binary:
            y=int(row[out]==event)
        else:
            y=Decimal(row[out]) if number(row[out],i,head[out]) else Decimal(0)
        if baseline is not None:
            base=Decimal(row[baseline]) if number(row[baseline],i,head[baseline]) else Decimal(0)
            # Difference in recorded units before rounding a large baseline.
            with localcontext() as ctx:
                ctx.prec=400
                change=y-base
                if change and change.adjusted() < -150:
                    raise ValueError("Rescale very small within-pair differences before analysis.")
                y=change
        values.append(y)
    if not grouped:
        raise ValueError("No rows have complete values for the selected grouping fields.")
    cols=["Valid n","Missing","Events","Proportion","Lower 95%","Upper 95%"] if binary else ["Valid n","Missing","Mean","Lower 95%","Upper 95%","SD","Q1","Median","Q3"]
    names=column_labels([head[j] for j in strat] or ["Sample"],cols+["Reference","Difference"])
    tab=[names+cols]
    shown={}
    points=[]
    high_precision=False
    for key,values in sorted(grouped.items()):
        n=len(values)
        if n<k or (binary and min(sum(values),n-sum(values))<k):
            continue
        labels=list(key) or ["All rows"]
        if binary:
            count=sum(values)
            y=count/n
            lo,hi=wilson(count,n)
            more=[count,y,lo,hi]
            sd=None
        else:
            y,sd,more,detailed=_distribution(values)
            high_precision|=detailed
            lo,hi=more[1:3]
            if not math.isfinite(sd) or (not sd and values[0]!=values[-1]):
                raise ValueError("Rescale differences that exceed numerical precision.")
        shown[key]=(y,lo,hi,sd,n)
        tab.append(labels+[n,mask(incomplete[key],k)]+more)
        points.append([" / ".join(labels),float(y),float(lo),float(hi)])
    if len({pt[0] for pt in points})<len(points):
        # Distinct pairs such as ("A / B", "C") and ("A", "B / C") can
        # otherwise appear as a single repeated stratum on an interval plot.
        for j,pt in enumerate(points,1):
            pt[0]=f"{j} · {pt[0]}"
    if not shown:
        reason=" Both event and non-event counts must reach the minimum." if binary else ""
        raise ValueError(f"No reportable cells at the current minimum of {k}. Check complete cases or remove a grouping field."+reason)
    contrast=[]
    ref=s.get("reference")
    if strat and ref:
        if not any(g[0]==ref for g in grouped):
            raise ValueError("The reference level is unavailable after missing-value handling.")
        for g,(p,lp,hp,a,n) in shown.items():
            orig=(ref,)+g[1:]
            if g[0]==ref or orig not in shown:
                continue
            q,lq,hq,b,m=shown[orig]
            if binary:
                d=(sum(grouped[g])*m-sum(grouped[orig])*n)/(n*m)
                low=d-math.hypot(p-lp,hq-q)
                high=d+math.hypot(hp-p,q-lq)
            else:
                d=float(p-q)
                se=math.hypot(a/math.sqrt(n),b/math.sqrt(m))
                if se:
                    frac=(a/math.sqrt(n)/se)**2
                    df=1/(frac**2/(n-1)+(1-frac)**2/(m-1))
                    low,high=tband(d,se,df)
                else:
                    low=high=d
            if not contrast:
                contrast=[names+["Reference","Difference","Lower 95%","Upper 95%"]]
            contrast.append([*g,ref,d,low,high])
    title={"mean":"Mean","change":"Paired change","binary":"Event proportion"}[kind]+" · "+head[out]
    if kind=="change":
        title+=" − "+head[baseline]
    if binary:
        title+=" = "+str(event)
    if not strat:
        y,l,h,_,n=next(iter(shown.values()))
        if high_precision:
            summary=f"{n:,} observations · {tab[1][3]} (95% CI {l} to {h})"
        else:
            summary=f"{n:,} observations · {fmt(y)} (95% CI {fmt(l)} to {fmt(h)})"
    else:
        summary=f"{len(shown)} of {len(grouped)} strata shown · cell minimum {k}"
    if len(contrast)==2:
        d,l,h=contrast[1][-3:]
        summary+=f" · difference {fmt(d)} (95% CI {fmt(l)} to {fmt(h)})" 
    if omitted:
        summary+=f" · {mask(omitted,k)} rows without complete grouping fields"
    methods=("Wilson 95% score intervals for the proportion of observed responses." if binary else
        "Two-sided 95% Student t intervals for the mean. Quartiles use linear interpolation.")
    if kind=="change":
        methods="Follow-up minus baseline within each complete pair. "+methods
    if contrast:
        methods+=(" Newcombe score intervals for independent proportion differences." if binary else " Welch t intervals for independent mean differences.")
        methods+=" Each comparison subtracts the reference within the same stratum. Intervals are unadjusted for multiplicity."
    if not binary and any(r[3]==0 for r in shown.values()):
        methods+=" A zero-width interval indicates no observed variation. Treat that estimate as descriptive."
    if high_precision:
        points=[]
        methods+=" High-precision locations are given in the table. Center the outcome on a shared baseline to plot these narrow intervals."
    if len(shown)!=len(grouped):
        methods+=" Small or incomplete strata are omitted from every output."
    if strat and ref and not contrast:
        methods+=" No eligible within-stratum comparison with the selected reference."
        s.pop("reference",None)
    return result(info,s,title,summary,methods,tab,contrast=contrast,points=points,axis="Proportion" if binary else "Mean change" if kind=="change" else "Mean",zero=0 if kind=="change" else None)



def fit(y,v,model):
    df=len(y)-1
    offset=float(y[np.argmin(v)])
    y=y-offset
    def calc(tau):
        w=1/(v+tau)
        b=float(w@y/w.sum())
        return float(w@(y-b)**2),b,w
    q,b,w=calc(0.)
    tau=0.
    if model=="random":
        if q>df:
            right=2*float(np.sum((y-y.mean())**2))/df
            tau=brentq(lambda t:calc(t)[0]-df,0.,right,xtol=1e-30,maxiter=200)
        wq,b,w=calc(tau)
        se=math.sqrt(max(1.,wq/df)/float(w.sum()))
        lo,hi=tband(b,se,df)
    else:
        se=1/math.sqrt(float(w.sum()))
        lo,hi=b-Z*se,b+Z*se
    return b+offset,lo+offset,hi+offset,se,tau,q,(w/w.sum()).tolist()


def pool(head,rows,info,s):
    if not 2<=len(rows)<=250:
        raise ValueError("Pool between 2 and 250 independent estimates.")
    a,b,c=[col(head,s,w) for w in ("study","estimate","se")]
    f=col(head,s,"cohort") if s.get("cohort") else None
    if len(set([a,b,c,f]))!=4:
        raise ValueError("Use separate columns for each role.")
    def check_unique(ix,label):
        names=[r[ix] for r in rows]
        if any(not t or len(t)>150 for t in names):
            raise ValueError(f"Each {label} must have a non-empty label up to 150 characters.")
        if len(set(t.casefold() for t in names))!=len(rows):
            raise ValueError(f"Repeated {label} detected. Use one independent estimate per cohort.")
        return names
    names=check_unique(a,"study")
    if any(t.casefold()=="pooled" for t in names):
        raise ValueError("Pooled is reserved for the summary row. Use the independent study identifier.")
    if f is not None:
        check_unique(f,"cohort")
    scale=s.get("scale","difference")
    model=s.get("model","random")
    if scale not in ("difference","ratio","log") or model not in ("fixed","random"):
        raise ValueError("Check the scale and model.")
    ratio=scale!="difference"
    y=np.array([number(r[b],i,head[b]) for i,r in enumerate(rows,1)],float)
    err=np.array([number(r[c],i,head[c]) for i,r in enumerate(rows,1)],float)
    if np.any((err<1e-10)|(err>1e9)):
        raise ValueError("Standard errors must be positive and between 10⁻¹⁰ and 10⁹. Rescale if needed.")
    if scale=="ratio":
        if any(y<=0):
            raise ValueError("Ratio estimates must be positive. Choose log ratio for values already transformed.")
        y=np.log(y)
    if np.max(abs(y))>1e9:
        raise ValueError("Rescale extreme estimates before pooling.")
    def back(x):
        if ratio and abs(x)>690:
            raise ValueError("A log estimate or limit is outside the display range. Check the scale and log SE.")
        return math.exp(x) if ratio else float(x)
    k=len(y)
    var=err**2
    mu,lo,hi,se,tau,q,w=fit(y,var,model)
    i2=100*max(0,1-(k-1)/q) if q>0 else 0.
    pv=float(stats.chi2.sf(q,k-1))
    brief="Random effects" if model=="random" else "Common effect"
    unit="Ratio" if ratio else "Difference"
    table=[["Study",unit,"Lower 95%","Upper 95%","Weight (%)"]]
    points=[]
    for i,key in enumerate(names):
        pt=[key,back(y[i]),back(y[i]-Z*err[i]),back(y[i]+Z*err[i]),100*w[i]]
        table.append(pt)
        points.append(pt)
    estimate,low,high=map(back,[mu,lo,hi])
    table.append(["Pooled",estimate,low,high,100.])
    points.append(["Pooled",estimate,low,high,None])
    sensitivity=[]
    if k>=3:
        sensitivity=[["Omitted",unit,"Lower 95%","Upper 95%","Shift","τ²"]]
        for i in range(k):
            b,l,h,_,t,_,_=fit(np.delete(y,i),np.delete(var,i),model)
            sensitivity.append([names[i],back(b),back(l),back(h),back(b)-estimate,t])
    prediction=None
    if k>=3 and model=="random":
        prediction=[back(x) for x in tband(mu,math.sqrt(tau+se**2),k-2)]
    summary=f"{k} studies · {unit.lower()} {fmt(estimate)} (95% CI {fmt(low)} to {fmt(high)}) · I² {i2:.1f}%"
    methods=("Inverse-variance pooling on "+("the natural log scale, back-transformed to ratios." if ratio else "the supplied additive scale."))
    if model=="random":
        methods+=" Paule–Mandel τ² and a modified Knapp–Hartung interval with variance multiplier bounded below by one."
        if prediction:
            methods+=" Approximate 95% prediction limits use t with k − 2 degrees of freedom. Interpret cautiously with few studies."
    else:
        methods+=" A normal interval assumes one underlying effect."
    methods+=" Study intervals use the normal approximation. Each omission refits the selected model." if sensitivity else " Study intervals use the normal approximation."
    if ratio:
        methods+=" Ratios use natural log estimates and standard errors."
    pval=fmt(pv) if pv else "<1e-300"
    methods+=f" Cochran Q = {fmt(q)} (df {k-1}, p {pval})."
    if model=="random":
        methods+=f" Estimated τ² = {fmt(tau)}."
    if prediction:
        methods+=f" The 95% prediction interval spans {fmt(prediction[0])} to {fmt(prediction[1])}."
    return result(info,s,brief+" · "+str(s.get("label") or unit),summary,methods,table,points=points,axis=unit,zero=1 if ratio else 0,
                  ratio=ratio,meta=True,q=q,i2=i2,tau=tau,p=pv,df=k-1,prediction=prediction,sensitivity=sensitivity)


def handle(action,data):
    if action not in ("profile","analyze","pool") or not isinstance(data,dict):
        raise ValueError("Choose a supported quantitative request.")
    head,rows,info=load(data)
    if action=="profile":
        return profile(head,rows,info)
    s=data.get("spec")
    if not isinstance(s,dict):
        raise ValueError("Set up the analysis fields first.")
    keys=("kind","outcome","total","baseline","group","second","event","reference","threshold","predictors","missing") if action=="analyze" else ("label","study","estimate","se","model","scale","cohort")
    s={k:s[k] for k in keys if k in s}
    if action=="analyze":
        if s.get("kind")!="counts":s.pop("total",None)
        if s.get("kind")!="ols":s.pop("predictors",None)
        if s.get("kind")!="binary":s.pop("event",None)
        if s.get("kind")!="change":s.pop("baseline",None)
        if s.get("kind")=="ols":
            for key in ("group","second","reference"):s.pop(key,None)
        if not s.get("group"):s.pop("reference",None)
    if any(not isinstance(v,str) or len(v)>1024 for key,v in s.items() if key not in ("predictors","threshold")):
        raise ValueError("Choose valid field labels.")
    try:
        return pool(head,rows,info,s) if action=="pool" else analyze(head,rows,info,s)
    except (ArithmeticError,np.linalg.LinAlgError) as exc:
        raise ValueError("Numerical instability. Check the selected columns and units.") from exc
