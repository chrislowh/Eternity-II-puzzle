import math,collections
rows=open(r"data.csv").read().splitlines()[1:]
P=[tuple(int(x,2) for x in l.split(',')[:4]) for l in rows]
E=65535
# border-colour half-edges (on edge pieces, the sides adjacent to frame along the frame) vs interior half-edges
bc=collections.Counter(); ic=collections.Counter()
for p in P:
    n=sum(c==E for c in p)
    for i,c in enumerate(p):
        if c==E: continue
        if n>0 and (p[(i-1)%4]==E or p[(i+1)%4]==E) and p[(i+2)%4]!=E: bc[c]+=1
        else: ic[c]+=1
def pm(cnt):
    t=sum(cnt.values()); return sum(v*(v-1) for v in cnt.values())/(t*(t-1))
pb,pi=pm(bc),pm(ic)
print("frame edges",sum(bc.values())//2,"p_match",round(pb,4)," inner edges",sum(ic.values())//2,"p_match",round(pi,4))
nb=60; ni=420  # 60 along-frame joins, 420 others
lgN=math.lgamma(5)+math.lgamma(57)+math.lgamma(196)+195*math.log(4)  # corners, edges, interior minus starter
print("log10 boards ~",round(lgN/math.log(10),1))
# distribution of matches: binomial convolution (independence approx)
def binom(n,p):
    return [math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+k*math.log(p)+(n-k)*math.log(1-p) if 0<p<1 else 0 for k in range(n+1)]
B=binom(nb,pb); I=binom(ni,pi)
for s in [455,460,461,462,465,467,470,475,480]:
    terms=[B[a]+I[s-a] for a in range(nb+1) if 0<=s-a<=ni]
    m=max(terms); l=m+math.log(sum(math.exp(t-m) for t in terms))
    print(s,"log10 E[#boards with exactly s] ~",round((lgN+l)/math.log(10),1))
