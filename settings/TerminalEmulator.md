# Xfce Terminal Emulator (Xubuntu) #

💡 Disable pop-up "Warning: Unsafe Paste"

Edit 🡒 Preferences...
    🡒 General
        • Scrolling 🡒 [✓] Scroll on keystroke
        • Clipboard 🡒 [ ] Show unsafe paste dialog
    🡒 Appearance
        Font: [Ubuntu Mono Regular, 14]
    🡒 Colors
        Presets: [Solarized (light)]
    🡒 Advanced
        [✓] Disable all menu access keys (such as Alt + f)
        [✓] Disable menu shortcut key (F10 by default)
    🡒 Shortcuts
        • Set Title...: F2
        • Previous Tab: Ctrl+Left
        • Next Tab: Ctrl+Right


## GNOME Terminal (Ubuntu) ##

≡ 🡒 Preferences
    🡒 Global / General
        • [X] Enable the menu accelerator key (F10 by default)
        • Open new terminals in: [Tab]
    🡒 Shortcuts 🡒 Tabs
        • Switch to Previous Tab: [Ctrl+Left]
        • Switch to Next Tab: [Ctrl+Right]
    🡒 Profiles 🡒 ...
        🡒 Text
            • [✓] Custom font: [Ubuntu Mono 12]
        🡒 Colors
            • [ ] Use colors from system theme
            • Built-in schemes [Solarized light]
            • Default color: #242424


## MATE Terminal ##

Edit 🡒 Profile Preferences
    🡒 General 🡒 [✓] Allow bold text

Edit 🡒 Keyboard Shortcuts...
    🡒 [ ] Enable menu access keys (such as Alt+F to open the File menu)
    🡒 [ ] Enable the menu shortcut key (F10 by default)
    🡒 Shortcut keys:
        • Tabs / Switch to Next Tab: [Ctrl+Right]
        • Tabs / Switch to Previous Tab: [Ctrl+Left]
        • Terminal / Set Title: [F2]


## MINGW64 (Windows) ##

Right Click on the window title 🡒 Options...
    🡒 Looks 🡒 Theme [kohlrausch]
    🡒 Text 🡒 Font 🡒 [Select...] 🡒 `Consolas, 16pt`

```bash
export PS1="\[\033[34m\]\w\[\033[32m\] $\[\033[0m\] "
```
