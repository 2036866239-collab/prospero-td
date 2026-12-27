# -*- coding: utf-8 -*-
"""Tiny helper to call dreamina-canvas CLI safely with UTF-8 prompts."""
import json, subprocess, sys

PID = "f29a75fb-88a6-4330-926e-6a656eb05049"
EXE = r"C:\Users\a2036\bin\dreamina-canvas"

def run(args):
    p = subprocess.run([EXE] + args + ["--format", "json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout.strip()
    try:
        return json.loads(out)
    except Exception:
        return {"raw": out, "err": p.stderr[-800:], "code": p.returncode}

def data(resp):
    return resp.get("data", resp)
