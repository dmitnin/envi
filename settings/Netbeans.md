# Netbeans #

## Install ##

```bash
sudo apt install openjdk-26-jre
sudo snap install netbeans --classic
```

## Configure UI Font ##

```
$ vim ~/.netbeans/24/config/LookAndFeel/FlatLaf.properties

...
defaultFont = 14 "Ubuntu", "Open Sans", "Noto Sans", Roboto, Arial
```

## Configure Keymaps ##

Tools 🡒 Options
    🡒 Keymap
        🡒 Next Error in Editor: [Alt+E]
        🡒 Show inline hints: [Alt+I]
        🡒 Select in Projects: [Ctrl+0]

## Remove Trailing Whitespace On Save ##

Tools 🡒 Options
    🡒 Editor 🡒 On Save
        Language: [Java]
            [✗] Use All Languages Settings:
                Reformat: [All Lines]
                Remove Trailing Whitespace From: [All Lines]
            [✓] Remove Unused Imports
            [✓] Organize Imports
    🡒 Keymap
        Format: [Alt+F]

## Start-up Error: Java 17 or newer required ##

_Cannot run on older versions of Java than Java 17. Please install Java 17 or newer or use --jdkhome switch to point to its installation directory._

```
sudo update-alternatives --config javac
```
