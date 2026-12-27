"""Common Shaman module (active in all 3 specs): Mana + FSR, 4 Totems, Alerts, Utility CDs."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..builders import (
    make_ability_cd,
    make_fsr_bar,
    make_group,
    make_mana_bar,
    make_secret_aura_icon,
    make_sub_text,
    make_totem_slot,
    make_weapon_enchant_alert,
)
from ..layout import (
    BAR_WIDTH,
    COLOR_BORDER_ALERT,
    COLOR_FSR,
    COLOR_GLOW_ALERT,
    COLOR_MANA,
    FSR_BAR_HEIGHT,
    MANA_BAR_HEIGHT,
    SIDE_ICON_SIZE,
    TOTEM_ICON_GAP,
    TOTEM_ICON_SIZE,
    UTILITY_ICON_GAP,
    UTILITY_ICON_SIZE,
    X_RIGHT_COL,
    Y_CORE_ROW,
    Y_FSR_BAR,
    Y_MANA_BAR,
    Y_TOTEMS_ROW,
    Y_UTILITY_ROW,
    centered_row_xs,
)
from ..spells import ALL_SHIELD_IDS, SPELLS, TOTEM_SLOTS

if TYPE_CHECKING:
    from . import ModuleOutput, PreviewItem


UTILITY_KEYS = (
    "grounding_totem",
    "tremor_totem",
    "earthbind_totem",
    "purge",
    "ghost_wolf",
    "totemic_projection",
    "totemic_recall",
    "reincarnation",
)


def build_common_module(parent_id: str) -> ModuleOutput:
    from . import ModuleOutput, PreviewItem

    group_id = "Шаман — Общее (Мана, Тотемы, Напоминания)"
    children: list[dict[str, Any]] = []
    preview: list[PreviewItem] = []

    # 1. Mana bar + 5-Second Rule overlay
    mana = make_mana_bar(
        aura_id="Общее: Полоса маны",
        uid_seed="shaman_common_mana_bar",
        parent_id=group_id,
        x=0,
        y=Y_MANA_BAR,
        width=BAR_WIDTH,
        height=MANA_BAR_HEIGHT,
        bar_color=COLOR_MANA,
    )
    children.append(mana)
    preview.append(
        PreviewItem(
            key="mana_bar",
            label="Полоса маны",
            short="Мана 78%",
            spec="common",
            kind="bar",
            x=0,
            y=Y_MANA_BAR,
            width=BAR_WIDTH,
            height=MANA_BAR_HEIGHT,
            color="#0ea5e9",
            note="Текущая мана + % (работает в бою)",
        )
    )

    fsr = make_fsr_bar(
        aura_id="Общее: Правило 5 секунд (FSR)",
        uid_seed="shaman_common_fsr_bar",
        parent_id=group_id,
        x=0,
        y=Y_FSR_BAR,
        width=BAR_WIDTH,
        height=FSR_BAR_HEIGHT,
        bar_color=COLOR_FSR,
    )
    children.append(fsr)
    preview.append(
        PreviewItem(
            key="fsr_bar",
            label="5-секундное правило (FSR)",
            short="FSR 5с",
            spec="common",
            kind="fsr",
            x=0,
            y=Y_FSR_BAR,
            width=BAR_WIDTH,
            height=FSR_BAR_HEIGHT,
            color="#facc15",
            note="Таймер 5с до тика регенерации маны от духа",
            overlay_allowed=True,
        )
    )

    # 2. Utility CDs row (8 compact 32x32 icons aligned to 284px bar width)
    util_xs = centered_row_xs(len(UTILITY_KEYS), UTILITY_ICON_SIZE, UTILITY_ICON_GAP)
    for key, x in zip(UTILITY_KEYS, util_xs):
        sp = SPELLS[key]
        aura = make_ability_cd(
            aura_id=f"Утилити: {sp.ru_name}",
            uid_seed=f"shaman_common_util_{key}",
            parent_id=group_id,
            spell_id=sp.spell_id,
            x=x,
            y=Y_UTILITY_ROW,
            size=UTILITY_ICON_SIZE,
            spec_key=None,
            ready_glow=False,
            low_mana_tint=True,
            fallback_icon=sp.fallback_icon,
        )
        children.append(aura)
        preview.append(
            PreviewItem(
                key=f"util_{key}",
                label=sp.ru_name,
                short=sp.short,
                spec="common",
                kind="cd",
                x=x,
                y=Y_UTILITY_ROW,
                width=UTILITY_ICON_SIZE,
                height=UTILITY_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"КД ({sp.en_name}, ID {sp.spell_id})",
            )
        )

    # 3. 4 Active Totem timers (Fire / Earth / Water / Air)
    totem_xs = centered_row_xs(len(TOTEM_SLOTS), TOTEM_ICON_SIZE, TOTEM_ICON_GAP)
    for (slot_idx, elem_ru, rgba, hex_color, icon_id), x in zip(TOTEM_SLOTS, totem_xs):
        aura = make_totem_slot(
            aura_id=f"Тотем: {elem_ru}",
            uid_seed=f"shaman_common_totem_{slot_idx}",
            parent_id=group_id,
            totem_slot=slot_idx,
            element_label=elem_ru,
            border_color=rgba,
            fallback_icon=icon_id,
            x=x,
            y=Y_TOTEMS_ROW,
            size=TOTEM_ICON_SIZE,
        )
        children.append(aura)
        preview.append(
            PreviewItem(
                key=f"totem_{slot_idx}",
                label=f"Тотем: {elem_ru}",
                short=elem_ru[:3],
                spec="common",
                kind="totem",
                x=x,
                y=Y_TOTEMS_ROW,
                width=TOTEM_ICON_SIZE,
                height=TOTEM_ICON_SIZE,
                color=hex_color,
                note=f"Слот тотема #{slot_idx} ({elem_ru})",
            )
        )

    # 4. Right-side reminders: Missing Shield & Missing/Expiring Weapon Imbue
    shield_alert = make_secret_aura_icon(
        aura_id="Напоминание: Нет Щита",
        uid_seed="shaman_common_missing_shield",
        parent_id=group_id,
        rank_spell_ids=ALL_SHIELD_IDS,
        x=X_RIGHT_COL,
        y=Y_CORE_ROW,
        width=SIDE_ICON_SIZE,
        height=SIDE_ICON_SIZE,
        unit="player",
        debuff_type="HELPFUL",
        show_on="showOnMissing",
        own_only=False,
        spec_key=None,
        show_timer=False,
        show_stacks=False,
        glow=True,
        glow_type="buttonOverlay",
        glow_color=COLOR_GLOW_ALERT,
        border_color=COLOR_BORDER_ALERT,
        display_icon=SPELLS["lightning_shield"].fallback_icon,
        icon_source=0,
        show_swipe=False,
    )
    shield_alert["subRegions"].append(
        make_sub_text("Щит!", 10, "BOTTOM", 0, -2, (1.0, 0.9, 0.7, 1.0))
    )
    children.append(shield_alert)
    preview.append(
        PreviewItem(
            key="missing_shield",
            label="Нет Щита (Молний / Водный / Земляной)",
            short="Щит!",
            spec="common",
            kind="alert",
            x=X_RIGHT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color="#ef4444",
            spell_id=SPELLS["lightning_shield"].spell_id,
            note="Горит, если на вас нет ни одного щита",
        )
    )

    weapon_y = Y_CORE_ROW + SIDE_ICON_SIZE + 8  # +13 (cleanly above shield alert)
    weapon_alert = make_weapon_enchant_alert(
        aura_id="Напоминание: Нет Чарки оружия",
        uid_seed="shaman_common_missing_weapon_imbue",
        parent_id=group_id,
        x=X_RIGHT_COL,
        y=weapon_y,
        size=SIDE_ICON_SIZE,
        warn_seconds=300,
        display_icon=int(SPELLS["weapon_imbue"].fallback_icon or 136018),
        border_color=COLOR_BORDER_ALERT,
    )
    children.append(weapon_alert)
    preview.append(
        PreviewItem(
            key="missing_weapon",
            label="Нет Чарки оружия (< 5 мин)",
            short="Чарка!",
            spec="common",
            kind="alert",
            x=X_RIGHT_COL,
            y=weapon_y,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color="#f97316",
            spell_id=SPELLS["weapon_imbue"].spell_id,
            note="Напоминает о баффе оружия (MH) при отсутствии или < 5 мин",
        )
    )

    group = make_group(
        aura_id=group_id,
        uid_seed="shaman_common_group",
        children_ids=[c["id"] for c in children],
        parent_id=parent_id,
        x=0,
        y=0,
        scale=1.0,
        group_icon=136098,
        spec_key=None,
    )
    return ModuleOutput(group=group, children=children, preview=preview)
