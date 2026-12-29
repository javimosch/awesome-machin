#!/usr/bin/env python3
"""Render apple-touch-icon.png (180) and og.png (1200x630) from a repo's docs/icon.svg."""
import subprocess, sys, os, textwrap
repo = sys.argv[1]
title = sys.argv[2]
tagline = sys.argv[3]
docs = os.path.join(repo, "docs")
icon = open(os.path.join(docs, "icon.svg")).read()
# apple-touch-icon: icon centered on dark tile
page = f"""<!doctype html><html><body style="margin:0;background:#0a0c10;display:flex;align-items:center;justify-content:center;width:180px;height:180px">{icon.replace('<svg', '<svg width="140" height="140"', 1)}</body></html>"""
open("/tmp/mg-launch/touch.html","w").write(page)
subprocess.run(["google-chrome","--headless","--disable-gpu","--hide-scrollbars",
  "--window-size=180,180","--screenshot=/tmp/mg-launch/touch.png",
  "file:///tmp/mg-launch/touch.html"], check=True, capture_output=True)
os.replace("/tmp/mg-launch/touch.png", os.path.join(docs, "apple-touch-icon.png"))
# og image: icon + title + tagline on brand bg
og = f"""<!doctype html><html><body style="margin:0;width:1200px;height:630px;background:#0a0c10;display:flex;align-items:center;justify-content:center;gap:48px;font-family:ui-monospace,Menlo,monospace">
{icon.replace('<svg','<svg width="220" height="220"',1)}
<div><div style="color:#e6edf3;font-size:84px;font-weight:700">{title}</div>
<div style="color:#58e1a5;font-size:34px;margin-top:16px">{tagline}</div>
<div style="color:#8b97a4;font-size:24px;margin-top:20px">built with MFL — github.com/javimosch/{title}</div></div>
</body></html>"""
open("/tmp/mg-launch/og.html","w").write(og)
subprocess.run(["google-chrome","--headless","--disable-gpu","--hide-scrollbars",
  "--window-size=1200,630","--screenshot=/tmp/mg-launch/og.png",
  "file:///tmp/mg-launch/og.html"], check=True, capture_output=True)
os.replace("/tmp/mg-launch/og.png", os.path.join(docs, "og.png"))
print("rendered", docs)
