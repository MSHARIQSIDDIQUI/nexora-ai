"""Restricted evaluator for Nexora's reviewed inventory formula contract.

No arbitrary code, workbook macros, external references, or Excel process.
Only invoked after exact serialized native formula contract checks succeed.
Fixture inputs are synthetic and never modify the deliverable bytes.
"""
import re
from openpyxl.formula.tokenizer import Tokenizer
from openpyxl.utils.cell import column_index_from_string, get_column_letter

OPS = {"=": 1, "<": 1, ">": 1, "<=": 1, ">=": 1, "+": 2, "-": 2, "*": 3}
ARITY = {"IF": 3, "SUMIFS": 5, "COUNTIF": 2, "COUNTA": 1, "SUM": 1, "ISNUMBER": 1}

def parse(formula):
    tokens = Tokenizer(formula).items
    if len(tokens) > 128:
        raise ValueError("Formula token limit")
    i = 0
    def take():
        nonlocal i
        if i >= len(tokens):
            raise ValueError("Incomplete formula")
        t = tokens[i]
        i += 1
        return t
    def expr(minimum=1):
        t = take()
        if t.type == "OPERAND":
            if t.subtype == "RANGE":
                left = ("ref", t.value)
            elif t.subtype == "TEXT":
                left = ("value", t.value[1:-1].replace('""', '"'))
            elif t.subtype == "NUMBER":
                left = ("value", float(t.value))
            else:
                raise ValueError("Unsupported operand")
        elif t.type == "FUNC" and t.subtype == "OPEN":
            name = t.value[:-1]
            if name not in ARITY:
                raise ValueError("Unsupported function")
            args = []
            for index in range(ARITY[name]):
                if index:
                    sep = take()
                    if (sep.type, sep.subtype) != ("SEP", "ARG"):
                        raise ValueError("Invalid argument")
                args.append(expr())
            end = take()
            if (end.type, end.subtype) != ("FUNC", "CLOSE"):
                raise ValueError("Unclosed function")
            left = ("call", name, args)
        else:
            raise ValueError("Unsupported formula token")
        while i < len(tokens) and tokens[i].type == "OPERATOR-INFIX":
            op = tokens[i].value
            if op not in OPS:
                raise ValueError("Unsupported operator")
            if OPS[op] < minimum:
                break
            take()
            left = ("op", op, left, expr(OPS[op] + 1))
        return left
    result = expr()
    if i != len(tokens):
        raise ValueError("Unexpected formula suffix")
    return result

def equal(a, b):
    if isinstance(a, str) and isinstance(b, str):
        return a.casefold() == b.casefold()
    return a == b

def number(v):
    if v is None or v == "":
        return 0
    if type(v) in (int, float):
        return v
    raise ValueError("Non-numeric fixture value")

class Evaluator:
    def __init__(self, formulas, values):
        self.formulas = formulas
        self.values = values
        self.cache = {}
        self.active = set()

    def cell(self, sheet, address):
        key = (sheet, address)
        if key in self.cache:
            return self.cache[key]
        if key not in self.formulas:
            return self.values.get(key, "")
        if key in self.active:
            raise ValueError("Circular reference")
        self.active.add(key)
        try:
            value = self.evaluate(self.formulas[key], sheet)
            self.cache[key] = value
            return value
        finally:
            self.active.remove(key)

    def reference(self, ref, sheet):
        match = re.fullmatch(r"(?:(Inventory|Transactions|Dashboard)!)?([A-K])\$?([1-9][0-9]{0,3})(?::([A-K])\$?([1-9][0-9]{0,3}))?", ref.replace("$", ""))
        if not match:
            raise ValueError("Unsupported reference")
        name, col, row, end_col, end_row = match.groups()
        name = name or sheet
        start = int(row)
        if start > 2001:
            raise ValueError("Reference outside fixture bounds")
        if not end_col:
            return self.cell(name, col + row)
        finish = int(end_row)
        if col != end_col or finish < start or finish > 2001:
            raise ValueError("Unsupported range")
        return [self.cell(name, col + str(r)) for r in range(start, finish + 1)]

    def evaluate(self, node, sheet):
        kind = node[0]
        if kind == "value":
            return node[1]
        if kind == "ref":
            return self.reference(node[1], sheet)
        if kind == "op":
            op = node[1]
            a, b = (self.evaluate(n, sheet) for n in node[2:])
            if op == "=":
                return equal(a, b)
            a, b = number(a), number(b)
            if op == "+": return a + b
            if op == "-": return a - b
            if op == "*": return a * b
            if op == "<": return a < b
            if op == ">": return a > b
            if op == "<=": return a <= b
            if op == ">=": return a >= b
            raise ValueError("Unsupported operator")
        name, args = node[1:]
        if name == "IF":
            return self.evaluate(args[1] if self.evaluate(args[0], sheet) else args[2], sheet)
        vals = [self.evaluate(arg, sheet) for arg in args]
        if name == "SUMIFS":
            sums, first, key1, second, key2 = vals
            if not len(sums) == len(first) == len(second):
                raise ValueError("Mismatched ranges")
            return sum(number(v) for v, a, b in zip(sums, first, second) if equal(a, key1) and equal(b, key2))
        if name == "COUNTIF":
            return sum(equal(v, vals[1]) for v in vals[0])
        if name == "COUNTA":
            return sum(v != "" for v in vals[0])
        if name == "SUM":
            return sum(number(v) for v in vals[0])
        if name == "ISNUMBER":
            return type(vals[0]) in (int, float)
        raise ValueError("Unsupported function")

def inventory_fixture(rows, dashboard, capacity):
    # Use the real serialized formula cells, not regenerated expressions.
    formulas = {}
    for r, row in enumerate(rows[1:], 2):
        for col in (5, 6, 7, 8, 10, 11):
            formulas[("Inventory", get_column_letter(col) + str(r))] = parse(row[col-1])
    for r, row in enumerate(dashboard, 2):
        formulas[("Dashboard", "B" + str(r))] = parse(row[1])
    observations = []
    # Three independent scenarios fit even a capacity-one workbook. Test first
    # and last rows to expose wrong ranges; use fresh fixtures each time.
    for row in sorted({2, capacity + 1}):
        for receipts, issues, stock, value, alert in (
            (50, 20, 30, 3000, "OK"),
            (50, 45, 5, 500, "REORDER"),
            (0, 1, -1, -100, "NEGATIVE STOCK"),
        ):
            values = {("Inventory", "A"+str(row)): "TEST-SKU",
                      ("Inventory", "C"+str(row)): 0,
                      ("Inventory", "D"+str(row)): 10,
                      ("Inventory", "I"+str(row)): 100,
                      ("Transactions", "B2"): "TEST-SKU",
                      ("Transactions", "C2"): "Receipt",
                      ("Transactions", "D2"): receipts,
                      ("Transactions", "B2001"): "TEST-SKU",
                      ("Transactions", "C2001"): "Issue",
                      ("Transactions", "D2001"): issues,
                      ("Transactions", "B3"): "OTHER-SKU",
                      ("Transactions", "C3"): "Receipt",
                      ("Transactions", "D3"): 999}
            e = Evaluator(formulas, values)
            actual = tuple(e.cell("Inventory", col+str(row)) for col in ("E","F","G","H","J","K"))
            totals = tuple(e.cell("Dashboard", "B"+str(r)) for r in range(2, 9))
            expected = (receipts, issues, stock, alert, value, "OK")
            expected_totals = (1, stock, value, int(alert=="REORDER"), int(alert=="NEGATIVE STOCK"), 0, 0)
            observations.append((actual == expected and totals == expected_totals,
                                 f"row {row}: stock {actual[2]}, value {actual[4]}, alert {actual[3]}, dashboard {totals}"))
    # Duplicate SKU and missing cost checks on independent fixtures.
    values = {("Inventory","A2"):"DUP",("Inventory","C2"):2,("Inventory","D2"):0}
    if capacity >= 2:
        values.update({("Inventory","A3"):"DUP",("Inventory","C3"):1,("Inventory","D3"):0,("Inventory","I3"):5})
    e = Evaluator(formulas, values)
    missing = e.cell("Inventory","K2")
    duplicates = e.cell("Dashboard","B7")
    missing_count = e.cell("Dashboard","B8")
    observations.append((missing=="MISSING COST" and missing_count==1 and duplicates==(2 if capacity>=2 else 0),
                         f"missing cost {missing}; dashboard missing {missing_count}, duplicate rows {duplicates}"))
    return observations
