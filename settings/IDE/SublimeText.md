# Sublime Text #

## 1. Packages ##

CTRL+SHIFT+P 🡒 Install Package Control
CTRL+SHIFT+P 🡒 Package Control: Install Package 🡒 Xcode Colors
CTRL+SHIFT+P 🡒 Package Control: Install Package 🡒 Highlight Trailing Whitespace

## 2. Settings ##

Preferences 🡒 Settings

```json
{
    "tab_size": 4,
    "translate_tabs_to_spaces": true,
    "trim_trailing_white_space_on_save": false,
    "ensure_newline_at_eof_on_save": true,
    "detect_indentation": true,
    "draw_white_space": "all",
    "highlight_line": true,
    "highlight_modified_tabs": true,
    "index_files": true,

    "color_scheme": "Xcode Basic.sublime-color-scheme",
    "theme": "auto",
    "dark_theme": "Adaptive.sublime-theme",
    "light_theme": "Default.sublime-theme",

    // "font_face": "CMU Typewriter Text",
    "font_face": "Ubuntu Mono",
    "font_size": 14,

    "file_exclude_patterns": [
        ".*",
        ".DS_Store",
        "*.a",
        "*.class",
        "*.db",
        "*.dll",
        "*.dylib",
        "*.exe",
        "*.idb",
        "*.la",
        "*.lo",
        "*.lib",
        "*.ncb",
        "*.o",
        "*.obj",
        "*.pdb",
        "*.psd",
        "*.pyc",
        "*.pyo",
        "*.sdf",
        "*.so",
        "*.suo"
    ],

    "folder_exclude_patterns": [
        ".*",
        ".svn",
        ".git",
        ".hg",
        "cvs",
        "CVS",
        "backup",
        "backup-files",
        "__pycache__"
    ],

    "ignored_packages": [
        "Vintage",
    ]
}
```

## 3. Key Bindings ##

Preferences 🡒 Key Bindings

```json
[
    { "keys": ["alt+left"], "command": "prev_view"},
    { "keys": ["alt+right"], "command": "next_view"},
    { "keys": ["alt+up"], "command": "swap_line_up" },
    { "keys": ["alt+down"], "command": "swap_line_down" },
    { "keys": ["ctrl+shift+up"], "command": "select_lines", "args": {"forward": false} },
    { "keys": ["ctrl+shift+down"], "command": "select_lines", "args": {"forward": true} },
    { "keys": ["ctrl+alt+left"], "command": "jump_back" },
    { "keys": ["ctrl+alt+right"], "command": "jump_forward" }
]
```
