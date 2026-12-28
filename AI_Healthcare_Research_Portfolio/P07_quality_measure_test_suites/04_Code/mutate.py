"""Enumerate every first-order mutant of measures.py for a fixed operator set."""
import ast, copy, os
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(f"{HERE}/measures.py").read()
REL = {ast.Lt:[ast.LtE,ast.Gt], ast.LtE:[ast.Lt,ast.GtE], ast.Gt:[ast.GtE,ast.Lt], ast.GtE:[ast.Gt,ast.LtE], ast.Eq:[ast.NotEq], ast.NotEq:[ast.Eq], ast.Is:[ast.IsNot], ast.IsNot:[ast.Is]}
def options(n):
    """(operator, description, function that edits a copied node and returns its replacement)"""
    o = []
    if isinstance(n, ast.Compare):
        for i, op in enumerate(n.ops):
            for r in REL.get(type(op), []):
                o.append(("relational", f"{type(op).__name__}->{r.__name__}", lambda m,i=i,r=r: (m.ops.__setitem__(i, r()), m)[1]))
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
        step = .1 if isinstance(n.value, float) and n.value > 1 else (.01 if isinstance(n.value, float) else 1)
        for d in (step, -step): o.append(("constant", f"{n.value}->{round(n.value+d,2)}", lambda m,d=d: ast.Constant(round(m.value+d,2) if isinstance(m.value,float) else m.value+d)))
    if isinstance(n, ast.BoolOp):
        r = ast.Or if isinstance(n.op, ast.And) else ast.And
        o.append(("connective", f"{type(n.op).__name__}->{r.__name__}", lambda m,r=r: ast.BoolOp(r(), m.values)))
        for i in range(len(n.values)):
            o.append(("condition dropped", f"operand {i}: {ast.unparse(n.values[i])}", lambda m,i=i: (lambda v: v[0] if len(v)==1 else ast.BoolOp(m.op, v))([x for j,x in enumerate(m.values) if j!=i])))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): o.append(("negation", "not removed", lambda m: m.operand))
    if isinstance(n, ast.If): 
        o.append(("branch removed", f"if {ast.unparse(n.test)}", lambda m: (setattr(m, "test", ast.Constant(False)), m)[1]))
        if n.orelse: o.append(("branch removed", f"always {ast.unparse(n.test)}", lambda m: (setattr(m, "test", ast.Constant(True)), m)[1]))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("min","max"):
        r = "max" if n.func.id == "min" else "min"; o.append(("min/max", f"{n.func.id}->{r}", lambda m,r=r: (setattr(m.func,"id",r), m)[1]))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "set" and n.args: o.append(("deduplication", "set->list", lambda m: (setattr(m.func,"id","list"), m)[1]))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "sorted": o.append(("ordering", "sorted->list", lambda m: (setattr(m.func,"id","list"), m)[1]))
    if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
        r = ast.Sub if isinstance(n.op, ast.Add) else ast.Add; o.append(("arithmetic", f"{type(n.op).__name__}->{r.__name__}", lambda m,r=r: (setattr(m,"op",r()), m)[1]))
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitAnd): o.append(("connective", "set and->or", lambda m: (setattr(m,"op",ast.BitOr()), m)[1]))
    return o
class Rep(ast.NodeTransformer):
    def __init__(s, k, f): s.k, s.f, s.i = k, f, -1
    def visit(s, n):
        s.i += 1; me = s.i; n = s.generic_visit(n)
        return s.f(n) if me == s.k else n
def order(tree):  # same pre-order numbering as Rep
    out = []
    def go(n): out.append(n); [go(c) for c in ast.iter_child_nodes(n)]
    go(tree); return out
TREE = ast.parse(SRC)
def calls(fn, defs, seen):
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and n.id in defs and n.id not in seen: seen.add(n.id); calls(defs[n.id], defs, seen)
    return seen
DEFS = {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}
DEFS.update({n.targets[0].id: n for n in TREE.body if isinstance(n, ast.Assign) and n.targets[0].id != "MEASURES"})
def mutants():
    owner = {}
    for name, n in DEFS.items():
        for x in ast.walk(n): owner[id(x)] = name
    users = {name: [m.upper() for m in ("m1","m2","m3","m4","m5","m6") if name == m or name in calls(DEFS[m], DEFS, set())] for name in DEFS}
    for k, n in enumerate(order(TREE)):
        for op, desc, f in options(n):
            t = Rep(k, f).visit(copy.deepcopy(TREE)); src = ast.unparse(ast.fix_missing_locations(t))
            for m in users.get(owner.get(id(n)), []):
                yield dict(measure=m, function=owner[id(n)], line=n.lineno, operator=op, change=desc, source=src)
def build(src):
    ns = {"__name__": "mutant"}; exec(compile(src, "mutant", "exec"), ns); return ns["MEASURES"]
if __name__ == "__main__":
    import collections; L = list(mutants()); print(len(L), collections.Counter(x["measure"] for x in L), collections.Counter(x["operator"] for x in L))
    assert ast.unparse(Rep(-5, None).visit(copy.deepcopy(TREE))) == ast.unparse(TREE)
    print([ (x["change"]) for x in L if x["function"]=="m1"][:12])
