"""Boundary tests. Expected values are worked by hand from the slab table."""
from engine import compute, presumptive_income
# (label, regime, taxable income, expected total tax)
CASES = [
 ("B1 new, below nil limit","new",400000,0),
 ("B2 new, at rebate limit","new",1200000,0),
 ("B3 new, Rs 10 above limit","new",1200010,10),
 ("B4 new, inside relief","new",1250000,52000),
 ("B5 new, relief nearly ends","new",1270000,72800),
 ("B6 new, relief over","new",1271000,73476),
 ("B7 new, 16 lakh","new",1600000,124800),
 ("B8 new, 24 lakh","new",2400000,312000),
 ("B9 new, 30 lakh","new",3000000,499200),
 ("B10 old, at rebate limit","old",500000,0),
 ("B11 old, Rs 10 above limit","old",500010,13002),
 ("B12 old, 10 lakh","old",1000000,117000),
]
def run():
    rows=[]
    for name,reg,ti,exp in CASES:
        got=compute(ti,reg,salaried=False)["total"]
        rows.append((name,ti,exp,got,got==exp))
    # input validation
    for bad in (lambda: compute(-1,"new"), lambda: compute(6000000,"new"),
                lambda: presumptive_income(25000000,20000000)):
        try: bad(); raise AssertionError("expected rejection")
        except ValueError: pass
    assert compute(2000000,"old",deductions={"investments":900000})["ti"]==1800000
    assert presumptive_income(10000000,6000000)==680000
    return rows
if __name__=="__main__":
    rows=run()
    for r in rows: print(r)
    print(sum(r[-1] for r in rows),"of",len(rows),"passed")
