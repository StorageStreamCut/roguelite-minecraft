#!/usr/bin/env python3
"""Read one role's pinned context; never fetch, switch branches, edit, or execute a checkpoint."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

def git(*args):
    process = subprocess.run(["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if process.returncode:
        raise ValueError(f"Git object/ref unavailable ({args[-1]}). Fetch the named role/producer branch explicitly.")
    return process.stdout

def parse_sel(value, default):
    m = re.fullmatch(r"(?:(?P<sha>[0-9a-f]{40}):)?(?P<path>[A-Za-z0-9_./-]+)#L(?P<lo>[1-9][0-9]*)-L(?P<hi>[1-9][0-9]*)", value)
    if not m or '..' in PurePosixPath(m['path']).parts or m['path'].startswith('/'):
        raise ValueError("Invalid selector")
    return m['sha'] or default, m['path'], int(m['lo']), int(m['hi'])

def read_role(ns):
    key = ns.role.lower()
    # Resolve index once. Use object IDs in later invocations to avoid mutable ref races.
    pin = git("rev-parse","--verify","--end-of-options",ns.index+"^{commit}").decode().strip()
    raw = git("show",f"{pin}:docs/context/state/{key}.json")
    if len(raw) > 2048:
        raise ValueError("Over-budget card (>2048 UTF-8 bytes).")
    card = json.loads(raw)
    snap = card["snapshot"]
    if not re.fullmatch(r"[a-f0-9]{40}",snap) or card["role"] != key or card["v"] != 1:
        raise ValueError("Invalid card identity.")
    if ns.field is None:
        if ns.lines: raise ValueError("--lines needs --read")
        return raw
    sha, path, lo, hi = parse_sel(card['read'][ns.field], snap)
    if ns.lines:
        l,h = map(int,ns.lines.split(':'))
        if l < lo or h > hi or l > h: raise ValueError(f"Pick a subrange of {lo}:{hi}.")
        lo,hi=l,h
    if lo > hi: raise ValueError("Invalid provenance range.")
    obj=f"{sha}:{path}"
    if int(git("cat-file","-s",obj))>2*1024*1024: raise ValueError("Not a compact text source; use its manifest.")
    full=git("show",obj).splitlines(keepends=True)
    if hi>len(full): raise ValueError("Selector beyond file length.")
    data=b"".join(full[lo-1:hi])
    if len(data)>6000: raise ValueError(f"Selection {lo}:{hi} is {len(data)} bytes. Use --lines LO:HI within it; do not treat a partial section as a complete contract.")
    data.decode('utf-8')
    return data

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("role",choices=["a","b","d","m","lab"])
    p.add_argument("--index",default="HEAD",help="Ref containing the cards; for sidecar use origin/feature/context-optimization")
    p.add_argument("--read",dest="field",help="One name from card.read")
    p.add_argument("--lines",help="For a long contract: inclusive absolute LO:HI, within the selected range")
    try:
        sys.stdout.buffer.write(read_role(p.parse_args()))
    except (ValueError,KeyError,OSError) as exc:
        print(f"context: {exc}",file=sys.stderr)
        sys.exit(2)
