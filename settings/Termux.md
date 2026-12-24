# Termux #

## 1. Extra Keys Bar ##

The bar of ESC, CTRL, ALT, arrows etc. above the keyboard: show or hide it with a long press on
"Keyboard" in the left drawer, or Volume Up + K.
See https://wiki.termux.com/wiki/Touch_Keyboard


## 2. Key Bindings ##

```
CTRL+T - Open a new session
CTRL+1 - Switch to previous session
CTRL+2 - Switch to next session
```


## 3. Repository on Shared Storage ##

A clone on shared storage (`/storage/emulated/0/...`) belongs to another user than Termux, and git
refuses to work in it ("detected dubious ownership"). Allow it once per clone:

```bash
git config --global --add safe.directory /storage/emulated/0/<path to the clone>
```
