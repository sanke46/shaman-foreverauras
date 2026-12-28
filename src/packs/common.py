"""Common Shaman module (active in all 3 specs):
- Main-Hand Swing Timer (auto-attack tick with timer, visible whenever swinging)
- Mana bar + 5-Second Rule (FSR)
- Centered dynamicgroup Utility CDs (Grounding, Earthbind, Stoneclaw, Purge, Totemic Projection,
  Stoneform [if Dwarf], Mana Tide Totem [if talented], Reincarnation — auto-hides unknown spells!)
- 4 Clean Totem Presence Icons (no duration numbers/swipe) + 4 drift-free Totem Tick bars underneath
- Missing / expiring (<5m) Weapon Imbue alert on the right
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..builders import (
    make_ability_cd,
    make_dynamic_row_group,
    make_fsr_bar,
    make_group,
    make_mana_bar,
    make_stoneform_cd_icon,
    make_stoneform_dispel_alert,
    make_swing_timer_bar,
    make_totem_slot,
    make_totem_tick_bar,
    make_weapon_enchant_alert,
)
from ..layout import (
    BAR_WIDTH,
    COLOR_BORDER_ALERT,
    COLOR_FSR,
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
    SPELLS,
    TOTEM_MAX_DURATION_BY_SPELL,
    TOTEM_NON_TICK_BY_SLOT,
    TOTEM_SLOTS,
    TOTEM_TICK_PERIODS_BY_SLOT,
)

if TYPE_CHECKING:
    from . import ModuleOutput


# Combat utilities in centered dynamicgroup (all use_spellknown=True so Stoneform / Mana Tide / etc.
# appear ONLY when known/talented and leave zero gaps when absent).
# Tremor Totem (no CD), Ghost Wolf and Totemic Recall are excluded.
UTILITY_SPECS: tuple[tuple[str, bool], ...] = (
    ("grounding_totem", False),
    ("earthbind_totem", False),
    ("stoneclaw_totem", False),
    ("purge", False),
    ("totemic_projection", False),
    ("stoneform", False),         # Smart glow: glows ONLY when <=40% HP in combat (debuff alert is on the right)
    ("mana_tide_totem", True),    # Shows only when talented in Restoration tree!
    ("reincarnation", False),
)


def build_common_module(parent_id: str) -> ModuleOutput:
    from . import ModuleOutput, PreviewItem

    group_id = "Шаман — Общее (Мана, Тотемы, Утилити)"
    children: list[dict[str, Any]] = []
    preview: list[PreviewItem] = []

    # 1. Main-Hand Swing Timer (auto-attack tick, 14px tall with timer, visible whenever swinging)
    children.append(
        make_swing_timer_bar(
            aura_id="Общее: Тик автоатак (Правая рука)",
            uid_seed="shaman_enh_swing_mh",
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

    # 3. Utility CDs in a centered horizontal dynamicgroup (auto-hides unlearned/untalented spells)
    util_group_id = "Общее: Утилити-ряд (Авто-центр)"
    util_auras: list[dict[str, Any]] = []
    util_xs = centered_row_xs(len(UTILITY_SPECS), UTILITY_ICON_SIZE, UTILITY_ICON_GAP)
    for (key, ready_glow), x in zip(UTILITY_SPECS, util_xs):
        sp = SPELLS[key]
        if key == "stoneform":
            util_auras.append(
                make_stoneform_cd_icon(
                    aura_id=f"Утилити: {sp.ru_name}",
                    uid_seed=f"shaman_common_util_{key}",
                    parent_id=util_group_id,
                    spell_id=sp.spell_id,
                    size=UTILITY_ICON_SIZE,
                    hp_threshold=40,
                    fallback_icon=sp.fallback_icon,
                )
            )
            note = f"КД ({sp.en_name}, ID {sp.spell_id}); светится только в бою при HP ≤ 40%"
        else:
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
                    ready_glow=ready_glow,
                    low_mana_tint=True,
                    fallback_icon=sp.fallback_icon,
                    require_known=True,
                )
            )
            note = f"КД ({sp.en_name}, ID {sp.spell_id}; появляется только если выучено/взято в ветке)"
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
                note=note,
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

    # 4. 4 Clean Active Totem presence icons (NO duration digits/swipe) + 4 drift-free Totem Tick bars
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
                label=f"Тотем: {elem_ru} (стоит)",
                short=elem_ru[:3],
                spec="common",
                kind="totem",
                x=x,
                y=Y_TOTEMS_ROW,
                width=TOTEM_ICON_SIZE,
                height=TOTEM_ICON_SIZE,
                color=hex_color,
                note=f"Слот тотема #{slot_idx} ({elem_ru}) — чистая иконка без таймера",
            )
        )

        children.append(
            make_totem_tick_bar(
                aura_id=f"Тик тотема: {elem_ru}",
                uid_seed=f"shaman_common_totem_tick_{slot_idx}",
                parent_id=group_id,
                totem_slot=slot_idx,
                element_label=elem_ru,
                tick_periods=TOTEM_TICK_PERIODS_BY_SLOT[slot_idx],
                max_durations=TOTEM_MAX_DURATION_BY_SPELL,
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
                note=f"Бездрейфовый тик ({elem_ru}); заполняется к тику и исчезает с тотемом",
            )
        )

    # 5. Right-side reminders: Weapon Imbue (Y_CORE_ROW) + Smart Stoneform Dispel Signal (+13)
    children.append(
        make_weapon_enchant_alert(
            aura_id="Напоминание: Нет Чарки оружия",
            uid_seed="shaman_common_missing_weapon_imbue",
            parent_id=group_id,
            x=X_RIGHT_COL,
            y=Y_CORE_ROW,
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
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color="#f97316",
            spell_id=SPELLS["weapon_imbue"].spell_id,
            note="Напоминает о баффе оружия (MH) при отсутствии или < 5 мин",
        )
    )

    sf = SPELLS["stoneform"]
    sf_alert_y = Y_CORE_ROW + SIDE_ICON_SIZE + 8  # +13 (cleanly above Weapon Imbue)
    children.append(
        make_stoneform_dispel_alert(
            aura_id="Сигнал: Каменная форма (Снять дебафф)",
            uid_seed="shaman_common_stoneform_dispel",
            parent_id=group_id,
            spell_id=sf.spell_id,
            x=X_RIGHT_COL,
            y=sf_alert_y,
            size=SIDE_ICON_SIZE,
            display_icon=int(sf.fallback_icon or 136225),
        )
    )
    preview.append(
        PreviewItem(
            key="stoneform_dispel_alert",
            label="Каменная форма: Снять Яд / Болезнь / Кровотечение",
            short="СНЯТЬ!",
            spec="common",
            kind="alert",
            x=X_RIGHT_COL,
            y=sf_alert_y,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color="#eab308",
            spell_id=sf.spell_id,
            note="Загорается в бою, когда на вас Яд / Болезнь / Кровотечение и Каменная форма готова (только Дворф)",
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
