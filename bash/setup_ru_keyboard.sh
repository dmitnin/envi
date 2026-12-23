#!/bin/bash
#
# Re-apply the US + Russian keyboard layouts with Alt+Shift to switch.
#
# Useful where keyboard settings get reset now and then: MATE desktops that
# reset them, Xubuntu/XFCE when a session hands the layout back to defaults,
# and GNOME (e.g. stock Ubuntu desktop) after a fresh login or a settings
# reset. Run as: dude setup ru-keyboard.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib/log.sh"


LAYOUTS="us,ru"
OPTION="grp:alt_shift_toggle"

if ! command -v setxkbmap >/dev/null 2>&1; then
    log_error_and_exit "setxkbmap is not found: this needs an X session."
fi

# All at once: "gsettings list-schemas | grep -q" could fail under pipefail
# when grep exits early and gsettings gets SIGPIPE.
schemas=""
if command -v gsettings >/dev/null 2>&1; then
    schemas="$(gsettings list-schemas 2>/dev/null || true)"
fi

has_schema() {
    grep -qx "$1" <<< "$schemas"
}

persisted=()

# XFCE (Xubuntu): xfsettingsd owns the layout and restores it at every login.
# The keyboard-layout channel does not exist until the settings dialog is
# opened once, so create the properties rather than assuming they are there.
if command -v xfconf-query >/dev/null 2>&1; then
    xfconf-query -c keyboard-layout -p /Default/XkbDisable -n -t bool -s false
    xfconf-query -c keyboard-layout -p /Default/XkbLayout -n -t string -s "$LAYOUTS"
    xfconf-query -c keyboard-layout -p /Default/XkbVariant -n -t string -s ","
    xfconf-query -c keyboard-layout -p /Default/XkbOptions/Group -n -t string -s "$OPTION"
    persisted+=("xfconf")
fi

# MATE: survives logout, until something resets it again. The "\t" is part
# of the GVariant string: MATE stores options as "group<TAB>option".
if has_schema "org.mate.peripherals-keyboard-xkb.kbd"; then
    gsettings set org.mate.peripherals-keyboard-xkb.kbd layouts "['us', 'ru']"
    gsettings set org.mate.peripherals-keyboard-xkb.kbd options "['grp\t$OPTION']"
    persisted+=("mate-gsettings")
fi

# GNOME (Ubuntu desktop): the layouts live under input-sources, not libgnomekbd.
# GNOME Shell ignores the xkb grp:* option for switching between sources: it
# switches with its own keybinding, Super+Space by default, so rebind that to
# Alt+Shift to match.
if has_schema "org.gnome.desktop.input-sources"; then
    gsettings set org.gnome.desktop.input-sources sources "[('xkb', 'us'), ('xkb', 'ru')]"
    gsettings set org.gnome.desktop.input-sources xkb-options "['$OPTION']"
    gsettings set org.gnome.desktop.wm.keybindings switch-input-source "['<Alt>Shift_L']"
    gsettings set org.gnome.desktop.wm.keybindings switch-input-source-backward "['<Shift>Alt_L']"
    persisted+=("gnome-gsettings")
fi

if (( ${#persisted[@]} == 0 )); then
    log_warning "No known settings backend found, applying to this session only."
fi

# Apply to the running X session right away. On XFCE xfsettingsd reacts to the
# xfconf writes above on its own, but this also covers a bare X session and
# makes the result the same whoever wins the race.
setxkbmap -layout "$LAYOUTS" -variant "" -option "" -option "$OPTION"

if (( ${#persisted[@]} > 0 )); then
    log_info "Keyboard reconfigured, persisted in: ${persisted[*]}"
else
    log_info "Keyboard reconfigured"
fi
setxkbmap -query | grep -E '^(layout|options):'
