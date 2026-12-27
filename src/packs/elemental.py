"""Elemental Shaman module (load.forever_spec = SHAMAN_ELEMENTAL)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..builders import (
    make_ability_cd,
    make_dynamic_row_group,
    make_group,
    make_secret_aura_icon,
)
from ..layout import (
    COLOR_BORDER_DOT,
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
from ..spells import SPEC_ELEMENTAL, SPELLS

if TYPE_CHECKING:
    from . import ModuleOutput


ELEMENTAL_CORE = (
    ("lava_burst", True),
    ("fire_nova", False),
    ("chain_lightning", False),
    ("flame_shock", False),
    ("earth_shock", False),
    ("elemental_mastery", True),
)

ELEMENTAL_PROCS = (
    ("clearcasting", True),
    ("elemental_mastery", True),
    ("elemental_devastation", False),
)

ELEMENTAL_EXTRA = (
    ("frost_shock", X_RIGHT_COL - 10, Y_UTILITY_ROW),
    ("magma_totem", X_RIGHT_COL + 26, Y_UTILITY_ROW),
    ("searing_totem", X_RIGHT_COL - 10, Y_TOTEMS_ROW),
)


def build_elemental_module(parent_id: str) -> ModuleOutput:
    from . import ModuleOutput, PreviewItem

    group_id = "Шаман — Стихии (Элем)"
    children: list[dict[str, Any]] = []
    preview: list[PreviewItem] = []

    # 1. Core 6 rotational CDs in centered dynamicgroup (unlearned spells collapse cleanly)
    core_group_id = "Элем: Основной ряд КД"
    core_auras: list[dict[str, Any]] = []
    core_xs = centered_row_xs(len(ELEMENTAL_CORE), CORE_ICON_SIZE, CORE_ICON_GAP)
    for (key, ready_glow), x in zip(ELEMENTAL_CORE, core_xs):
        sp = SPELLS[key]
        core_auras.append(
            make_ability_cd(
                aura_id=f"Элем КД: {sp.ru_name}",
                uid_seed=f"shaman_ele_cd_{key}",
                parent_id=core_group_id,
                spell_id=sp.spell_id,
                x=0,
                y=0,
                size=CORE_ICON_SIZE,
                spec_key=SPEC_ELEMENTAL,
                ready_glow=ready_glow,
                low_mana_tint=True,
                fallback_icon=sp.fallback_icon,
                require_known=True,
            )
        )
        preview.append(
            PreviewItem(
                key=f"ele_cd_{key}",
                label=sp.ru_name,
                short=sp.short,
                spec="elemental",
                kind="cd",
                x=x,
                y=Y_CORE_ROW,
                width=CORE_ICON_SIZE,
                height=CORE_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Основной КД Элема ({sp.en_name}, ID {sp.spell_id}; авто-скрытие если не выучено)",
            )
        )
    core_group = make_dynamic_row_group(
        aura_id=core_group_id,
        uid_seed="shaman_ele_core_dyn_row",
        children_ids=[a["id"] for a in core_auras],
        parent_id=group_id,
        x=0,
        y=Y_CORE_ROW,
        space=CORE_ICON_GAP,
        group_icon=SPELLS["lava_burst"].fallback_icon or 136048,
        spec_key=SPEC_ELEMENTAL,
    )
    children.append(core_group)
    children.extend(core_auras)

    # 2. Active Procs row (Modern secretAura, works in combat)
    proc_xs = centered_row_xs(len(ELEMENTAL_PROCS), PROC_ICON_SIZE, PROC_ICON_GAP)
    for (key, glow), x in zip(ELEMENTAL_PROCS, proc_xs):
        sp = SPELLS[key]
        children.append(
            make_secret_aura_icon(
                aura_id=f"Элем Прок: {sp.ru_name}",
                uid_seed=f"shaman_ele_proc_{key}",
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
                spec_key=SPEC_ELEMENTAL,
                show_timer=True,
                show_stacks=False,
                glow=glow,
                glow_color=COLOR_GLOW_READY,
                border_color=COLOR_BORDER_PROC,
                display_icon=sp.fallback_icon,
            )
        )
        preview.append(
            PreviewItem(
                key=f"ele_proc_{key}",
                label=f"Прок: {sp.ru_name}",
                short=sp.short,
                spec="elemental",
                kind="proc",
                x=x,
                y=Y_PROCS_ROW,
                width=PROC_ICON_SIZE,
                height=PROC_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Modern Aura ({sp.en_name}, IDs {sp.rank_ids})",
            )
        )

    # 3. Left column: Flame Shock DoT on target (Modern secretAura HARMFUL ownOnly)
    fs = SPELLS["flame_shock"]
    children.append(
        make_secret_aura_icon(
            aura_id="Элем Цель: Огненный шок",
            uid_seed="shaman_ele_target_flame_shock",
            parent_id=group_id,
            rank_spell_ids=fs.rank_ids,
            x=X_LEFT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            unit="target",
            debuff_type="HARMFUL",
            show_on="showOnActive",
            own_only=True,
            spec_key=SPEC_ELEMENTAL,
            show_timer=True,
            show_stacks=False,
            glow=False,
            border_color=COLOR_BORDER_DOT,
            display_icon=fs.fallback_icon,
        )
    )
    preview.append(
        PreviewItem(
            key="ele_target_fs",
            label="Огненный шок на цели (ДоТ)",
            short="ОШ ДоТ",
            spec="elemental",
            kind="dot",
            x=X_LEFT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color=fs.color,
            spell_id=fs.spell_id,
            note="Ваш ДоТ Огненного шока на цели (для крита Выброса лавы)",
        )
    )

    # 4. Extra Elemental icons (bottom-right cluster, zero overlap with utility/totems)
    for key, x, y in ELEMENTAL_EXTRA:
        sp = SPELLS[key]
        children.append(
            make_ability_cd(
                aura_id=f"Элем Доп: {sp.ru_name}",
                uid_seed=f"shaman_ele_extra_{key}",
                parent_id=group_id,
                spell_id=sp.spell_id,
                x=x,
                y=y,
                size=UTILITY_ICON_SIZE,
                spec_key=SPEC_ELEMENTAL,
                ready_glow=False,
                low_mana_tint=True,
                fallback_icon=sp.fallback_icon,
                require_known=True,
            )
        )
        preview.append(
            PreviewItem(
                key=f"ele_extra_{key}",
                label=sp.ru_name,
                short=sp.short,
                spec="elemental",
                kind="cd",
                x=x,
                y=y,
                width=UTILITY_ICON_SIZE,
                height=UTILITY_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Доп. слот Элема ({sp.en_name}, ID {sp.spell_id})",
            )
        )

    direct_children_ids = [c["id"] for c in children if c.get("parent") == group_id]
    group = make_group(
        aura_id=group_id,
        uid_seed="shaman_ele_group",
        children_ids=direct_children_ids,
        parent_id=parent_id,
        x=0,
        y=0,
        scale=1.0,
        group_icon=SPELLS["lava_burst"].fallback_icon or 136048,
        spec_key=SPEC_ELEMENTAL,
    )
    return ModuleOutput(group=group, children=children, preview=preview)
