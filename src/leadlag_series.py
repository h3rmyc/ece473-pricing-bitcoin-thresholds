import json,random,statistics as st,collections,math
R=json.load(open('ll_series.json'))
def corr(x,y):
    n=len(x)
    if n<8:return None
    mx,my=sum(x)/n,sum(y)/n;sx=math.sqrt(sum((a-mx)**2 for a in x));sy=math.sqrt(sum((b-my)**2 for b in y))
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sx*sy) if sx>0 and sy>0 else None
for nm in('BTC','ETH'):
    ser=[(d,t,l,{m:(k,dd) for m,k,dd in s}) for d,t,l,s in R[nm] if len(s)>=5]
    print(nm,'series',len(ser))
    for lad in('all','early','late'):
        S=[x for x in ser if lad=='all' or x[2]==lad]
        line=[]
        for L in range(-3,4):
            pairs=[]
            for d,t,l,s in S:
                for m in s:
                    if (m-1) in s and (m+L) in s and (m+L-1) in s:
                        dk=s[m][0]-s[m-1][0];dd=s[m+L][1]-s[m+L-1][1]
                        pairs.append((d,dk,dd))
            c=corr([p[1] for p in pairs],[p[2] for p in pairs]) if len(pairs)>=8 else None
            bd=collections.defaultdict(list)
            for p in pairs:bd[p[0]].append(p)
            if c is not None and len(bd)>3:
                random.seed(1);bs=[]
                ks=list(bd)
                for _ in range(300):
                    q=[];[q.extend(bd[k]) for k in random.choices(ks,k=len(ks))]
                    cc=corr([a[1] for a in q],[a[2] for a in q])
                    if cc is not None:bs.append(cc)
                bs.sort();ci=(bs[int(.025*len(bs))],bs[int(.975*len(bs))])
            else:ci=(0,0)
            line.append((L,len(pairs),c,ci))
        print(' ',lad,' '.join(f'L{L:+d}:n={n},r={(c if c is not None else float("nan")):+.2f}[{ci[0]:+.2f},{ci[1]:+.2f}]' for L,n,c,ci in line))
