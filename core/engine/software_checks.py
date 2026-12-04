"""Bounded static inspection of software packages. Never imports uploaded modules."""
import ast
import io
import json
import re
import zipfile
from pathlib import PurePosixPath

MANIFESTS={"package.json","requirements.txt","pyproject.toml","Pipfile","Cargo.toml","go.mod","pom.xml","composer.json","Gemfile","Dockerfile"}
SOURCE_SUFFIXES={".py",".js",".mjs",".cjs",".ts",".tsx",".jsx",".java",".go",".rs",".php",".cs",".rb",".sh",".sql"}
def is_source_candidate(names):
    return any(PurePosixPath(n).name in MANIFESTS or PurePosixPath(n).suffix.lower() in SOURCE_SUFFIXES for n in names)

def inspect_source(data,names,check,blocked):
    syntax=[]; malformed=[]; parsed=0; scripts=0; manifests=[]; tests=[]; sensitive=[]; skipped=0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in sorted(names):
            p=PurePosixPath(name)
            if name.endswith("/"):continue
            lower=p.name.lower()
            if lower==".env" or (lower.startswith(".env.") and lower not in (".env.example",".env.sample",".env.template")) or lower.endswith((".pem",".key",".p12",".pfx")) or lower in ("id_rsa","id_ed25519"):
                sensitive.append(name)
            if p.name in MANIFESTS:manifests.append(name)
            if lower.startswith("test_") or lower.endswith(("_test.py",".test.js",".spec.js",".test.ts",".spec.ts",".test.mjs")) or "tests" in p.parts:tests.append(name)
            if p.suffix.lower() not in (".py",".json"):continue
            info=z.getinfo(name)
            if info.file_size>500_000 or parsed>=150:
                skipped+=1;continue
            parsed+=1
            try:
                raw=z.read(name)
                if p.suffix.lower()==".py":
                    # AST only: no imports, compilation to bytecode, eval or runtime execution.
                    ast.parse(raw,filename="uploaded.py")
                else:
                    def unique(pairs):
                        obj={}
                        for k,v in pairs:
                            if k in obj:raise ValueError("Duplicate key")
                            obj[k]=v
                        return obj
                    def invalid(value):raise ValueError("Invalid JSON constant")
                    obj=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique,parse_constant=invalid)
                    if lower=="package.json":
                        if not isinstance(obj,dict):raise ValueError("Manifest must be an object")
                        scripts+=len(obj.get("scripts",{})) if isinstance(obj.get("scripts"),dict) else 0
            except (SyntaxError,ValueError,UnicodeError,RecursionError):
                (syntax if p.suffix.lower()==".py" else malformed).append(name)
    check("Python syntax and JSON manifest parsing",not syntax and not malformed,
          f"{parsed} Python/JSON files parsed; {len(syntax)} Python syntax failures; {len(malformed)} JSON parse failures."
          + (" Files: "+", ".join((syntax+malformed)[:8]) if syntax or malformed else ""))
    check("Software package inventory",True,f"{len(manifests)} dependency/build manifests; {len(tests)} test-path candidates; {scripts} declared npm scripts. Presence does not establish executable tests.")
    if skipped:blocked("Source scan coverage",f"{skipped} files exceeded static scan bounds; inspect externally.")
    if sensitive:blocked("Potential secret-bearing files",f"{len(sensitive)} sensitive filename candidates detected. Review and remove actual secrets before delivery. Contents are not included in this report.")
    blocked("Software functional tests and dependency review","Static parsing does not verify behavior, dependencies, compilation of other languages, security, integration or deployment. Execute only reviewed source in a disposable environment. Local runner supports Python standard-library unittest only.")
