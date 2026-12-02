#!/usr/bin/env python3
"""Offline link hygiene: malformed/empty links, insecure http, banned domains. --online does HEAD requests."""
import re, sys, urllib.request
from urllib.parse import urlparse
from _lib import *
MD = re.compile(r"\[([^\]]*)\]\(([^)\s]*)\)")
BARE = re.compile(r"https?://[^\s)>\]\"']+")
BANNED_DOMAINS = {"bit.ly", "tinyurl.com"}  # shorteners hide destinations; extend via link-auditor tickets

def scan(paths=None, online=False):
    out = []
    for f in iter_files(paths):
        if f.suffix != ".md": continue
        text, r = read(f), rel(f)
        for m in MD.finditer(text):
            label, url = m.groups(); ln = line_of(text, m.start())
            if not url: out.append(f"{r}:{ln} empty link target"); continue
            if not label.strip(): out.append(f"{r}:{ln} empty link text for {url}")
        for url in set(BARE.findall(text)):
            u = urlparse(url.rstrip(".,;"))
            if u.scheme == "http": out.append(f"{r}: insecure http link {url}")
            if u.hostname and u.hostname.lower() in BANNED_DOMAINS: out.append(f"{r}: banned domain {u.hostname}")
            if online:
                try: urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=10)
                except Exception as e: out.append(f"{r}: unreachable {url} ({e})")
    return out

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--online"]
    sys.exit(report(scan(args or None, "--online" in sys.argv), "links"))
