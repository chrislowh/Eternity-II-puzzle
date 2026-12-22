import json,sys,collections
rows=open(sys.argv[1]).read().splitlines()
print("header:",rows[0])
P=[]
for l in rows[1:]:
    f=l.split(',')
    P.append(tuple(int(x,2) for x in f[:4]))
print("pieces",len(P))
# colour stats
cols=collections.Counter(c for p in P for c in p)
print("distinct colours",len(cols), "zeroish", [c for c in cols if c in (0,65535)])
ext=65535
kind=collections.Counter(sum(c==ext for c in p) for p in P); print("ext-side counts",kind)
border=set(c for p in P if ext in p for i,c in enumerate(p) if c!=ext and (p[(i+1)%4]==ext or p[(i-1)%4]==ext))
inner=set(cols)-{ext}-border
print("border colours",len(border),"interior colours",len(inner-border) )
# check every colour appears even number of times (needed for perfect)
odd=[c for c,n in cols.items() if c!=ext and n%2]; print("odd-count colours",odd)
print("piece139",P[139])
b=json.load(open(sys.argv[2]))
assert len(b)==256 and sorted(t//4 for t in b)==list(range(256))
def rot(p,r): # r clockwise quarter turns: new north = old west
    return tuple(p[(k-r)%4] for k in range(4))
A=[rot(P[t//4],t%4) for t in b]
for i,a in enumerate(A):
    r,c=divmod(i,16)
    want=(r==0,c==15,r==15,c==0)
    assert tuple(x==ext for x in a)==want,(i,a)
h=sum(A[r*16+c][1]==A[r*16+c+1][3] for r in range(16) for c in range(15))
v=sum(A[r*16+c][2]==A[(r+1)*16+c][0] for r in range(15) for c in range(16))
print("I8 tile",b[135],"=> piece",b[135]//4,"rot",b[135]%4)
print("score",h+v,"h",h,"v",v)
bad=[(i//16,i%16,'E') for i in range(256) if i%16<15 and A[i][1]!=A[i+1][3]]+[(i//16,i%16,'S') for i in range(240) if A[i][2]!=A[i+16][0]]
print(len(bad),bad)
