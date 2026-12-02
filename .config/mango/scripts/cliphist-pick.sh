#!/bin/sh
# Pick a clipboard history entry with fuzzel and copy it back
sel=$(cliphist list | fuzzel --dmenu --prompt 'clip> ') || exit 0
printf '%s' "$sel" | cliphist decode | wl-copy
