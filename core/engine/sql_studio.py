import re
import sqlite3

def ident(value):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,62}",value) or value.lower().startswith("sqlite_"):
        raise ValueError("Invalid identifier")
    return '"'+value+'"'

def generate_schema(tables):
    if not 1<=len(tables)<=30:
        raise ValueError("Require 1–30 tables")
    lookup={}
    for t in tables:
        name=t["name"]
        ident(name)
        if name.lower() in lookup: raise ValueError("Duplicate table")
        cols=t["columns"]
        if not 1<=len(cols)<=50: raise ValueError("Require 1–50 columns")
        names=set()
        for c in cols:
            ident(c["name"])
            if c["name"].lower() in names: raise ValueError("Duplicate column")
            names.add(c["name"].lower())
            if c["type"] not in ("INTEGER","REAL","TEXT","BLOB","NUMERIC"): raise ValueError("Unsupported type")
        if sum(bool(c.get("primary_key")) for c in cols)!=1: raise ValueError("Require one primary key per table")
        lookup[name.lower()]=t
    statements=[]
    for t in tables:
        parts=[]
        for c in t["columns"]:
            p=ident(c["name"])+" "+c["type"]
            if c.get("primary_key"): p+=" PRIMARY KEY NOT NULL"
            elif not c.get("nullable",True): p+=" NOT NULL"
            ref=c.get("references")
            if ref:
                target=lookup.get(ref["table"].lower())
                if not target: raise ValueError("Unknown referenced table")
                pk=next(x for x in target["columns"] if x.get("primary_key"))
                if pk["name"].lower()!=ref["column"].lower() or pk["type"]!=c["type"]: raise ValueError("Reference must match target primary key and type")
                p+=" REFERENCES "+ident(ref["table"])+" ("+ident(ref["column"])+")"
            parts.append(p)
        statements.append("CREATE TABLE "+ident(t["name"])+" (\n  "+",\n  ".join(parts)+"\n);")
    sql="PRAGMA foreign_keys=ON;\nBEGIN;\n"+"\n\n".join(statements)+"\nCOMMIT;\n"
    db=sqlite3.connect(":memory:")
    try:
        db.executescript(sql)
        if db.execute("PRAGMA foreign_key_check").fetchall(): raise ValueError("Foreign key validation failed")
    except sqlite3.Error as exc: raise ValueError("SQLite schema validation failed") from exc
    finally: db.close()
    return sql
