#!/usr/bin/env python3
"""Optional local-only runner for HUMAN-REVIEWED Python projects. Never called by the web server.
Requires a local Docker installation and an already available Python image.
No network, no writable project mount, no host credentials passed deliberately.
Docker is defense in depth, NOT a guarantee against hostile code. Do not run unknown code.
"""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import uuid

def run(folder,image,timeout):
    root=pathlib.Path(folder).resolve(strict=True)
    if not root.is_dir() or not (root/"tests").is_dir():
        raise ValueError("Choose a reviewed source directory with a tests/ folder")
    if root==pathlib.Path(root.anchor) or root==pathlib.Path.home().resolve():
        raise ValueError("Do not mount a home or filesystem root")
    if "," in str(root) or "\n" in str(root):
        raise ValueError("Unsupported directory path")
    digest=hashlib.sha256()
    count=0;total=0
    for p in sorted(root.rglob("*")):
        if p.is_symlink():raise ValueError("Symbolic links are not allowed")
        if p.is_dir():continue
        if not p.is_file():raise ValueError("Only regular files allowed")
        rel=p.relative_to(root).as_posix()
        if any(part in (".git",".env","node_modules","__pycache__") or part.startswith(".env.") and part not in (".env.example",".env.sample",".env.template") for part in p.relative_to(root).parts) or p.suffix.lower() in (".pem",".key",".p12",".pfx"):
            raise ValueError("Remove secrets, VCS metadata and generated dependencies before testing")
        count+=1;total+=p.stat().st_size
        if count>500 or total>20_000_000:raise ValueError("Project exceeds runner bounds")
        digest.update(rel.encode()+b"\0"+hashlib.sha256(p.read_bytes()).digest())
    # Resolve existing local image to an immutable image ID; never pull automatically.
    image_id=subprocess.check_output(["docker","image","inspect","--format","{{.Id}}",image],text=True,timeout=15).strip()
    if not image_id.startswith("sha256:"):raise ValueError("Invalid local image ID")
    name="nexora-reviewed-"+uuid.uuid4().hex
    cmd=["docker","run","--rm","--name",name,"--pull=never","--network=none","--read-only","--cap-drop=ALL","--security-opt=no-new-privileges","--user=65534:65534","--memory=256m","--memory-swap=256m","--cpus=0.5","--pids-limit=64","--tmpfs","/tmp:rw,noexec,nosuid,nodev,size=32m","--mount","type=bind,src="+str(root)+",dst=/project,readonly","--workdir=/project","--env","PYTHONDONTWRITEBYTECODE=1","--env","HOME=/tmp","--entrypoint","python",image_id,"-B","-m","unittest","discover","-s","tests","-v"]
    result={"source_snapshot_sha256":digest.hexdigest(),"image_id":image_id,"files":count,"method":"Local reviewed Python unittest; no network; exit status only, review actual output","exit_code":None}
    try:
        completed=subprocess.run(cmd,timeout=timeout)
        result["exit_code"]=completed.returncode
    except subprocess.TimeoutExpired:
        result["timed_out"]=True
    finally:
        subprocess.run(["docker","rm","-f",name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15,check=False)
    print(json.dumps(result,indent=2))
    return 0 if result["exit_code"]==0 else 1

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("--image",default="python:3.11-slim")
    parser.add_argument("--timeout",type=int,default=60,choices=range(10,121),metavar="10–120")
    parser.add_argument("--reviewed",action="store_true",help="Confirm human review of all project files, tests, dependencies and local image")
    args=parser.parse_args()
    if not args.reviewed:parser.error("Explicit human review is required. Never run unknown source.")
    sys.exit(run(args.folder,args.image,args.timeout))
