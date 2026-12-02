#!/usr/bin/python3
"""Put external monitor(s) in a row on top at their highest refresh rate, with the laptop panel centred below."""
import json, subprocess

LAPTOP = "eDP-1"

def best_mode(o):
    base = next((m for m in o["modes"] if m.get("preferred")), None) or \
           next((m for m in o["modes"] if m.get("current")), o["modes"][0])
    return max(
        (m for m in o["modes"] if (m["width"], m["height"]) == (base["width"], base["height"])),
        key=lambda m: m["refresh"],
    )

def logical_size(o, m=None):
    m = m or next((m for m in o["modes"] if m.get("current")), None) or \
        next((m for m in o["modes"] if m.get("preferred")), o["modes"][0])
    w, h = m["width"], m["height"]
    if "90" in str(o.get("transform", "")) or "270" in str(o.get("transform", "")):
        w, h = h, w
    s = o.get("scale") or 1
    return round(w / s), round(h / s)

outs = [o for o in json.loads(subprocess.check_output(["wlr-randr", "--json"])) if o["enabled"] and o["modes"]]
lap = next((o for o in outs if o["name"] == LAPTOP), None)
ext = [o for o in outs if o["name"] != LAPTOP]
if not lap or not ext:
    raise SystemExit(0)

ext_modes = [best_mode(o) for o in ext]
lw, _ = logical_size(lap)
fw, _ = logical_size(ext[0], ext_modes[0])
top_h = max(logical_size(o, m)[1] for o, m in zip(ext, ext_modes))
shift = max(0, (lw - fw) // 2)          # if the external is narrower, centre it over the laptop
cmd, x = ["wlr-randr"], shift
for o, m in zip(ext, ext_modes):
    w, h = logical_size(o, m)
    cmd += ["--output", o["name"], "--pos", f"{x},{top_h - h}"]
    if not m.get("current"):
        cmd += ["--mode", f"{m['width']}x{m['height']}@{m['refresh']:.6f}Hz"]
    x += w
cmd += ["--output", LAPTOP, "--pos", f"{max(0, (fw - lw) // 2)},{top_h}"]
subprocess.run(cmd, check=False)
