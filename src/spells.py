"""Verified WoW Forever (1.60.1 / Interface 16001) Shaman spell IDs, ranks and metadata.

All spell IDs are cross-checked against ForeverAuras 1.4.78:
- ForeverAuras/SecretAuraRanks.lua (generated from talentsforever.com)
- ForeverAuras/SpellNameData.lua (Forever client build 70374)
- ForeverAuras/PlayerSpecialization.lua
- Reference Wago aura LF5o4UYi3 (Maelstrom DEEZ)

Triggers ALWAYS use numeric spell IDs so the pack works 100% identically on ruRU clients.
Russian labels are used only for display/group titles inside /fa and preview.html.
"""

from __future__ import annotations

from dataclasses import dataclass

# ForeverAuras 1.4.78 official Shaman specialization keys (PlayerSpecialization.lua)
SPEC_ELEMENTAL = "SHAMAN_ELEMENTAL"
SPEC_ENHANCEMENT = "SHAMAN_ENHANCEMENT"
SPEC_RESTORATION = "SHAMAN_RESTORATION"

ALL_SHAMAN_SPECS = (SPEC_ELEMENTAL, SPEC_ENHANCEMENT, SPEC_RESTORATION)

# Built-in WoW & ForeverAuras media assets
LIGHTNING_BOLT_ICON = 136048  # Crisp Blizzard Lightning Bolt icon for Maelstrom 5 ready signal
MAELSTROM_ICON_PATH = LIGHTNING_BOLT_ICON
MAELSTROM_SOUND_PATH = r"Interface\AddOns\ForeverAuras\Media\Sounds\Empowered.ogg"
SHAMAN_CLASS_ICON = r"Interface\Icons\Spell_Nature_BloodLust"


@dataclass(frozen=True)
class SpellInfo:
    key: str
    ru_name: str
    en_name: str
    spell_id: int
    rank_ids: tuple[int, ...]
    short: str = ""
    color: str = "#38bdf8"  # Used only in preview.html
    fallback_icon: int | str | None = None

    @property
    def all_ids_str(self) -> list[str]:
        return [str(sid) for sid in self.rank_ids]


SPELLS: dict[str, SpellInfo] = {
    # --- Shields & Weapon Imbues (Common) ---
    "lightning_shield": SpellInfo(
        key="lightning_shield",
        ru_name="Щит молний",
        en_name="Lightning Shield",
        spell_id=324,
        rank_ids=(324, 325, 905, 945, 8134, 10431, 10432),
        short="ЩМ",
        color="#60a5fa",
        fallback_icon=136051,
    ),
    "water_shield": SpellInfo(
        key="water_shield",
        ru_name="Водный щит",
        en_name="Water Shield",
        spell_id=408510,
        rank_ids=(408510, 408511, 409941, 24398, 33736, 52127),
        short="ВЩ",
        color="#38bdf8",
        fallback_icon=132315,
    ),
    "earth_shield": SpellInfo(
        key="earth_shield",
        ru_name="Щит земли",
        en_name="Earth Shield",
        spell_id=974,
        rank_ids=(974, 408514, 408519, 409947),
        short="ЩЗ",
        color="#f59e0b",
        fallback_icon=136089,
    ),
    "weapon_imbue": SpellInfo(
        key="weapon_imbue",
        ru_name="Чарка оружия",
        en_name="Weapon Imbue",
        spell_id=8232,
        rank_ids=(8232, 8235, 10486, 16362, 8024, 8027, 8030, 16339, 16341, 16342, 8017, 8033),
        short="Чарка",
        color="#22d3ee",
        fallback_icon=136018,
    ),
    # --- Utility & Totem Management (Common) ---
    "grounding_totem": SpellInfo(
        key="grounding_totem",
        ru_name="Тотем заземления",
        en_name="Grounding Totem",
        spell_id=8177,
        rank_ids=(8177,),
        short="Заз",
        color="#67e8f9",
        fallback_icon=136039,
    ),
    "tremor_totem": SpellInfo(
        key="tremor_totem",
        ru_name="Тотем трепета",
        en_name="Tremor Totem",
        spell_id=8143,
        rank_ids=(8143,),
        short="Треп",
        color="#d97706",
        fallback_icon=136108,
    ),
    "earthbind_totem": SpellInfo(
        key="earthbind_totem",
        ru_name="Тотем оков земли",
        en_name="Earthbind Totem",
        spell_id=2484,
        rank_ids=(2484,),
        short="Оковы",
        color="#b45309",
        fallback_icon=136102,
    ),
    "stoneclaw_totem": SpellInfo(
        key="stoneclaw_totem",
        ru_name="Тотем каменного когтя",
        en_name="Stoneclaw Totem",
        spell_id=5730,
        rank_ids=(5730, 6390, 6391, 6392, 10427, 10428),
        short="Когть",
        color="#d97706",
        fallback_icon=136097,
    ),
    "stoneform": SpellInfo(
        key="stoneform",
        ru_name="Каменная форма",
        en_name="Stoneform",
        spell_id=20594,
        rank_ids=(20594, 7020),
        short="КамФ",
        color="#94a3b8",
        fallback_icon=136225,
    ),
    "purge": SpellInfo(
        key="purge",
        ru_name="Развеивание магии",
        en_name="Purge",
        spell_id=370,
        rank_ids=(370, 8012),
        short="Пурж",
        color="#a78bfa",
        fallback_icon=136075,
    ),
    "ghost_wolf": SpellInfo(
        key="ghost_wolf",
        ru_name="Призрачный волк",
        en_name="Ghost Wolf",
        spell_id=2645,
        rank_ids=(2645,),
        short="Волк",
        color="#94a3b8",
        fallback_icon=136095,
    ),
    "totemic_projection": SpellInfo(
        key="totemic_projection",
        ru_name="Проекция тотемов",
        en_name="Totemic Projection",
        spell_id=437009,
        rank_ids=(437009,),
        short="Проек",
        color="#34d399",
        fallback_icon=136098,
    ),
    "totemic_recall": SpellInfo(
        key="totemic_recall",
        ru_name="Возвращение тотемов",
        en_name="Totemic Recall",
        spell_id=36936,
        rank_ids=(36936,),
        short="Возвр",
        color="#2dd4bf",
        fallback_icon=136099,
    ),
    "reincarnation": SpellInfo(
        key="reincarnation",
        ru_name="Перерождение",
        en_name="Reincarnation",
        spell_id=20608,
        rank_ids=(20608,),
        short="Анкх",
        color="#fbbf24",
        fallback_icon=136080,
    ),
    # --- Shared Shocks, Fire Nova, Offensive Totems ---
    "flame_shock": SpellInfo(
        key="flame_shock",
        ru_name="Огненный шок",
        en_name="Flame Shock",
        spell_id=8050,
        rank_ids=(8050, 8052, 8053, 10447, 10448, 29228),
        short="ОШ",
        color="#f97316",
        fallback_icon=135813,
    ),
    "earth_shock": SpellInfo(
        key="earth_shock",
        ru_name="Земной шок",
        en_name="Earth Shock",
        spell_id=8042,
        rank_ids=(8042, 8044, 8045, 8046, 10412, 10413, 10414),
        short="ЗШ",
        color="#eab308",
        fallback_icon=136026,
    ),
    "frost_shock": SpellInfo(
        key="frost_shock",
        ru_name="Ледяной шок",
        en_name="Frost Shock",
        spell_id=8056,
        rank_ids=(8056, 8058, 10472, 10473),
        short="ЛШ",
        color="#38bdf8",
        fallback_icon=135849,
    ),
    "fire_nova": SpellInfo(
        key="fire_nova",
        ru_name="Кольцо огня",
        en_name="Fire Nova",
        spell_id=408341,
        rank_ids=(408341, 408342, 408343, 408344, 408345),
        short="Кольц",
        color="#ef4444",
        fallback_icon=135824,
    ),
    "magma_totem": SpellInfo(
        key="magma_totem",
        ru_name="Тотем магмы",
        en_name="Magma Totem",
        spell_id=8190,
        rank_ids=(8190, 10585, 10586, 10587),
        short="Магма",
        color="#dc2626",
        fallback_icon=135826,
    ),
    "searing_totem": SpellInfo(
        key="searing_totem",
        ru_name="Опаляющий тотем",
        en_name="Searing Totem",
        spell_id=3599,
        rank_ids=(3599, 6363, 6364, 6365, 10437, 10438),
        short="Опал",
        color="#fb923c",
        fallback_icon=135825,
    ),
    # --- Elemental ---
    "lava_burst": SpellInfo(
        key="lava_burst",
        ru_name="Выброс лавы",
        en_name="Lava Burst",
        spell_id=408490,
        rank_ids=(408490, 1238299, 1238300),
        short="Лава",
        color="#f97316",
        fallback_icon=237582,
    ),
    "chain_lightning": SpellInfo(
        key="chain_lightning",
        ru_name="Цепная молния",
        en_name="Chain Lightning",
        spell_id=421,
        rank_ids=(421, 930, 2860, 10605),
        short="ЦМ",
        color="#3b82f6",
        fallback_icon=136015,
    ),
    "lightning_bolt": SpellInfo(
        key="lightning_bolt",
        ru_name="Молния",
        en_name="Lightning Bolt",
        spell_id=403,
        rank_ids=(403, 529, 548, 915, 943, 6041, 10391, 10392, 15207, 15208),
        short="Молн",
        color="#60a5fa",
        fallback_icon=136048,
    ),
    "elemental_mastery": SpellInfo(
        key="elemental_mastery",
        ru_name="Покорение стихий",
        en_name="Elemental Mastery",
        spell_id=16166,
        rank_ids=(16166,),
        short="Покор",
        color="#fbbf24",
        fallback_icon=136115,
    ),
    "clearcasting": SpellInfo(
        key="clearcasting",
        ru_name="Ясность мысли",
        en_name="Clearcasting",
        spell_id=16246,
        rank_ids=(16246,),
        short="Ясн",
        color="#c084fc",
        fallback_icon=136170,
    ),
    "elemental_devastation": SpellInfo(
        key="elemental_devastation",
        ru_name="Опустошение стихий",
        en_name="Elemental Devastation",
        spell_id=30165,
        rank_ids=(30160, 30165),
        short="Опуст",
        color="#fb7185",
        fallback_icon=135791,
    ),
    # --- Enhancement ---
    "maelstrom_weapon": SpellInfo(
        key="maelstrom_weapon",
        ru_name="Оружие Водоворота",
        en_name="Maelstrom Weapon",
        spell_id=408505,
        rank_ids=(408505, 408498, 409946),
        short="Вод",
        color="#06b6d4",
        fallback_icon=MAELSTROM_ICON_PATH,
    ),
    "stormstrike": SpellInfo(
        key="stormstrike",
        ru_name="Удар бури",
        en_name="Stormstrike",
        spell_id=17364,
        rank_ids=(17364, 410156),
        short="УБ",
        color="#38bdf8",
        fallback_icon=132314,
    ),
    "rage_of_the_farseer": SpellInfo(
        key="rage_of_the_farseer",
        ru_name="Ярость предсказателя",
        en_name="Rage of the Farseer",
        spell_id=425336,
        rank_ids=(425336,),
        short="Ярость",
        color="#f43f5e",
        fallback_icon=136042,
    ),
    "flurry": SpellInfo(
        key="flurry",
        ru_name="Шквал",
        en_name="Flurry",
        spell_id=16257,
        rank_ids=(16256, 16257, 16277, 16278, 16279, 16280),
        short="Шквал",
        color="#f59e0b",
        fallback_icon=132152,
    ),
    # --- Restoration ---
    "riptide": SpellInfo(
        key="riptide",
        ru_name="Быстрина",
        en_name="Riptide",
        spell_id=408521,
        rank_ids=(408521, 1239242, 1239243),
        short="Быстр",
        color="#22d3ee",
        fallback_icon=252995,
    ),
    "natures_swiftness": SpellInfo(
        key="natures_swiftness",
        ru_name="Природная стремительность",
        en_name="Nature's Swiftness",
        spell_id=16188,
        rank_ids=(16188,),
        short="ПС",
        color="#4ade80",
        fallback_icon=136076,
    ),
    "mana_tide_totem": SpellInfo(
        key="mana_tide_totem",
        ru_name="Тотем прилива маны",
        en_name="Mana Tide Totem",
        spell_id=16190,
        rank_ids=(16190, 17354, 17359),
        short="ПрилМ",
        color="#60a5fa",
        fallback_icon=135861,
    ),
    "chain_heal": SpellInfo(
        key="chain_heal",
        ru_name="Цепное исцеление",
        en_name="Chain Heal",
        spell_id=1064,
        rank_ids=(1064, 10622, 10623),
        short="ЦХ",
        color="#34d399",
        fallback_icon=136042,
    ),
    "lesser_healing_wave": SpellInfo(
        key="lesser_healing_wave",
        ru_name="Малая волна исцеления",
        en_name="Lesser Healing Wave",
        spell_id=8004,
        rank_ids=(8004, 8008, 8010, 10466, 10467, 10468),
        short="МВИ",
        color="#86efac",
        fallback_icon=136043,
    ),
    "healing_wave": SpellInfo(
        key="healing_wave",
        ru_name="Волна исцеления",
        en_name="Healing Wave",
        spell_id=331,
        rank_ids=(331, 332, 547, 913, 939, 959, 8005, 10395, 10396, 25357),
        short="ВИ",
        color="#22c55e",
        fallback_icon=136052,
    ),
    "tidal_waves": SpellInfo(
        key="tidal_waves",
        ru_name="Приливные волны",
        en_name="Tidal Waves",
        spell_id=432041,
        rank_ids=(432041, 432042, 432233),
        short="Волны",
        color="#38bdf8",
        fallback_icon=252998,
    ),
    "cure_poison": SpellInfo(
        key="cure_poison",
        ru_name="Выведение яда",
        en_name="Cure Poison",
        spell_id=526,
        rank_ids=(526,),
        short="Яд",
        color="#4ade80",
        fallback_icon=136067,
    ),
    "cure_disease": SpellInfo(
        key="cure_disease",
        ru_name="Излечение болезни",
        en_name="Cure Disease",
        spell_id=2870,
        rank_ids=(2870,),
        short="Бол",
        color="#a3e635",
        fallback_icon=136083,
    ),
    "poison_cleansing_totem": SpellInfo(
        key="poison_cleansing_totem",
        ru_name="Тотем очищения от яда",
        en_name="Poison Cleansing Totem",
        spell_id=8166,
        rank_ids=(8166,),
        short="Т.Яд",
        color="#10b981",
        fallback_icon=136070,
    ),
    "disease_cleansing_totem": SpellInfo(
        key="disease_cleansing_totem",
        ru_name="Тотем очищения от болезней",
        en_name="Disease Cleansing Totem",
        spell_id=8170,
        rank_ids=(8170,),
        short="Т.Бол",
        color="#84cc16",
        fallback_icon=136025,
    ),
}

# Combined list of all shield spell IDs for the "Missing Shield" reminder
ALL_SHIELD_IDS: tuple[int, ...] = (
    SPELLS["lightning_shield"].rank_ids
    + SPELLS["water_shield"].rank_ids
    + SPELLS["earth_shield"].rank_ids
)

# Totem slots in WoW Classic / Forever API (GetTotemInfo 1..4)
TOTEM_SLOTS = (
    (1, "Огонь", (0.95, 0.35, 0.15, 1.0), "#f97316", 135825),
    (2, "Земля", (0.85, 0.62, 0.20, 1.0), "#d97706", 136108),
    (3, "Вода", (0.15, 0.72, 0.98, 1.0), "#38bdf8", 135861),
    (4, "Воздух", (0.65, 0.85, 1.00, 1.0), "#93c5fd", 136039),
)

# Pulsing / ticking totem spell IDs per slot (1=Fire, 2=Earth, 3=Water, 4=Air) -> period in seconds.
# Calibrated to WoW Forever 1.60.1 (Searing/Magma/Mana Spring/Healing Stream 2.0s, Mana Tide 3.0s, Tremor/Cleansing/WF 5.0s).
TOTEM_TICK_PERIODS_BY_SLOT: dict[int, dict[int, float]] = {
    1: {
        # Magma Totem (2.0s AoE pulse)
        8190: 2.0, 10585: 2.0, 10586: 2.0, 10587: 2.0,
        # Searing Totem (2.0s bolt in WoW Forever)
        3599: 2.0, 6363: 2.0, 6364: 2.0, 6365: 2.0, 10437: 2.0, 10438: 2.0,
    },
    2: {
        # Tremor Totem (5.0s pulse in WoW Forever)
        8143: 5.0,
        # Earthbind Totem (3.0s slow pulse)
        2484: 3.0,
        # Stoneclaw Totem (2.0s threat pulse)
        5730: 2.0, 6390: 2.0, 6391: 2.0, 6392: 2.0, 10427: 2.0, 10428: 2.0,
    },
    3: {
        # Healing Stream Totem (2.0s heal tick)
        5394: 2.0, 6375: 2.0, 6377: 2.0, 10462: 2.0, 10463: 2.0,
        # Mana Spring Totem (2.0s mana tick)
        5675: 2.0, 10495: 2.0, 10496: 2.0, 10497: 2.0,
        # Mana Tide Totem (3.0s mana tick)
        16190: 3.0, 17354: 3.0, 17359: 3.0,
        # Poison & Disease Cleansing Totems (5.0s dispel pulse)
        8166: 5.0,
        8170: 5.0,
    },
    4: {
        # Windfury Totem (5.0s buff refresh pulse)
        8512: 5.0, 10613: 5.0, 10614: 5.0,
    },
}

# Non-ticking totem spell IDs per slot so replacing a ticking totem stops the old tick bar immediately
TOTEM_NON_TICK_BY_SLOT: dict[int, tuple[int, ...]] = {
    1: (8184, 10537, 10538, 8227, 8249, 10526, 16387),
    2: (8071, 8154, 8155, 10406, 10407, 10408, 8075, 8160, 8161, 10442, 25361),
    3: (8181, 10478, 10479),
    4: (8177, 8835, 10627, 25359, 10595, 10600, 10601, 15107, 15111, 15112, 6495),
}

# Hard max duration (seconds) per ticking totem spell ID (buff totems last up to 5 min / 300s in WoW Forever)
TOTEM_MAX_DURATION_BY_SPELL: dict[int, int] = {
    # Fire: Magma 20s, Searing 55s
    8190: 20, 10585: 20, 10586: 20, 10587: 20,
    3599: 55, 6363: 55, 6364: 55, 6365: 55, 10437: 55, 10438: 55,
    # Earth: Tremor 300s, Earthbind 45s, Stoneclaw 15s
    8143: 300,
    2484: 45,
    5730: 15, 6390: 15, 6391: 15, 6392: 15, 10427: 15, 10428: 15,
    # Water: Healing Stream 300s, Mana Spring 300s, Mana Tide 12s, Cleansing 300s
    5394: 300, 6375: 300, 6377: 300, 10462: 300, 10463: 300,
    5675: 300, 10495: 300, 10496: 300, 10497: 300,
    16190: 12, 17354: 12, 17359: 12,
    8166: 300, 8170: 300,
    # Air: Windfury 300s
    8512: 300, 10613: 300, 10614: 300,
}

# All Shaman totem spell IDs -> (slot 1..4, effective range in yards, max duration sec) for Totem Range Radar
TOTEM_RADAR_SPELLS: dict[int, tuple[int, int, int]] = {
    # Fire (slot 1)
    8190: (1, 12, 20), 10585: (1, 12, 20), 10586: (1, 12, 20), 10587: (1, 12, 20),
    3599: (1, 25, 55), 6363: (1, 25, 55), 6364: (1, 25, 55), 6365: (1, 25, 55), 10437: (1, 25, 55), 10438: (1, 25, 55),
    8184: (1, 30, 300), 10537: (1, 30, 300), 10538: (1, 30, 300),
    8227: (1, 30, 300), 8249: (1, 30, 300), 10526: (1, 30, 300), 16387: (1, 30, 300),
    # Earth (slot 2)
    8143: (2, 30, 300),
    2484: (2, 15, 45),
    5730: (2, 15, 15), 6390: (2, 15, 15), 6391: (2, 15, 15), 6392: (2, 15, 15), 10427: (2, 15, 15), 10428: (2, 15, 15),
    8071: (2, 30, 300), 8154: (2, 30, 300), 8155: (2, 30, 300), 10406: (2, 30, 300), 10407: (2, 30, 300), 10408: (2, 30, 300),
    8075: (2, 30, 300), 8160: (2, 30, 300), 8161: (2, 30, 300), 10442: (2, 30, 300), 25361: (2, 30, 300),
    # Water (slot 3)
    5394: (3, 30, 300), 6375: (3, 30, 300), 6377: (3, 30, 300), 10462: (3, 30, 300), 10463: (3, 30, 300),
    5675: (3, 30, 300), 10495: (3, 30, 300), 10496: (3, 30, 300), 10497: (3, 30, 300),
    16190: (3, 30, 12), 17354: (3, 30, 12), 17359: (3, 30, 12),
    8166: (3, 30, 300), 8170: (3, 30, 300),
    8181: (3, 30, 300), 10478: (3, 30, 300), 10479: (3, 30, 300),
    # Air (slot 4)
    8512: (4, 30, 300), 10613: (4, 30, 300), 10614: (4, 30, 300),
    8177: (4, 30, 45),
    8835: (4, 30, 300), 10627: (4, 30, 300), 25359: (4, 30, 300),
    10595: (4, 30, 300), 10600: (4, 30, 300), 10601: (4, 30, 300),
    15107: (4, 30, 300), 15111: (4, 30, 300), 15112: (4, 30, 300),
}
