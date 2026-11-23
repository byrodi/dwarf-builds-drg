"""Paths, game types, colours, fonts and widget-tree helpers shared by the Dwarf Builds spec modules.

Colours are the game's own (linear values read from LIB_MenuColors, LIB_PerkColors, SCAT_OC_* and PCD_*).
Fonts are the game's three UI fonts; the editor stubs in Content/Art/Fonts resolve to the real fonts in game.
"""
import json
import os

from drgkit import mod
from drgkit.bp.dsl import ACTOR, GS, KARR, KMAP, KML, KSL, KSTR, KTXT, UMG, WBL, Graph, ref, t  # noqa: F401

MANIFEST = mod.current()   # drgmod.toml: the only place of the name, version and author
MOD_NAME = MANIFEST.name
MOD_AUTHOR = MANIFEST.author
# A dev build (drg build dwarf-builds --dev, which sets DWARFBUILDS_DEV=1 from drgmod.toml [dev]) has test helpers
# that a release must not have: see scan.py. Its version ends with -dev (shown on the Mod Hub page).
DEV = os.environ.get("DWARFBUILDS_DEV", "") == "1"
MOD_VERSION = MANIFEST.version + ("-dev" if DEV else "")
CODE_VERSION = "DB1"  # first field of a build code
SITE_URL = "https://dwarfbuilds.pages.dev"   # the website (BROWSE, PUBLISH MY BUILD, OPEN IN BROWSER)

MOD = "/Game/_DwarfBuilds/"
UI = MOD + "UI/"


def cls(path):
    """Generated class path of a mod asset: /Game/_DwarfBuilds/UI/DB_Tip -> /Game/_DwarfBuilds/UI/DB_Tip.DB_Tip_C."""
    name = path.rsplit("/", 1)[1]
    return "%s.%s_C" % (path, name)


# Mod assets (paths). Their classes: cls(path).
DATA = MOD + "DB_Data"
SHARE = MOD + "Net/DB_PerkShare_v1"   # replicated layout is frozen: a new layout needs a new path
LINK = MOD + "Net/DB_BuildShare_v2"   # one per player: the player's build code (frozen layout too, see contract)
CORE = MOD + "DB_Mod"
INIT_SPACERIG = MOD + "InitSpacerig"
INIT_CAVE = MOD + "InitCave"
WINDOW = UI + "DB_Window"
TAKE = UI + "DB_TakeDialog"
COLUMN = UI + "DB_Column"
CARD = UI + "DB_WeaponCard"
GEAR = UI + "DB_GearRow"
CELL = UI + "DB_UpgCell"
PERK = UI + "DB_PerkTile"
TIP = UI + "DB_Tip"
CHIP = UI + "DB_Chip"
SLOTBTN = UI + "DB_SlotBtn"
SELECT = UI + "DB_Select"             # builds shown on the game's class selection screen
SCAN = UI + "DB_Scan"                 # loadout scan: a teammate's weapons float around them under the laser pointer
SCANITEM = UI + "DB_ScanItem"         # one floating item of the scan (picture, name, overclock)
SETTINGS = MOD + "DB_Settings"        # the mod's own save game (save slot SAVE_SLOT)
HUBMOD = MOD + "DB_Hub"               # registers the mod with Mod Hub (spawned only when Mod Hub is installed)
HUBPAGE = UI + "DB_HubPage"           # the mod's Mod Hub page: the hotkey
MODHUB = "/Game/_ModHub/"             # Mod Hub's interfaces; never imported, only loaded by path
KEY = "/Script/InputCore.Key"
DEFAULT_KEY = "B"                     # the hotkey until the player picks another in Mod Hub
SAVE_SLOT = "DwarfBuilds"

# Game and engine types.
FSD = "/Script/FSD."
PS = FSD + "FSDPlayerState"
GAMESTATE = FSD + "FSDGameState"
PC = FSD + "FSDPlayerController"
CHARID = FSD + "PlayerCharacterID"
PLAYERCHAR = FSD + "PlayerCharacter"
INVENTORY = FSD + "InventoryComponent"
LASERPOINTER = FSD + "LaserPointerItem"
ITEMID = FSD + "ItemID"
ITEMDATA = FSD + "ItemData"
UPGRADE = FSD + "ItemUpgrade"
OVERCLOCK = FSD + "OverclockUpgrade"
PERKASSET = FSD + "PerkAsset"
PROFASSET = FSD + "ProficiencyPerkAsset"
PERKTYPE = FSD + "EPerkUsageType"
ONLINE = FSD + "FSDOnlineSystemUtils"
SAVEGAME = FSD + "FSDSaveGame"
SGSC = FSD + "SaveGameStateComponent"
GEARCOMP = FSD + "UpgradableGearComponent"
INVLIST = FSD + "InventoryList"
GFL = FSD + "GameFunctionLibrary"
AFL = FSD + "ActorFunctionLibrary"
PFL = FSD + "PerkFunctionLibrary"
LFL = FSD + "LoadoutFunctionLibrary"
FRONTEND = FSD + "FrontendBlueprintLibrary"
WINDOWWIDGET = FSD + "WindowWidget"
WINDOWMANAGER = FSD + "WindowManager"
LOADOUTCOPY = FSD + "LoadoutCopy"
ITEMLOADOUT = FSD + "ItemLoadout"
UPGRADELOADOUT = FSD + "UpgradeLoadout"
SELECTION = FSD + "ItemUpgradeSelection"
UPGRADETIER = FSD + "UpgradeTier"
PERKITEM = FSD + "SaveGameStatePerkItem"
CHARSAVE = FSD + "CharacterSave"
GUID = "/Script/CoreUObject.Guid"
LINEAR = "/Script/CoreUObject.LinearColor"
TEXTURE = "/Script/Engine.Texture2D"
USERWIDGET = UMG + "UserWidget"

# Code slots (order of the parts in a build code) and the game's item category of each (EItemCategory index).
# The names are FItemLoadout fields. The flare is not a code slot.
SLOTS = ["PrimaryWeapon", "SecondaryWeapon", "TraversalTool", "ClassTool", "Armor", "Grenade", "MiningTool"]
SLOT_CATEGORY = {"PrimaryWeapon": 0, "SecondaryWeapon": 1, "TraversalTool": 2, "ClassTool": 3, "Grenade": 4,
                 "MiningTool": 6, "Armor": 7}
SLOT_LIST = {"PrimaryWeapon": "PrimaryWeapons", "SecondaryWeapon": "SecondaryWeapons", "TraversalTool": "TraversalTools",
             "ClassTool": "ClassTools", "Armor": "Armors", "Grenade": "Grenades",
             "MiningTool": "MiningTools"}  # UInventoryList arrays
GEAR_LABELS = ["TRAVERSAL", "SUPPORT", "ARMOR", "GRENADE"]  # code slots 2..5 (the column's gear cards)
SHOWN_SLOTS = 6   # code slots 0..5 are shown in a column; slot 6 (pickaxe) is only in the code and TAKE BUILD

# Perk IDs of the build code: ID = position in Tools/dwarfbuilds/perk_ids.json + 1 (frozen, append-only; the website
# uses the same file). Read when the spec is made and baked into DB_Data as a literal list of asset names.
PERK_IDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "perk_ids.json")


def perk_names():
    with open(PERK_IDS_FILE, encoding="utf-8") as ids:
        names = json.load(ids)
    assert names and len(set(names)) == len(names), "perk_ids.json: empty or duplicate names"
    return names


# Runtime-loaded textures (not in the project; DB_Data loads them by path asynchronously when it spawns).
TEX_HEX_BG = "/Game/UI/Menu_Loadout/Assets/Upgrade_BG.Upgrade_BG"
TEX_HEX_OUTLINE = "/Game/UI/Menu_Loadout/Assets/Upgrade_Outline.Upgrade_Outline"
TEX_OC_FRAME = {
    "Clean": "/Game/UI/Art/Icons/Icons_Overclocks/Rewards/RewardFrame_OverclockClean.RewardFrame_OverclockClean",
    "Balanced": "/Game/UI/Art/Icons/Icons_Overclocks/Rewards/RewardFrame_OverclockBalanced.RewardFrame_OverclockBalanced",
    "Unstable": "/Game/UI/Art/Icons/Icons_Overclocks/Rewards/RewardFrame_OverclockUnstable.RewardFrame_OverclockUnstable",
}


# The game's look (colours, fonts, widget-tree helpers) lives in drgkit.bp.ui; re-exported for the modules.
from drgkit.bp.ui import (APPROVAL, BLACK_TEXT, BODY, BODY_BOLD, BTN_BAR, BTN_BAR_DIM, BTN_GAP,  # noqa: F401,E402
                          BTN_OFF, CARBON, CARBON_REG, DARK, GREY, GREY_DARK, LIGHT_TEXT, OC_COLOURS, ORANGE,
                          ORANGE_LIGHT, PERK_ACTIVE, PERK_PASSIVE, PERK_PROF, RIFT, SELECTED_BG, VERY_DARK, WARNING,
                          WHITE, WINDOW_BG, _btn_brush, border, box, colour, font, game_button, hslot, image, margin,
                          oslot, press_feedback, rgba, slate, soft_load, text, vslot, w)
