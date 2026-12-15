#!/usr/bin/env python3
import json
import os
import socket
import sys
import time
import glob
import html

MAX_TITLE_LEN = 15

APP_ICONS = {
    # browsers / terminals
    "firefox": "\uf269",
    "alacritty": "\ue795",
    "foot": "\ue795",
    "footclient": "\ue795",
    "fuzzel": "\uf002",
    # files
    "thunar": "\U000f024b",
    "spacefm": "\U000f024b",
    # editors
    "vscodium": "\U000f0a1e",
    "codium": "\U000f0a1e",
    "dev.zed.zed": "\U000f140b",
    "zed": "\U000f140b",
    "nvim": "\ue6ae",
    # chat / media
    "vesktop": "\U000f066f",
    "discord": "\U000f066f",
    "dev.vencord.vesktop": "\U000f066f",
    "slack": "\U000f04b1",
    "com.slack.slack": "\U000f04b1",
    "spotify": "\U000f04c7",
    "com.spotify.client": "\U000f04c7",
    "mpv": "\U000f040a",
    "com.obsproject.studio": "\U000f044b",
    "obs": "\U000f044b",
    "shotcut": "\U000f0231",
    "org.shotcut.shotcut": "\U000f0231",
    "org.kde.kolourpaint": "\U000f03d8",
    # documents
    "org.pwmt.zathura": "\U000f0226",
    "zathura": "\U000f0226",
    "libreoffice-writer": "\U000f0219",
    "libreoffice-calc": "\U000f021b",
    "libreoffice-impress": "\U000f0227",
    "libreoffice": "\U000f0219",
    "soffice": "\U000f0219",
    # misc
    "org.prismlauncher.prismlauncher": "\U000f0373",
    "prismlauncher": "\U000f0373",
    "minecraft": "\U000f0373",
    "blueman-manager": "\U000f00af",
    "quartus": "\U000f061a",
    "octoxbps": "\U000f03d6",
    "btop": "\U000f04c5",
    "default": "\U000f05b2",
}

def icon_for(appid):
    """Exact match, then reverse-DNS tail (dev.zed.Zed -> zed), then prefix (libreoffice-*)."""
    if appid in APP_ICONS:
        return APP_ICONS[appid]
    tail = appid.rsplit(".", 1)[-1]
    if tail in APP_ICONS:
        return APP_ICONS[tail]
    for key, icon in APP_ICONS.items():
        if appid.startswith(key):
            return icon
    return APP_ICONS["default"]

def get_socket_path():
    runtime_dir = os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    sockets = glob.glob(os.path.join(runtime_dir, "mango-*.sock"))
    return sockets[0] if sockets else None

def render_client_tabs(data):
    try:
        obj = json.loads(data)
    except Exception:
        return None

    clients = obj.get("clients", [])
    visible = [c for c in clients if c.get("is_visible")]

    if not visible:
        return {"text": "", "tooltip": "No windows on current workspace"}

    spans = []
    tooltip_lines = ["Current Workspace Windows:"]

    for c in visible:
        appid = (c.get("appid") or "").lower()
        icon = icon_for(appid)
        raw_title = c.get("title") or appid or "Window"

        if len(raw_title) > MAX_TITLE_LEN:
            display_title = raw_title[:MAX_TITLE_LEN - 1].rstrip() + "…"
        else:
            display_title = raw_title

        escaped_title = html.escape(display_title)
        is_focused = c.get("is_focused", False)

        if is_focused:
            spans.append(f"<span background='#4e3330' color='#ffffff'>  {icon}  <b>{escaped_title}</b>  </span>")
            tooltip_lines.append(f"• [Active] {icon} {raw_title}")
        else:
            spans.append(f"<span background='#2d2021' color='#b5a8a2'>  {icon}  {escaped_title}  </span>")
            tooltip_lines.append(f"• {icon} {raw_title}")
    text = " ".join(spans)
    return {"text": text, "tooltip": "\n".join(tooltip_lines), "class": "tabs"}

def main():
    while True:
        sock_path = get_socket_path()
        if not sock_path or not os.path.exists(sock_path):
            time.sleep(1)
            continue

        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
                s.connect(sock_path)
                s.sendall(b"watch all-clients\n")
                buffer = ""

                while True:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    buffer += chunk.decode("utf-8", errors="replace")
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        line = line.strip()
                        if not line:
                            continue
                        res = render_client_tabs(line)
                        if res:
                            sys.stdout.write(json.dumps(res) + "\n")
                            sys.stdout.flush()
        except Exception:
            time.sleep(1)

if __name__ == "__main__":
    main()
