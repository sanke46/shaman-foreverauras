"""ForeverAuras 1.4.78 (Interface 16001) aura table builders.

Every generated aura:
- Targets tocversion=16001 and internalVersion=91 (ForeverAuras 1.4.78).
- Uses numeric spell IDs / native slots only (100% ruRU-safe).
- Uses Modern Auras (secretAura) for buffs/debuffs/procs so they work in combat under Secret API.
- Uses deterministic UIDs so re-importing updates existing auras in-place.
"""

from __future__ import annotations

from typing import Any

from .codec import stable_uid
from .layout import (
    BAR_TEXTURE,
    COLOR_BG_DARK,
    COLOR_BORDER_DARK,
    COLOR_GLOW_READY,
    COLOR_LOW_MANA_TINT,
    FONT_NAME,
    FONT_OUTLINE,
)

FOREVER_TOC_VERSION = 16001
FOREVER_INTERNAL_VERSION = 91
FOREVER_ADDON_VERSION = "1.4.78"
TRANSMIT_FORMAT_VERSION = 2000


def base_animation() -> dict[str, Any]:
    return {
        "main": {
            "type": "none",
            "duration_type": "seconds",
            "easeType": "none",
            "easeStrength": 3,
        },
        "start": {
            "type": "none",
            "duration_type": "seconds",
            "easeType": "none",
            "easeStrength": 3,
        },
        "finish": {
            "type": "none",
            "duration_type": "seconds",
            "easeType": "none",
            "easeStrength": 3,
        },
    }


def base_actions(sound_path: str | None = None) -> dict[str, Any]:
    start: dict[str, Any] = {}
    if sound_path:
        start = {
            "do_sound": True,
            "sound": sound_path,
            "sound_channel": "Master",
        }
    return {"init": {}, "start": start, "finish": {}}


def make_load(
    spec_key: str | None = None,
    combat_only: bool = False,
    ooc_only: bool = False,
    alive_only: bool = True,
    spell_known: int | None = None,
) -> dict[str, Any]:
    """Build ForeverAuras load table restricted to SHAMAN, optional forever_spec and spellknown."""
    load: dict[str, Any] = {
        "use_never": False,
        "use_class": True,
        "class": {"single": "SHAMAN", "multi": {"SHAMAN": True}},
        "talent": {"multi": {}},
        "spec": {"multi": {}},
        "size": {"multi": {}},
    }
    if alive_only:
        load["use_alive"] = True
    if spec_key:
        load["use_forever_spec"] = True
        load["forever_spec"] = {"single": spec_key, "multi": {spec_key: True}}
    if spell_known is not None:
        load["use_spellknown"] = True
        load["spellknown"] = int(spell_known)
        load["use_exact_spellknown"] = False
    if combat_only:
        load["use_combat"] = True
    elif ooc_only:
        load["use_combat"] = False
    return load


def make_sub_text(
    text: str,
    font_size: int,
    anchor: str = "CENTER",
    x_off: int = 0,
    y_off: int = 0,
    color: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    self_point: str = "AUTO",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    sub: dict[str, Any] = {
        "type": "subtext",
        "text_visible": True,
        "text_text": text,
        "text_font": FONT_NAME,
        "text_fontSize": font_size,
        "text_fontType": FONT_OUTLINE,
        "text_color": list(color),
        "text_alpha": 1,
        "text_automaticWidth": "Auto",
        "text_fixedWidth": 64,
        "text_wordWrap": "WordWrap",
        "text_justify": "CENTER",
        "text_selfPoint": self_point,
        "rotateText": "NONE",
        "anchor_point": anchor,
        "anchorXOffset": x_off,
        "anchorYOffset": y_off,
        "text_shadowColor": [0, 0, 0, 1],
        "text_shadowXOffset": 1,
        "text_shadowYOffset": -1,
        "text_text_format_p_format": "timed",
        "text_text_format_p_time_format": 0,
        "text_text_format_p_time_precision": 1,
        "text_text_format_p_time_dynamic_threshold": 3,
        "text_text_format_p_time_legacy_floor": False,
        "text_text_format_p_time_mod_rate": True,
    }
    if extra:
        sub.update(extra)
    return sub


def make_sub_border(
    color: tuple[float, float, float, float] = COLOR_BORDER_DARK,
    size: int = 2,
    visible: bool = True,
    is_bar: bool = False,
) -> dict[str, Any]:
    sub: dict[str, Any] = {
        "type": "subborder",
        "border_visible": visible,
        "border_edge": "Square Full White",
        "border_size": size,
        "border_offset": 0,
        "border_alpha": 1,
        "border_color": list(color),
    }
    if is_bar:
        sub["anchor_area"] = "bar"
    return sub


def make_sub_glow(
    glow_type: str = "buttonOverlay",
    color: tuple[float, float, float, float] = COLOR_GLOW_READY,
    use_color: bool = True,
    active: bool = False,
) -> dict[str, Any]:
    return {
        "type": "subglow",
        "glow": active,
        "glowType": glow_type,
        "useGlowColor": use_color,
        "glowColor": list(color),
        "glowLines": 8,
        "glowThickness": 2,
        "glowLength": 8,
        "glowBorder": False,
        "glowScale": 1,
        "glowXOffset": 0,
        "glowYOffset": 0,
        "glowDuration": 1,
        "glowFrequency": 0.25,
    }


def make_group(
    aura_id: str,
    uid_seed: str,
    children_ids: list[str],
    parent_id: str | None = None,
    x: int = 0,
    y: int = 0,
    scale: float = 1.0,
    group_icon: int | str = 136012,
    spec_key: str | None = None,
) -> dict[str, Any]:
    group: dict[str, Any] = {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "regionType": "group",
        "xOffset": x,
        "yOffset": y,
        "scale": scale,
        "alpha": 1,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 1,
        "controlledChildren": children_ids,
        "border": False,
        "borderColor": [0, 0, 0, 1],
        "borderEdge": "Square Full White",
        "borderBackdrop": "Blizzard Tooltip",
        "borderSize": 2,
        "borderOffset": 4,
        "borderInset": 1,
        "backdropColor": [1, 1, 1, 0.5],
        "groupIcon": group_icon,
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "conditions": [],
        "subRegions": [],
        "load": make_load(spec_key=spec_key, alive_only=False),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "spellIds": [],
                    "type": "aura2",
                    "unit": "player",
                    "event": "Health",
                    "debuffType": "HELPFUL",
                    "subeventSuffix": "_CAST_START",
                    "subeventPrefix": "SPELL",
                    "names": [],
                },
            }
        },
    }
    if parent_id:
        group["parent"] = parent_id
    return group


def make_dynamic_row_group(
    aura_id: str,
    uid_seed: str,
    children_ids: list[str],
    parent_id: str,
    x: int = 0,
    y: int = 0,
    space: int = 4,
    group_icon: int | str = 136012,
    spec_key: str | None = None,
) -> dict[str, Any]:
    """Centered horizontal dynamicgroup so unknown/unlearned spells collapse cleanly with no gaps."""
    group = make_group(
        aura_id=aura_id,
        uid_seed=uid_seed,
        children_ids=children_ids,
        parent_id=parent_id,
        x=x,
        y=y,
        scale=1.0,
        group_icon=group_icon,
        spec_key=spec_key,
    )
    group.update(
        {
            "regionType": "dynamicgroup",
            "grow": "HORIZONTAL",
            "align": "CENTER",
            "centerType": "LR",
            "space": space,
            "stagger": 0,
            "sort": "none",
            "animate": False,
            "useLimit": False,
            "limit": 12,
            "rowSpace": 1,
            "columnSpace": 1,
            "gridType": "RD",
            "gridWidth": 12,
            "radius": 200,
            "rotation": 0,
            "constantFactor": "RADIUS",
            "arcLength": 360,
            "fullCircle": True,
            "stepAngle": 15,
        }
    )
    return group


def make_ability_cd(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    spell_id: int,
    x: int,
    y: int,
    size: int = 44,
    spec_key: str | None = None,
    ready_glow: bool = False,
    low_mana_tint: bool = True,
    fallback_icon: int | str | None = None,
    show_timer: bool = True,
    border_color: tuple[float, float, float, float] = COLOR_BORDER_DARK,
    exact_spell_id: bool = False,
    require_known: bool = True,
) -> dict[str, Any]:
    """Spell cooldown icon using numeric spellId (100% ruRU-compatible)."""
    sub_regions: list[dict[str, Any]] = [{"type": "subbackground"}]
    if show_timer:
        sub_regions.append(make_sub_text("%p", max(12, int(size * 0.42)), "CENTER"))
    sub_regions.append(make_sub_border(border_color, size=2, visible=True))

    conditions: list[dict[str, Any]] = [
        {
            "check": {"trigger": 1, "variable": "onCooldown", "value": 1},
            "changes": [{"property": "desaturate", "value": True}],
        }
    ]
    if low_mana_tint:
        conditions.append(
            {
                "check": {
                    "trigger": -2,
                    "variable": "AND",
                    "checks": [
                        {"trigger": 1, "variable": "onCooldown", "value": 0},
                        {"trigger": 1, "variable": "insufficientResources", "value": 1},
                    ],
                },
                "changes": [{"property": "color", "value": list(COLOR_LOW_MANA_TINT)}],
            }
        )
    if ready_glow:
        sub_regions.append(make_sub_glow("buttonOverlay", COLOR_GLOW_READY, True, active=False))
        glow_idx = len(sub_regions)
        conditions.append(
            {
                "check": {
                    "trigger": -2,
                    "variable": "AND",
                    "checks": [
                        {"trigger": 1, "variable": "onCooldown", "value": 0},
                        {"trigger": 1, "variable": "spellUsable", "value": 1},
                    ],
                },
                "changes": [{"property": f"sub.{glow_idx}.glow", "value": True}],
            }
        )

    aura: dict[str, Any] = {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "icon",
        "width": size,
        "height": size,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 2,
        "alpha": 1,
        "zoom": 0.08,
        "icon": True,
        "iconSource": -1,
        "keepAspectRatio": True,
        "desaturate": False,
        "inverse": False,
        "cooldown": True,
        "cooldownSwipe": True,
        "cooldownEdge": False,
        "cooldownTextDisabled": True,
        "useCooldownModRate": True,
        "color": [1, 1, 1, 1],
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": conditions,
        "load": make_load(
            spec_key=spec_key,
            spell_known=int(spell_id) if require_known else None,
        ),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "spell",
                    "event": "Cooldown Progress (Spell)",
                    "unit": "player",
                    "use_unit": True,
                    "debuffType": "HELPFUL",
                    "spellName": int(spell_id),
                    "use_spellName": True,
                    "use_exact_spellName": exact_spell_id,
                    "genericShowOn": "showAlways",
                    "use_genericShowOn": True,
                    "use_inverse": False,
                    "track": "auto",
                    "use_track": True,
                    "remaining": "3",
                    "remaining_operator": "<=",
                    "use_remaining": False,
                    "names": [],
                    "spellIds": [],
                    "subeventPrefix": "SPELL",
                    "subeventSuffix": "_CAST_START",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
    }
    if fallback_icon is not None:
        aura["displayIcon"] = fallback_icon
    return aura


def make_stoneform_cd_icon(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    spell_id: int,
    size: int = 32,
    hp_threshold: int = 40,
    fallback_icon: int | str | None = 136225,
) -> dict[str, Any]:
    """Stoneform CD icon in utility dynamicgroup: quiet when idle, glows ONLY when ready AND <= hp_threshold% HP in combat."""
    aura = make_ability_cd(
        aura_id=aura_id,
        uid_seed=uid_seed,
        parent_id=parent_id,
        spell_id=spell_id,
        x=0,
        y=0,
        size=size,
        spec_key=None,
        ready_glow=False,
        low_mana_tint=False,
        fallback_icon=fallback_icon,
        require_known=True,
    )
    aura["subRegions"].append(make_sub_glow("buttonOverlay", COLOR_GLOW_READY, True, active=False))
    glow_idx = len(aura["subRegions"])

    # Trigger 2: Player Health (combat-safe in ForeverAuras)
    aura["triggers"][2] = {
        "untrigger": {},
        "trigger": {
            "type": "unit",
            "event": "Health",
            "unit": "player",
            "use_unit": True,
            "use_percenthealth": False,
            "use_health": False,
            "debuffType": "HELPFUL",
            "names": [],
            "spellIds": [],
            "subeventPrefix": "SPELL",
            "subeventSuffix": "_CAST_START",
        },
    }
    # Trigger 3: In Combat condition
    aura["triggers"][3] = {
        "untrigger": {},
        "trigger": {
            "type": "unit",
            "event": "Conditions",
            "unit": "player",
            "use_incombat": True,
            "incombat": True,
            "debuffType": "HELPFUL",
            "names": [],
            "spellIds": [],
            "subeventPrefix": "SPELL",
            "subeventSuffix": "_CAST_START",
        },
    }
    aura["triggers"]["disjunctive"] = "any"
    aura["triggers"]["activeTriggerMode"] = 1

    aura["conditions"].append(
        {
            "check": {
                "trigger": -2,
                "variable": "AND",
                "checks": [
                    {"trigger": 1, "variable": "onCooldown", "value": 0},
                    {"trigger": 2, "variable": "percenthealth", "op": "<=", "value": str(hp_threshold)},
                    {"trigger": 3, "variable": "active", "value": 1},
                ],
            },
            "changes": [{"property": f"sub.{glow_idx}.glow", "value": True}],
        }
    )
    aura["desc"] = f"Каменная форма: спокойна в покое; загорается в бою при HP <= {hp_threshold}% (если не на КД)."
    return aura


def make_stoneform_dispel_alert(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    spell_id: int,
    x: int,
    y: int,
    size: int = 44,
    display_icon: int = 136225,
) -> dict[str, Any]:
    """Combat-safe Stoneform dispel alert (Poison / Disease / Bleed) via native Blizzard CDM includeDispelTypes.

    Shown ONLY when player has a Poison, Disease or Bleed debuff AND Stoneform (20594) is off cooldown.
    """
    sub_regions: list[dict[str, Any]] = [
        {"type": "subbackground"},
        make_sub_border((0.98, 0.80, 0.22, 1.0), size=2, visible=True),
        make_sub_glow("buttonOverlay", COLOR_GLOW_READY, True, active=True),
        make_sub_text("СНЯТЬ!", 10, "BOTTOM", 0, -2, (1.0, 0.94, 0.72, 1.0)),
    ]
    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "icon",
        "width": size,
        "height": size,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "zoom": 0.08,
        "icon": True,
        "iconSource": 0,
        "displayIcon": display_icon,
        "keepAspectRatio": True,
        "desaturate": False,
        "inverse": False,
        "cooldown": False,
        "cooldownSwipe": False,
        "cooldownEdge": False,
        "cooldownTextDisabled": True,
        "useCooldownModRate": True,
        "color": [1, 1, 1, 1],
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [],
        "load": make_load(spec_key=None, spell_known=int(spell_id)),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "secretAura",
                    "auraTracking": "native",
                    "unit": "player",
                    "debuffType": "HARMFUL",
                    "auraReadableSettings": {"debuffType": "HARMFUL"},
                    "secretShowOn": "showOnActive",
                    "matchesShowOn": "showOnActive",
                    "secretUseSpellIDs": False,
                    "secretUseRankSpellIDs": False,
                    "useName": False,
                    "useExactSpellId": False,
                    "auraRankSpellIDs": [],
                    "auraspellids": [],
                    "names": [],
                    "spellIds": [],
                    "includeDispelTypes": {
                        "Poison": True,
                        "Disease": True,
                        "Bleed": True,
                    },
                    "isFromPlayerOrPlayerPet": False,
                    "event": "Health",
                    "subeventPrefix": "SPELL",
                    "subeventSuffix": "_CAST_START",
                },
            },
            2: {
                "untrigger": {},
                "trigger": {
                    "type": "spell",
                    "event": "Cooldown Progress (Spell)",
                    "unit": "player",
                    "use_unit": True,
                    "debuffType": "HELPFUL",
                    "spellName": int(spell_id),
                    "use_spellName": True,
                    "use_exact_spellName": False,
                    "genericShowOn": "showOnReady",
                    "use_genericShowOn": True,
                    "use_inverse": False,
                    "track": "auto",
                    "use_track": True,
                    "names": [],
                    "spellIds": [],
                    "subeventPrefix": "SPELL",
                    "subeventSuffix": "_CAST_START",
                },
            },
            "secretFallback": "none",
            "disjunctive": "all",
            "activeTriggerMode": 1,
        },
        "desc": "Загорается в бою, когда на вас Яд / Болезнь / Кровотечение и Каменная форма не на КД.",
    }


def make_secret_aura_icon(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    rank_spell_ids: list[str] | tuple[int, ...],
    x: int,
    y: int,
    width: int = 40,
    height: int = 40,
    unit: str = "player",
    debuff_type: str = "HELPFUL",
    show_on: str = "showOnActive",
    own_only: bool = True,
    spec_key: str | None = None,
    stacks: int | None = None,
    stacks_op: str = ">=",
    show_timer: bool = True,
    show_stacks: bool = False,
    glow: bool = False,
    glow_type: str = "buttonOverlay",
    glow_color: tuple[float, float, float, float] = COLOR_GLOW_READY,
    border_color: tuple[float, float, float, float] = COLOR_BORDER_DARK,
    display_icon: int | str | None = None,
    icon_source: int = -1,
    color: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    sound_path: str | None = None,
    combat_only: bool = False,
    desaturate: bool = False,
    show_swipe: bool = True,
    exact_spell_id: bool = False,
    timer_anchor: str = "CENTER",
    timer_y_off: int = 0,
    timer_font_size: int | None = None,
    stacks_font_size: int | None = None,
) -> dict[str, Any]:
    """Modern Aura (secretAura) icon — works in combat under WoW Forever Secret API / CDM.

    Uses `secretUseRankSpellIDs = True` + `auraRankSpellIDs = ["<id>", ...]` with
    `useExactSpellId = False` by default so ForeverAuras expands server-specific variants
    via SameNameSpellIDs (100% ruRU-safe, zero English names).
    """
    str_ids = [str(sid) for sid in rank_spell_ids]

    sub_regions: list[dict[str, Any]] = [{"type": "subbackground"}]
    sub_regions.append(make_sub_border(border_color, size=2, visible=True))
    if glow:
        sub_regions.append(make_sub_glow(glow_type, glow_color, True, active=True))
    if show_timer:
        t_size = timer_font_size if timer_font_size is not None else max(12, int(min(width, height) * 0.40))
        sub_regions.append(make_sub_text("%p", t_size, timer_anchor, 0, timer_y_off))
    if show_stacks:
        s_size = stacks_font_size if stacks_font_size is not None else max(11, int(min(width, height) * 0.34))
        sub_regions.append(
            make_sub_text("%s", s_size, "INNER_BOTTOMRIGHT", -2, 2, (1.0, 0.92, 0.35, 1.0))
        )

    trig: dict[str, Any] = {
        "type": "secretAura",
        "auraTracking": "native",
        "unit": unit,
        "debuffType": debuff_type,
        "auraReadableSettings": {"debuffType": debuff_type},
        "secretShowOn": show_on,
        "matchesShowOn": show_on,
        "secretUseSpellIDs": False,
        "secretUseRankSpellIDs": True,
        "useName": not exact_spell_id,
        "useExactSpellId": exact_spell_id,
        "auraRankSpellIDs": str_ids,
        "auraspellids": [],
        "names": [],
        "spellIds": [],
        "isFromPlayerOrPlayerPet": own_only,
        "event": "Health",
        "subeventPrefix": "SPELL",
        "subeventSuffix": "_CAST_START",
    }
    if own_only:
        trig["nativeFilters"] = {"PLAYER": True}
    if stacks is not None:
        trig["secretUseStacks"] = True
        trig["secretStacks"] = int(stacks)
        trig["secretStacksOperator"] = stacks_op

    aura: dict[str, Any] = {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "icon",
        "width": width,
        "height": height,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "zoom": 0.08 if icon_source == -1 else 0,
        "icon": True,
        "iconSource": icon_source,
        "keepAspectRatio": width == height,
        "desaturate": desaturate,
        "inverse": show_on == "showOnActive" and show_swipe,
        "cooldown": show_on == "showOnActive" and show_swipe,
        "cooldownSwipe": show_on == "showOnActive" and show_swipe,
        "cooldownEdge": False,
        "cooldownTextDisabled": True,
        "useCooldownModRate": True,
        "color": list(color),
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(sound_path=sound_path),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [],
        "load": make_load(spec_key=spec_key, combat_only=combat_only),
        "triggers": {
            1: {"untrigger": {}, "trigger": trig},
            "secretFallback": "none",
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
    }
    if display_icon is not None:
        aura["displayIcon"] = display_icon
    return aura


def make_totem_slot(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    totem_slot: int,
    element_label: str,
    border_color: tuple[float, float, float, float],
    fallback_icon: int,
    x: int,
    y: int,
    size: int = 32,
) -> dict[str, Any]:
    """Clean active totem presence icon for WoW slot 1..4 (no duration digits or dark swipe)."""
    sub_regions: list[dict[str, Any]] = [
        {"type": "subbackground"},
        make_sub_border(border_color, size=2, visible=True),
    ]
    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "icon",
        "width": size,
        "height": size,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 2,
        "alpha": 1,
        "zoom": 0.08,
        "icon": True,
        "iconSource": -1,
        "displayIcon": fallback_icon,
        "keepAspectRatio": True,
        "desaturate": False,
        "inverse": False,
        "cooldown": False,
        "cooldownSwipe": False,
        "cooldownEdge": False,
        "cooldownTextDisabled": True,
        "useCooldownModRate": True,
        "color": [1, 1, 1, 1],
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "spell",
                    "event": "Totem",
                    "unit": "player",
                    "use_totemType": True,
                    "totemType": int(totem_slot),
                    "use_totemName": False,
                    "use_inverse": False,
                    "use_clones": False,
                    "use_remaining": False,
                    "names": [],
                    "spellIds": [],
                    "debuffType": "HELPFUL",
                    "subeventPrefix": "SPELL",
                    "subeventSuffix": "_CAST_START",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
        "desc": f"Активный тотем: {element_label}",
    }


def make_missing_shield_alert(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    shield_ids: tuple[int, ...],
    x: int,
    y: int,
    size: int = 44,
    display_icon: int = 132315,
    border_color: tuple[float, float, float, float] = (1.0, 0.28, 0.22, 1.0),
) -> dict[str, Any]:
    """Bulletproof Missing Shield alert (Water / Lightning / Earth Shield) for WoW Forever ruRU.

    Uses C_UnitAuras.GetAuraDataByIndex (by all known IDs AND localized RU/EN spell names)
    plus UNIT_SPELLCAST_SUCCEEDED:player in combat so casting ANY shield immediately hides the alert
    regardless of WoW Forever internal buff IDs or Blizzard CDM membership.
    """
    id_entries = ", ".join(f"[{sid}] = true" for sid in sorted(set(shield_ids)))

    custom_tsu = f"""function(allstates, event, unit, castGUID, spellID)
    local SHIELD_IDS = {{ {id_entries} }}

    local function isReadable(v)
        return v ~= nil and not (issecretvalue and issecretvalue(v))
    end

    local function getSpellName(id)
        if C_Spell and C_Spell.GetSpellName then
            local ok, n = pcall(C_Spell.GetSpellName, id)
            if ok and isReadable(n) and type(n) == "string" and n ~= "" then return n end
        end
        if GetSpellInfo then
            local ok, n = pcall(GetSpellInfo, id)
            if ok and isReadable(n) and type(n) == "string" and n ~= "" then return n end
        end
        return nil
    end

    if not aura_env.shieldNames then
        local names = {{
            ["водный щит"] = true,
            ["щит молний"] = true,
            ["щит земли"] = true,
            ["water shield"] = true,
            ["lightning shield"] = true,
            ["earth shield"] = true,
        }}
        for _, baseId in ipairs({{ 324, 408510, 24398, 974, 408514 }}) do
            local n = getSpellName(baseId)
            if n then names[string.lower(n)] = true end
        end
        aura_env.shieldNames = names
    end

    local function isShieldSpell(sid, name)
        if isReadable(sid) and SHIELD_IDS[sid] then return true end
        if isReadable(name) and type(name) == "string" and aura_env.shieldNames[string.lower(name)] then
            return true
        end
        return false
    end

    local function aurasLocked()
        if C_Secrets and C_Secrets.ShouldAurasBeSecret then
            local ok, locked = pcall(C_Secrets.ShouldAurasBeSecret)
            if ok and locked == true then return true end
        end
        return false
    end

    if event == "UNIT_SPELLCAST_SUCCEEDED" and unit == "player" and isReadable(spellID) then
        local castName = getSpellName(spellID)
        if isShieldSpell(spellID, castName) then
            aura_env.hasShield = true
            allstates[""] = {{ show = false, changed = true }}
            return true
        end
        return false
    end

    if not aurasLocked() then
        local found = false
        if C_UnitAuras and C_UnitAuras.GetAuraDataByIndex then
            for i = 1, 40 do
                local ok, a = pcall(C_UnitAuras.GetAuraDataByIndex, "player", i, "HELPFUL")
                if not ok or not a then break end
                if isShieldSpell(a.spellId, a.name) then
                    found = true
                    break
                end
            end
        elseif UnitBuff then
            for i = 1, 40 do
                local ok, name, _, _, _, _, _, _, _, _, sid = pcall(UnitBuff, "player", i)
                if not ok or not name then break end
                if isShieldSpell(sid, name) then
                    found = true
                    break
                end
            end
        end
        aura_env.hasShield = found
    end

    local shouldShow = not (aura_env.hasShield == true)
    allstates[""] = {{ show = shouldShow, changed = true }}
    return true
end"""

    sub_regions: list[dict[str, Any]] = [
        {"type": "subbackground"},
        make_sub_border(border_color, size=2, visible=True),
        make_sub_glow("buttonOverlay", border_color, True, active=True),
        make_sub_text("Щит!", 10, "BOTTOM", 0, -2, (1.0, 0.9, 0.7, 1.0)),
    ]
    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "icon",
        "width": size,
        "height": size,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "zoom": 0.08,
        "icon": True,
        "iconSource": 0,
        "displayIcon": display_icon,
        "keepAspectRatio": True,
        "desaturate": False,
        "inverse": False,
        "cooldown": False,
        "cooldownSwipe": False,
        "cooldownEdge": False,
        "cooldownTextDisabled": True,
        "useCooldownModRate": True,
        "color": [1, 1, 1, 1],
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "custom",
                    "custom_type": "stateupdate",
                    "check": "event",
                    "events": "UNIT_AURA:player, UNIT_SPELLCAST_SUCCEEDED:player, PLAYER_REGEN_ENABLED, PLAYER_ENTERING_WORLD",
                    "custom": custom_tsu,
                    "customVariables": "{}",
                    "unit": "player",
                    "debuffType": "HELPFUL",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
        "desc": "Напоминание о щите: полностью скрывается при Водном, Молний или Земляном щите.",
    }


def make_weapon_enchant_alert(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    x: int,
    y: int,
    size: int = 44,
    warn_seconds: int = 300,
    display_icon: int = 136018,
    border_color: tuple[float, float, float, float] = (1.0, 0.28, 0.22, 1.0),
) -> dict[str, Any]:
    """Missing or expiring (<5 min) Main-Hand Shaman weapon imbue alert (ruRU-safe)."""
    sub_regions: list[dict[str, Any]] = [
        {"type": "subbackground"},
        make_sub_border(border_color, size=2, visible=True),
        make_sub_glow("buttonOverlay", border_color, True, active=True),
        make_sub_text("%p", 14, "CENTER"),
        make_sub_text("Чарка", 10, "BOTTOM", 0, -2, (1.0, 0.9, 0.7, 1.0)),
    ]
    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "icon",
        "width": size,
        "height": size,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "zoom": 0.08,
        "icon": True,
        "iconSource": 0,
        "displayIcon": display_icon,
        "keepAspectRatio": True,
        "desaturate": False,
        "inverse": False,
        "cooldown": False,
        "cooldownSwipe": False,
        "cooldownEdge": False,
        "cooldownTextDisabled": True,
        "useCooldownModRate": True,
        "color": [1, 1, 1, 1],
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "item",
                    "event": "Weapon Enchant",
                    "weapon": "main",
                    "enchantKind": "imbue",
                    "use_enchant": False,
                    "enchant": "",
                    "showOn": "showOnMissing",
                },
            },
            2: {
                "untrigger": {},
                "trigger": {
                    "type": "item",
                    "event": "Weapon Enchant",
                    "weapon": "main",
                    "enchantKind": "imbue",
                    "use_enchant": False,
                    "enchant": "",
                    "showOn": "showOnActive",
                    "use_remaining": True,
                    "remaining_operator": "<=",
                    "remaining": str(warn_seconds),
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
    }


def make_mana_bar(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    x: int,
    y: int,
    width: int,
    height: int,
    bar_color: tuple[float, float, float, float],
) -> dict[str, Any]:
    """Combat-safe Shaman Mana bar with current value (left) and percentage (right)."""
    sub_regions: list[dict[str, Any]] = [
        {"type": "subbackground"},
        {"type": "subforeground"},
        make_sub_text(
            "%1.power",
            max(11, int(height * 0.65)),
            "INNER_LEFT",
            x_off=6,
            y_off=0,
            self_point="LEFT",
            extra={
                "text_text_format_1.power_format": "BigNumber",
                "text_text_format_1.power_big_number_format": "AbbreviateNumbers",
            },
        ),
        make_sub_text(
            "%1.percentpower%%",
            max(11, int(height * 0.65)),
            "INNER_RIGHT",
            x_off=-6,
            y_off=0,
            self_point="RIGHT",
            extra={
                "text_text_format_1.percentpower_format": "Number",
                "text_text_format_1.percentpower_decimal_precision": 0,
                "text_text_format_1.percentpower_round_type": "floor",
            },
        ),
        make_sub_border(COLOR_BORDER_DARK, size=2, visible=True, is_bar=True),
    ]
    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "aurabar",
        "width": width,
        "height": height,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 2,
        "alpha": 1,
        "orientation": "HORIZONTAL",
        "texture": BAR_TEXTURE,
        "textureSource": "LSM",
        "barColor": list(bar_color),
        "barColor2": [0.1, 0.85, 1.0, 1.0],
        "backgroundColor": list(COLOR_BG_DARK),
        "enableGradient": False,
        "gradientOrientation": "HORIZONTAL",
        "smoothProgress": True,
        "overlayclip": True,
        "icon": False,
        "icon_side": "RIGHT",
        "icon_color": [1, 1, 1, 1],
        "iconSource": -1,
        "auto": True,
        "desaturate": False,
        "inverse": False,
        "zoom": 0,
        "spark": False,
        "sparkTexture": r"Interface\CastingBar\UI-CastingBar-Spark",
        "sparkColor": [1, 1, 1, 1],
        "sparkBlendMode": "ADD",
        "sparkHidden": "NEVER",
        "sparkRotation": 0,
        "sparkRotationMode": "AUTO",
        "sparkHeight": height + 6,
        "sparkWidth": 8,
        "sparkOffsetX": 0,
        "sparkOffsetY": 0,
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "unit",
                    "event": "Power",
                    "unit": "player",
                    "use_unit": True,
                    "debuffType": "HELPFUL",
                    "powertype": 0,
                    "use_powertype": True,
                    "use_requirePowerType": False,
                    "use_power": False,
                    "use_percentpower": False,
                    "use_absorbMode": False,
                    "use_showCost": False,
                    "power": ["100"],
                    "power_operator": ["<"],
                    "percentpower": ["100"],
                    "percentpower_operator": ["<="],
                    "duration": "1",
                    "unevent": "auto",
                    "names": [],
                    "spellIds": [],
                    "subeventPrefix": "SPELL",
                    "subeventSuffix": "_CAST_START",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
    }


def make_fsr_bar(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    x: int,
    y: int,
    width: int,
    height: int,
    bar_color: tuple[float, float, float, float],
) -> dict[str, Any]:
    """5-Second Rule (FSR) thin overlay bar along top of Mana bar.

    Uses player's own UNIT_SPELLCAST_SUCCEEDED (public in WoW Forever combat) with
    strict `issecretvalue` + `pcall` guards so it never throws Lua errors under Secret API.
    """
    custom_tsu = """function(allstates, event, unit, castGUID, spellID)
    if event == "PLAYER_ENTERING_WORLD" then
        aura_env.lastMana = nil
        allstates[""] = { show = false, changed = true }
        return true
    end

    local function isReadable(v)
        return v ~= nil and not (issecretvalue and issecretvalue(v))
    end

    local spentMana = false

    if event == "UNIT_SPELLCAST_SUCCEEDED" and unit == "player" and isReadable(spellID) then
        local getCost = (C_Spell and C_Spell.GetSpellPowerCost) or GetSpellPowerCost
        if getCost then
            local ok, costs = pcall(getCost, spellID)
            if ok and type(costs) == "table" then
                for _, c in ipairs(costs) do
                    if type(c) == "table" and isReadable(c.type) and c.type == 0 then
                        local amt = (isReadable(c.cost) and c.cost) or (isReadable(c.minCost) and c.minCost) or 0
                        if amt > 0 then
                            spentMana = true
                            break
                        end
                    end
                end
            end
        end
    elseif event == "UNIT_POWER_FREQUENT" and unit == "player" then
        local ok, cur = pcall(UnitPower, "player", 0)
        if ok and isReadable(cur) and type(cur) == "number" then
            if aura_env.lastMana and cur < aura_env.lastMana then
                spentMana = true
            end
            aura_env.lastMana = cur
        end
    end

    if spentMana then
        local now = GetTime()
        allstates[""] = {
            show = true,
            changed = true,
            progressType = "timed",
            duration = 5,
            expirationTime = now + 5,
            autoHide = true,
        }
        return true
    end
    return false
end"""

    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "aurabar",
        "width": width,
        "height": height,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 4,
        "alpha": 1,
        "orientation": "HORIZONTAL",
        "texture": BAR_TEXTURE,
        "textureSource": "LSM",
        "barColor": list(bar_color),
        "barColor2": [1, 1, 0, 1],
        "backgroundColor": [0, 0, 0, 0],
        "enableGradient": False,
        "gradientOrientation": "HORIZONTAL",
        "smoothProgress": True,
        "overlayclip": True,
        "icon": False,
        "icon_side": "RIGHT",
        "icon_color": [1, 1, 1, 1],
        "iconSource": -1,
        "auto": True,
        "desaturate": False,
        "inverse": False,
        "zoom": 0,
        "spark": True,
        "sparkTexture": r"Interface\CastingBar\UI-CastingBar-Spark",
        "sparkColor": [1, 0.95, 0.6, 1],
        "sparkBlendMode": "ADD",
        "sparkHidden": "NEVER",
        "sparkRotation": 0,
        "sparkRotationMode": "AUTO",
        "sparkHeight": height + 10,
        "sparkWidth": 8,
        "sparkOffsetX": 0,
        "sparkOffsetY": 0,
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": [
            {"type": "subbackground"},
            {"type": "subforeground"},
        ],
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "custom",
                    "custom_type": "stateupdate",
                    "check": "event",
                    "events": "UNIT_SPELLCAST_SUCCEEDED:player, UNIT_POWER_FREQUENT:player, PLAYER_ENTERING_WORLD",
                    "custom": custom_tsu,
                    "customVariables": "{}",
                    "unit": "player",
                    "debuffType": "HELPFUL",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
        "desc": "Правило 5 секунд (FSR): показывает время до возобновления регенерации маны от духа.",
    }


def make_totem_tick_bar(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    totem_slot: int,
    element_label: str,
    tick_periods: dict[int, float],
    max_durations: dict[int, int],
    non_tick_ids: tuple[int, ...],
    bar_color: tuple[float, float, float, float],
    x: int,
    y: int,
    width: int = 32,
    height: int = 5,
) -> dict[str, Any]:
    """Drift-free pulse/tick bar directly under each totem icon (100% numeric IDs + Call of the Elements).

    Synchronizes tick phase to server `startTime` from GetTotemInfo(SLOT) and detects totems
    both by UNIT_SPELLCAST_SUCCEEDED and by localized name on PLAYER_TOTEM_UPDATE.
    Fills left-to-right (inverse=True) towards each tick and stops immediately on expiry.
    """
    tick_entries = ", ".join(f"[{sid}] = {per}" for sid, per in sorted(tick_periods.items()))
    dur_entries = ", ".join(
        f"[{sid}] = {max_durations.get(sid, 60)}" for sid in sorted(tick_periods.keys())
    )
    nontick_entries = ", ".join(f"[{sid}] = true" for sid in sorted(non_tick_ids))
    event_tag = f"SHAMAN_FA_TOTEM_TICK_{totem_slot}"

    custom_tsu = f"""function(allstates, event, arg1, arg2, arg3)
    local SLOT = {totem_slot}
    local TICKS = {{ {tick_entries} }}
    local MAX_DUR = {{ {dur_entries} }}
    local NON_TICKS = {{ {nontick_entries} }}
    local RECALL = {{ [36936] = true }}

    local function isReadable(v)
        return v ~= nil and not (issecretvalue and issecretvalue(v))
    end

    local function getSpellName(id)
        if C_Spell and C_Spell.GetSpellName then
            local ok, n = pcall(C_Spell.GetSpellName, id)
            if ok and isReadable(n) and type(n) == "string" and n ~= "" then return n end
        end
        if GetSpellInfo then
            local ok, n = pcall(GetSpellInfo, id)
            if ok and isReadable(n) and type(n) == "string" and n ~= "" then return n end
        end
        return nil
    end

    if not aura_env.namePeriods then
        local np, nd = {{}}, {{}}
        for sid, per in pairs(TICKS) do
            local n = getSpellName(sid)
            if n then
                local low = string.lower(n)
                np[low] = per
                nd[low] = MAX_DUR[sid] or 60
            end
        end
        aura_env.namePeriods = np
        aura_env.nameMaxDur = nd
    end

    local function stopTick()
        aura_env.gen = (aura_env.gen or 0) + 1
        aura_env.period = nil
        aura_env.origin = nil
        aura_env.expiresAt = nil
        aura_env.lastStart = nil
        allstates[""] = {{ show = false, changed = true }}
        return true
    end

    local function readSlot()
        local ok, haveTotem, name, startTime, duration = pcall(GetTotemInfo, SLOT)
        if not ok then return nil end
        return haveTotem, name, startTime, duration
    end

    local function scheduleNext(allstates)
        local now = GetTime()
        local period = aura_env.period
        local origin = aura_env.origin
        if not period or not origin then return stopTick() end
        if aura_env.expiresAt and now >= aura_env.expiresAt then return stopTick() end

        local elapsed = math.max(0, now - origin)
        local nextTick = origin + (math.floor(elapsed / period) + 1) * period
        local delay = nextTick - now
        if delay < 0.04 then
            nextTick = nextTick + period
            delay = nextTick - now
        end
        if aura_env.expiresAt and (nextTick - period) >= aura_env.expiresAt then
            return stopTick()
        end

        aura_env.gen = (aura_env.gen or 0) + 1
        local myGen = aura_env.gen
        C_Timer.After(delay, function()
            if WeakAuras and WeakAuras.ScanEvents then
                WeakAuras.ScanEvents("{event_tag}", myGen)
            end
        end)

        allstates[""] = {{
            show = true,
            changed = true,
            progressType = "timed",
            duration = period,
            expirationTime = nextTick,
            autoHide = true,
        }}
        return true
    end

    local function startFor(period, maxDur, startTime, duration)
        local now = GetTime()
        local origin = (isReadable(startTime) and type(startTime) == "number" and startTime > 0) and startTime or now
        local exp = now + (maxDur or 60)
        if isReadable(startTime) and isReadable(duration) and type(startTime) == "number" and type(duration) == "number" and startTime > 0 and duration > 0 then
            exp = startTime + duration
            aura_env.lastStart = startTime
        end
        aura_env.period = period
        aura_env.origin = origin
        aura_env.expiresAt = exp
        return scheduleNext(allstates)
    end

    if event == "PLAYER_ENTERING_WORLD" then
        return stopTick()
    end

    if event == "UNIT_SPELLCAST_SUCCEEDED" and arg1 == "player" and isReadable(arg3) then
        local sid = arg3
        if RECALL[sid] or NON_TICKS[sid] then
            return stopTick()
        end
        local period = TICKS[sid]
        if period then
            local _, _, st, dur = readSlot()
            return startFor(period, MAX_DUR[sid] or 60, st, dur)
        end
        return false
    end

    if event == "PLAYER_TOTEM_UPDATE" then
        if isReadable(arg1) and type(arg1) == "number" and arg1 ~= SLOT then
            return false
        end
        local haveTotem, tName, st, dur = readSlot()
        local dead = (isReadable(haveTotem) and not haveTotem)
            or (isReadable(st) and st == 0)
            or (isReadable(dur) and dur == 0)
            or (isReadable(st) and isReadable(dur) and type(st) == "number" and type(dur) == "number" and dur > 0 and (st + dur) <= GetTime())
        if dead then
            if aura_env.period then return stopTick() end
            return false
        end
        -- Sync origin & exact duration from server startTime, and also detect totems placed via Call of the Elements
        if isReadable(tName) and type(tName) == "string" and tName ~= "" then
            local low = string.lower(tName)
            local matchedPer = aura_env.namePeriods[low]
            if not matchedPer then
                for baseName, per in pairs(aura_env.namePeriods) do
                    if string.find(low, baseName, 1, true) then
                        matchedPer = per
                        low = baseName
                        break
                    end
                end
            end
            if matchedPer then
                local newStart = isReadable(st) and type(st) == "number" and st > 0 and st or nil
                if (not aura_env.period) or (newStart and aura_env.lastStart ~= newStart) then
                    return startFor(matchedPer, aura_env.nameMaxDur[low] or 60, st, dur)
                elseif newStart and isReadable(dur) and type(dur) == "number" and dur > 0 then
                    aura_env.origin = newStart
                    aura_env.expiresAt = newStart + dur
                end
            elseif aura_env.period and isReadable(st) and type(st) == "number" and st > 0 and aura_env.lastStart and st ~= aura_env.lastStart then
                return stopTick()
            end
        end
        return false
    end

    if event == "{event_tag}" then
        if arg1 ~= aura_env.gen or not aura_env.period then
            return false
        end
        local haveTotem, _, st, dur = readSlot()
        local dead = (isReadable(haveTotem) and not haveTotem)
            or (isReadable(st) and st == 0)
            or (isReadable(dur) and dur == 0)
            or (isReadable(st) and isReadable(dur) and type(st) == "number" and type(dur) == "number" and dur > 0 and (st + dur) <= GetTime())
        if dead then
            return stopTick()
        end
        if isReadable(st) and isReadable(dur) and type(st) == "number" and type(dur) == "number" and st > 0 and dur > 0 then
            aura_env.origin = st
            aura_env.expiresAt = st + dur
        end
        return scheduleNext(allstates)
    end

    return false
end"""

    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "aurabar",
        "width": width,
        "height": height,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "orientation": "HORIZONTAL",
        "texture": BAR_TEXTURE,
        "textureSource": "LSM",
        "barColor": list(bar_color),
        "barColor2": [1, 1, 1, 1],
        "backgroundColor": [0.04, 0.05, 0.08, 0.85],
        "enableGradient": False,
        "gradientOrientation": "HORIZONTAL",
        "smoothProgress": True,
        "overlayclip": True,
        "icon": False,
        "icon_side": "LEFT",
        "icon_color": [1, 1, 1, 1],
        "iconSource": -1,
        "auto": True,
        "desaturate": False,
        "inverse": True,
        "zoom": 0,
        "spark": True,
        "sparkTexture": r"Interface\CastingBar\UI-CastingBar-Spark",
        "sparkColor": [1, 1, 1, 1],
        "sparkBlendMode": "ADD",
        "sparkHidden": "NEVER",
        "sparkRotation": 0,
        "sparkRotationMode": "AUTO",
        "sparkHeight": height + 6,
        "sparkWidth": 5,
        "sparkOffsetX": 0,
        "sparkOffsetY": 0,
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": [
            {"type": "subbackground"},
            {"type": "subforeground"},
            make_sub_border(COLOR_BORDER_DARK, size=1, visible=True, is_bar=True),
        ],
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "custom",
                    "custom_type": "stateupdate",
                    "check": "event",
                    "events": f"UNIT_SPELLCAST_SUCCEEDED:player, PLAYER_TOTEM_UPDATE, PLAYER_ENTERING_WORLD, {event_tag}",
                    "custom": custom_tsu,
                    "customVariables": "{}",
                    "unit": "player",
                    "debuffType": "HELPFUL",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
        "desc": f"Бездрейфовый таймер тика тотема ({element_label})",
    }


def make_swing_timer_bar(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    x: int,
    y: int,
    width: int,
    height: int,
    bar_color: tuple[float, float, float, float],
    oor_color: tuple[float, float, float, float],
    spec_key: str | None = None,
    swing_type: int = 0,
    show_timer: bool = True,
    label_text: str | None = None,
) -> dict[str, Any]:
    """Native ForeverAuras Swing Timer bar (PLAYER_SWING API, combat-safe + timer + melee range color)."""
    sub_regions: list[dict[str, Any]] = [
        {"type": "subbackground"},
        {"type": "subforeground"},
    ]
    if label_text:
        sub_regions.append(
            make_sub_text(
                label_text,
                max(9, int(height * 0.72)),
                "INNER_LEFT",
                x_off=6,
                y_off=0,
                color=(1.0, 0.95, 0.85, 0.95),
                self_point="LEFT",
            )
        )
    if show_timer:
        sub_regions.append(
            make_sub_text(
                "%p",
                max(10, int(height * 0.78)),
                "INNER_RIGHT",
                x_off=-6,
                y_off=0,
                self_point="RIGHT",
                extra={
                    "text_text_format_p_time_dynamic_threshold": 10,
                    "text_text_format_p_time_precision": 1,
                },
            )
        )
    sub_regions.append(make_sub_border(COLOR_BORDER_DARK, size=1, visible=True, is_bar=True))

    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "aurabar",
        "width": width,
        "height": height,
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "CENTER",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "orientation": "HORIZONTAL",
        "texture": BAR_TEXTURE,
        "textureSource": "LSM",
        "barColor": list(bar_color),
        "barColor2": [1, 1, 0, 1],
        "backgroundColor": list(COLOR_BG_DARK),
        "enableGradient": False,
        "gradientOrientation": "HORIZONTAL",
        "smoothProgress": True,
        "overlayclip": True,
        "icon": False,
        "icon_side": "LEFT",
        "icon_color": [1, 1, 1, 1],
        "iconSource": -1,
        "auto": True,
        "desaturate": False,
        "inverse": True,
        "zoom": 0,
        "spark": True,
        "sparkTexture": r"Interface\CastingBar\UI-CastingBar-Spark",
        "sparkColor": [1, 0.95, 0.7, 1],
        "sparkBlendMode": "ADD",
        "sparkHidden": "NEVER",
        "sparkRotation": 0,
        "sparkRotationMode": "AUTO",
        "sparkHeight": height + 6,
        "sparkWidth": 8,
        "sparkOffsetX": 0,
        "sparkOffsetY": 0,
        "adjustedMin": "",
        "adjustedMax": "",
        "useAdjustededMin": False,
        "useAdjustededMax": False,
        "progressSource": [-1, ""],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": sub_regions,
        "conditions": [
            {
                "check": {"trigger": 1, "variable": "inRange", "value": 0},
                "changes": [{"property": "barColor", "value": list(oor_color)}],
            }
        ],
        "load": make_load(spec_key=spec_key),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "unit",
                    "event": "Swing Timer",
                    "swingType": int(swing_type),
                    "use_swingType": True,
                    "unit": "player",
                    "debuffType": "HELPFUL",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
    }


def make_maelstrom_pip(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    stack_threshold: int,
    rank_spell_ids: tuple[int, ...],
    x: int,
    y: int,
    width: int,
    height: int,
    pip_color: tuple[float, float, float, float],
    spec_key: str,
) -> dict[str, Any]:
    """One charge pip (1..5) for Maelstrom Weapon using Modern secretAura.

    Pips 1..4 use `>= 1..4`; pip 5 uses `= 5` (matching the proven 5-stack exact formatter
    in ForeverAuras SecretAuraSingle.lua) without pixel glow on the 10px bar, ensuring all
    5 segments reliably illuminate at 5 stacks.
    """
    is_fifth = stack_threshold == 5
    return make_secret_aura_icon(
        aura_id=aura_id,
        uid_seed=uid_seed,
        parent_id=parent_id,
        rank_spell_ids=rank_spell_ids,
        x=x,
        y=y,
        width=width,
        height=height,
        unit="player",
        debuff_type="HELPFUL",
        show_on="showOnActive",
        own_only=True,
        spec_key=spec_key,
        stacks=stack_threshold,
        stacks_op="=" if is_fifth else ">=",
        show_timer=False,
        show_stacks=False,
        glow=False,
        border_color=COLOR_BORDER_DARK,
        display_icon=r"Interface\AddOns\ForeverAuras\Media\Textures\Square_FullWhite.tga",
        icon_source=0,
        color=pip_color,
        sound_path=None,
        show_swipe=False,
    )


def make_totem_radar_widget(
    aura_id: str,
    uid_seed: str,
    parent_id: str,
    radar_spells: dict[int, tuple[int, int, int]],
    x: int,
    y: int,
) -> dict[str, Any]:
    """Totem Range Radar on the right side of the HUD.

    Auto-captures ANY totem placed via single cast OR Call of the Elements via PLAYER_TOTEM_UPDATE.
    Uses a dual coordinate fallback: UnitPosition("player") -> C_Map.GetPlayerMapPosition + GetMapWorldSize.
    - Open world: green (in range) / yellow (edge) / red ("ОТОШЁЛ <dist>м!")
    - Instances (where Blizzard blocks coordinates): compact status line of active totem elements.
    """
    spell_rows = ", ".join(
        f"[{sid}] = {{{slot}, {rng}, {dur}}}"
        for sid, (slot, rng, dur) in sorted(radar_spells.items())
    )
    event_tag = "SHAMAN_FA_TOTEM_RADAR_POLL"

    custom_tsu = f"""function(allstates, event, arg1, arg2, arg3)
    local SPELLS = {{ {spell_rows} }}
    local NAMES = {{ [1] = "Огонь", [2] = "Земля", [3] = "Вода", [4] = "Воздух" }}
    local RECALL = {{ [36936] = true }}
    local PROJECTION = {{ [437009] = true }}

    local function isReadable(v)
        return v ~= nil and not (issecretvalue and issecretvalue(v))
    end

    local function getPos()
        if UnitPosition then
            local ok, py, px = pcall(UnitPosition, "player")
            if ok and isReadable(py) and isReadable(px) and type(py) == "number" and type(px) == "number" then
                return px, py, "world"
            end
        end
        if C_Map and C_Map.GetBestMapForUnit and C_Map.GetPlayerMapPosition then
            local okM, mapID = pcall(C_Map.GetBestMapForUnit, "player")
            if okM and isReadable(mapID) and type(mapID) == "number" then
                local okP, pos = pcall(C_Map.GetPlayerMapPosition, mapID, "player")
                if okP and isReadable(pos) and type(pos) == "table" and pos.GetXY then
                    local nx, ny = pos:GetXY()
                    if isReadable(nx) and isReadable(ny) and type(nx) == "number" and type(ny) == "number" and (nx ~= 0 or ny ~= 0) then
                        local w, h = 1000, 1000
                        if C_Map.GetMapWorldSize then
                            local okS, mw, mh = pcall(C_Map.GetMapWorldSize, mapID)
                            if okS and isReadable(mw) and isReadable(mh) and type(mw) == "number" and mw > 0 and mh > 0 then
                                w, h = mw, mh
                            end
                        end
                        return nx * w, ny * h, "map:" .. tostring(mapID)
                    end
                end
            end
        end
        return nil, nil, nil
    end

    local function stopTicker()
        if aura_env.ticker then
            aura_env.ticker:Cancel()
            aura_env.ticker = nil
        end
    end

    local function ensureTicker()
        if not aura_env.ticker then
            aura_env.ticker = C_Timer.NewTicker(0.25, function()
                if WeakAuras and WeakAuras.ScanEvents then
                    WeakAuras.ScanEvents("{event_tag}")
                end
            end)
        end
    end

    aura_env.totems = aura_env.totems or {{}}

    if event == "PLAYER_ENTERING_WORLD" then
        wipe(aura_env.totems)
        stopTicker()
        allstates[""] = {{ show = false, changed = true }}
        return true
    end

    local px, py, posSpace = getPos()
    local now = GetTime()

    if event == "UNIT_SPELLCAST_SUCCEEDED" and arg1 == "player" and isReadable(arg3) then
        local sid = arg3
        if RECALL[sid] then
            wipe(aura_env.totems)
            stopTicker()
            allstates[""] = {{ show = false, changed = true }}
            return true
        end
        if PROJECTION[sid] then
            for _, entry in pairs(aura_env.totems) do
                entry.x, entry.y, entry.space = px, py, posSpace
            end
        else
            local info = SPELLS[sid]
            if info then
                local slot, rng, maxDur = info[1], info[2], info[3]
                aura_env.totems[slot] = {{
                    x = px,
                    y = py,
                    space = posSpace,
                    range = rng,
                    expiresAt = now + maxDur,
                    startTime = nil,
                }}
            end
        end
    end

    -- Synchronize all 4 slots directly with GetTotemInfo (captures Call of the Elements & any spell rank!)
    for slot = 1, 4 do
        local ok, haveTotem, _, st, dur = pcall(GetTotemInfo, slot)
        local entry = aura_env.totems[slot]
        local dead = false
        local aliveConfirmed = false

        if ok then
            if (isReadable(haveTotem) and not haveTotem)
                or (isReadable(st) and st == 0)
                or (isReadable(dur) and dur == 0)
                or (isReadable(st) and isReadable(dur) and type(st) == "number" and type(dur) == "number" and dur > 0 and (st + dur) <= now)
            then
                dead = true
            elseif isReadable(haveTotem) and haveTotem then
                aliveConfirmed = true
            end
        end

        if dead or (entry and entry.expiresAt and now >= entry.expiresAt) then
            aura_env.totems[slot] = nil
        elseif aliveConfirmed then
            local validSt = isReadable(st) and type(st) == "number" and st > 0 and st or nil
            local validDur = isReadable(dur) and type(dur) == "number" and dur > 0 and dur or nil
            if not entry or (validSt and entry.startTime and math.abs(entry.startTime - validSt) > 0.5) then
                aura_env.totems[slot] = {{
                    x = px,
                    y = py,
                    space = posSpace,
                    range = 30,
                    expiresAt = (validSt and validDur) and (validSt + validDur) or (now + 300),
                    startTime = validSt,
                }}
            else
                if validSt then entry.startTime = validSt end
                if validSt and validDur then entry.expiresAt = validSt + validDur end
                if not entry.x and px and py then
                    entry.x, entry.y, entry.space = px, py, posSpace
                end
            end
        end
    end

    local lines = {{}}
    local instNames = {{}}
    local anyActive = false

    for slot = 1, 4 do
        local entry = aura_env.totems[slot]
        if entry then
            anyActive = true
            local tag = NAMES[slot]
            if px and py and entry.x and entry.y and entry.space == posSpace then
                local dx = px - entry.x
                local dy = py - entry.y
                local dist = math.floor(math.sqrt(dx * dx + dy * dy) + 0.5)
                local rng = entry.range or 30
                if dist > rng then
                    lines[#lines + 1] = string.format("|cffef4444● %s: ОТОШЁЛ %dм!|r", tag, dist)
                elseif dist >= (rng - 5) then
                    lines[#lines + 1] = string.format("|cfffacc15● %s: %d/%dм|r", tag, dist, rng)
                else
                    lines[#lines + 1] = string.format("|cff22c55e● %s: %dм|r", tag, dist)
                end
            else
                instNames[#instNames + 1] = tag
            end
        end
    end

    if not anyActive then
        stopTicker()
        allstates[""] = {{ show = false, changed = true }}
        return true
    end

    ensureTicker()

    if #lines == 0 and #instNames > 0 then
        lines[1] = "|cff94a3b8● Тотемы: " .. table.concat(instNames, ", ") .. "|r"
    end

    allstates[""] = {{
        show = true,
        changed = true,
        name = table.concat(lines, "\\n"),
    }}
    return true
end"""

    return {
        "id": aura_id,
        "uid": stable_uid(uid_seed),
        "parent": parent_id,
        "regionType": "text",
        "xOffset": x,
        "yOffset": y,
        "anchorPoint": "CENTER",
        "selfPoint": "LEFT",
        "anchorFrameType": "SCREEN",
        "frameStrata": 3,
        "alpha": 1,
        "displayText": "%n",
        "customTextUpdate": "event",
        "font": FONT_NAME,
        "fontSize": 12,
        "outline": FONT_OUTLINE,
        "color": [1, 1, 1, 1],
        "justify": "LEFT",
        "automaticWidth": "Auto",
        "fixedWidth": 150,
        "wordWrap": "WordWrap",
        "shadowXOffset": 1,
        "shadowYOffset": -1,
        "shadowColor": [0, 0, 0, 1],
        "internalVersion": FOREVER_INTERNAL_VERSION,
        "tocversion": FOREVER_TOC_VERSION,
        "information": {"showNilIsFalse": True},
        "animation": base_animation(),
        "actions": base_actions(),
        "authorOptions": [],
        "config": {},
        "subRegions": [],
        "conditions": [],
        "load": make_load(spec_key=None),
        "triggers": {
            1: {
                "untrigger": {},
                "trigger": {
                    "type": "custom",
                    "custom_type": "stateupdate",
                    "check": "event",
                    "events": f"UNIT_SPELLCAST_SUCCEEDED:player, PLAYER_TOTEM_UPDATE, PLAYER_ENTERING_WORLD, {event_tag}",
                    "custom": custom_tsu,
                    "customVariables": '{\n  name = "string",\n}',
                    "unit": "player",
                    "debuffType": "HELPFUL",
                },
            },
            "disjunctive": "any",
            "activeTriggerMode": 1,
        },
        "desc": "Радар дистанции тотемов (зелёный — в радиусе, жёлтый — край, красный — ОТОШЁЛ!)",
    }


def wrap_transmit(root_group: dict[str, Any], children: list[dict[str, Any]]) -> dict[str, Any]:
    """Wrap root group and flat child list into ForeverAuras transmit envelope."""
    return {
        "m": "d",
        "d": root_group,
        "c": children,
        "v": TRANSMIT_FORMAT_VERSION,
        "s": FOREVER_ADDON_VERSION,
    }
