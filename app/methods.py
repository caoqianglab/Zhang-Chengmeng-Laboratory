"""Transparent study planning and measurement utilities. Rows never written to disk."""
import csv,io,math
from decimal import Decimal, InvalidOperation, localcontext
import numpy as np
from fractions import Fraction
from scipy import stats
Z=stats.norm.ppf(.975)
def fmt(x):
    if not math.isfinite(x):return 'Undefined'
    x=float(x)
    short=format(x,'.5g')
    # Keep probabilities, ratios and correlations distinct from exact
    # boundaries when the default five significant figures hide a contrast.
    if short in ('1','-1') and abs(abs(x)-1)>8*math.ulp(1.0):
        precise=format(x,'.12g')
        return precise if precise not in ('1','-1') else repr(x)
    return short
def result(title,method,head,rows,note,**more):
    return dict(title=title,method=method,table=[head]+rows,note=note,**more)
def _decimal(value):
    if isinstance(value,bool) or not isinstance(value,(str,float,int)):
        raise ValueError('Use a finite decimal number for each value.')
    raw=str(value).strip()
    if not raw or len(raw)>128 or '_' in raw:
        raise ValueError('Use finite decimal numbers without separators.')
    try:n=Decimal(raw)
    except InvalidOperation:raise ValueError('Use a valid numeric value.') from None
    if not n.is_finite():raise ValueError('Use finite numeric values.')
    if n and n.adjusted() < -300:
        raise ValueError('Rescale magnitudes smaller than 10⁻³⁰⁰ before analysis.')
    return n if n else Decimal(0)

def matrix(raw,cols=None,numeric=True,minimum=1,integer_cols=(),protect_integers=False):
    if not isinstance(raw,str) or len(raw)>3000000:raise ValueError('Paste up to 3 MB of data.')
    raw=raw.removeprefix('\ufeff')
    # Detect delimiters outside quoted fields. A tab inside a quoted label must
    # not change a CSV into TSV. Prefer tabs if a pasted TSV includes commas.
    outside=True
    sep=','
    for c in raw.lstrip('\r\n'):
        if c=='"':outside=not outside
        if outside and c=='\t':sep='\t';break
        if outside and c in '\r\n':break
    try:r=[[c.strip() for c in row] for row in csv.reader(io.StringIO(raw,newline=''),delimiter=sep,strict=True) if len(row)>1 or any(c.strip() for c in row)]
    except csv.Error:raise ValueError('Check delimiters and quotes.')
    if not minimum<=len(r)<=50000 or not r[0] or any(len(a)!=(cols or len(r[0])) for a in r):raise ValueError(f'Use {minimum} to 50,000 rows with the expected number of columns. Omit headers.')
    if not numeric:return r
    if '_' in raw:raise ValueError('Remove separators inside numeric entries.')
    for row in r:
        for j in integer_cols:
            v=_decimal(row[j])
            if v!=v.to_integral_value():raise ValueError('Counts must be whole numbers.')
    try:x=np.array(r,dtype=float)
    except (TypeError,ValueError):raise ValueError('All entries must be numeric. Remove headers and incomplete rows.')
    if not np.isfinite(x).all() or np.max(np.abs(x))>1e12:raise ValueError('Use finite values with magnitude below 10¹².')
    for row in r:
        for cell in row:
            # A long, ordinary decimal can underflow as well as e-notation.
            if len(cell)>128 or 'e-' in cell.lower():_decimal(cell)
    if protect_integers:
        for row, values in zip(r,x):
            for cell,value in zip(row,values):
                if value.is_integer() and (len(cell)>13 or 'e' in cell.lower()) and _decimal(cell)!=Decimal(int(value)):
                    raise ValueError('An entry rounds to an integer at machine precision. Check numeric precision.')
    return x
def handle(action,d,zh=False):
    if not isinstance(d,dict):raise ValueError('Provide all required fields.')
    if 'columns' in d:
        import toolkit
        reduced, order = toolkit.project(d, zh)
        answer=handle(action,reduced,zh)
        answer['columnOrder']=order
        return answer
    if (action.startswith(('stat_', 'epi_', 'clin_', 'meta_')) and action!='meta_regression') or 'options' in d:
        import toolkit
        answer=toolkit.handle(action,d,zh)
        if answer is not None:return answer
    def val(k,l=0,h=1,integer=False):
        x=_decimal(d.get(k))
        if not Decimal(str(l))<=x<=Decimal(str(h)) or (integer and x!=x.to_integral_value()):raise ValueError(f'{k.replace("_"," ").capitalize()} must be '+('an integer ' if integer else '')+f'between {l} and {h}.')
        return int(x) if integer else float(x)
    text=d.get('text','')
    if action in ('meta_regression','prediction_interval','paired_tost','reliability_icc','auc'):
        import research_methods
        return research_methods.handle(action,d)
    if action in ('clustered','paired_rates','trend','equity_index','agreement_limits'):
        import survey_methods
        return survey_methods.handle(action,d)
    if action in ('logistic','modified_poisson','welch','rank_sum'):
        import advanced_models
        return advanced_models.handle(action,d)
    if action in ('fisher','mh','composition_gap','cascade','selection'):
        import advanced_access
        return advanced_access.handle(action,d)
    if action in ('care','rounding','omnibus'):
        import denominators
        return denominators.handle(action,d)
    if action in ('rubin','standardize','mcnemar'):
        import composition
        return composition.handle(action,d)
    if action in ('ordinal','multi_rater'):
        import concordance
        return concordance.handle(action,d)
    if action in ('screening','overlap'):
        import diagnostics
        return diagnostics.handle(action,d)
    if action=='power':
        effect=val('effect',.001,5);a=val('alpha',.00001,.25);target=val('power',.5,.9999);loss=val('loss',0,.95)
        design=d.get('type','independent')
        if design not in ('paired','independent'):raise ValueError('Choose a paired or independent design.')
        paired=design=='paired'
        def power(n):
            df=(n-1)*(1 if paired else 2)
            t=stats.t.isf(a/2,df)
            k=effect*math.sqrt(n/(1 if paired else 2))
            # Squaring a noncentral t gives F(1, df, k²). This is the exact
            # two-sided probability, including at df where nct tails return NaN.
            value=float(stats.ncf.sf(t*t,1,df,k*k))
            if not math.isfinite(value) or not 0<=value<=1:
                raise ValueError('The noncentral probability did not converge. Check the effect and power.')
            return value
        lo,hi=1,2
        while power(hi)<target:
            if hi>=2**29:raise ValueError('The design exceeds the sample-size search range.')
            hi*=2
        while hi-lo>1:
            m=(lo+hi)//2
            if power(m)>=target:hi=m
            else:lo=m
        label='pairs' if paired else 'per group'
        designs=([('Smaller',max(2,hi*4//5))] if hi>2 else [])+[('Minimum',hi),('Larger',(6*hi+4)//5)]
        return result('Study power · '+('paired' if paired else 'two groups'),f'Two-sided noncentral t. Standardized difference {effect}, α = {a}, target power {target}, anticipated loss {loss:.1%}.',
        ['Design','Complete '+label,'Recruit '+label,'Power'],[[tag,n,math.ceil(n/(1-Fraction(str(loss)))),fmt(power(n))] for tag,n in designs],
        'For paired data use the SD of the differences. For independent groups use a common SD and equal group sizes. Select the smallest meaningful effect with community partners.')
    if action=='precision':
        p=val('proportion',.0001,.9999);margin=val('margin',.0001,.5);deff=val('design_effect',1,100);loss=val('loss',0,.95)
        n=math.ceil(Z**2*p*(1-p)*deff/margin**2)
        return result('Survey precision',f'Normal approximation at 95% confidence. Expected proportion {p}, half-width {margin}, design effect {deff}, nonresponse {loss:.1%}.',['Completed','Invite','Conservative completed at p = 0.5'],[[n,math.ceil(n/(1-Fraction(str(loss)))),math.ceil(Z**2*.25*deff/margin**2)]],'A planning approximation. Allow extra observations for rare responses, subgroup analyses and non-probability designs.')
    if action=='adjust':
        values=[_decimal(row[0]) for row in matrix(text,1,numeric=False,minimum=2)]
        if any(not 0<=v<=1 for v in values):raise ValueError('p-values must lie between 0 and 1.')
        x=np.array(values,dtype=float);n=len(x)
        order=np.argsort(x);y=x[order];k=np.arange(1,n+1)
        bh=np.minimum.accumulate((y*n/k)[::-1])[::-1];holm=np.maximum.accumulate(y*(n-k+1))
        ix=order.argsort()
        return result('Multiple comparisons',f'{n} hypotheses in one family. Benjamini–Hochberg and Holm adjustments, in input order.',['Test','Raw p','BH','Holm','Bonferroni'],[[i+1,fmt(v),fmt(min(1,bh[ix[i]])),fmt(min(1,holm[ix[i]])),fmt(min(1,v*n))] for i,v in enumerate(x)],'Define the hypothesis family before looking at results. BH controls the false discovery rate under independence or suitable positive dependence. Holm controls family-wise error.')
    if action=='missing':
        y=val('events',0,1e9,True);n=val('observed',0,1e9,True);alln=val('eligible',1,1e9,True)
        if not y<=n<=alln:raise ValueError('Require events ≤ observed ≤ eligible.')
        return result('Missing outcome bounds',f'{y} events in {n} responses among {alln} eligible observations. Missing outcomes vary from all negative to all positive.',
        ['Complete cases','Lower bound','Upper bound','Missing fraction'],[[fmt(y/n) if n else 'Undefined',fmt(y/alln),fmt((y+alln-n)/alln),fmt((alln-n)/alln)]],
        'These are identification bounds for a binary outcome. Never assign identities to nonrespondents. Keep declined answers distinct from missing fields.')
    if action=='binary':
        a=val('events_a',0,1e8,True);n=val('total_a',1,1e8,True);b=val('events_b',0,1e8,True);m=val('total_b',1,1e8,True)
        if a>n or b>m:raise ValueError('Event counts must not exceed group sizes.')
        if a+b in [0,n+m]:raise ValueError('Constant responses across both groups. Ratios are uninformative.')
        corr=.5 if min(a,b,n-a,m-b)==0 else 0
        p,q=a/n,b/m
        aa,ab,ba,bb=a+corr,n-a+corr,b+corr,m-b+corr
        def ratio(label,value,se):return [label,fmt(value),fmt(value*np.exp(-Z*se)),fmt(value*np.exp(Z*se))]
        def wil(v,k):
            c=1+Z**2/k;mid=(v+Z**2/(2*k))/c;half=Z*math.sqrt(v*(1-v)/k+Z**2/(4*k*k))/c;return mid-half,mid+half
        l,h=wil(p,n);ll,hh=wil(q,m)
        diff=(a*m-b*n)/(n*m)
        return result('Two-group effects',f'Independent groups A ({a}/{n}) and B ({b}/{m}). Newcombe difference with Wilson limits. Log-scale ratio intervals. Correction for ratios = {corr} per cell.',
        ['Measure','Estimate','95% low','95% high'],[['Risk difference A − B',fmt(diff),fmt(diff-math.hypot(p-l,hh-q)),fmt(diff+math.hypot(h-p,q-ll))],
        ratio('Risk ratio A / B',aa/(aa+ab)/(ba/(ba+bb)),math.sqrt(1/aa-1/(aa+ab)+1/ba-1/(ba+bb))),ratio('Odds ratio',aa*bb/ab/ba,math.sqrt(1/aa+1/ab+1/ba+1/bb))],
        'Use independent observations and a common outcome definition. Check sparse cells before sharing.')
    if action=='scale':
        x=matrix(text,minimum=5)
        n,k=x.shape
        if not 2<=k<=60 or x.size>500000:raise ValueError('Use 2–60 items and at most 500,000 values.')
        if np.min(np.ptp(x,axis=0))==0:raise ValueError('Remove constant items before calculating reliability.')
        # A common scale and column offsets leave alpha invariant. Centering
        # avoids loss of precision for scores with a large constant offset.
        means=x.mean(axis=0)
        x=x-x[0]
        x=x/np.max(np.abs(x))
        def varies(total,m):
            return np.ptp(total)>np.finfo(float).eps*4*m
        def alpha(y):
            total=y.sum(axis=1);m=y.shape[1]
            if m<=1 or not varies(total,m):return float('nan')
            v=np.var(total)
            return (1-y.var(axis=0).sum()/v)*m/(m-1)
        a=alpha(x)
        if not np.isfinite(a):raise ValueError('The total score has no variability.')
        rng=np.random.default_rng(7129);bs=np.array([alpha(x[rng.integers(n,size=n)]) for _ in range(500)])
        good=bs[np.isfinite(bs)]
        ci='unstable' if len(good)<450 else ' to '.join(map(fmt,np.quantile(good,[.025,.975])))
        rows=[]
        for j in range(k):
            other=np.delete(x,j,axis=1);v=other.sum(axis=1)
            r=np.corrcoef(x[:,j],v)[0,1] if varies(v,k-1) else float('nan')
            rows.append([j+1,fmt(means[j]),fmt(r),fmt(alpha(other))])
        return result('Scale reliability',f'Cronbach α = {fmt(a)}. Percentile 95% interval {ci}. {n} complete observations, {k} items, {len(good)}/500 valid bootstrap draws, seed 7129.',['Item','Mean','Corrected item–total r','α if dropped'],rows,'Align item directions first. Internal consistency does not establish construct validity or measurement equivalence across languages or communities.')
    if action=='policy':
        x=matrix(text,2,minimum=4,integer_cols=(0,1))
        if x.shape!=(4,2) or (x%1).any() or np.any(x<0) or np.any(x[:,1]<=0) or np.any(x[:,0]>x[:,1]):raise ValueError('Use four valid rows of event count and total.')
        p=x[:,0]/x[:,1]
        if np.any((p==0)|(p==1)):raise ValueError('The normal interval needs non-boundary proportions.')
        se=np.sqrt(p*(1-p)/x[:,1]);u=np.linalg.norm(se)
        rates=[Fraction(int(a),int(b)) for a,b in x]
        change_a=rates[1]-rates[0];change_b=rates[3]-rates[2]
        delta=float(change_a-change_b)
        return result('Policy difference in differences','Two populations, two periods, independent repeated cross-sections. Unpooled binomial variance. All changes are in percentage points.',
        ['Contrast','Change','95% low','95% high'],[[label,fmt(100*v),fmt(100*(v-Z*r)),fmt(100*(v+Z*r))] for label,v,r in [('Policy area',float(change_a),np.linalg.norm(se[:2])),('Comparison',float(change_b),np.linalg.norm(se[2:])),('Difference in differences',delta,u)]],
        'This comparison is descriptive. Assess parallel trends, implementation dates, compositional shifts, serial correlation and clustering with additional data.')
    if action=='weights':
        x=matrix(text,2,minimum=5);y,w=x.T
        if np.min(w)<=0:raise ValueError('Weights must be positive.')
        anchor=float(y[0]) if np.ptp(y)<abs(y[0])*.25 else 0.
        z=y-anchor
        if anchor and np.ptp(y)<abs(anchor)*1e-8:
            with localcontext() as ctx:
                ctx.prec=160
                source=matrix(text,2,numeric=False)
                origin=_decimal(source[0][0])
                z=np.array([float(_decimal(v)-origin) for v,_ in source])
        def measure(w):
            p=w/w.sum()
            centered=math.fsum(z*p)
            v=anchor+centered
            u=math.sqrt(len(w)/(len(w)-1))*math.hypot(*(p*(z-centered)))
            return [fmt(v),fmt(1/(p@p)),fmt(u),fmt(v-Z*u),fmt(v+Z*u)]
        return result('Weight sensitivity',f'{len(w)} independent observations. Ratio mean, Kish effective n and linearized standard error. Weights capped at the sample 95th percentile for sensitivity.',
        ['Weights','Mean','Effective n','SE','95% low','95% high'],[[k,*measure(v)] for k,v in [('Equal',np.ones_like(w)),('Supplied',w),('Capped',np.minimum(w,np.quantile(w,.95)))]],
        'This diagnostic assumes independent rows. Use survey-design software for stratified, clustered or replicate-weight inference.')
    if action=='agreement':
        rows=matrix(text,2,numeric=False,minimum=5)
        with localcontext() as ctx:
            ctx.prec=160
            diffs=[]
            for pair in rows:
                a,b=map(_decimal,pair)
                if max(abs(a),abs(b))>10**12:raise ValueError('Use measurements with magnitude at most 10¹².')
                diffs.append(float(b-a))
        n=len(diffs);m=math.fsum(diffs)/n
        offset=diffs[0]
        centered=[v-offset for v in diffs]
        center=math.fsum(centered)/n
        sd=math.hypot(*(v-center for v in centered))/math.sqrt(n-1)
        h=stats.t.ppf(.975,n-1)*sd/math.sqrt(n)
        return result('Measurement agreement',f'{n} complete pairs. Bland–Altman differences B − A, t interval for the mean difference and approximate normal limits of agreement.',
        ['Mean bias','95% low','95% high','Lower LoA','Upper LoA'],[[fmt(v) for v in [m,m-h,m+h,m-Z*sd,m+Z*sd]]],'Assess proportional bias, normality and changing variance before interpreting the limits. Each person should contribute one pair.')
    if action=='equivalence':
        est=val('estimate',-1e9,1e9);se=val('se',1e-10,1e9);df=val('df',1,1e8);margin=val('margin',1e-10,1e9)
        low=stats.t.sf((est+margin)/se,df);high=stats.t.cdf((est-margin)/se,df);w=stats.t.ppf(.95,df)*se
        return result('Equivalence test',f'Two one-sided t tests, α = 0.05 each. Estimate {est}, SE {se}, df {df}, symmetric margin ±{margin}.',
        ['90% low','90% high','Lower p','Upper p','TOST p'],[[fmt(est-w),fmt(est+w),*[fmt(z) if z>=1e-300 else '<1e-300' for z in (low,high,max(low,high))]]],'Define meaningful bounds with the community before examining estimates. A small conventional difference test p-value answers a different question.')
    if action=='intersection':
        r=matrix(text,2,False,5);k=val('minimum',5,10000,True)
        if any(not v for a in r for v in a):raise ValueError('Use explicit categories for skipped and missing responses.')
        from collections import Counter
        f=Counter(a for a,b in r);g=Counter(b for a,b in r);both=Counter(map(tuple,r))
        def summary(c):
            vals=np.array(list(c.values()))
            if len(r)<k or (vals<k).all():return ['Withheld']*3
            return [str(len(vals)),fmt((vals<k).mean()),fmt(vals[vals<k].sum()/len(r))]
        return result('Intersectional disclosure review',f'Explicit user-supplied categories. Cells below {k} observations are flagged. No category labels are returned.',
        ['Grouping','Distinct cells','Small cell fraction','Rows in small cells'],[['Field A',*summary(f)],['Field B',*summary(g)],['Joint',*summary(both)]],
        'This is a private planning diagnostic. Rare combinations and linked releases can identify individuals. Review aggregation with partners and avoid deriving identity from other attributes.')
    raise ValueError('Unknown analysis.')

