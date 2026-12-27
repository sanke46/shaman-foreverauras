"""Common Shaman module (active in all 3 specs):
- Mana bar + 5-Second Rule (FSR)
- Main-Hand Swing Timer (auto-attack tick with timer, visible whenever swinging)
- Centered dynamicgroup Utility CDs (auto-hides unlearned spells with no empty gap)
- 4 Active Totems + 4 Totem Pulse/Tick bars directly underneath
- Unified Smart Shield slot (shows active Water/Lightning/Earth Shield with stacks & timer, or red "Щит!" alert when missing)
- Missing / expiring (<5m) Weapon Imbue alert
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..builders import (
    make_ability_cd,
    make_dynamic_row_group,
    make_fsr_bar,
    make_group,
    make_mana_bar,
    make_secret_aura_icon,
    make_sub_text,
    make_swing_timer_bar,
    make_totem_slot,
    make_totem_tick_bar,
    make_weapon_enchant_alert,
)
from ..layout import (
    BAR_WIDTH,
    COLOR_BORDER_ALERT,
    COLOR_BORDER_PROC,
    COLOR_FSR,
    COLOR_GLOW_ALERT,
    COLOR_MANA,
    COLOR_SWING,
    COLOR_SWING_OOR,
    FSR_BAR_HEIGHT,
    MANA_BAR_HEIGHT,
    SIDE_ICON_SIZE,
    SWING_BAR_HEIGHT,
    TOTEM_ICON_GAP,
    TOTEM_ICON_SIZE,
    TOTEM_TICK_HEIGHT,
    UTILITY_ICON_GAP,
    UTILITY_ICON_SIZE,
    X_RIGHT_COL,
    Y_CORE_ROW,
    Y_FSR_BAR,
    Y_MANA_BAR,
    Y_SWING_BAR,
    Y_TOTEM_TICKS_ROW,
    Y_TOTEMS_ROW,
    Y_UTILITY_ROW,
    centered_row_xs,
)
from ..spells import (
    ALL_SHIELD_IDS,
    SPELLS,
    TOTEM_NON_TICK_BY_SLOT,
    TOTEM_SLOTS,
    TOTEM_TICK_PERIODS_BY_SLOT,
)

if TYPE_CHECKING:
    from . import ModuleOutput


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

ACTIVE_SHIELD_SPECS = (
    ("water_shield", (0.22, 0.74, 0.98, 1.0)),
    ("lightning_shield", (0.38, 0.65, 0.98, 1.0)),
    ("earth_shield", (0.96, 0.62, 0.04, 1.0)),
)


def build_common_module(parent_id: str) -> ModuleOutput:
    from . import ModuleOutput, PreviewItem

    group_id = "Шаман — Общее (Мана, Тотемы, Напоминания)"
    children: list[dict[str, Any]] = []
    preview: list[PreviewItem] = []

    # 1. Main-Hand Swing Timer (auto-attack tick, 14px tall with timer, visible whenever swinging)
    children.append(
        make_swing_timer_bar(
            aura_id="Общее: Тик автоатак (Правая рука)",
            uid_seed="shaman_enh_swing_mh",  # Keeps existing UID for clean in-place update
            parent_id=group_id,
            x=0,
            y=Y_SWING_BAR,
            width=BAR_WIDTH,
            height=SWING_BAR_HEIGHT,
            bar_color=COLOR_SWING,
            oor_color=COLOR_SWING_OOR,
            spec_key=None,
            swing_type=0,
            show_timer=True,
            label_text="Автоатака",
        )
    )
    preview.append(
        PreviewItem(
            key="common_swing_mh",
            label="Тик автоатак (Правая рука / MH)",
            short="Автоатака  2.4с",
            spec="common",
            kind="swing",
            x=0,
            y=Y_SWING_BAR,
            width=BAR_WIDTH,
            height=SWING_BAR_HEIGHT,
            color="#f59e0b",
            note="Полоса автоатаки с таймером и искрой (краснеет вне мили-радиуса)",
        )
    )

    # 2. Mana bar + 5-Second Rule overlay
    children.append(
        make_mana_bar(
            aura_id="Общее: Полоса маны",
            uid_seed="shaman_common_mana_bar",
            parent_id=group_id,
            x=0,
            y=Y_MANA_BAR,
            width=BAR_WIDTH,
            height=MANA_BAR_HEIGHT,
            bar_color=COLOR_MANA,
        )
    )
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

    children.append(
        make_fsr_bar(
            aura_id="Общее: Правило 5 секунд (FSR)",
            uid_seed="shaman_common_fsr_bar",
            parent_id=group_id,
            x=0,
            y=Y_FSR_BAR,
            width=BAR_WIDTH,
            height=FSR_BAR_HEIGHT,
            bar_color=COLOR_FSR,
        )
    )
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

    # 3. Utility CDs in a centered horizontal dynamicgroup (unlearned spells collapse with no gaps)
    util_group_id = "Общее: Утилити-ряд (Авто-центр)"
    util_auras: list[dict[str, Any]] = []
    util_xs = centered_row_xs(len(UTILITY_KEYS), UTILITY_ICON_SIZE, UTILITY_ICON_GAP)
    for key, x in zip(UTILITY_KEYS, util_xs):
        sp = SPELLS[key]
        util_auras.append(
            make_ability_cd(
                aura_id=f"Утилити: {sp.ru_name}",
                uid_seed=f"shaman_common_util_{key}",
                parent_id=util_group_id,
                spell_id=sp.spell_id,
                x=0,
                y=0,
                size=UTILITY_ICON_SIZE,
                spec_key=None,
                ready_glow=False,
                low_mana_tint=True,
                fallback_icon=sp.fallback_icon,
                require_known=True,
            )
        )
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
                note=f"КД ({sp.en_name}, ID {sp.spell_id}; скрывается если не выучено)",
            )
        )
    util_group = make_dynamic_row_group(
        aura_id=util_group_id,
        uid_seed="shaman_common_util_dyn_row",
        children_ids=[a["id"] for a in util_auras],
        parent_id=group_id,
        x=0,
        y=Y_UTILITY_ROW,
        space=UTILITY_ICON_GAP,
        group_icon=136039,
        spec_key=None,
    )
    children.append(util_group)
    children.extend(util_auras)

    # 4. 4 Active Totem timers + 4 Totem Tick/Pulse bars directly underneath
    totem_xs = centered_row_xs(len(TOTEM_SLOTS), TOTEM_ICON_SIZE, TOTEM_ICON_GAP)
    for (slot_idx, elem_ru, rgba, hex_color, icon_id), x in zip(TOTEM_SLOTS, totem_xs):
        children.append(
            make_totem_slot(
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
        )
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

        # Totem pulse/tick bar underneath each slot
        children.append(
            make_totem_tick_bar(
                aura_id=f"Тик тотема: {elem_ru}",
                uid_seed=f"shaman_common_totem_tick_{slot_idx}",
                parent_id=group_id,
                totem_slot=slot_idx,
                element_label=elem_ru,
                tick_periods=TOTEM_TICK_PERIODS_BY_SLOT[slot_idx],
                non_tick_ids=TOTEM_NON_TICK_BY_SLOT[slot_idx],
                bar_color=rgba,
                x=x,
                y=Y_TOTEM_TICKS_ROW,
                width=TOTEM_ICON_SIZE,
                height=TOTEM_TICK_HEIGHT,
            )
        )
        preview.append(
            PreviewItem(
                key=f"totem_tick_{slot_idx}",
                label=f"Тик тотема: {elem_ru}",
                short="тик",
                spec="common",
                kind="tick",
                x=x,
                y=Y_TOTEM_TICKS_ROW,
                width=TOTEM_ICON_SIZE,
                height=TOTEM_TICK_HEIGHT,
                color=hex_color,
                note=f"Полоска тика тотема ({elem_ru}: Магма 2с / Трепет 3с / Поток 2с / Прилив 3с / Очищение 5с / ВФ 5с)",
            )
        )

    # 5. Unified Smart Shield slot (X_RIGHT_COL, Y_CORE_ROW):
    #    - Red glowing "Щит!" when NO shield is active
    #    - Active Water / Lightning / Earth Shield icon with stacks & timer on the EXACT same spot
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

    for shield_key, border_rgba in ACTIVE_SHIELD_SPECS:
        sp = SPELLS[shield_key]
        children.append(
            make_secret_aura_icon(
                aura_id=f"Активный щит: {sp.ru_name}",
                uid_seed=f"shaman_common_active_{shield_key}",
                parent_id=group_id,
                rank_spell_ids=sp.rank_ids,
                x=X_RIGHT_COL,
                y=Y_CORE_ROW,
                width=SIDE_ICON_SIZE,
                height=SIDE_ICON_SIZE,
                unit="player",
                debuff_type="HELPFUL",
                show_on="showOnActive",
                own_only=False,
                spec_key=None,
                show_timer=True,
                show_stacks=True,
                glow=False,
                border_color=border_rgba if border_rgba else COLOR_BORDER_PROC,
                display_icon=sp.fallback_icon,
                icon_source=-1,
            )
        )

    preview.append(
        PreviewItem(
            key="smart_shield_slot",
            label="Умный слот Щита (Водный / Молний / Земляной / Нет Щита!)",
            short="Щит (3)",
            spec="common",
            kind="alert",
            x=X_RIGHT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color="#38bdf8",
            spell_id=SPELLS["water_shield"].spell_id,
            note="Показывает активный Водный / Молний / Земляной щит (заряды + таймер), или красное 'Щит!' если щита нет",
        )
    )

    # 6. Right-side Weapon Imbue reminder (above Shield slot)
    weapon_y = Y_CORE_ROW + SIDE_ICON_SIZE + 8  # +13
    children.append(
        make_weapon_enchant_alert(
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
    )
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

    direct_children_ids = [c["id"] for c in children if c.get("parent") == group_id]
    group = make_group(
        aura_id=group_id,
        uid_seed="shaman_common_group",
        children_ids=direct_children_ids,
        parent_id=parent_id,
        x=0,
        y=0,
        scale=1.0,
        group_icon=136098,
        spec_key=None,
    )
    return ModuleOutput(group=group, children=children, preview=preview)
