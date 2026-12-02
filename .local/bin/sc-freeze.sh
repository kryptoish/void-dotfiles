#!/bin/sh
# Freeze the screen at keypress, let slurp pick a region of the frozen frame, grab it with grim.
# Usage: sc-freeze.sh clip|file
# hyprpicker -r -z just paints a still copy of every output as an overlay; apps keep running underneath.
hyprpicker -r -z -d -q &
picker=$!
trap 'kill "$picker" 2>/dev/null' EXIT
sleep 0.2   # give the overlay time to map before slurp goes on top of it

geom=$(slurp) || exit 0   # Esc / cancelled selection

case "$1" in
  file)
    mkdir -p ~/Pictures/Screenshots
    grim -g "$geom" ~/Pictures/Screenshots/sc-$(date +'%Y-%m-%d-%H%M%S').png ;;
  *)
    grim -g "$geom" - | wl-copy -t image/png ;;
esac
