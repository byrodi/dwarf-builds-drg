# Dwarf Builds

[![Latest release](https://img.shields.io/github/v/release/byrodi/dwarf-builds-drg)](https://github.com/byrodi/dwarf-builds-drg/releases/latest)
[![License](https://img.shields.io/github/license/byrodi/dwarf-builds-drg?cacheSeconds=3600)](LICENSE)
[![mod.io](https://img.shields.io/badge/mod.io-Dwarf%20Builds-07c1d8)](https://mod.io/g/drg/m/dwarf-builds)

Deep Rock Galactic mod: see your whole team's builds in game and share them as build codes.

Share builds at [dwarfbuilds.rodi.sh](https://dwarfbuilds.rodi.sh). The site source is [byrodi/dwarf-builds-web](https://github.com/byrodi/dwarf-builds-web),
included here as the `Web` submodule.

![Class selection with the team's builds on the left and the Edit Loadout button next to Back](.github/images/cover.jpg)

## Features

- Press B to see every player's weapons, upgrades, overclocks, equipment and perks. With
  [Mod Hub](https://mod.io/g/drg/m/mod-hub) the key can be changed on the mod's page there.
- Each build card shows the equipped grenade and both pickaxe upgrade tiers.
- The class selection screen shows your team's builds next to yours.
- Edit your selected loadout in the Equipment Terminal before dropping in.
- Hold the laser pointer on a teammate: their weapons, overclocks, grenade and perks float around them.
- Copy any build as a short code, or paste one to preview it.
- TAKE BUILD saves a code into one of your loadouts on the Space Rig, using only what you own.
- BROWSE opens the build website in the Steam overlay.
- Client-side: other players do not need the mod.

The game does not send a client other players' perks, and only part of their upgrades. When the host runs the mod
too, every player who has it shares their full build and perks with everyone; players without it show what the
game sends. Lobbies can mix this version, 0.1.0 and players without the mod.

## Screenshots

**Class selection.** Compare builds and open the Equipment Terminal with **EDIT LOADOUT** next to **BACK**.

![Engineer on the class selection screen with team builds and the Edit Loadout button](.github/images/class-selection.jpg)

**Equipment Terminal.** Edit the selected slot using the same gear and perk controls as on the Space Rig. With More Loadout Slots, the perks sit below the extended grid.

![Equipment Terminal with the active loadout, gear and perks](.github/images/equipment-terminal.jpg)

**Loadout scan (laser pointer).** Hold the pointer on a teammate: their weapons with overclocks, grenade and perks
float around them in their class colour. To turn this off, clear **LOADOUT SCAN** on the Dwarf Builds page in Mod Hub.

![The loadout scan: a Driller under the laser pointer with Cryo Cannon, Colette Wave Cooker and Impact Axe floating around them](.github/images/loadout-scan.jpg)

**The window (B).** One column per player: weapons with every upgrade tier, overclocks, equipment and perks,
with tooltips in the game's style.

![The Dwarf Builds window with four players: weapons, overclocks, equipment and perks of everyone in the lobby](.github/images/team-window.jpg)

**TAKE BUILD.** Save a teammate's build into one of your loadout slots; only what you own is applied.

![The TAKE BUILD dialog: loadout slots A to Z and the option to equip the loadout after saving](.github/images/take-build.jpg)

**Build codes.** Paste a code on the BUILD CODE tab, check the preview, then take it.

![The BUILD CODE tab: a pasted code shown as a full build, with TAKE BUILD](.github/images/build-code.jpg)

**The website.** Find and share builds on the Dwarf Builds website ([source](https://github.com/byrodi/dwarf-builds-web)); BROWSE opens it
in the Steam overlay.

![The Dwarf Builds website: builds shared by players, filtered by class, weapon and overclock](.github/images/website.jpg)

## Installation

Subscribe on [mod.io](https://mod.io/g/drg/m/dwarf-builds), or download `dwarfbuilds-0.9.0.zip` from the
[latest release](https://github.com/byrodi/dwarf-builds-drg/releases/latest) and add it to
[mint](https://github.com/trumank/mint) as a local mod, then install the profile. Or build it from source (below).

## Usage

| Key or button | What it does |
| --- | --- |
| Laser pointer held on a teammate | Their weapons, overclocks, grenade and perks float around them. |
| B (or your key from Mod Hub) | Opens the window (when no other game window is open). The same key or Escape closes it. |
| EDIT LOADOUT | Open the Equipment Terminal from class selection. Changes are saved to the selected slot. |
| Esc in the Equipment Terminal | Return from gear modifications to the terminal, then from the terminal to class selection. |
| TEAM | Everyone in the lobby, one column per player. |
| BUILD CODE | Paste a code, preview it, take it into a loadout, copy or publish your own. |
| BROWSE | The website in the Steam overlay. |

Copy a code on the website, then press PASTE FROM CLIPBOARD on the BUILD CODE tab.

## Building from source

The mod is built with drg-toolkit, the author's own workspace for DRG mods (not published). It holds the
Unreal Engine 4.27 project, the BPForge editor plugin that writes Blueprints from a spec, and the `drg`
command line. This repository sits in it as `mods/dwarf-builds-drg`; `drgmod.toml` is the mod's manifest
(name, version, folder, pak name). You need Unreal Engine 4.27, Python 3.11 or newer and Deep Rock Galactic.

Clone with the website: `git clone --recurse-submodules https://github.com/byrodi/dwarf-builds-drg.git`.
Use the current drg-toolkit and rebuild BPForge with support for the equipment widget signatures. Then run the commands below from the workspace root.

| Command | What it does |
| --- | --- |
| `drg build dwarf-builds` | Compiles every Blueprint as a check; nothing is saved. `--only <module>` (data, widgets, shell, scan or hub) compiles one module's graphs. |
| `drg build dwarf-builds --save` | Imports the art and regenerates `/Game/_DwarfBuilds` in the workspace's UE project. |
| `drg build dwarf-builds --save --dev` | A test build: the laser pointer scan also works on bots (for example [Beard Bots](https://mod.io/g/drg/m/beard-bots)) and enemies, with sample builds. Never release a dev build. |
| `drg pack dwarf-builds` | Cooks the mod folder and writes `dwarfbuilds.pak`. |
| `drg install dwarf-builds` | With mint and the game closed: adds the pak to the active mint profile. |
| `drg release dwarf-builds` | Zips the pak into `Release/dwarfbuilds-<version>.zip`. |

The Blueprints live as code in `Tools/dwarfbuilds`; edit them there, not in the editor. Generated assets are not
in git.

The website's game data comes from the installed game: `python Tools/dwarfbuilds_export.py` (in the workspace;
`--game <DRG folder>` picks another install) reads the game's pak and writes `Web/public/data` and
`Web/public/img`.

## Credits

The idea and the window layout come from [Build Inspector](https://mod.io/g/drg/m/build-inspector) by
AssemblyStorm. Dwarf Builds is a remake with its own assets and code.

## License

[MIT](LICENSE)
