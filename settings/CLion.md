# CLion #

## Configure clang-format on a hot-key ##

File 🡒 Settings...
    🡒 Editor 🡒 General 🡒 Code Folding
        General
            [✗] Imports
    🡒 Tools 🡒 External Tools 🡒 ➕
        Name:               clang-format
        Program:            clang-format-17
        Arguments:          -i $FileName$
        Working directory:  $FileDir$
        [✓] Synchronize files after execution
        [✗] Open console for tool output

File 🡒 Settings...
    🡒 Keymap
      🡒 Editor Actions
          🡒 Clone Caret Above 🡒 Ctrl+Shift+Up
          🡒 Clone Caret Below 🡒 Ctrl+Shift+Down
      🡒 Main Menu 🡒 Edit
          🡒 Sort Lines 🡒 Alt+S
      🡒 Main Menu 🡒 Code
          🡒 Move Line Down 🡒 Alt+Down
          🡒 Move Line Up 🡒 Alt+Up
      🡒 Main Menu 🡒 Navigate
          🡒 Back 🡒 Ctrl+Alt+Left
          🡒 Forward 🡒 Ctrl+Alt+Right
      🡒 Other 🡒 File Chooser
          🡒 Select Opened File 🡒 Ctrl+0
      🡒 External Tools 🡒 External Tools 🡒 clang-format
          🡒 RIGHT_MOUSE 🡒 Add Keyboard Shortcut 🡒 Alt+F

## Disable ClangFormat plugin ##

File 🡒 Settings...
    🡒 Plugins
      🡒 Other Tools
          • ClangFormat [✗]
