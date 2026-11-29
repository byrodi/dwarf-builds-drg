"""Loadout scan: DB_Scan (the layer) and DB_ScanItem (one floating item).

While the laser pointer rests on a teammate, their primary and secondary weapon (with overclock), grenade and
perks float around them, tied to them by thin lines. The pointer is the game's scanner (it already names what it
points at), so this reads as one more thing it can scan.

The shared hexscan layer animates the class-coloured reticle, loadout items and their lines.
What is shown: the two weapons with their overclocks (what differs between two dwarves of a class), the grenade
and the perks when they are known. Traversal tool, support tool and armor are one per class: not shown. The
full build is in the window (B).

Cost: DB_Scan is collapsed (no Tick) until the pointer is out. With the pointer out and no dwarf under it a Tick
reads the pointer's own hit result (ALaserPointerItem.LookAtHit, which the game fills for its display anyway: no
trace of our own) and stops. Only during a scan it moves widgets, by render transform only (no layout pass).
The build is read once per lock (DB_Data.CodeOf, DecodeSlot, ItemVisual, OverclockTip, PerksOf).
BPForge has no locals, so a function's working values are member variables (T...); a pure node is evaluated
again by every node that reads it, so values used more than once are stored first.

Dev build (common.DEV, drg build dwarf-builds --dev): to test alone, the scan also takes any other pawn
under the pointer (a bot of the Beard Bots mod, an enemy) and shows a sample build on it, the next of DEV_CODES
on every lock. Such a pawn is no player: it has no class, no loadout and no player state, so there is nothing
real to show. None of this is in a release build.
"""
from drgkit.bp import hexscan
from drgkit.bp.hexscan import cslot, hidden, num
from dwarfbuilds.common import (ACTOR, CARBON, DATA, DEV, GS, ITEMID, KML, KSTR, LASERPOINTER, LINEAR, PERK,
                                PERKASSET, PLAYERCHAR, RIFT, SCAN, SCANITEM, USERWIDGET, WHITE, border,
                                box, cls, image, oslot, hslot, t, text, vslot, w)
from dwarfbuilds.widgets import DIM, G, deco, hbox, overlay, props, unref, vbox

PAWN = "/Script/Engine.Pawn"
TARGET = ACTOR if DEV else PLAYERCHAR   # what can be scanned (see the dev build note above)
# Dev build: sample builds, one per class (Scout and Driller: Web/tests/code_vectors.json).
DEV_CODES = [
    "DB1:S:2-21221-3:1-12213-1:1-2122-0:1-212-0:1-3113-0:2--0:1-12-0:3.7.13.17.22.36",
    "DB1:D:1-21321-4:2-12213-0:1-3112-0:1-2121-0:1-2112-0:3--0:1-12-0:2.3.5.4.8.34",
    "DB1:E:2-21123-2:1-21322-7:1-212-0:1-1221-0:1-1213-0:4--0:1-12-0:24.27.33.23",
    "DB1:G:1-21321-2:3-12213-3:1-212-0:1-2121-0:1-2112-0:2--0:1-12-0:2.3.5.4.8.34",
]
MAX_RANGE = 4000.0     # cm: no scan of a dwarf farther than this
DWELL = 0.14           # s the pointer must stay on a dwarf before the scan starts
GRACE = 0.45           # s the scan stays after the pointer left the dwarf
ANCHOR_Z = 15.0        # cm above the dwarf's centre: where the hexagon sits and the lines meet

# Loadout item sizes in Slate units.
SIL_W, SIL_H = 290, 110
F_NAME, F_OC, F_NOTE = 21, 14, 13
OC_BOX, OC_ICON = 30, 20
PLATE = (0.0, 0.0, 0.0, 0.5)
SHADOW = {"ShadowOffset": "(X=1.0,Y=1.0)", "ShadowColorAndOpacity": "(R=0,G=0,B=0,A=0.85)"}
PERK_TILES = 6
SCAN_ZORDER = hexscan.ZORDER
PRIMARY, SECONDARY, GRENADE, PERKS, NOTE = range(5)
STATIONS = [
    hexscan.STATIONS[hexscan.S_LEFT],
    hexscan.STATIONS[hexscan.S_RIGHT],
    hexscan.STATIONS[hexscan.S_UNDER_LEFT],
    dict(at="under", side=1, under=SECONDARY, delay=0.21, phase=4.4),
    hexscan.STATIONS[hexscan.S_BOTTOM],
]


# ============================================================================= DB_ScanItem

def item_tree():
    """The picture (the item's outline over its fill at 40 %, both in the class colour) floats free; under it a
    small dark plate with a class-colour rule: the name, and for weapons the overclock (its frame and icon, its
    name in the type colour). Everything is centred, so the same item sits left or right of a dwarf."""
    picture = box("SilBox", SIL_W, SIL_H, var=True, slot=vslot(halign="HAlign_Center"), child=w(
        "ScaleBox", "SilScale", props={"Stretch": "ScaleToFit"}, children=[overlay("Sil", [
            props(deco(image("SilFill", WHITE, var=True, slot=oslot())), RenderOpacity="0.4"),
            deco(image("SilLine", WHITE, var=True, slot=oslot())),
        ], slot=oslot("HAlign_Center", "VAlign_Center"))]))
    name = props(text("NameText", "ITEM", RIFT, F_NAME, WHITE, var=True, justify="Center",
                      slot=vslot(halign="HAlign_Center")), **SHADOW)
    oc_icon = box("OcBox", OC_BOX, OC_BOX, var=True, slot=hslot(pad=(0, 0, 6, 0)), child=overlay("OcStack", [
        deco(image("OcFrame", WHITE, var=True, slot=oslot())),
        deco(image("OcIcon", WHITE, size=(OC_ICON, OC_ICON), var=True, slot=oslot("HAlign_Center", "VAlign_Center"))),
    ]))
    oc_name = props(text("OcName", "NO OVERCLOCK", CARBON, F_OC, DIM, var=True, slot=hslot()), **SHADOW)
    oc_row = hbox("OcRow", [oc_icon, oc_name], slot=vslot(halign="HAlign_Center", pad=(0, 1, 0, 0)), var=True)
    plate = border("Plate", PLATE, child=vbox("Texts", [name, oc_row]), pad=(12, 4, 12, 5))
    label = vbox("Label", [deco(image("Rule", WHITE, size=(8, 2), var=True)), plate],
                 slot=vslot(halign="HAlign_Center", pad=(0, 4, 0, 0)))
    return deco(vbox("Root", [picture, label]))


def g_item_show():
    g = G()
    item, oc, tint = "@entry.Item", "@entry.Overclock", "@entry.Tint"
    colours = [g.tint("SilLine", tint), g.tint("SilFill", tint), g.tint("Rule", tint)]
    known = g.br(g.and_(g.valid(item), g.valid(g.v("Data"))))
    visual = g.f(cls(DATA) + ":ItemVisual", target=g.v("Data"), Item=item)
    line = "@%s.Line" % visual
    shown = [visual, g.set_text("NameText", "@%s.Name" % visual),
             g.set_image("SilFill", "@%s.Fill" % visual, match=True), g.set_image("SilLine", line, match=True),
             g.set_vis(g.v("SilBox"), g.vis_if(g.valid(line), "HitTestInvisible", "Collapsed"))]
    unknown = [g.set_text("NameText", "UNKNOWN"), g.set_vis(g.v("SilBox"), "Collapsed")]
    with_oc = g.br("@entry.WithOc")
    g.flow("entry", *colours, known, *shown, with_oc)
    g.flow(known + ".else", *unknown, with_oc)

    g.flow(with_oc + ".else", g.set_vis(g.v("OcRow"), "Collapsed"))
    row_on = g.set_vis(g.v("OcRow"), "HitTestInvisible")
    has_oc = g.br(g.and_(g.valid(oc), g.valid(g.v("Data"))))
    tip = g.f(cls(DATA) + ":OverclockTip", target=g.v("Data"), Overclock=oc)
    out = lambda pin: "@%s.%s" % (tip, pin)  # noqa: E731
    framed = g.valid(out("Frame"))
    full = [tip, g.set_text("OcName", out("Title")), g.set_text_colour("OcName", g.slate_colour(out("Color"))),
            g.set_image("OcFrame", out("Frame")), g.tint("OcFrame", out("Color")),
            g.set_vis(g.v("OcFrame"), g.vis_if(framed, "HitTestInvisible", "Hidden")),
            g.set_image("OcIcon", out("Icon")),
            # On its frame the icon is white; without the frame (not loaded) it takes the type colour itself.
            g.tint("OcIcon", g.pick_colour(framed, "(R=1,G=1,B=1,A=1)", out("Color"))),
            g.set_vis(g.v("OcBox"), g.vis_if(g.valid(out("Icon")), "HitTestInvisible", "Collapsed"))]
    none = [g.set_text("OcName", "NO OVERCLOCK"), g.set_text_colour("OcName", DIM),
            g.set_vis(g.v("OcBox"), "Collapsed")]
    g.flow(with_oc, row_on, has_oc, *full)
    g.flow(has_oc + ".else", *none)
    return g.data()


# ============================================================================= DB_Scan

def scan_tree():
    items = [hidden(w(cls(SCANITEM), "Item%d" % i, True, slot=cslot())) for i in (PRIMARY, SECONDARY, GRENADE)]
    tiles = [props(w(cls(PERK), "T%d" % i, True, slot=hslot(pad=(3 if i else 0, 0, 0, 0))), Visibility="Collapsed")
             for i in range(PERK_TILES)]
    perks = hidden(border("Item%d" % PERKS, PLATE, child=hbox("Tiles", tiles), pad=(4, 4, 4, 4), var=True,
                          slot=cslot()))
    note = hidden(border("Item%d" % NOTE, PLATE, child=props(text("NoteText", "NO BUILD DATA", CARBON, F_NOTE, DIM), **SHADOW),
                         pad=(8, 3, 8, 3), var=True, slot=cslot()))
    return hexscan.layer_with_items(items + [perks, note])


def scan_members():
    variables = hexscan.layer_variables(STATIONS) + [
        t("Pointer", "object", LASERPOINTER), t("On", "bool"),
        t("Hit", "object", TARGET), t("Cand", "object", TARGET), t("Target", "object", TARGET),
        t("CandT", "float"), t("HasBuild", "bool"), t("Tint", "struct", LINEAR), t("Code", "string"),
        t("ScanPerks", "object", PERKASSET, array=True), t("ScanRanks", "int", array=True),
    ]
    if DEV:
        # Fill: Target as a player (None for a stand-in); how many stand-ins were scanned (picks the sample).
        variables += [t("Dwarf", "object", PLAYERCHAR), t("DevN", "int")]
    return {"variables": variables, "functions": [{"name": "Lock"}, {"name": "Fill"}, {"name": "HideAll"}]}


def g_scan_point():
    """Out: the layer is drawn again (its Tick runs). Away: the scan lets go; the Tick fades it and collapses the
    layer when nothing is left. When disabled, keep the pointer for re-enabling but collapse immediately."""
    g = G()
    keep = [g.put("Pointer", "@entry.Pointer"), g.put("Cand"), g.put("CandT", "0")]
    enabled = g.f(cls(DATA) + ":ScanEnabled", target=g.v("Data"))
    allowed = g.br("@%s.On" % enabled)
    out = g.br(g.v("On"))
    g.flow("entry", *keep, enabled, allowed, g.put("On", g.valid(g.v("Pointer"))), out,
           g.set_vis(g.me(), "HitTestInvisible"))
    g.flow(out + ".else", g.put("Locked", "false"))
    g.flow(allowed + ".else", g.put("On", "false"), g.put("Locked", "false"), g.put("Target"),
           g.f("HideAll"), g.set_vis(g.me(), "Collapsed"))
    return g.data()


def g_scan_refresh():
    g = G()
    g.flow("entry", g.f("Point", Pointer=g.v("Pointer")))
    return g.data()


def g_scan_lock():
    g = G()
    g.flow("entry", g.put("Target", g.v("Cand")), g.put("Locked", "true"), g.put("LostT", "0"), g.put("Age", "0"),
           g.put("HasInfo", "true"), g.put("Snap", "true"), g.put("AnyShown", "true"), g.f("Fill"))
    return g.data()


def g_scan_fill():
    """Target's build into the items, once per lock. First the code, the perks and the colour (a player: from
    DB_Data, the class colour of the dwarf; a dev build's stand-in: a sample code and its class colour), then the
    colours (they also show without a build) and the items. No Data, no player state or no code: HasBuild stays
    false and the note shows."""
    g = G()
    data = g.v("Data")
    last = "Show%d" % PERKS
    reset = [g.put("HasBuild", "false")]
    reset += [g.put("Show%d" % i, "true" if i == NOTE else "false") for i in range(len(STATIONS))]
    has_data = g.br(g.valid(data))
    g.flow("entry", *reset, has_data)

    # ---- a player
    dwarf = g.v("Dwarf") if DEV else g.v("Target")
    tint = g.put("Tint", g.rv(PLAYERCHAR + ":GetHeroColor", target=dwarf))
    state = g.rv(PLAYERCHAR + ":GetPlayerState", target=dwarf)
    has_state = g.br(g.valid(state))
    code = g.f(cls(DATA) + ":CodeOf", target=data, Player=state)
    # Perks: only when they are known (state 0); else the perk item is left out.
    perks = g.f(cls(DATA) + ":PerksOf", target=data, Player=state)
    player = [code, g.put("Code", "@%s.Code" % code),
              g.put("HasBuild", g.gt(g.rv(KSTR + ":Len", S=g.v("Code")), "0")),
              perks, g.put("ScanPerks", "@%s.Perks" % perks), g.put("ScanRanks", "@%s.Ranks" % perks),
              g.put(last, g.and_(g.eq("@%s.State" % perks, "0"), g.gt(g.length(g.v("ScanPerks")), "0")))]
    paint = g.tint("Ret", g.v("Tint"))
    g.flow(tint, has_state, *player, paint)
    g.flow(has_state + ".else", paint)
    if not DEV:
        g.flow(has_data, tint)
    else:
        # ---- dev build: anything else under the pointer gets the next sample build.
        g.cast("asDwarf", PLAYERCHAR, unref(g.v("Target")))
        index = g.rv(KML + ":Percent_IntInt", A=g.v("DevN"), B=str(len(DEV_CODES)))
        sample = DEV_CODES[-1]
        for i in range(len(DEV_CODES) - 2, -1, -1):
            sample = g.pick_string(g.eq(index, str(i)), DEV_CODES[i], sample)
        header = g.f(cls(DATA) + ":HeaderOfCode", target=data, Code=g.v("Code"))
        code_perks = g.f(cls(DATA) + ":PerksOfCode", target=data, Code=g.v("Code"))
        stand_in = [g.put("Code", sample), g.put("DevN", g.add(g.v("DevN"), "1")), g.put("HasBuild", "true"),
                    header, g.put("Tint", "@%s.Color" % header),
                    code_perks, g.put("ScanPerks", "@%s.Perks" % code_perks),
                    g.put("ScanRanks", "@%s.Ranks" % code_perks), g.put(last, "@%s.Found" % code_perks)]
        g.flow(has_data, "asDwarf", g.put("Dwarf", "@asDwarf.$cast"), tint)
        g.flow("asDwarf.CastFailed", *stand_in, paint)

    # ---- colours, then the items
    tints = [g.tint(name, g.v("Tint")) for name in ["Ping"] + ["Line%d" % i for i in range(len(STATIONS))]]
    outline = g.v("HexOutline", cls(DATA), data)
    has_hex = g.br(g.valid(outline))
    hexes = [g.set_image("Ret", outline), g.set_image("Ping", outline), g.put("HasHex", "true")]
    no_hex = g.put("HasHex", "false")
    has_build = g.br(g.v("HasBuild"))
    g.flow(paint, *tints, has_hex, *hexes, has_build)
    g.flow(has_hex + ".else", no_hex, has_build)
    steps = []
    for chip, slot, with_oc in ((PRIMARY, 0, True), (SECONDARY, 1, True), (GRENADE, 5, False)):
        decoded = g.f(cls(DATA) + ":DecodeSlot", target=data, Code=g.v("Code"), Slot=str(slot))
        out = lambda pin, node=decoded: "@%s.%s" % (node, pin)  # noqa: E731
        widget = g.v("Item%d" % chip)
        steps += [decoded, g.put("Data", data, cls(SCANITEM), widget),
                  g.f(cls(SCANITEM) + ":Show", target=widget, Item=g.pick_obj(out("Found"), out("Item"), ITEMID),
                      Overclock=out("Overclock"), Tint=g.v("Tint"), WithOc="true" if with_oc else "false"),
                  g.put("Show%d" % chip, out("Found"))]
    g.flow(has_build, g.put("Show%d" % NOTE, "false"), *steps)
    tails = [steps[-1]]
    for i in range(PERK_TILES):
        tile = g.v("T%d" % i)
        there = g.br(g.lt(str(i), g.length(g.v("ScanPerks"))))
        fill = [g.f(cls(PERK) + ":Set", target=tile, Perk=g.at(g.v("ScanPerks"), str(i)),
                    Rank=g.at(g.v("ScanRanks"), str(i))), g.set_vis(tile, "HitTestInvisible")]
        hide = g.set_vis(tile, "Collapsed")
        g.after(tails, there)
        g.flow(there, *fill)
        g.flow(there + ".else", hide)
        tails = [fill[-1], hide]
    return g.data()


def g_scan_events():
    """Tick: what is under the pointer, the scan's state, then (with a scanned dwarf) its place on screen, the
    items, the hexagon and the note. See the module text."""
    g = hexscan.G()
    g.node("tick", "event", name="Tick", **{"class": USERWIDGET})
    start = hexscan.begin_frame(g, "@tick.InDeltaTime") + [g.put("Hit")]

    # ---- the dwarf under the pointer: the pointer's own hit result (the game fills it for its display).
    pointer = g.v("Pointer")
    out = g.br(g.and_(g.v("On"), g.valid(pointer)))
    near = g.br(g.flt(g.v("LookAtDistance", LASERPOINTER, pointer), num(MAX_RANGE)))
    hit_actor = g.rv(GS + ":BreakHitResult", "HitActor", Hit=g.v("LookAtHit", LASERPOINTER, pointer))
    g.cast("asDwarf", PLAYERCHAR, unref(hit_actor))
    keep_hit = g.put("Hit", "@asDwarf.$cast")

    # ---- state
    hit = g.br(g.valid(g.v("Hit")))
    same = g.br(g.and_(g.v("Locked"), g.obj_eq(g.v("Hit"), g.v("Target"))))
    held = g.put("LostT", "0")
    resting = g.br(g.obj_eq(g.v("Hit"), g.v("Cand")))
    dwell = g.put("CandT", g.fadd(g.v("CandT"), g.v("Dt")))
    ready = g.br(g.fge(g.v("CandT"), num(DWELL)))
    lock = g.f("Lock")
    new_cand = [g.put("Cand", g.v("Hit")), g.put("CandT", "0")]
    no_cand = [g.put("Cand"), g.put("CandT", "0")]
    lost = g.put("LostT", g.fadd(g.v("LostT"), g.v("Dt")))
    release = g.br(g.and_(g.v("Locked"), g.fgt(g.v("LostT"), num(GRACE))))
    unlock = g.put("Locked", "false")
    aging = g.br(g.v("Locked"))
    age = g.put("Age", g.fadd(g.v("Age"), g.v("Dt")))
    scanned = g.br(g.valid(g.v("Target")))

    g.flow("tick", *start, out, near, "asDwarf", keep_hit, hit)
    g.flow(out + ".else", hit)
    g.flow(near + ".else", hit)
    if DEV:
        # Dev build: any other pawn can be scanned too.
        g.cast("asPawn", PAWN, unref(hit_actor))
        g.flow("asDwarf.CastFailed", "asPawn", g.put("Hit", "@asPawn.$cast"), hit)
        g.flow("asPawn.CastFailed", hit)
    else:
        g.flow("asDwarf.CastFailed", hit)
    g.flow(hit, same, held, g.put("Cand", g.v("Target")), g.put("CandT", "0"), release)
    g.flow(same + ".else", resting, dwell, ready, lock, release)
    g.flow(ready + ".else", lost)
    g.flow(resting + ".else", *new_cand, lost)
    g.flow(hit + ".else", *no_cand, lost)
    g.flow(lost, release, unlock, aging)
    g.flow(release + ".else", aging)
    g.flow(aging, age, scanned)
    g.flow(aging + ".else", scanned)

    # ---- nothing scanned (or the dwarf is gone): hide what is left; with the pointer away, stop ticking.
    left = g.br(g.v("AnyShown"))
    idle = g.br(g.v("On"))
    collapse = g.set_vis_self("Collapsed")
    g.flow(scanned + ".else", left, g.f("HideAll"), g.put("Locked", "false"), idle)
    g.flow(left + ".else", idle)
    g.flow(idle + ".else", collapse)

    # ---- the dwarf on screen: its place, and the pixels of one metre there.
    where = g.k("Add_VectorVector", A=g.rv(ACTOR + ":K2_GetActorLocation", target=g.v("Target")),
                B=g.k("MakeVector", X="0", Y="0", Z=num(ANCHOR_Z)))
    first, in_front = hexscan.project(g, "@tick.MyGeometry")
    g.flow(scanned, g.put("Anchor", where), first)
    g.flow(in_front + ".else", g.f("HideAll"), g.put("Locked", "false"), g.put("Target"))

    last = hexscan.animate(g, in_front, STATIONS)
    over = g.br(g.and_(g.not_(g.v("Locked")), hexscan.faded(g, STATIONS)))
    away = g.br(g.v("On"))
    g.flow(last, over, g.f("HideAll"), g.put("Target"), away)
    g.flow(away + ".else", g.set_vis_self("Collapsed"))
    return g.data()


# ============================================================================= module parts

def trees():
    return {SCANITEM: item_tree(), SCAN: scan_tree()}


def members():
    return {SCANITEM: {"variables": [], "functions": []}, SCAN: scan_members()}


def graphs():
    return {
        SCANITEM: {"Show": g_item_show()},
        SCAN: {"Point": g_scan_point(), "RefreshScan": g_scan_refresh(), "Lock": g_scan_lock(),
               "Fill": g_scan_fill(), "HideAll": hexscan.g_hide_all(STATIONS),
               "EventGraph": g_scan_events()},
    }
