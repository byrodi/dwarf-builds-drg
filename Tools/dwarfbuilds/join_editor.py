"""Open the two shipping equipment windows from class selection."""
from dwarfbuilds.common import (CHARID, DATA, FSD, GFL, GS, ITEMID, KARR, KML, KSL, PC, PS, SGSC, UMG,
                                USERWIDGET, WBL, WINDOWMANAGER, WINDOWWIDGET, cls, t)
from dwarfbuilds.data import D, obj

ROOT = "/Game/UI/Menu_Loadout/"
CARD = cls(ROOT + "ITM_Loadout_ItemWindow")
LOADOUT = cls(ROOT + "MENU_Loadout")
UPGRADE = cls(ROOT + "MENU_UpgradeScreen")
BAR_NAME = "LoadoutSelection/ITM_LoadoutSelectorBar"
BAR = cls(ROOT + BAR_NAME)
CATEGORY = FSD + "EItemCategory"
MLS_ROOT = "/Game/MoreLoadoutSlots/"
# MLS's menu handler waits 0.2 seconds before adding slots. Check briefly for its
# first layout and stop waiting if it adds no rows or the menu is incompatible.
PERK_LAYOUT_TIMEOUT = "0.65"


def signatures():
    """Only fields, delegates and function pins used by the adapter. Derived from shipping bytecode."""
    def widget(name, parent, variables=(), functions=()):
        return dict(kind="widget", path=ROOT + name, parent=parent, variables=list(variables), functions=list(functions))

    return [
        widget("ITM_Loadout_ItemWindow", USERWIDGET,
               [obj("CharacterClass", CHARID), obj("ItemClass", ITEMID), t("Item Category", "enum", CATEGORY)],
               [dict(name="On Clicked", dispatcher=True, inputs=[obj("Item", USERWIDGET)])]),
        widget(BAR_NAME, USERWIDGET, [obj("HorizontalBox_Buttons", UMG + "HorizontalBox")]),
        widget("MENU_Loadout", WINDOWWIDGET, [obj("LoadoutItems", CARD, array=True),
               obj("ITM_LoadoutSelectorBar", BAR), obj("ITM_Loadout_PerksEquip", USERWIDGET)]),
        widget("MENU_UpgradeScreen", WINDOWWIDGET, functions=[
            dict(name="Show", inputs=[t("InCharacterClass", "class", FSD + "PlayerCharacter"),
                                      t("InItemClass", "class", "/Script/Engine.Actor"),
                                      t("InItemCategory", "enum", CATEGORY)])]),
    ]


def variables():
    return [obj("LoadoutRows", UMG + "VerticalBox"), obj("PerkSlot", UMG + "CanvasPanelSlot"),
            t("EquipmentActive", "bool"), t("EquipmentDetaching", "bool"),
            t("LastPerkLayoutTime", "float", default="-1"), t("PerkLayoutPending", "bool"), t("PerkLayoutDeadline", "float"),
            t("PerkOpacity", "float"), t("PerksEnabled", "bool"),
            t("PerkShift", "float"), t("HandledEscape", "bool"), obj("EquipmentWindow", LOADOUT), obj("UpgradeWindow", UPGRADE),
            obj("SelectionChildren", UMG + "Widget", array=True),
            t("SelectionVisibility", "enum", UMG + "ESlateVisibility", array=True)]


def bind(g, nid, owner, prop, target, fn):
    g.node(nid + "Fn", "createdelegate", fn=fn)
    g.node(nid, "adddelegate", name=prop, **{"class": owner})
    g.pins(nid, {"self": target, "Delegate": "@" + nid + "Fn.OutputDelegate"})


def events(g):
    g.node("editClick", "boundevent", widget="EditBtn", name="OnClicked")
    g.call("openEquipment", "OpenEquipment")
    g.flow("editClick", "openEquipment")


def find_perk_layout():
    """Resolve the same terminal fields used by the native menu and More Loadout Slots."""
    g = D()
    menu = g.var("EquipmentWindow")
    perks = g.var("ITM_Loadout_PerksEquip", LOADOUT, menu)
    bar = g.var("ITM_LoadoutSelectorBar", LOADOUT, menu)
    g.br("hasWidgets", g.and_(g.valid(perks), g.valid(bar)))
    buttons = g.var("HorizontalBox_Buttons", BAR, bar)
    g.br("hasButtons", g.valid(buttons))
    parent = buttons
    for _ in range(3):
        parent = g.val(UMG + "Widget:GetParent", target=parent)
    rows = g.cast_("rowsBox", UMG + "VerticalBox", parent)
    slot = g.cast_("canvasSlot", UMG + "CanvasPanelSlot", g.var("Slot", UMG + "Widget", perks))
    g.put("keepRows", "LoadoutRows", rows)
    g.put("keepSlot", "PerkSlot", slot)
    me = "@" + g.self_()
    g.do("watch", KSL + ":K2_SetTimer", Object=me, FunctionName="FitPerkLayout", Time="0.35", bLooping="true")
    g.flow("entry", "hasWidgets", "hasButtons", "rowsBox", "canvasSlot", "keepRows", "keepSlot")
    g.br("hasExtraRows", g.cmp("Greater", g.val(UMG + "PanelWidget:GetChildrenCount", target=rows), "2"))
    g.flow("keepSlot", "hasExtraRows", "watch")
    g.flow("hasExtraRows.else", "InitCave")
    for loader, next_step in (("InitCave", "InitSpacerig"), ("InitSpacerig", "watch")):
        soft = g.val(KSL + ":MakeSoftClassPath", PathString=cls(MLS_ROOT + loader))
        reference = g.val(KSL + ":Conv_SoftClassPathToSoftClassRef", SoftClassPath=soft)
        loaded = g.val(KSL + ":Conv_SoftClassReferenceToClass", SoftClass=reference)
        g.node(loader, "classcast", **{"class": "/Script/Engine.Actor"})
        g.pins(loader, {"Class": loaded})
        find = g.do(loader + "Actor", GS + ":GetActorOfClass", ActorClass="@" + loader + ".$cast")
        running = loader + "Running"
        g.br(running, g.valid("@" + find + ".ReturnValue"))
        g.flow(loader, find, running, "wait")
        g.ends([loader + ".CastFailed", running + ".else"], next_step)
    widget = UMG + "Widget:"
    g.put("wait", "PerkLayoutPending", "true")
    g.put("deadline", "PerkLayoutDeadline",
          g.val(KML + ":Add_FloatFloat", A=g.val(GS + ":GetRealTimeSeconds"), B=PERK_LAYOUT_TIMEOUT))
    g.put("opacity", "PerkOpacity", g.val(widget + "GetRenderOpacity", target=perks))
    g.put("enabled", "PerksEnabled", g.val(widget + "GetIsEnabled", target=perks))
    # Opacity preserves layout geometry for measurement during the next Slate passes.
    g.do("hide", widget + "SetRenderOpacity", target=perks, InOpacity="0")
    g.do("disable", widget + "SetIsEnabled", target=perks, bInIsEnabled="false")
    g.do("settle", KSL + ":K2_SetTimer", Object=me, FunctionName="FitPerkLayout", Time="0.03", bLooping="true")
    g.flow("wait", "deadline", "opacity", "enabled", "hide", "disable", "settle")
    return g.data()


def show_perks():
    g = D()
    g.br("pending", g.var("PerkLayoutPending"))
    g.put("clear", "PerkLayoutPending", "false")
    perks = g.var("ITM_Loadout_PerksEquip", LOADOUT, g.var("EquipmentWindow"))
    g.do("show", UMG + "Widget:SetRenderOpacity", target=perks, InOpacity=g.var("PerkOpacity"))
    g.do("enable", UMG + "Widget:SetIsEnabled", target=perks, bInIsEnabled=g.var("PerksEnabled"))
    g.do("watch", KSL + ":K2_SetTimer", Object="@" + g.self_(), FunctionName="FitPerkLayout", Time="0.35", bLooping="true")
    g.flow("entry", "pending", "clear", "show", "enable", "watch")
    return g.data()


def fit_perk_layout():
    """Compare painted edges in the perk canvas's coordinates, including the viewport's DPI scale."""
    g = D()
    menu, rows, slot = g.var("EquipmentWindow"), g.var("LoadoutRows"), g.var("PerkSlot")
    widget, panel = UMG + "Widget:", UMG + "PanelWidget:"
    slate = UMG + "SlateBlueprintLibrary:"
    g.br("valid", g.and_(g.valid(slot), g.valid(rows)))
    now = g.val(GS + ":GetRealTimeSeconds")
    # TimerManager can catch up more than once before Slate paints another frame.
    g.br("newSample", g.val(KML + ":NotEqual_FloatFloat", A=now, B=g.var("LastPerkLayoutTime")))
    g.put("sampleTime", "LastPerkLayoutTime", now)
    g.br("visible", g.val(widget + "IsVisible", target=menu))
    g.br("waiting", g.var("PerkLayoutPending"))
    g.br("expired", g.val(KML + ":GreaterEqual_FloatFloat", A=now, B=g.var("PerkLayoutDeadline")))
    g.do("reveal", "ShowPerkLayout")
    g.do("fallback", "ShowPerkLayout")
    count = g.val(panel + "GetChildrenCount", target=rows)
    g.br("wrapped", g.cmp("Greater", count, "2"))
    bottom_row = g.val(panel + "GetChildAt", target=rows, Index=g.sub(count, "1"))
    row_geo = g.val(widget + "GetCachedGeometry", target=bottom_row)
    size = g.val(slate + "GetLocalSize", Geometry=row_geo)
    height = g.val(KML + ":BreakVector2D", out="Y", InVec=size)
    g.br("laidOut", g.val(KML + ":Greater_FloatFloat", A=height, B="0"))
    perks = g.var("ITM_Loadout_PerksEquip", LOADOUT, menu)
    canvas = g.val(widget + "GetParent", target=perks)
    canvas_geo = g.val(widget + "GetCachedGeometry", target=canvas)
    def canvas_y(geometry, point):
        absolute = g.val(slate + "LocalToAbsolute", Geometry=geometry, LocalCoordinate=point)
        local = g.val(slate + "AbsoluteToLocal", Geometry=canvas_geo, AbsoluteCoordinate=absolute)
        return g.val(KML + ":BreakVector2D", out="Y", InVec=local)
    bottom = canvas_y(row_geo, g.val(KML + ":MakeVector2D", X="0", Y=height))
    top = canvas_y(g.val(widget + "GetCachedGeometry", target=perks), "(X=0,Y=0)")
    shift = g.var("PerkShift")
    overlap = g.val(KML + ":Subtract_FloatFloat", A=g.val(KML + ":Add_FloatFloat", A=bottom, B="8"), B=top)
    wanted = g.val(KML + ":FMax", A="0", B=g.val(KML + ":Add_FloatFloat", A=shift, B=overlap))
    g.br("same", g.val(KML + ":NearlyEqual_FloatFloat", A=shift, B=wanted, ErrorTolerance="0.5"))
    pos = g.val(UMG + "CanvasPanelSlot:GetPosition", target=slot)
    x = g.val(KML + ":BreakVector2D", out="X", InVec=pos)
    y = g.val(KML + ":Subtract_FloatFloat", A=g.val(KML + ":BreakVector2D", out="Y", InVec=pos), B=shift)
    for nid, amount in (("move", wanted), ("restore", "0")):
        new_y = g.val(KML + ":Add_FloatFloat", A=y, B=amount)
        g.do(nid, UMG + "CanvasPanelSlot:SetPosition", target=slot,
             InPosition=g.val(KML + ":MakeVector2D", X=x, Y=new_y))
        g.put(nid + "Shift", "PerkShift", amount)
        g.flow(nid, nid + "Shift")
    g.br("shifted", g.val(KML + ":Greater_FloatFloat", A=shift, B="0"))
    g.flow("entry", "valid", "newSample", "sampleTime", "waiting", "expired", "fallback", "visible", "wrapped", "laidOut", "same", "reveal")
    g.flow("waiting.else", "visible")
    g.flow("expired.else", "visible")
    g.flow("same.else", "move")
    g.flow("wrapped.else", "shifted", "restore")
    bar = g.var("ITM_LoadoutSelectorBar", LOADOUT, menu)
    buttons = g.var("HorizontalBox_Buttons", BAR, bar)
    g.br("inline", g.cmp("Greater", g.val(panel + "GetChildrenCount", target=buttons), "7"))
    g.flow("shifted.else", "inline", "reveal")
    return g.data()


def mount_window():
    """Mount above the class selector in its own canvas, including while a lobby is loading."""
    from dwarfbuilds.shell import ANCHORS, CANVAS, CANVASSLOT, MARGIN
    g = D()
    win = "@entry.Window"
    canvas = g.var("EquipmentCanvas")
    g.br("hasCanvas", g.valid(canvas))
    g.do("attach", CANVAS + ":AddChildToCanvas", target=canvas, Content=win)
    slot = "@attach.ReturnValue"
    g.node("stretch", "makestruct", struct=ANCHORS)
    g.defaults["stretch.Minimum"] = "(X=0,Y=0)"
    g.defaults["stretch.Maximum"] = "(X=1,Y=1)"
    g.node("zero", "makestruct", struct=MARGIN)
    g.do("anchors", CANVASSLOT + ":SetAnchors", target=slot, InAnchors="@stretch.Anchors")
    g.do("offset", CANVASSLOT + ":SetOffsets", target=slot, InOffset="@zero.Margin")
    g.do("layer", CANVASSLOT + ":SetZOrder", target=slot, InZOrder="@entry.Layer")
    g.do("viewport", UMG + "UserWidget:AddToViewport", target=win, ZOrder="@entry.Layer")
    g.flow("entry", "hasCanvas", "attach", "anchors", "offset", "layer")
    g.flow("hasCanvas.else", "viewport")
    return g.data()


def selection_visibility(hide):
    g = D()
    widgets, states = g.var("SelectionChildren"), g.var("SelectionVisibility")
    g.do("cards", UMG + "Widget:SetVisibility", target=g.var("SelectionCards"),
         InVisibility="Hidden" if hide else "SelfHitTestInvisible")
    if hide:
        canvas = g.var("Canvas")
        g.br("hasCanvas", g.valid(canvas))
        count = g.val(UMG + "PanelWidget:GetChildrenCount", target=canvas)
        index = g.fori("children", "0", g.sub(count, "1"))
        child = g.val(UMG + "PanelWidget:GetChildAt", target=canvas, Index=index)
        g.br("child", g.valid(child))
        g.br("other", g.not_(g.same(child, "@" + g.self_())))
        g.append("remember", widgets, child)
        g.append("state", states, g.val(UMG + "Widget:GetVisibility", target=child))
        g.do("hide", UMG + "Widget:SetVisibility", target=child, InVisibility="Hidden")
        g.flow("entry", "cards", "hasCanvas", "children")
        g.flow("children.LoopBody", "child", "other", "remember", "state", "hide")
    else:
        child, index = g.each("children", widgets)
        g.br("valid", g.valid(child))
        g.do("restore", UMG + "Widget:SetVisibility", target=child, InVisibility=g.at(states, index))
        g.clear("clearWidgets", widgets)
        g.clear("clearStates", states)
        g.flow("entry", "cards", "children.Exec")
        g.flow("children.LoopBody", "valid", "restore")
        g.flow("children.Completed", "clearWidgets", "clearStates")
    return g.data()


def open_equipment():
    g = D()
    pc = g.val(UMG + "Widget:GetOwningPlayer")
    wm = g.var("WindowManager", FSD + "FSDPlayerControllerBase", g.cast_("owner", FSD + "FSDPlayerControllerBase", pc))
    g.br("hasManager", g.valid(wm))
    win = g.var("EquipmentWindow")
    g.br("active", g.var("EquipmentActive"))
    g.br("cached", g.valid(win))
    g.do("makeMenu", WBL + ":Create", WidgetType=LOADOUT, OwningPlayer=pc)
    new = g.cast_("asMenu", LOADOUT, "@makeMenu.ReturnValue")
    g.put("remember", "EquipmentWindow", new)
    g.do("mountMenu", "MountEquipment", Window=new, Layer="10001")
    g.do("collapseMenu", UMG + "Widget:SetVisibility", target=new, InVisibility="Collapsed")
    bind(g, "closed", WINDOWWIDGET, "OnWindowClosed", new, "EquipmentClosed")
    # On the rig the real controller already handles every item click.
    controller = g.cast_("controller", PC, pc)
    g.br("rig", g.var("IsOnSpaceRig", PC, controller))
    card, _ = g.each("cards", g.var("LoadoutItems", LOADOUT, new))
    g.br("validCard", g.valid(card))
    bind(g, "click", CARD, "On Clicked", card, "EquipmentCardClicked")
    g.put("activate", "EquipmentActive", "true")
    g.do("open", WINDOWMANAGER + ":OpenWindow", target=wm, Window=win, PlayAudio="true", ShowCursor="true")
    g.do("visible", UMG + "Widget:SetVisibility", target=win, InVisibility="SelfHitTestInvisible")
    g.do("focus", WBL + ":SetInputMode_UIOnlyEx", PlayerController=pc, InWidgetToFocus=win)
    g.do("hideSelection", "HideSelectionChildren")
    g.br("layoutCached", g.valid(g.var("PerkSlot")))
    g.do("resumeLayout", KSL + ":K2_SetTimer", Object="@" + g.self_(), FunctionName="FitPerkLayout",
         Time="0.35", bLooping="true")
    g.do("layout", "FindPerkLayout")
    g.flow("entry", "owner", "hasManager", "active")
    g.flow("active.else", "cached", "activate")
    g.flow("cached.else", "makeMenu", "asMenu", "remember", "mountMenu", "collapseMenu", "closed", "controller", "rig")
    g.ends(["rig.then", "controller.CastFailed", "cards.Completed"], "activate")
    g.flow("activate", "open", "visible", "focus", "hideSelection", "layoutCached", "resumeLayout")
    g.flow("layoutCached.else", "layout")
    for nid, pin, label in (("badOwner", "owner.CastFailed", "NO LOCAL CONTROLLER"),
                            ("noManager", "hasManager.else", "WINDOW MANAGER UNAVAILABLE"),
                            ("noMenu", "asMenu.CastFailed", "TERMINAL UNAVAILABLE")):
        g.do(nid, UMG + "TextBlock:SetText", target=g.var("EditBtnText"), InText=label)
        g.flow(pin, nid)
    g.flow("rig.else", "cards.Exec")
    g.flow("cards.LoopBody", "validCard", "click")
    return g.data()


def card_clicked():
    g = D()
    wm = g.val(GFL + ":GetWindowManager")
    card = g.cast_("card", CARD, "@entry.Item")
    win = g.var("EquipmentWindow")
    g.br("hasMenu", g.valid(win))
    g.br("mine", g.val(KARR + ":Array_Contains", TargetArray=g.var("LoadoutItems", LOADOUT, win), ItemToFind=card))
    g.br("manager", g.valid(wm))
    g.br("top", g.val(WINDOWMANAGER + ":IsTopWindow", target=wm, Window=win))
    who, item = g.var("CharacterClass", CARD, card), g.var("ItemClass", CARD, card)
    g.br("hasIds", g.and_(g.valid(who), g.valid(item)))
    hero, gear = g.val(CHARID + ":GetCharacterClass", target=who), g.val(ITEMID + ":GetItemClass", target=item)
    g.br("classes", g.and_(g.valid_class(hero), g.valid_class(gear)))
    g.br("cached", g.valid(g.var("UpgradeWindow")))
    pc = g.val(UMG + "Widget:GetOwningPlayer")
    g.do("make", WBL + ":Create", WidgetType=UPGRADE, OwningPlayer=pc)
    upgrades = g.cast_("asUpgrade", UPGRADE, "@make.ReturnValue")
    g.put("cache", "UpgradeWindow", upgrades)
    g.do("mount", "MountEquipment", Window=upgrades, Layer="10002")
    g.do("collapse", UMG + "Widget:SetVisibility", target=upgrades, InVisibility="Collapsed")
    g.do("show", UPGRADE + ":Show", target=g.var("UpgradeWindow"), InCharacterClass=hero,
         InItemClass=gear, InItemCategory=g.var("Item Category", CARD, card))
    g.do("hideMenu", UMG + "Widget:SetVisibility", target=win, InVisibility="Collapsed")
    g.flow("show", "hideMenu")
    g.flow("entry", "card", "hasMenu", "mine", "manager", "top", "hasIds", "classes", "cached", "show")
    g.flow("cached.else", "make", "asUpgrade", "cache", "mount", "collapse", "show")
    return g.data()


def equipment_closed():
    g = D()
    g.br("ours", g.same("@entry.Window", g.var("EquipmentWindow")))
    g.do("restorePerks", "ShowPerkLayout")
    g.do("stopLayout", KSL + ":K2_ClearTimer", Object="@" + g.self_(), FunctionName="FitPerkLayout")
    g.put("deactivate", "EquipmentActive", "false")
    g.br("detaching", g.var("EquipmentDetaching"))
    g.br("data", g.valid(g.var("Data")))
    g.do("local", cls(DATA) + ":LocalPS", target=g.var("Data"))
    g.br("ps", g.valid("@local.PS"))
    who = g.val(PS + ":GetSelectedCharacterID", target="@local.PS")
    g.br("hero", g.valid(who))
    comp = g.var("SaveGameStateComponent", PS, "@local.PS")
    g.br("comp", g.valid(comp))
    g.do("refresh", SGSC + ":RefreshLoadoutFromSave", target=comp, characterID=who)
    data = g.var("Data")
    g.set("revision", "Revision", cls(DATA), data[1:], g.add(g.var("Revision", cls(DATA), data), "1")[1:])
    g.do("share", cls(DATA) + ":SendOwn", target=data)
    g.br("screen", g.valid(g.var("Screen")))
    g.br("visible", g.val(UMG + "Widget:IsVisible", target=g.var("Screen")))
    instance = g.val(GFL + ":GetFSDGameInstance")
    g.br("hasInstance", g.valid(instance))
    g.do("preview", FSD + "FSDGameInstance:SetCharacterSelectionWorldVisible", target=instance, V="true",
         cameraLocation="Selection", resetHud="false", itemStatus="LeaveAsIs")
    g.do("input", WBL + ":SetInputMode_UIOnlyEx", PlayerController=g.val(UMG + "Widget:GetOwningPlayer"),
         InWidgetToFocus=g.var("Screen"))
    g.do("focus", UMG + "Widget:SetKeyboardFocus", target=g.var("Screen"))
    g.do("collapse", UMG + "Widget:SetVisibility", target="@entry.Window", InVisibility="Collapsed")
    g.do("restoreSelection", "RestoreSelectionChildren")
    g.flow("entry", "ours", "restorePerks", "stopLayout", "restoreSelection", "collapse", "deactivate", "detaching")
    g.flow("detaching.else", "data", "local", "ps", "hero", "comp", "refresh", "revision", "share",
           "screen", "visible", "hasInstance", "preview", "input", "focus")
    g.flow("hasInstance.else", "input")
    g.flow("comp.else", "revision")
    return g.data()


def detach_equipment():
    """Close owned windows before the class selector leaves the viewport."""
    g = D()
    menu, upgrade = g.var("EquipmentWindow"), g.var("UpgradeWindow")
    wm = g.val(GFL + ":GetWindowManager")
    g.put("begin", "EquipmentDetaching", "true")
    g.br("manager", g.valid(wm))
    tails = ["manager"]
    for nid, window in (("upgrade", upgrade), ("terminal", menu)):
        valid, opened, close = "has" + nid, "open" + nid, "close" + nid
        g.br(valid, g.valid(window))
        g.br(opened, g.val(WINDOWMANAGER + ":IsWindowOpen", target=wm, Window=window))
        g.do(close, WINDOWMANAGER + ":CloseWindow", target=wm, Window=window)
        g.ends(tails, valid)
        g.flow(valid, opened, close)
        tails = [valid + ".else", opened + ".else", close]
    g.br("hasMenu", g.valid(menu))
    g.do("restorePerks", "ShowPerkLayout")
    g.do("removeMenu", UMG + "Widget:RemoveFromParent", target=menu)
    g.br("hasItem", g.valid(upgrade))
    g.do("removeItem", UMG + "Widget:RemoveFromParent", target=upgrade)
    g.do("timer", KSL + ":K2_ClearTimer", Object="@" + g.self_(), FunctionName="FitPerkLayout")
    g.do("restore", "RestoreSelectionChildren")
    for nid, field, value in (("dropMenu", "EquipmentWindow", None), ("dropUpgrade", "UpgradeWindow", None),
                              ("dropRows", "LoadoutRows", None), ("dropSlot", "PerkSlot", None),
                              ("shift", "PerkShift", "0"), ("active", "EquipmentActive", "false"),
                              ("finish", "EquipmentDetaching", "false")):
        g.put(nid, field, value)
    g.flow("entry", "begin", "manager")
    g.ends(tails + ["manager.else"], "hasMenu")
    g.flow("hasMenu", "restorePerks", "removeMenu", "hasItem", "removeItem", "timer")
    g.flow("hasMenu.else", "hasItem")
    g.flow("hasItem.else", "timer")
    g.flow("timer", "restore", "dropMenu", "dropUpgrade", "dropRows", "dropSlot", "shift", "active", "finish")
    return g.data()


def escape_key(released):
    """Take focus on Escape down so its release closes exactly one native window."""
    from dwarfbuilds.shell import INPUTLIB
    g = D()
    g.br("active", g.var("EquipmentActive"))
    key = g.val(INPUTLIB + ":GetKey", Input="@entry.InKeyEvent")
    g.br("escape", g.val(INPUTLIB + ":EqualEqual_KeyKey", A=key, B="Escape"))
    g.do("handled", WBL + ":Handled")
    g.do("unhandled", WBL + ":Unhandled")
    g.put("yes", "HandledEscape", "true")
    g.put("no", "HandledEscape", "false")
    g.node("reply", "select", index="bool", type={"type":"struct", "class":UMG + "EventReply"})
    g.pins("reply", {"Index":g.var("HandledEscape"), "Option 0":"@unhandled.ReturnValue",
                     "Option 1":"@handled.ReturnValue"})
    g.out("ReturnValue", "@reply.ReturnValue")
    g.flow("entry", "active", "escape", "yes")
    g.ends(["active.else", "escape.else"], "no")
    g.flow("no", "result")
    if not released:
        g.do("focus", UMG + "Widget:SetKeyboardFocus")
        g.flow("yes", "focus", "result")
    else:
        wm = g.val(GFL + ":GetWindowManager")
        g.br("manager", g.valid(wm))
        top = g.val(WINDOWMANAGER + ":GetCurrentWindow", target=wm)
        upgrade = g.var("UpgradeWindow")
        g.br("isUpgrade", g.and_(g.valid(upgrade), g.same(top, upgrade)))
        g.br("isEquipment", g.same(top, g.var("EquipmentWindow")))
        # The shipping upgrade event dismisses a purchase prompt before it closes the window.
        g.do("nativeBack", KSL + ":K2_SetTimer", Object=upgrade, FunctionName="ReceiveCloseCommand",
             Time="0.001", bLooping="false")
        g.do("close", WINDOWMANAGER + ":CloseWindow", target=wm, Window=top)
        g.flow("yes", "manager", "isUpgrade", "nativeBack", "result")
        g.flow("isUpgrade.else", "isEquipment", "close", "result")
        g.ends(["manager.else", "isEquipment.else"], "result")
    return g.data()


def functions():
    return [dict(name="FindPerkLayout"), dict(name="FitPerkLayout"), dict(name="ShowPerkLayout"), dict(name="OnPreviewKeyDown", override=True), dict(name="OnKeyUp", override=True), dict(name="HideSelectionChildren"), dict(name="RestoreSelectionChildren"), dict(name="MountEquipment", inputs=[obj("Window", WINDOWWIDGET), t("Layer", "int")]),
            dict(name="OpenEquipment"), dict(name="EquipmentCardClicked", inputs=[obj("Item", USERWIDGET)]),
            dict(name="DetachEquipment"), dict(name="EquipmentClosed", inputs=[obj("Window", WINDOWWIDGET)])]


def graphs():
    return {"FindPerkLayout": find_perk_layout(), "FitPerkLayout": fit_perk_layout(), "ShowPerkLayout": show_perks(), "OnPreviewKeyDown": escape_key(False), "OnKeyUp": escape_key(True), "HideSelectionChildren": selection_visibility(True), "RestoreSelectionChildren": selection_visibility(False),
            "MountEquipment": mount_window(), "OpenEquipment": open_equipment(), "EquipmentCardClicked": card_clicked(), "EquipmentClosed": equipment_closed(), "DetachEquipment": detach_equipment()}
