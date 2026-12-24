#  Visual Studio Code #


## Install Extensions ##

* CTRL+SHIFT+X => Extensions => "Python" => [Install]


## Configure Settings ##

1) Via user `settings.json`

CTRL+SHIFT+P 🡒 Preferences: Open User Settings (JSON)

```json
{
    "workbench.colorTheme": "Default Light Modern",
    "editor.renderWhitespace": "all",
    "editor.fontSize": 18,
    "editor.fontFamily": "'Ubuntu Mono', 'Droid Sans Mono', 'monospace', monospace",
    "files.trimTrailingWhitespace": true,
    "files.trimFinalNewlines": true,
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.sqlite-journal": true
    },
    "python.analysis.typeCheckingMode": "strict"
}
```

2) Or manually

File 🡒 Preferences 🡒 Settings

* Editor: Render Whitespace [all]
* Editor: Font Size [18]
* Editor: Font Family ['Ubuntu Mono', 'Droid Sans Mono', 'monospace', monospace]
* Files: Trim Trailing Whitespace [✓]
* Files: Trim Final Newlines [✓]

* Python › Analysis: Type Checking Mode [strict]

❗ In envi, the extra paths and the type checking mode come from file `pyrightconfig.json`; select
   the interpreter `~/.envi/venv/bin/python` (CTRL+SHIFT+P 🡒 Python: Select Interpreter).

* Files: Exclude

```
    [
        ...
        **/__pycache__
        **/.buildozer
        **/*.sqlite-journal
    ]
```


## Key Bindings ##

File 🡒 Preferences 🡒 Keyboard Shortcuts
    🡒 View: Open Previous Editor [Alt+LeftArrow]
    🡒 View: Open Next Editor     [Alt+RightArrow]
    🡒 Go Back                    [Ctrl+Alt+LeftArrow]
    🡒 Go Forward                 [Ctrl+Alt+RightArrow]
    🡒 Quick Fix...               [Alt+Enter]
