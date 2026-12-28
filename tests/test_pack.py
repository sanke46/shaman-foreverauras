"""Automated validation suite for ShamanForeverAuras codec, ruRU safety, schema and HUD layout."""

from __future__ import annotations

import re
import unittest
import zipfile
from pathlib import Path

import build
from src.builders import FOREVER_INTERNAL_VERSION, FOREVER_TOC_VERSION
from src.codec import decode_wa_string, encode_wa_string, stable_uid
from src.packs import PreviewItem, build_all_packs
from src.spells import ALL_SHAMAN_SPECS

# Real ForeverAuras Wago sample (wago.io/LF5o4UYi3 - Maelstrom DEEZ) cached during research
LF5_CACHE = Path("/tmp/lf5.txt")


class TestCodec(unittest.TestCase):
    def test_roundtrip_complex_lua_structures(self) -> None:
        sample = {
            "m": "d",
            "v": 2000,
            "s": "1.4.78",
            "d": {
                "id": "Шаман — Тест кириллицы",
                "uid": stable_uid("test_seed"),
                "neg_small": -150,
                "neg_big": -70000,
                "pos_small": 42,
                "pos_big": 408505,
                "float_val": 0.75,
                "flag_t": True,
                "flag_f": False,
                "arr": [1, 2, 3, "a", "repeated_long_string", "repeated_long_string"],
                "mixed": {1: {"a": 1}, 2: {"b": 2}, "disjunctive": "any", "activeTriggerMode": 1},
            },
        }
        encoded = encode_wa_string(sample)
        self.assertTrue(encoded.startswith("!WA:2!"))
        decoded = decode_wa_string(encoded)
        self.assertEqual(decoded, sample)

    def test_real_wago_lf5o4uyi3_roundtrip(self) -> None:
        if not LF5_CACHE.exists():
            self.skipTest("/tmp/lf5.txt not present")
        raw = LF5_CACHE.read_text(encoding="ascii").strip()
        decoded = decode_wa_string(raw)
        self.assertEqual(decoded["m"], "d")
        self.assertEqual(decoded["d"]["id"], "Maelstrom DEEZ")
        re_encoded = encode_wa_string(decoded)
        self.assertEqual(decode_wa_string(re_encoded), decoded)


class TestPackIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.written = build.build()
        cls.packs = build_all_packs()

    def test_all_five_packs_decode_and_match_schema(self) -> None:
        expected_keys = {
            "00_shaman_master_all_specs",
            "01_shaman_common",
            "02_shaman_elemental",
            "03_shaman_enhancement",
            "04_shaman_restoration",
        }
        self.assertEqual(set(self.packs.keys()), expected_keys)

        for key in expected_keys:
            txt_path = self.written[key]
            wa_str = txt_path.read_text(encoding="ascii")
            self.assertTrue(wa_str.startswith("!WA:2!"), key)
            self.assertNotIn("\n", wa_str, key)
            self.assertNotIn("\r", wa_str, key)

            decoded = decode_wa_string(wa_str)
            self.assertEqual(decoded["m"], "d", key)
            self.assertEqual(decoded["v"], 2000, key)

            all_auras = [decoded["d"], *decoded["c"]]
            ids = [a["id"] for a in all_auras]
            uids = [a["uid"] for a in all_auras]
            self.assertEqual(len(ids), len(set(ids)), f"Duplicate aura IDs in {key}")
            self.assertEqual(len(uids), len(set(uids)), f"Duplicate UIDs in {key}")

            for aura in all_auras:
                self.assertEqual(aura["tocversion"], FOREVER_TOC_VERSION, aura["id"])
                self.assertEqual(aura["internalVersion"], FOREVER_INTERNAL_VERSION, aura["id"])
                self.assertEqual(aura["load"]["class"]["single"], "SHAMAN", aura["id"])

                # Verify ruRU independence: triggers must NEVER use English spell names
                triggers = aura.get("triggers", {})
                if isinstance(triggers, list):
                    entries = triggers
                elif isinstance(triggers, dict):
                    entries = [triggers[k] for k in (1, 2, 3) if k in triggers]
                else:
                    entries = []
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    trig = entry.get("trigger", {})
                    t_type = trig.get("type")
                    t_event = trig.get("event")

                    if t_type == "spell" and t_event == "Cooldown Progress (Spell)":
                        self.assertIsInstance(
                            trig["spellName"],
                            int,
                            f"{aura['id']} must use numeric spellId for ruRU compatibility",
                        )
                    elif t_type == "secretAura":
                        self.assertEqual(triggers.get("activeTriggerMode"), 1, aura["id"])
                        dispel_types = trig.get("includeDispelTypes") or {}
                        if dispel_types:
                            for dt_key, dt_val in dispel_types.items():
                                self.assertIn(dt_key, ("Magic", "Curse", "Disease", "Poison", "Bleed", ""))
                                self.assertTrue(dt_val)
                        else:
                            self.assertTrue(trig.get("secretUseRankSpellIDs"), aura["id"])
                            rank_ids = trig.get("auraRankSpellIDs", [])
                            self.assertGreater(len(rank_ids), 0, aura["id"])
                            for rid in rank_ids:
                                self.assertRegex(str(rid), r"^\d+$", f"Non-numeric rank ID in {aura['id']}: {rid}")
                        self.assertNotIn("auranames", trig, f"English auranames found in {aura['id']}")
                        if trig.get("secretUseStacks"):
                            self.assertIn(trig.get("secretStacksOperator"), ("=", ">=", "<=", ">", "<"))
                    elif t_type == "spell" and t_event == "Totem":
                        self.assertIn(trig.get("totemType"), (1, 2, 3, 4))
                        self.assertFalse(trig.get("use_totemName"))

                # Validate forever_spec keys
                load = aura["load"]
                if load.get("use_forever_spec"):
                    spec_single = load["forever_spec"]["single"]
                    self.assertIn(spec_single, ALL_SHAMAN_SPECS, aura["id"])

    def test_deterministic_uids_across_rebuilds(self) -> None:
        first = self.written["00_shaman_master_all_specs"].read_text(encoding="ascii")
        build.build()
        second = self.written["00_shaman_master_all_specs"].read_text(encoding="ascii")
        self.assertEqual(first, second, "Rebuilding without edits must produce identical output & UIDs")

    def test_no_hud_bounding_box_overlaps_per_spec(self) -> None:
        _, master_preview = self.packs["00_shaman_master_all_specs"]

        def overlaps(a: PreviewItem, b: PreviewItem) -> bool:
            if a.overlay_allowed or b.overlay_allowed:
                return False
            ax1, ax2 = a.x - a.width / 2, a.x + a.width / 2
            ay1, ay2 = a.y - a.height / 2, a.y + a.height / 2
            bx1, bx2 = b.x - b.width / 2, b.x + b.width / 2
            by1, by2 = b.y - b.height / 2, b.y + b.height / 2
            return (ax1 < bx2) and (ax2 > bx1) and (ay1 < by2) and (ay2 > by1)

        for spec in ("elemental", "enhancement", "restoration"):
            visible = [p for p in master_preview if p.spec in ("common", spec)]
            for i in range(len(visible)):
                for j in range(i + 1, len(visible)):
                    a, b = visible[i], visible[j]
                    self.assertFalse(
                        overlaps(a, b),
                        f"Overlap in {spec}: {a.key} ({a.x},{a.y} {a.width}x{a.height}) "
                        f"vs {b.key} ({b.x},{b.y} {b.width}x{b.height})",
                    )

    def test_preview_html_and_portable_zip_bundle(self) -> None:
        for target_key in ("preview", "docs_index"):
            page_html = self.written[target_key].read_text(encoding="utf-8")
            # Offline self-contained check: no external http(s) script/css CDN links
            self.assertNotRegex(page_html, re.compile(r'<script[^>]+src=["\']https?://', re.I))
            self.assertNotRegex(page_html, re.compile(r'<link[^>]+href=["\']https?://', re.I))
            self.assertIn("COPY IMPORT STRING", page_html)
            for pack_key in build.PACK_META:
                self.assertIn(f'id="ta-{pack_key}"', page_html)
                self.assertIn("!WA:2!", page_html)

        self.assertTrue(self.written["docs_nojekyll"].exists())
        for pack_key in build.PACK_META:
            docs_txt = build.DOCS_PACKS_DIR / f"{pack_key}.txt"
            self.assertTrue(docs_txt.exists(), f"Missing docs pack file: {docs_txt}")

        zip_path = self.written["bundle_zip"]
        self.assertTrue(zip_path.exists())
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = set(zf.namelist())
            self.assertIn("ShamanForeverAuras/preview.html", names)
            self.assertIn("ShamanForeverAuras/IMPORT_GUIDE.txt", names)
            self.assertIn("ShamanForeverAuras/00_shaman_master_all_specs.txt", names)
            self.assertEqual(len(names), 7)

    def test_v1_4_clean_hud_requirements(self) -> None:
        master_str = self.written["00_shaman_master_all_specs"].read_text(encoding="ascii")
        decoded = decode_wa_string(master_str)
        by_id = {a["id"]: a for a in [decoded["d"], *decoded["c"]]}

        # 1. Rage of the Farseer hides when unlearned + lives inside centered dynamicgroup
        rage_cd = by_id["Энх КД: Ярость предсказателя"]
        self.assertTrue(rage_cd["load"]["use_spellknown"])
        self.assertEqual(rage_cd["load"]["spellknown"], 425336)
        self.assertFalse(rage_cd["load"]["use_exact_spellknown"])
        enh_row = by_id[rage_cd["parent"]]
        self.assertEqual(enh_row["regionType"], "dynamicgroup")
        self.assertEqual(enh_row["grow"], "HORIZONTAL")

        # 2. Maelstrom Weapon pips & center Lightning icon removed
        for i in range(1, 6):
            self.assertNotIn(f"Энх Водоворот: Заряд {i}", by_id)
        self.assertNotIn("Энх Водоворот: 5 СТАКОВ (МОЛНИЯ!)", by_id)

        # 3. Missing Shield & Totem Radar removed
        self.assertNotIn("Напоминание: Нет Щита", by_id)
        self.assertNotIn("Общее: Радар дистанции тотемов", by_id)

        # 4. Utility bar: Tremor, Ghost Wolf & Totemic Recall removed;
        #    Stoneform (20594), Stoneclaw (5730), Mana Tide (16190) present with use_spellknown=True
        self.assertNotIn("Утилити: Тотем трепета", by_id)
        self.assertNotIn("Утилити: Призрачный волк", by_id)
        self.assertNotIn("Утилити: Возвращение тотемов", by_id)
        for name, expected_id in (
            ("Утилити: Каменная форма", 20594),
            ("Утилити: Тотем каменного когтя", 5730),
            ("Утилити: Тотем прилива маны", 16190),
        ):
            aura = by_id[name]
            self.assertTrue(aura["load"]["use_spellknown"])
            self.assertEqual(aura["load"]["spellknown"], expected_id)
        self.assertNotIn("Рестор КД: Тотем прилива маны", by_id)

        # 5. 4 Totem presence icons have NO duration timer & NO cooldown swipe; 4 drift-free tick bars kept
        for elem in ("Огонь", "Земля", "Вода", "Воздух"):
            totem_icon = by_id[f"Тотем: {elem}"]
            self.assertFalse(totem_icon["cooldown"])
            self.assertFalse(totem_icon["cooldownSwipe"])
            self.assertFalse(any(sr.get("type") == "subtext" for sr in totem_icon["subRegions"]))

            tick_bar = by_id[f"Тик тотема: {elem}"]
            self.assertEqual(tick_bar["regionType"], "aurabar")
            self.assertTrue(tick_bar["inverse"])
            code = tick_bar["triggers"][1]["trigger"]["custom"]
            self.assertIn("st == 0", code)
            self.assertIn("dur == 0", code)
            self.assertIn("aura_env.namePeriods", code)

        # 6. Swing Timer MH (common, 14px, timer) + OH (Enhancement)
        mh = by_id["Общее: Тик автоатак (Правая рука)"]
        self.assertGreaterEqual(mh["height"], 14)
        self.assertTrue(any(sr.get("text_text") == "%p" for sr in mh["subRegions"]))
        oh = by_id["Энх: Тик автоатак (Левая рука / OH)"]
        self.assertEqual(oh["triggers"][1]["trigger"]["swingType"], 1)

        # 7. Smart Stoneform (v1.5.0):
        #    - Utility icon glows ONLY when ready + HP <= 40% + in combat (no idle ready_glow)
        #    - Right-side combat dispel alert fires ONLY on Poison/Disease/Bleed AND Stoneform off cooldown
        sf_cd = by_id["Утилити: Каменная форма"]
        self.assertEqual(sf_cd["triggers"][2]["trigger"]["event"], "Health")
        self.assertEqual(sf_cd["triggers"][3]["trigger"]["event"], "Conditions")
        self.assertTrue(sf_cd["triggers"][3]["trigger"]["use_incombat"])
        hp_conds = [
            c for c in sf_cd["conditions"]
            if any(ch.get("variable") == "percenthealth" and ch.get("value") == "40" for ch in c["check"].get("checks", []))
        ]
        self.assertEqual(len(hp_conds), 1)

        sf_alert = by_id["Сигнал: Каменная форма (Снять дебафф)"]
        self.assertEqual(sf_alert["load"]["spellknown"], 20594)
        self.assertTrue(sf_alert["load"]["use_spellknown"])
        self.assertEqual(sf_alert["triggers"]["disjunctive"], "all")
        self.assertEqual(
            sf_alert["triggers"][1]["trigger"]["includeDispelTypes"],
            {"Poison": True, "Disease": True, "Bleed": True},
        )
        self.assertEqual(sf_alert["triggers"][2]["trigger"]["spellName"], 20594)
        self.assertEqual(sf_alert["triggers"][2]["trigger"]["genericShowOn"], "showOnReady")


if __name__ == "__main__":
    unittest.main()
