# CopperInstaller

A keyboard-driven, full-terminal setup utility for Copper Linux. Run `sudo copperinstaller` or `sudo copperinstaller install` to open the menu.

Use the arrow keys or J/K to move, Enter to select, and Escape or Q to go back. The software menu supports searching with its Search entry. Settings are staged until Start is confirmed.

## Features

- Stage users, passwords and administrator membership
- Choose a keyboard layout
- Search and select Ingot packages
- Review, save and apply settings
- Restore the terminal on exit

This is a setup utility for the running Copper system. It does not partition disks or install an operating system onto a target disk.

## Build

On Linux, run `sh scripts/build-package.sh`. The resulting Ingot-compatible archive and package metadata are written to `dist/`. GitHub Actions builds and uploads these artifacts on pushes and pull requests. Set `PACKAGE_URL` to override the URL in the generated metadata.

The package installs the frontend in `/usr/bin/copperinstaller` and the core in `/usr/lib/copperinstaller/core`. When integrating with the ISO, remove the old bundled copy to avoid file conflicts.

## Development

Run `sh tests/smoke.sh` for the isolated staging tests. For local UI testing, set `COPPERINSTALLER_CORE` to the absolute path of an executable copy of `src/core`. Set `COPPERINSTALLER_ROOT` to a disposable directory containing an `etc` directory to avoid changing the host.

The current settings file contains staged passwords and is restricted to mode 0600. Remove it when setup is complete if you no longer need the staged configuration.
