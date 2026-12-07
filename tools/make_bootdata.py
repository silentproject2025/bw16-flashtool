#!/usr/bin/env python3
"""Bikin bootdata.js (base64) dari km0_boot_all, km4_boot_all, dan flashloader."""
import argparse, base64, hashlib, json, pathlib, sys

ap = argparse.ArgumentParser()
ap.add_argument("--km0", required=True)
ap.add_argument("--km4", required=True)
ap.add_argument("--loader", required=True)
ap.add_argument("--out", default="bootdata.js")
a = ap.parse_args()

def load(p, lo, hi):
    b = pathlib.Path(p).read_bytes()
    if not (lo <= len(b) <= hi):
        sys.exit(f"Ukuran aneh untuk {p}: {len(b)} byte (harusnya {lo}-{hi})")
    return b

km0 = load(a.km0, 1024, 64 * 1024)
km4 = load(a.km4, 1024, 64 * 1024)
ldr = load(a.loader, 1000, 20000)

b64 = lambda b: base64.b64encode(b).decode()
info = {n: {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
        for n, b in (("km0", km0), ("km4", km4), ("loader", ldr))}

pathlib.Path(a.out).write_text(
    "/* dibuat otomatis oleh tools/make_bootdata.py, jangan diedit */\n"
    "window.BOOT={km0:\"%s\",km4:\"%s\",loader:\"%s\",info:%s};\n"
    % (b64(km0), b64(km4), b64(ldr), json.dumps(info)),
    encoding="utf-8")
for n, i in info.items():
    print(f"{n}: {i['bytes']} byte, sha256 {i['sha256']}")
