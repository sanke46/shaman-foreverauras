"""Restoration Shaman module (load.forever_spec = SHAMAN_RESTORATION)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..builders import (
    make_ability_cd,
    make_dynamic_row_group,
    make_group,
    make_secret_aura_icon,
)
from ..layout import (
    COLOR_BORDER_PROC,
    COLOR_GLOW_READY,
    CORE_ICON_GAP,
    CORE_ICON_SIZE,
    PROC_ICON_GAP,
    PROC_ICON_SIZE,
    SIDE_ICON_SIZE,
    UTILITY_ICON_SIZE,
    X_LEFT_COL,
    X_RIGHT_COL,
    Y_CORE_ROW,
    Y_PROCS_ROW,
    Y_TOTEMS_ROW,
    Y_UTILITY_ROW,
    centered_row_xs,
)
from ..spells import SPEC_RESTORATION, SPELLS

if TYPE_CHECKING:
    from . import ModuleOutput


# Mana Tide Totem lives in the shared utility bar (auto-shown whenever talented!)
RESTORATION_CORE = (
    ("riptide", True),
    ("natures_swiftness", True),
    ("chain_heal", False),
    ("lesser_healing_wave", False),
    ("healing_wave", False),
)

RESTORATION_PROCS = (
    ("tidal_waves", True, False),
    ("natures_swiftness", False, True),
    ("clearcasting", False, True),
)

# 2x2 dispel cluster on bottom-right (6px gap from utility row, zero overlap)
RESTORATION_DISPELS = (
    ("cure_poison", X_RIGHT_COL - 10, Y_UTILITY_ROW),
    ("cure_disease", X_RIGHT_COL + 26, Y_UTILITY_ROW),
    ("poison_cleansing_totem", X_RIGHT_COL - 10, Y_TOTEMS_ROW),
    ("disease_cleansing_totem", X_RIGHT_COL + 26, Y_TOTEMS_ROW),
)


def build_restoration_module(parent_id: str) -> ModuleOutput:
    from . import ModuleOutput, PreviewItem

    group_id = "Шаман — Исцеление (Рестор)"
    children: list[dict[str, Any]] = []
    preview: list[PreviewItem] = []

    # 1. Core 6 healing spells & CDs in centered dynamicgroup
    core_group_id = "Рестор: Основной ряд КД"
    core_auras: list[dict[str, Any]] = []
    core_xs = centered_row_xs(len(RESTORATION_CORE), CORE_ICON_SIZE, CORE_ICON_GAP)
    for (key, ready_glow), x in zip(RESTORATION_CORE, core_xs):
        sp = SPELLS[key]
        core_auras.append(
            make_ability_cd(
                aura_id=f"Рестор КД: {sp.ru_name}",
                uid_seed=f"shaman_resto_cd_{key}",
                parent_id=core_group_id,
                spell_id=sp.spell_id,
                x=0,
                y=0,
                size=CORE_ICON_SIZE,
                spec_key=SPEC_RESTORATION,
                ready_glow=ready_glow,
                low_mana_tint=True,
                fallback_icon=sp.fallback_icon,
                require_known=True,
            )
        )
        preview.append(
            PreviewItem(
                key=f"resto_cd_{key}",
                label=sp.ru_name,
                short=sp.short,
                spec="restoration",
                kind="cd",
                x=x,
                y=Y_CORE_ROW,
                width=CORE_ICON_SIZE,
                height=CORE_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Основной слот Рестора ({sp.en_name}, ID {sp.spell_id}; авто-скрытие если не выучено)",
            )
        )
    core_group = make_dynamic_row_group(
        aura_id=core_group_id,
        uid_seed="shaman_resto_core_dyn_row",
        children_ids=[a["id"] for a in core_auras],
        parent_id=group_id,
        x=0,
        y=Y_CORE_ROW,
        space=CORE_ICON_GAP,
        group_icon=SPELLS["riptide"].fallback_icon or 136042,
        spec_key=SPEC_RESTORATION,
    )
    children.append(core_group)
    children.extend(core_auras)

    # 2. Active Procs row (Tidal Waves stacks, Nature's Swiftness active, Clearcasting)
    proc_xs = centered_row_xs(len(RESTORATION_PROCS), PROC_ICON_SIZE, PROC_ICON_GAP)
    for (key, show_stacks, glow), x in zip(RESTORATION_PROCS, proc_xs):
        sp = SPELLS[key]
        children.append(
            make_secret_aura_icon(
                aura_id=f"Рестор Прок: {sp.ru_name}",
                uid_seed=f"shaman_resto_proc_{key}",
                parent_id=group_id,
                rank_spell_ids=sp.rank_ids,
                x=x,
                y=Y_PROCS_ROW,
                width=PROC_ICON_SIZE,
                height=PROC_ICON_SIZE,
                unit="player",
                debuff_type="HELPFUL",
                show_on="showOnActive",
                own_only=True,
                spec_key=SPEC_RESTORATION,
                show_timer=True,
                show_stacks=show_stacks,
                glow=glow,
                glow_color=COLOR_GLOW_READY,
                border_color=COLOR_BORDER_PROC,
                display_icon=sp.fallback_icon,
            )
        )
        preview.append(
            PreviewItem(
                key=f"resto_proc_{key}",
                label=f"Прок: {sp.ru_name}",
                short=sp.short,
                spec="restoration",
                kind="proc",
                x=x,
                y=Y_PROCS_ROW,
                width=PROC_ICON_SIZE,
                height=PROC_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Modern Aura ({sp.en_name})",
            )
        )

    # 3. Left column: Active Riptide HoT on target (Water/Earth Shields are now in the unified right Shield slot!)
    rt = SPELLS["riptide"]
    children.append(
        make_secret_aura_icon(
            aura_id="Рестор Цель: Быстрина (ХоТ)",
            uid_seed="shaman_resto_target_riptide",
            parent_id=group_id,
            rank_spell_ids=rt.rank_ids,
            x=X_LEFT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            unit="target",
            debuff_type="HELPFUL",
            show_on="showOnActive",
            own_only=True,
            spec_key=SPEC_RESTORATION,
            show_timer=True,
            show_stacks=False,
            border_color=COLOR_BORDER_PROC,
            display_icon=rt.fallback_icon,
        )
    )
    preview.append(
        PreviewItem(
            key="resto_target_riptide",
            label="Быстрина на цели (ХоТ)",
            short="Быстр",
            spec="restoration",
            kind="proc",
            x=X_LEFT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color=rt.color,
            spell_id=rt.spell_id,
            note="Таймер вашей Быстрины на выбранной союзной цели",
        )
    )

    # 4. Bottom-right 2x2 dispel cluster
    for key, x, y in RESTORATION_DISPELS:
        sp = SPELLS[key]
        children.append(
            make_ability_cd(
                aura_id=f"Рестор Диспел: {sp.ru_name}",
                uid_seed=f"shaman_resto_dispel_{key}",
                parent_id=group_id,
                spell_id=sp.spell_id,
                x=x,
                y=y,
                size=UTILITY_ICON_SIZE,
                spec_key=SPEC_RESTORATION,
                ready_glow=False,
                low_mana_tint=True,
                fallback_icon=sp.fallback_icon,
                require_known=True,
            )
        )
        preview.append(
            PreviewItem(
                key=f"resto_dispel_{key}",
                label=sp.ru_name,
                short=sp.short,
                spec="restoration",
                kind="cd",
                x=x,
                y=y,
                width=UTILITY_ICON_SIZE,
                height=UTILITY_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Диспел Рестора ({sp.en_name}, ID {sp.spell_id})",
            )
        )

    direct_children_ids = [c["id"] for c in children if c.get("parent") == group_id]
    group = make_group(
        aura_id=group_id,
        uid_seed="shaman_resto_group",
        children_ids=direct_children_ids,
        parent_id=parent_id,
        x=0,
        y=0,
        scale=1.0,
        group_icon=SPELLS["riptide"].fallback_icon or 136042,
        spec_key=SPEC_RESTORATION,
    )
    return ModuleOutput(group=group, children=children, preview=preview)
