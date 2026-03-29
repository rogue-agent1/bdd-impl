#!/usr/bin/env python3
"""bdd_impl - Binary Decision Diagrams with reduction and apply."""
import sys, argparse

class BDDNode:
    def __init__(self, var=None, low=None, high=None, value=None):
        self.var = var; self.low = low; self.high = high; self.value = value
    def is_terminal(self): return self.value is not None
    def __repr__(self):
        if self.is_terminal(): return f"T({self.value})"
        return f"N({self.var})"

ZERO = BDDNode(value=0)
ONE = BDDNode(value=1)

class BDD:
    def __init__(self, variables):
        self.variables = variables
        self._cache = {}

    def mk(self, var, low, high):
        if low is high: return low
        key = (var, id(low), id(high))
        if key in self._cache: return self._cache[key]
        node = BDDNode(var, low, high)
        self._cache[key] = node
        return node

    def from_expr(self, expr_fn):
        return self._build(expr_fn, 0)

    def _build(self, expr_fn, var_idx):
        if var_idx >= len(self.variables):
            return ONE if expr_fn({}) else ZERO
        var = self.variables[var_idx]
        def with_val(val):
            orig = expr_fn
            def new_fn(env):
                e = dict(env); e[var] = val; return orig(e)
            return new_fn
        low = self._build(with_val(False), var_idx + 1)
        high = self._build(with_val(True), var_idx + 1)
        return self.mk(var, low, high)

    def apply(self, op, f, g):
        if f.is_terminal() and g.is_terminal():
            return ONE if op(f.value, g.value) else ZERO
        if f.is_terminal(): fvar = len(self.variables)
        else: fvar = self.variables.index(f.var)
        if g.is_terminal(): gvar = len(self.variables)
        else: gvar = self.variables.index(g.var)
        var_idx = min(fvar, gvar)
        var = self.variables[var_idx]
        f_low = f.low if not f.is_terminal() and f.var == var else f
        f_high = f.high if not f.is_terminal() and f.var == var else f
        g_low = g.low if not g.is_terminal() and g.var == var else g
        g_high = g.high if not g.is_terminal() and g.var == var else g
        low = self.apply(op, f_low, g_low)
        high = self.apply(op, f_high, g_high)
        return self.mk(var, low, high)

    def sat_count(self, node, var_idx=0):
        if node is ZERO: return 0
        if node is ONE: return 2 ** (len(self.variables) - var_idx)
        nidx = self.variables.index(node.var)
        skip = 2 ** (nidx - var_idx)
        return skip * (self.sat_count(node.low, nidx + 1) + self.sat_count(node.high, nidx + 1))

    def all_sat(self, node, assignment=None):
        if assignment is None: assignment = {}
        if node is ZERO: return []
        if node is ONE: return [dict(assignment)]
        results = []
        assignment[node.var] = False
        results.extend(self.all_sat(node.low, dict(assignment)))
        assignment[node.var] = True
        results.extend(self.all_sat(node.high, dict(assignment)))
        return results

    def node_count(self, node, seen=None):
        if seen is None: seen = set()
        if id(node) in seen or node.is_terminal(): return 0
        seen.add(id(node))
        return 1 + self.node_count(node.low, seen) + self.node_count(node.high, seen)

def main():
    p = argparse.ArgumentParser(description="Binary Decision Diagrams")
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo:
        bdd = BDD(["a", "b", "c"])
        f = bdd.from_expr(lambda e: e.get("a", False) and (e.get("b", False) or e.get("c", False)))
        g = bdd.from_expr(lambda e: not e.get("a", False) or e.get("c", False))
        print(f"f nodes: {bdd.node_count(f)}, sat_count: {bdd.sat_count(f)}")
        print(f"g nodes: {bdd.node_count(g)}, sat_count: {bdd.sat_count(g)}")
        h = bdd.apply(lambda a, b: a and b, f, g)
        print(f"f AND g: nodes={bdd.node_count(h)}, sat_count={bdd.sat_count(h)}")
        print(f"Solutions: {bdd.all_sat(h)}")
    else: p.print_help()

if __name__ == "__main__":
    main()
