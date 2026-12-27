"""Centralized HUD geometry, typography and Shaman color palette.

Edit values here and run `python3 build.py` to resize or reposition the entire HUD.
Because every aura keeps its deterministic UID, re-importing updates your pack in-place.
"""

from __future__ import annotations

# Root HUD anchor offset from screen CENTER (classic under-character placement)
HUD_X_OFFSET = 0
HUD_Y_OFFSET = -150
HUD_SCALE = 1.0

# Core bar width (6 core icons * 44px + 5 gaps * 4px = 284px)
BAR_WIDTH = 284

# Vertical coordinates (relative to HUD root CENTER, positive = up, negative = down)
Y_MAELSTROM_ICON = 118  # Big Maelstrom 5-stack Lightning Bolt signal (Enhancement)
Y_PROCS_ROW = 68        # Active proc icons row (Clearcasting, Flurry, Tidal Waves, etc.)
Y_MAELSTROM_PIPS = 39   # 5-pip Maelstrom Weapon charge bar (Enhancement)
Y_SWING_OH_BAR = 28     # Off-hand Swing Timer bar (Enhancement dual-wield, 6px tall)
Y_SWING_BAR = 16        # Main-hand Swing Timer bar (all specs when swinging, 14px tall with timer)
Y_MANA_BAR = -3         # Mana bar (284 x 20)
Y_FSR_BAR = 5           # 5-Second Rule thin overlay along top edge of Mana bar (284 x 4)
Y_CORE_ROW = -39        # Main rotational CD row (dynamic centered horizontal group, 44x44)
Y_UTILITY_ROW = -83     # Utility row (dynamic centered horizontal group, 32x32)
Y_TOTEMS_ROW = -123     # 4 active totem timers (Fire / Earth / Water / Air, 32x32)
Y_TOTEM_TICKS_ROW = -142  # 4 totem pulse/tick bars directly under each totem icon (32x5)

# Side columns (relative to HUD center)
X_LEFT_COL = -174       # Left margin: Target DoTs / Debuffs / HoTs (44x44)
X_RIGHT_COL = 174       # Right margin: Missing Buff & Weapon Imbue alerts (44x44)
X_TOTEM_RADAR = 266     # Far-right Totem Range Radar (116x64, clean 12px gap from right alerts)
Y_TOTEM_RADAR = -12
TOTEM_RADAR_WIDTH = 116
TOTEM_RADAR_HEIGHT = 64

# Sizes
CORE_ICON_SIZE = 44
CORE_ICON_GAP = 4

PROC_ICON_SIZE = 38
PROC_ICON_GAP = 6

UTILITY_ICON_SIZE = 32
UTILITY_ICON_GAP = 4

TOTEM_ICON_SIZE = 32
TOTEM_ICON_GAP = 8

SIDE_ICON_SIZE = 44
SIDE_ICON_GAP = 6

MANA_BAR_HEIGHT = 20
FSR_BAR_HEIGHT = 4
SWING_BAR_HEIGHT = 14
SWING_OH_BAR_HEIGHT = 6
TOTEM_TICK_HEIGHT = 5
MAELSTROM_PIP_HEIGHT = 10
MAELSTROM_PIP_GAP = 4
MAELSTROM_5_ICON_SIZE = 54

# Typography (Friz Quadrata TT natively supports Cyrillic in ruRU WoW client)
FONT_NAME = "Friz Quadrata TT"
FONT_OUTLINE = "OUTLINE"
BAR_TEXTURE = "Blizzard"

# Colors (RGBA 0..1)
COLOR_MANA = (0.04, 0.56, 0.98, 1.0)
COLOR_FSR = (0.98, 0.84, 0.25, 0.95)
COLOR_SWING = (0.94, 0.62, 0.18, 1.0)
COLOR_SWING_OH = (0.88, 0.78, 0.25, 0.92)
COLOR_SWING_OOR = (0.90, 0.20, 0.20, 1.0)
COLOR_MAELSTROM_PIP = (0.05, 0.85, 1.00, 1.0)
COLOR_MAELSTROM_5 = (1.00, 0.85, 0.20, 1.0)
COLOR_BORDER_DARK = (0.05, 0.05, 0.08, 1.0)
COLOR_BORDER_ALERT = (1.00, 0.28, 0.22, 1.0)
COLOR_BORDER_PROC = (0.30, 0.88, 1.00, 1.0)
COLOR_BORDER_DOT = (1.00, 0.50, 0.15, 1.0)
COLOR_BG_DARK = (0.04, 0.05, 0.08, 0.78)
COLOR_GLOW_READY = (1.00, 0.85, 0.25, 1.0)
COLOR_GLOW_MAELSTROM = (0.10, 0.90, 1.00, 1.0)
COLOR_GLOW_ALERT = (1.00, 0.30, 0.20, 1.0)
COLOR_LOW_MANA_TINT = (0.35, 0.50, 1.00, 1.0)


def centered_row_xs(count: int, item_size: int, gap: int) -> list[int]:
    """Return horizontally centered integer X coordinates for `count` items."""
    if count <= 0:
        return []
    total = count * item_size + (count - 1) * gap
    start = -total / 2.0 + item_size / 2.0
    return [round(start + i * (item_size + gap)) for i in range(count)]
