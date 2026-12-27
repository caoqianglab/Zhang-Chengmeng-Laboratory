"""Aggregate estimands, reported percentage checks, and independent group comparisons."""
from fractions import Fraction
from decimal import Decimal,InvalidOperation
from math import sqrt
from scipy.stats import chi2,norm

def handle(action,d):
    from methods import result, matrix, fmt, Z
    raw=d.get('text','')
    if action=='rounding':
        data=matrix(raw,3,numeric=False)
        if len(data)>500:raise ValueError('Check at most 500 rows per run.')
        rows=[]
        def whole(s):
            if len(s)>10 or not s.isascii() or not s.isdigit():raise ValueError('Enter counts and maximum sample sizes in whole digits.')
            return int(s)
        for j,(count,percentage,maximum) in enumerate(data):
            x,cap=whole(count),whole(maximum)
            if x>cap or cap<1:raise ValueError('The eligible sample must be positive and at least the count.')
            pct=percentage.removesuffix('%').strip()
            if not pct.isascii() or len(pct)>11 or any(c not in '0123456789.' for c in pct) or pct.endswith('.'):
                raise ValueError('Use percentages on the 0 to 100 scale, retaining the published decimal places.')
            try:p=Decimal(pct)
            except InvalidOperation:raise ValueError('Check the percentage field.') from None
            precision=-p.as_tuple().exponent
            if not 0<=p<=100 or not 0<=precision<=6:raise ValueError('Use a percentage from 0 to 100 with up to six decimal places.')
            half=Fraction(1,2*10**precision)
            low=Fraction(p)-half
            high=Fraction(p)+half
            lo=max(1,x,int((100*x)//high)+1)
            hi=min(cap,int((100*x)//low)) if low>0 else cap
            n=max(0,hi-lo+1)
            rows.append([j+1,x,pct,cap,n,lo if n else '—',hi if n else '—','Conflict' if not n else 'Unique' if n==1 else 'Multiple'])
        return result('Reported denominator check','Compatible integer denominators for unweighted percentages rounded half up. The last decimal place, including a trailing zero, fixes the tolerance.',
        ['Row','Count','Reported %','Maximum n','Matches','Min n','Max n','Status'],rows,
        'A match describes arithmetic compatibility. Check weighting, suppression, changing item eligibility and the original table before using any candidate denominator.')
    x=matrix(raw,4 if action=='care' else 2,minimum=1 if action=='care' else 2,integer_cols=range(4 if action=='care' else 2))
    if (x<0).any() or (x>1e9).any():raise ValueError('Use whole counts from zero to one billion.')
    if action=='care':
        if len(x)!=1:raise ValueError('Supply one row containing the four mutually exclusive responses.')
        a,b,c,d=map(int,x[0])
        if min(a,b,c,d)<5:raise ValueError('Each of the four counts must reach five to report linked margins.')
        total=a+b+c+d
        out=[]
        for label,k,n in [('Unmet / all answers',b,total),('Unmet / wanted',b,a+b),('Received / wanted',a,a+b),('Received / did not want',c,c+d),('Wanted / all answers',a+b,total)]:
            mid=(k+Z*Z/2)/(n+Z*Z)
            half=Z*sqrt(k*(n-k)/n+Z*Z/4)/(n+Z*Z)
            out.append([label,k,n,fmt(k/n),fmt(mid-half),fmt(mid+half)])
        return result('Service preference and receipt','One service and one recall window. The same four response counts contribute to different denominators. Proportions use Wilson 95% intervals.',
            ['Measure','Count','Base','Proportion','Lower 95%','Upper 95%'],out,
            'Keep undecided, skipped and unasked responses separate. Receiving a service that was not wanted does not establish coercion. These estimates overlap and must not be pooled.')
    if action!='omnibus':raise ValueError('Unknown summary operation.')
    if len(x)>100:raise ValueError('Use up to 100 independent groups.')
    if (x[:,0]<5).any() or ((x[:,1]-x[:,0])<5).any():raise ValueError('Each group needs at least five events and five non-events.')
    N=sum(map(int,x[:,1]));Y=sum(map(int,x[:,0]));p=Y/N
    residuals=[];stat=0
    for y,n in x:
        if int(n)*min(Y,N-Y)<5*N:raise ValueError('An expected count is below five. Revisit sparse strata or use an appropriate exact procedure.')
        v=int(n)*Y*(N-Y)/(N*N)
        diff=(int(y)*N-int(n)*Y)/N
        stat+=diff*diff/v
        residuals.append(diff/sqrt(v*(1-n/N)))
    df=len(x)-1
    pv=float(chi2.sf(stat,df))
    effect=sqrt(stat/N)
    rawp=[float(2*norm.sf(abs(r))) for r in residuals]
    order=sorted(range(len(x)),key=rawp.__getitem__)
    holm=[0]*len(x);maximum=0
    for rank,i in enumerate(order):
        maximum=max(maximum,(len(x)-rank)*rawp[i]);holm[i]=min(1,maximum)
    def prob(q):return fmt(q) if q>=1e-300 else '<1e-300'
    summary=f'Pearson χ² = {fmt(stat)}, df = {df}, p = {prob(pv)}. Cramér’s V = {fmt(effect)}. {N:,} observations. No continuity correction.'
    return result('Independent group proportions',summary,['Group','Events','Total','Proportion','Expected','Adjusted z','Holm p'],
        [[i+1,int(y),int(n),fmt(y/n),fmt(n*p),fmt(residuals[i]),prob(holm[i])] for i,(y,n) in enumerate(x)],
        'Each row is an independent group. Adjusted Pearson residuals compare the observed count to the common-rate expectation. Two-sided normal tails use Holm adjustment across groups. These are not pairwise tests. Do not interpret a group label as a cause.',
        metrics=dict(chi2=stat,df=df,p=pv,v=effect,n=N,events=Y))

