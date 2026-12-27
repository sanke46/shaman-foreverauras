"""Enhancement Shaman module (load.forever_spec = SHAMAN_ENHANCEMENT).

Includes:
- 5-pip Maelstrom Weapon tracker + big 5-stack glowing icon & sound (inspired by wago.io/LF5o4UYi3)
- Native ForeverAuras Swing Timer bar (Main Hand, turns red out of melee range)
- Flurry, Rage of the Farseer, Clearcasting procs (Modern secretAura)
- 6 core rotational CDs + Target Flame Shock & Stormstrike debuffs
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..builders import (
    make_ability_cd,
    make_group,
    make_maelstrom_pip,
    make_secret_aura_icon,
    make_swing_timer_bar,
)
from ..layout import (
    BAR_WIDTH,
    COLOR_BORDER_DOT,
    COLOR_BORDER_PROC,
    COLOR_GLOW_MAELSTROM,
    COLOR_GLOW_READY,
    COLOR_MAELSTROM_5,
    COLOR_MAELSTROM_PIP,
    COLOR_SWING,
    COLOR_SWING_OOR,
    CORE_ICON_GAP,
    CORE_ICON_SIZE,
    MAELSTROM_5_ICON_SIZE,
    MAELSTROM_PIP_GAP,
    MAELSTROM_PIP_HEIGHT,
    PROC_ICON_GAP,
    PROC_ICON_SIZE,
    SIDE_ICON_GAP,
    SIDE_ICON_SIZE,
    SWING_BAR_HEIGHT,
    X_LEFT_COL,
    Y_CORE_ROW,
    Y_MAELSTROM_ICON,
    Y_MAELSTROM_PIPS,
    Y_PROCS_ROW,
    Y_SWING_BAR,
    centered_row_xs,
)
from ..spells import MAELSTROM_ICON_PATH, MAELSTROM_SOUND_PATH, SPEC_ENHANCEMENT, SPELLS

if TYPE_CHECKING:
    from . import ModuleOutput


ENHANCEMENT_CORE = (
    ("stormstrike", True),
    ("rage_of_the_farseer", True),
    ("fire_nova", False),
    ("earth_shock", False),
    ("flame_shock", False),
    ("frost_shock", False),
)

ENHANCEMENT_PROCS = (
    ("flurry", True, False),
    ("rage_of_the_farseer", False, True),
    ("clearcasting", False, True),
)


def build_enhancement_module(parent_id: str) -> ModuleOutput:
    from . import ModuleOutput, PreviewItem

    group_id = "Шаман — Совершенствование (Энх)"
    children: list[dict[str, Any]] = []
    preview: list[PreviewItem] = []

    # 1. Maelstrom Weapon 5-pip charge bar (stacks >= 1 .. >= 5, Modern secretAura)
    mw = SPELLS["maelstrom_weapon"]
    pip_width = (BAR_WIDTH - 4 * MAELSTROM_PIP_GAP) // 5  # 53px each
    pip_xs = centered_row_xs(5, pip_width, MAELSTROM_PIP_GAP)
    for stack_idx, x in enumerate(pip_xs, start=1):
        pip_col = COLOR_MAELSTROM_5 if stack_idx == 5 else COLOR_MAELSTROM_PIP
        children.append(
            make_maelstrom_pip(
                aura_id=f"Энх Водоворот: Заряд {stack_idx}",
                uid_seed=f"shaman_enh_mw_pip_{stack_idx}",
                parent_id=group_id,
                stack_threshold=stack_idx,
                rank_spell_ids=mw.rank_ids,
                x=x,
                y=Y_MAELSTROM_PIPS,
                width=pip_width,
                height=MAELSTROM_PIP_HEIGHT,
                pip_color=pip_col,
                spec_key=SPEC_ENHANCEMENT,
            )
        )
        preview.append(
            PreviewItem(
                key=f"enh_mw_pip_{stack_idx}",
                label=f"Оружие Водоворота ({stack_idx}/5)",
                short=str(stack_idx),
                spec="enhancement",
                kind="pip",
                x=x,
                y=Y_MAELSTROM_PIPS,
                width=pip_width,
                height=MAELSTROM_PIP_HEIGHT,
                color="#22d3ee" if stack_idx == 5 else "#06b6d4",
                spell_id=mw.spell_id,
                note=f"Заряд Водоворота >= {stack_idx} (ID 408505)",
            )
        )

    # 2. Big Maelstrom Weapon 5-stack ready icon + glow + Empowered sound (LF5o4UYi3 style)
    children.append(
        make_secret_aura_icon(
            aura_id="Энх Водоворот: 5 СТАКОВ (ГОТОВО!)",
            uid_seed="shaman_enh_mw_5_alert",
            parent_id=group_id,
            rank_spell_ids=mw.rank_ids,
            x=0,
            y=Y_MAELSTROM_ICON,
            width=MAELSTROM_5_ICON_SIZE,
            height=MAELSTROM_5_ICON_SIZE,
            unit="player",
            debuff_type="HELPFUL",
            show_on="showOnActive",
            own_only=True,
            spec_key=SPEC_ENHANCEMENT,
            stacks=5,
            stacks_op="=",
            show_timer=True,
            show_stacks=False,
            glow=True,
            glow_type="buttonOverlay",
            glow_color=COLOR_GLOW_MAELSTROM,
            border_color=COLOR_MAELSTROM_5,
            display_icon=MAELSTROM_ICON_PATH,
            icon_source=0,
            sound_path=MAELSTROM_SOUND_PATH,
        )
    )
    preview.append(
        PreviewItem(
            key="enh_mw_5_icon",
            label="Оружие Водоворота — 5 стаков! (звук + свечение)",
            short="ВОД 5!",
            spec="enhancement",
            kind="proc",
            x=0,
            y=Y_MAELSTROM_ICON,
            width=MAELSTROM_5_ICON_SIZE,
            height=MAELSTROM_5_ICON_SIZE,
            color="#06b6d4",
            spell_id=mw.spell_id,
            note="Крупный сигнал + звук Empowered.ogg на 5 стаках (как LF5o4UYi3)",
        )
    )

    # 3. Native Swing Timer (Main Hand) directly above Mana bar
    children.append(
        make_swing_timer_bar(
            aura_id="Энх: Таймер взмаха (Правая рука)",
            uid_seed="shaman_enh_swing_mh",
            parent_id=group_id,
            x=0,
            y=Y_SWING_BAR,
            width=BAR_WIDTH,
            height=SWING_BAR_HEIGHT,
            bar_color=COLOR_SWING,
            oor_color=COLOR_SWING_OOR,
            spec_key=SPEC_ENHANCEMENT,
            swing_type=0,
        )
    )
    preview.append(
        PreviewItem(
            key="enh_swing_mh",
            label="Таймер взмаха (MH)",
            short="Взмах 2.6с",
            spec="enhancement",
            kind="swing",
            x=0,
            y=Y_SWING_BAR,
            width=BAR_WIDTH,
            height=SWING_BAR_HEIGHT,
            color="#f59e0b",
            note="Нативный Swing Timer (краснеет вне мили-радиуса)",
        )
    )

    # 4. Active Procs row (Flurry with stacks, Rage of the Farseer, Clearcasting)
    proc_xs = centered_row_xs(len(ENHANCEMENT_PROCS), PROC_ICON_SIZE, PROC_ICON_GAP)
    for (key, show_stacks, glow), x in zip(ENHANCEMENT_PROCS, proc_xs):
        sp = SPELLS[key]
        children.append(
            make_secret_aura_icon(
                aura_id=f"Энх Прок: {sp.ru_name}",
                uid_seed=f"shaman_enh_proc_{key}",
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
                spec_key=SPEC_ENHANCEMENT,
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
                key=f"enh_proc_{key}",
                label=f"Прок: {sp.ru_name}",
                short=sp.short,
                spec="enhancement",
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

    # 5. Core 6 rotational CDs (44x44)
    core_xs = centered_row_xs(len(ENHANCEMENT_CORE), CORE_ICON_SIZE, CORE_ICON_GAP)
    for (key, ready_glow), x in zip(ENHANCEMENT_CORE, core_xs):
        sp = SPELLS[key]
        children.append(
            make_ability_cd(
                aura_id=f"Энх КД: {sp.ru_name}",
                uid_seed=f"shaman_enh_cd_{key}",
                parent_id=group_id,
                spell_id=sp.spell_id,
                x=x,
                y=Y_CORE_ROW,
                size=CORE_ICON_SIZE,
                spec_key=SPEC_ENHANCEMENT,
                ready_glow=ready_glow,
                low_mana_tint=True,
                fallback_icon=sp.fallback_icon,
            )
        )
        preview.append(
            PreviewItem(
                key=f"enh_cd_{key}",
                label=sp.ru_name,
                short=sp.short,
                spec="enhancement",
                kind="cd",
                x=x,
                y=Y_CORE_ROW,
                width=CORE_ICON_SIZE,
                height=CORE_ICON_SIZE,
                color=sp.color,
                spell_id=sp.spell_id,
                note=f"Основной КД Энха ({sp.en_name}, ID {sp.spell_id})",
            )
        )

    # 6. Left column: Target Flame Shock DoT + Target Stormstrike debuff
    fs = SPELLS["flame_shock"]
    children.append(
        make_secret_aura_icon(
            aura_id="Энх Цель: Огненный шок",
            uid_seed="shaman_enh_target_flame_shock",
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
            spec_key=SPEC_ENHANCEMENT,
            show_timer=True,
            show_stacks=False,
            border_color=COLOR_BORDER_DOT,
            display_icon=fs.fallback_icon,
        )
    )
    preview.append(
        PreviewItem(
            key="enh_target_fs",
            label="Огненный шок на цели",
            short="ОШ ДоТ",
            spec="enhancement",
            kind="dot",
            x=X_LEFT_COL,
            y=Y_CORE_ROW,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color=fs.color,
            spell_id=fs.spell_id,
            note="Ваш ДоТ Огненного шока на цели",
        )
    )

    ss = SPELLS["stormstrike"]
    ss_y = Y_CORE_ROW - SIDE_ICON_SIZE - SIDE_ICON_GAP  # -89
    children.append(
        make_secret_aura_icon(
            aura_id="Энх Цель: Удар бури (дебафф)",
            uid_seed="shaman_enh_target_stormstrike",
            parent_id=group_id,
            rank_spell_ids=ss.rank_ids,
            x=X_LEFT_COL,
            y=ss_y,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            unit="target",
            debuff_type="HARMFUL",
            show_on="showOnActive",
            own_only=True,
            spec_key=SPEC_ENHANCEMENT,
            show_timer=True,
            show_stacks=True,
            border_color=COLOR_BORDER_PROC,
            display_icon=ss.fallback_icon,
        )
    )
    preview.append(
        PreviewItem(
            key="enh_target_ss",
            label="Дебафф Удара бури на цели",
            short="УБ деб",
            spec="enhancement",
            kind="dot",
            x=X_LEFT_COL,
            y=ss_y,
            width=SIDE_ICON_SIZE,
            height=SIDE_ICON_SIZE,
            color=ss.color,
            spell_id=ss.spell_id,
            note="Увеличенный урон силами природы на цели",
        )
    )

    group = make_group(
        aura_id=group_id,
        uid_seed="shaman_enh_group",
        children_ids=[c["id"] for c in children],
        parent_id=parent_id,
        x=0,
        y=0,
        scale=1.0,
        group_icon=SPELLS["stormstrike"].fallback_icon or 132314,
        spec_key=SPEC_ENHANCEMENT,
    )
    return ModuleOutput(group=group, children=children, preview=preview)
