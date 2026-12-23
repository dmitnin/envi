from envi.paths import BASH_DIR, ENVI_DIR

import os
import shutil
import subprocess
import sys
import tempfile
import unittest


_SCHEMAS = {
    "mate":  "org.mate.peripherals-keyboard-xkb.kbd",
    "gnome": "org.gnome.desktop.input-sources",
}


# What setxkbmap -query prints, after the layouts are set.
_QUERY = "rules:      evdev\nlayout:     us,ru\noptions:    grp:alt_shift_toggle\n"


class TestSetupRuKeyboard(unittest.TestCase):
    """Runs bash/setup_ru_keyboard.sh with stub commands that log their calls."""

    def setUp(self) -> None:
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.bin_dir = os.path.join(temp_dir.name, "bin")
        self.log_path = os.path.join(temp_dir.name, "calls.log")
        os.mkdir(self.bin_dir)

        # Only these real commands, so the desktop's own tools are never run.
        for name in ("bash", "dirname", "grep"):
            path = shutil.which(name)
            assert path is not None
            os.symlink(path, os.path.join(self.bin_dir, name))

    def stub(self, name: str, output: str = "") -> None:
        """A command that logs its arguments and prints output."""
        path = os.path.join(self.bin_dir, name)
        with open(f"{path}.out", "w") as f:
            f.write(output)
        with open(path, "w") as f:
            # Bash builtins only: PATH has no cat.
            f.write(f'#!/bin/bash\necho "{name} $*" >> "{self.log_path}"\nwhile IFS= read -r line || [[ -n $line ]]; do echo "$line"; done < "{path}.out"\n')
        os.chmod(path, 0o755)

    def run_script(self) -> tuple[int, str, list[str]]:
        """Exit code, output and the logged calls of dude setup ru-keyboard."""
        process = subprocess.run(
            [sys.executable, str(ENVI_DIR / "python" / "dude.py"), "setup", "ru-keyboard"],
            env    = {**os.environ, "PATH": self.bin_dir},
            stdout = subprocess.PIPE,
            stderr = subprocess.STDOUT,
            text   = True,
        )
        calls = open(self.log_path).read().splitlines() if os.path.exists(self.log_path) else []
        return process.returncode, process.stdout, calls

    def test_script_exists(self) -> None:
        self.assertTrue((BASH_DIR / "setup_ru_keyboard.sh").is_file())

    def test_no_setxkbmap(self) -> None:
        rc, output, calls = self.run_script()
        self.assertEqual(rc, 1)
        self.assertIn("setxkbmap is not found", output)
        self.assertEqual(calls, [])

    def test_bare_x_session(self) -> None:
        self.stub("setxkbmap", output=_QUERY)
        rc, output, calls = self.run_script()
        self.assertEqual(rc, 0)
        self.assertIn("No known settings backend found", output)
        self.assertIn("layout:     us,ru", output)
        self.assertEqual(calls, [
            "setxkbmap -layout us,ru -variant  -option  -option grp:alt_shift_toggle",
            "setxkbmap -query",
        ])

    def test_desktops(self) -> None:
        self.stub("setxkbmap", output=_QUERY)
        self.stub("xfconf-query")
        # The matches first, then more than a pipe buffer: "gsettings list-schemas | grep -q"
        # would get SIGPIPE and fail under pipefail.
        self.stub("gsettings", output="\n".join([*_SCHEMAS.values(), *(f"org.example.schema{i}" for i in range(10000))]) + "\n")
        rc, output, calls = self.run_script()
        self.assertEqual(rc, 0)
        self.assertIn("persisted in: xfconf mate-gsettings gnome-gsettings", output)
        self.assertEqual(sum(call.startswith("xfconf-query ") for call in calls), 4)
        self.assertIn("gsettings set org.mate.peripherals-keyboard-xkb.kbd options ['grp\\tgrp:alt_shift_toggle']", calls)
        self.assertIn("gsettings set org.gnome.desktop.wm.keybindings switch-input-source ['<Alt>Shift_L']", calls)

    def test_gnome_only(self) -> None:
        self.stub("setxkbmap", output=_QUERY)
        self.stub("gsettings", output=_SCHEMAS["gnome"])
        rc, output, calls = self.run_script()
        self.assertEqual(rc, 0)
        self.assertIn("persisted in: gnome-gsettings", output)
        self.assertFalse(any("mate" in call for call in calls))


if __name__ == "__main__":
    unittest.main()
