"""Short forms for writing answers."""
def q_(doc, quote): return {"doc": doc, "quote": quote}
def pic_(doc, picture, quote): return {"doc": doc, "picture": picture, "quote": quote}
def A(a, say=None, *e, **k): return {"answer": a, **({"say": say} if say else {}), **({"evidence": list(e)} if e else {}), **k}
N, D = A("not stated"), A("does not arise")
def S(say, *e, **k): return A("stated", say, *e, **k)
def PT(say, *e, **k): return A("partly", say, *e, **k)
def C(say, *e): return A("conflicting", say, *e)
def E(say, *e): return A("elsewhere", say, *e)
