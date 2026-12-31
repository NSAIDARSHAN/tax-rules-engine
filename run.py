import json
from engine import compute, presumptive_income
P=json.load(open("profiles.json"))
for k,p in P.items():
    g=p.get("gross") or presumptive_income(p["turnover"],p["digital"])
    n=compute(g,"new",salaried=p["salaried"]); o=compute(g,"old",salaried=p["salaried"],deductions=p["deductions"])
    x=0
    while compute(g,"old",salaried=p["salaried"],deductions=p["deductions"],extra=x)["total"]>n["total"]: x+=1000
    print(k,g,n["ti"],n["total"],o["ti"],o["total"],o["total"]-n["total"],x,n["slab_tax"],n["after"])
grid=range(300000,3000001,1000)
curves={"new":[compute(g,"new")["total"] for g in grid],"nr":[compute(g,"new",relief=False)["total"] for g in grid],
 "o1":[compute(g,"old",deductions=P["P1"]["deductions"])["total"] for g in grid],"o2":[compute(g,"old",deductions=P["P3"]["deductions"])["total"] for g in grid]}
print("points",len(grid))
for k in ("new","o1","o2"): print(k,"monotone",all(b>=a for a,b in zip(curves[k],curves[k][1:])))
binds=[g for g,a,b in zip(grid,curves["new"],curves["nr"]) if a<b and g>1275000]
print("binds",binds[0],binds[-1])
for g in (1275000,1276000): print(g,compute(g,"new")["total"],compute(g,"new",relief=False)["total"])
print("new<=old everywhere",all(a<=b and a<=c for a,b,c in zip(curves["new"],curves["o1"],curves["o2"])))
