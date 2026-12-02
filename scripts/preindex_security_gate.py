#!/usr/bin/env python3
"""Explicit indexing approval cannot deploy over old publicly cached sources."""
import os
import subprocess
from search_submission import approved,ORIGIN

SENSITIVE=("/build.py","/site_renderer.py","/data/products.json")

def _probe(url):
    """Return the final HTTP status, failing closed on transport errors.

    The Actions runner has occasionally stalled in Python's urllib while
    following the www->apex redirect even though the same endpoint is a
    confirmed 410.  curl is already a required runner primitive and gives us
    bounded redirect, connect, and retry behaviour.  A transport failure is
    never treated as a safe tombstone.
    """
    result=subprocess.run([
        "curl","--silent","--show-error","--location",
        "--connect-timeout","8","--max-time","20",
        "--retry","2","--retry-delay","1",
        "--output",os.devnull,"--write-out","%{http_code}",
        "-H","User-Agent: XUYI-Launch-Security-Gate/1.0",
        "-H","Cache-Control: no-cache",url,
    ],capture_output=True,text=True,check=False)
    if result.returncode!=0:
        detail=(result.stderr or "transport error").strip()
        raise RuntimeError("Source tombstone probe unavailable: "+url+" ("+detail+")")
    try:
        return int((result.stdout or "").strip()[-3:])
    except ValueError as error:
        raise RuntimeError("Source tombstone probe returned no HTTP status: "+url) from error

def check():
    if not approved():
        print("XUYI_PUBLIC_INDEX_SECURITY_GUARD_IDLE: indexingApproved=false")
        return
    failed=[]
    # Both hostnames must refuse the former source URLs before indexing can open.
    # Check original URLs, not only cache-busting query variants.
    for host in (ORIGIN,ORIGIN.replace("https://","https://www.",1)):
        for path in SENSITIVE:
            code=_probe(host+path)
            if code not in (404,410):failed.append((host+path,code))
    if failed:
        raise RuntimeError("Refusing Google/Bing/Yandex/Baidu indexing release: "
                           "Cloudflare old-source cache is accessible: "+str(failed))
    print("XUYI_PREINDEX_SECURITY_GATE_PASSED apex and www old source URLs return 404/410")

if __name__=="__main__":check()
