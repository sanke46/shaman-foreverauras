"""Shaman ForeverAuras pack modules (common + 3 specs) and master pack assembler."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..builders import make_group, wrap_transmit
from ..layout import HUD_SCALE, HUD_X_OFFSET, HUD_Y_OFFSET
from ..spells import SHAMAN_CLASS_ICON, SPEC_ELEMENTAL, SPEC_ENHANCEMENT, SPEC_RESTORATION
from .common import build_common_module
from .elemental import build_elemental_module
from .enhancement import build_enhancement_module
from .restoration import build_restoration_module


@dataclass
class PreviewItem:
    """Lightweight descriptor used by preview.html and overlap validation tests."""

    key: str
    label: str
    short: str
    spec: str  # "common", "elemental", "enhancement", "restoration"
    kind: str  # "cd", "proc", "dot", "alert", "totem", "bar", "pip", "fsr", "swing"
    x: int
    y: int
    width: int
    height: int
    color: str
    spell_id: int | None = None
    note: str = ""
    overlay_allowed: bool = False  # True for FSR bar intentionally layered over Mana bar


@dataclass
class ModuleOutput:
    group: dict[str, Any]
    children: list[dict[str, Any]]
    preview: list[PreviewItem]


def assemble_standalone_pack(
    root_id: str,
    root_uid_seed: str,
    module: ModuleOutput,
    spec_key: str | None = None,
) -> tuple[dict[str, Any], list[PreviewItem]]:
    """Wrap a single module as a standalone importable pack anchored at HUD offset."""
    root = make_group(
        aura_id=root_id,
        uid_seed=root_uid_seed,
        children_ids=[module.group["id"]],
        parent_id=None,
        x=HUD_X_OFFSET,
        y=HUD_Y_OFFSET,
        scale=HUD_SCALE,
        group_icon=SHAMAN_CLASS_ICON,
        spec_key=spec_key,
    )
    mod_group = dict(module.group)
    mod_group["parent"] = root["id"]
    return wrap_transmit(root, [mod_group, *module.children]), module.preview


def build_all_packs() -> dict[str, tuple[dict[str, Any], list[PreviewItem]]]:
    """Build master pack + 4 standalone module packs."""
    master_root_id = "Шаман HUD — Все спеки (WoW Forever)"
    common = build_common_module(parent_id=master_root_id)
    ele = build_elemental_module(parent_id=master_root_id)
    enh = build_enhancement_module(parent_id=master_root_id)
    resto = build_restoration_module(parent_id=master_root_id)

    master_root = make_group(
        aura_id=master_root_id,
        uid_seed="shaman_forever_master_root",
        children_ids=[
            common.group["id"],
            ele.group["id"],
            enh.group["id"],
            resto.group["id"],
        ],
        parent_id=None,
        x=HUD_X_OFFSET,
        y=HUD_Y_OFFSET,
        scale=HUD_SCALE,
        group_icon=SHAMAN_CLASS_ICON,
        spec_key=None,
    )
    master_children = [
        common.group,
        *common.children,
        ele.group,
        *ele.children,
        enh.group,
        *enh.children,
        resto.group,
        *resto.children,
    ]
    master_preview = common.preview + ele.preview + enh.preview + resto.preview
    master_transmit = wrap_transmit(master_root, master_children)

    # Standalone packs use distinct root UIDs so user can import them independently if desired,
    # while child module groups keep their stable internal structure.
    c_mod = build_common_module(parent_id="Шаман HUD — Общее")
    e_mod = build_elemental_module(parent_id="Шаман HUD — Стихии")
    n_mod = build_enhancement_module(parent_id="Шаман HUD — Совершенствование")
    r_mod = build_restoration_module(parent_id="Шаман HUD — Исцеление")

    return {
        "00_shaman_master_all_specs": (master_transmit, master_preview),
        "01_shaman_common": assemble_standalone_pack(
            "Шаман HUD — Общее", "shaman_forever_standalone_common", c_mod, None
        ),
        "02_shaman_elemental": assemble_standalone_pack(
            "Шаман HUD — Стихии", "shaman_forever_standalone_elemental", e_mod, SPEC_ELEMENTAL
        ),
        "03_shaman_enhancement": assemble_standalone_pack(
            "Шаман HUD — Совершенствование",
            "shaman_forever_standalone_enhancement",
            n_mod,
            SPEC_ENHANCEMENT,
        ),
        "04_shaman_restoration": assemble_standalone_pack(
            "Шаман HUD — Исцеление",
            "shaman_forever_standalone_restoration",
            r_mod,
            SPEC_RESTORATION,
        ),
    }
