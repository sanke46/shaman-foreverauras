#!/usr/bin/env python3
"""Build all Shaman ForeverAuras !WA:2! strings, Wago-style web page (docs/index.html & dist/preview.html), and portable ZIP."""

from __future__ import annotations

import html
import json
import zipfile
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from src.builders import FOREVER_ADDON_VERSION, FOREVER_TOC_VERSION
from src.codec import encode_wa_string
from src.packs import PreviewItem, build_all_packs

ROOT_DIR = Path(__file__).resolve().parent
DIST_DIR = ROOT_DIR / "dist"
DOCS_DIR = ROOT_DIR / "docs"
DOCS_PACKS_DIR = DOCS_DIR / "packs"

PACK_VERSION = "v1.2.0"
AUTHOR_NAME = "sanke46"

PACK_META: dict[str, tuple[str, str]] = {
    "00_shaman_master_all_specs": (
        "Мастер-пак: Шаман — Все 3 спека (Рекомендуется)",
        "Одна строка импорта: Общее + Стихии + Совершенствование + Исцеление с автопереключением по спеку.",
    ),
    "01_shaman_common": (
        "Только Общее (Мана + FSR, Тотемы, Напоминания, Утилити)",
        "Базовый слой, работающий во всех 3 специализациях шамана.",
    ),
    "02_shaman_elemental": (
        "Только Стихии (Элем)",
        "Выброс лавы, Кольцо огня, ЦМ, шоки, ДоТ Огненного шока на цели, Ясность мысли и Покорение стихий.",
    ),
    "03_shaman_enhancement": (
        "Только Совершенствование (Энх)",
        "5 стаков Оружия Водоворота + крупный сигнал со звуком на 5, Swing Timer, Шквал, Удар бури, Ярость предсказателя.",
    ),
    "04_shaman_restoration": (
        "Только Исцеление (Рестор)",
        "Быстрина, Природная стремительность, Прилив маны, Приливные волны, Водный/Земляной щит и 4 диспела.",
    ),
}

IMPORT_GUIDE_TEXT = f"""ШАМАН HUD ДЛЯ FOREVERAURAS (WoW Forever 1.60.1 / ForeverAuras {FOREVER_ADDON_VERSION})
=======================================================================

КАК УСТАНОВИТЬ НА ИГРОВОМ КОМПЬЮТЕРЕ:
1. Убедитесь, что установлен аддон ForeverAuras (версия 1.4.71+, рекомендуется {FOREVER_ADDON_VERSION}).
2. Включите Blizzard Cooldown Manager в игре (обязательно для баффов и проков в бою!):
   - Настройки игры -> Улучшение игрового процесса (Gameplay Enhancement) -> Cooldown Manager
   - Или введите в чат команду: /cdm
3. Откройте сайт https://sanke46.github.io/shaman-foreverauras/ (или локальный preview.html)
   и нажмите кнопку "COPY IMPORT STRING".
   Либо откройте файл 00_shaman_master_all_specs.txt в Блокноте -> Ctrl+A -> Ctrl+C.
4. В игре введите /fa -> нажмите "Импорт" -> Ctrl+V -> подтвердите импорт.

КАК ОБНОВЛЯТЬ ПАК ПОСЛЕ ПРАВОК:
- У каждой ауры стабильный UID: при повторном импорте ForeverAuras предложит
  обновить существующий пак на месте, сохранив ваши ручные сдвиги.
"""


def _render_wago_html(
    encoded_packs: dict[str, str],
    leaf_counts: dict[str, int],
    master_preview: list[PreviewItem],
    is_site: bool = True,
) -> str:
    preview_json = json.dumps([asdict(p) for p in master_preview], ensure_ascii=False)
    master_len = len(encoded_packs["00_shaman_master_all_specs"])
    master_auras = leaf_counts["00_shaman_master_all_specs"]
    build_date = datetime.now().strftime("%d.%m.%Y")

    packs_cards: list[str] = []
    for pack_key, (title, desc) in PACK_META.items():
        wa_str = encoded_packs[pack_key]
        is_master = pack_key == "00_shaman_master_all_specs"
        txt_href = f"packs/{pack_key}.txt" if is_site else f"{pack_key}.txt"
        packs_cards.append(
            f"""
            <div class="subpack-card {'is-master' if is_master else ''}">
              <div class="subpack-top">
                <div>
                  <div class="subpack-title">{html.escape(title)}</div>
                  <div class="subpack-desc">{html.escape(desc)}</div>
                  <div class="subpack-meta">{leaf_counts[pack_key]} аур • {len(wa_str):,} симв. • {pack_key}.txt</div>
                </div>
                <div class="subpack-btns">
                  <button class="wago-pill small" onclick="copyPack('{pack_key}', this)">
                    <span class="pill-icon" aria-hidden="true">
                      <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>
                    </span>
                    <span class="pill-label">COPY IMPORT STRING</span>
                  </button>
                  <button class="btn-ghost" onclick="toggleBox('{pack_key}')">Строка</button>
                  <a class="btn-ghost" href="{txt_href}" download="{pack_key}.txt">.txt</a>
                </div>
              </div>
              <textarea id="ta-{pack_key}" class="wa-box" readonly rows="3">{html.escape(wa_str)}</textarea>
            </div>
            """
        )

    cards_joined = "\n".join(packs_cards)

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Шаман HUD (3 спека) — ForeverAuras • WoW Forever 1.60.1</title>
<style>
  :root {{
    --bg: #181818;
    --card: #262626;
    --card-2: #2f2f2f;
    --border: #3a3a3a;
    --text: #ececec;
    --muted: #a3a3a3;
    --wago-red: #c1272d;
    --wago-red-hover: #d83138;
    --shaman-blue: #1a8cff;
    --shaman-bg: rgba(0, 112, 221, 0.16);
    --ok: #22c55e;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    line-height: 1.45;
  }}
  .page {{
    max-width: 1080px;
    margin: 0 auto;
    padding: 22px 16px 56px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid #323232;
    border-radius: 4px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.45);
  }}
  /* Top Wago Header Card */
  .wago-header {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 18px 22px;
    margin-bottom: 14px;
  }}
  .wago-title {{
    margin: 0;
    font-size: 22px;
    font-weight: 700;
    color: #fff;
  }}
  .wago-sub {{
    margin-top: 5px;
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    letter-spacing: 0.4px;
  }}
  .wago-sub .tag-fa {{ color: #d4d4d4; text-transform: uppercase; }}
  /* Signature Wago COPY IMPORT STRING pill */
  .wago-pill-wrap {{
    display: inline-flex;
    align-items: center;
    border: 2px solid var(--wago-red);
    border-radius: 999px;
    background: #2c2c2c;
    overflow: hidden;
    transition: border-color 0.15s ease, background 0.15s ease, transform 0.08s ease;
  }}
  .wago-pill-wrap:hover {{
    border-color: var(--wago-red-hover);
    background: #353535;
  }}
  .wago-pill-wrap.copied {{
    border-color: var(--ok);
    background: rgba(34, 197, 94, 0.18);
  }}
  .wago-pill {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 11px 18px 11px 20px;
    background: transparent;
    border: none;
    color: #f3f3f3;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.6px;
    cursor: pointer;
    text-transform: uppercase;
  }}
  .wago-pill.small {{
    padding: 8px 14px;
    font-size: 12px;
    border: 2px solid var(--wago-red);
    border-radius: 999px;
    background: #2c2c2c;
  }}
  .wago-pill.small:hover {{ background: #383838; border-color: var(--wago-red-hover); }}
  .wago-pill.small.copied {{ border-color: var(--ok); background: rgba(34,197,94,0.2); }}
  .pill-icon {{ display: inline-flex; align-items: center; }}
  .wago-help-btn {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    margin-right: 6px;
    border-radius: 50%;
    border: none;
    background: #dcdcdc;
    color: #1f1f1f;
    font-weight: 900;
    font-size: 16px;
    cursor: pointer;
  }}
  .wago-help-btn:hover {{ background: #fff; }}
  /* Meta Card */
  .wago-meta {{
    padding: 16px 22px;
    margin-bottom: 18px;
  }}
  .meta-row {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 24px;
    margin-bottom: 14px;
  }}
  .avatar {{
    width: 44px;
    height: 44px;
    border-radius: 6px;
    background: radial-gradient(circle at 30% 30%, #38bdf8, #0070dd 65%, #0b254a);
    border: 1px solid #4fa3ff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .meta-block .line1 {{ font-weight: 600; font-size: 14px; color: #f0f0f0; }}
  .meta-block .line2 {{ font-size: 13px; color: var(--muted); margin-top: 2px; }}
  .badges-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}
  .class-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 11px;
    border-radius: 4px;
    border: 1px solid #3c3c3c;
    background: #1d1d1d;
    color: var(--shaman-blue);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.12s ease, border-color 0.12s ease;
  }}
  .class-badge:hover {{ background: #262e3a; border-color: var(--shaman-blue); }}
  .class-badge.active {{
    background: var(--shaman-bg);
    border-color: var(--shaman-blue);
    color: #60b5ff;
  }}
  /* Main Two-Column Wago Body */
  .wago-body {{
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: 18px;
    align-items: start;
  }}
  @media (max-width: 780px) {{
    .wago-body {{ grid-template-columns: 1fr; }}
  }}
  .side-nav {{
    display: flex;
    flex-direction: column;
    gap: 2px;
  }}
  .nav-btn {{
    text-align: left;
    padding: 11px 14px;
    border: none;
    background: transparent;
    color: #d0d0d0;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.4px;
    text-transform: uppercase;
    cursor: pointer;
    border-radius: 2px;
  }}
  .nav-btn:hover {{ background: #262626; color: #fff; }}
  .nav-btn.active {{
    background: var(--wago-red);
    color: #fff;
  }}
  .content-panel {{
    padding: 18px 20px;
  }}
  .tab-pane {{ display: none; }}
  .tab-pane.active {{ display: block; }}
  /* Help banner */
  .help-drawer {{
    display: none;
    background: #1e2430;
    border: 1px solid #3b4f73;
    border-left: 4px solid var(--shaman-blue);
    border-radius: 4px;
    padding: 12px 16px;
    margin-bottom: 16px;
    font-size: 13px;
  }}
  .help-drawer.open {{ display: block; }}
  .help-drawer code {{
    background: #11151d;
    padding: 2px 6px;
    border-radius: 3px;
    color: #7dd3fc;
  }}
  /* HUD Stage */
  .hud-toolbar {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    margin-bottom: 12px;
  }}
  .spec-btn {{
    padding: 7px 13px;
    border-radius: 4px;
    border: 1px solid var(--border);
    background: #1d1d1d;
    color: #d4d4d4;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }}
  .spec-btn.active {{
    background: #0070dd;
    border-color: #38bdf8;
    color: #fff;
  }}
  .mw-control {{
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: #d4d4d4;
    background: #1d1d1d;
    padding: 5px 10px;
    border-radius: 4px;
    border: 1px solid var(--border);
  }}
  .stage {{
    position: relative;
    width: 100%;
    max-width: 660px;
    height: 368px;
    margin: 0 auto;
    background:
      radial-gradient(circle at 50% 50%, rgba(0,112,221,0.14), transparent 65%),
      repeating-linear-gradient(0deg, rgba(255,255,255,0.025) 0 1px, transparent 1px 24px),
      repeating-linear-gradient(90deg, rgba(255,255,255,0.025) 0 1px, transparent 1px 24px),
      #12151c;
    border: 1px solid #353b47;
    border-radius: 6px;
    overflow: hidden;
  }}
  .hud-item {{
    position: absolute;
    transform: translate(-50%, -50%);
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-weight: 700;
    font-size: 11px;
    color: #fff;
    border-radius: 3px;
    border: 2px solid rgba(0,0,0,0.88);
    text-shadow: 0 1px 2px #000;
    user-select: none;
    transition: transform 0.1s ease, opacity 0.15s ease;
  }}
  .hud-item:hover {{ transform: translate(-50%, -50%) scale(1.06); z-index: 40 !important; }}
  .hud-item.kind-bar {{ justify-content: space-between; padding: 0 8px; }}
  .hud-item.kind-fsr {{ border: none; border-radius: 2px; font-size: 0; box-shadow: 0 0 8px rgba(250,204,21,0.9); z-index: 15; }}
  .hud-item.kind-swing {{ border-width: 1px; font-size: 10px; justify-content: space-between; padding: 0 7px; }}
  .hud-item.kind-tick {{ border-width: 1px; font-size: 0; border-radius: 1px; box-shadow: 0 0 6px rgba(255,255,255,0.35); }}
  .hud-item.kind-radar {{
    background: rgba(15, 23, 42, 0.90) !important;
    border: 1px solid #334155;
    border-radius: 5px;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    padding: 5px 8px;
    font-size: 10px;
    line-height: 1.35;
    text-align: left;
  }}
  .hud-item.kind-pip {{ border-width: 1px; font-size: 9px; border-radius: 2px; }}
  .hud-item.kind-pip.off {{ opacity: 0.16; filter: grayscale(1); }}
  .hud-item.kind-alert {{ box-shadow: 0 0 14px rgba(239,68,68,0.85); border-color: #ef4444; }}
  .hud-item.kind-proc.mw5 {{ box-shadow: 0 0 22px rgba(6,182,212,0.95); border-color: #22d3ee; font-size: 12px; }}
  .hud-item.kind-proc.mw5.off {{ opacity: 0.12; box-shadow: none; }}
  .hud-item.kind-dot {{ border-color: #f97316; }}
  .tooltip-bar {{
    text-align: center;
    margin-top: 10px;
    min-height: 20px;
    font-size: 13px;
    color: #7dd3fc;
  }}
  .desc-copy {{
    margin-top: 16px;
    padding-top: 14px;
    border-top: 1px solid var(--border);
    font-size: 14px;
    color: #d4d4d4;
  }}
  .desc-copy ul {{ margin: 8px 0 0 18px; padding: 0; }}
  .desc-copy li {{ margin-bottom: 6px; }}
  /* Subpacks list */
  .subpack-card {{
    background: #1f1f1f;
    border: 1px solid #353535;
    border-radius: 4px;
    padding: 14px 16px;
    margin-bottom: 12px;
  }}
  .subpack-card.is-master {{
    border-color: var(--wago-red);
    background: #231d1e;
  }}
  .subpack-top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 12px;
    align-items: center;
  }}
  .subpack-title {{ font-weight: 700; font-size: 15px; color: #fff; }}
  .subpack-desc {{ font-size: 13px; color: var(--muted); margin-top: 3px; }}
  .subpack-meta {{ font-size: 12px; color: #8c8c8c; margin-top: 4px; font-family: ui-monospace, monospace; }}
  .subpack-btns {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .btn-ghost {{
    padding: 7px 11px;
    border-radius: 4px;
    border: 1px solid #444;
    background: #2a2a2a;
    color: #e0e0e0;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    cursor: pointer;
  }}
  .btn-ghost:hover {{ background: #383838; color: #fff; }}
  .wa-box {{
    display: none;
    width: 100%;
    margin-top: 10px;
    padding: 8px;
    background: #111;
    color: #cfcfcf;
    border: 1px solid #3f3f3f;
    border-radius: 4px;
    font-family: ui-monospace, monospace;
    font-size: 11px;
  }}
  .wa-box.open {{ display: block; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 8px 10px; border-bottom: 1px solid #343434; text-align: left; }}
  th {{ background: #1e1e1e; color: var(--muted); font-weight: 600; }}
  .toast {{
    position: fixed;
    bottom: 22px;
    right: 22px;
    background: #14532d;
    border: 1px solid var(--ok);
    color: #ecfdf5;
    padding: 12px 18px;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 600;
    box-shadow: 0 8px 24px rgba(0,0,0,0.55);
    opacity: 0;
    transform: translateY(12px);
    pointer-events: none;
    transition: opacity 0.2s ease, transform 0.2s ease;
    z-index: 999;
  }}
  .toast.show {{ opacity: 1; transform: translateY(0); }}
</style>
</head>
<body>
<div class="page">
  <!-- TOP WAGO HEADER CARD -->
  <div class="card wago-header">
    <div>
      <h1 class="wago-title">Шаман HUD — Все 3 спека (ruRU)</h1>
      <div class="wago-sub">
        <span>{PACK_VERSION}</span>
        <span class="tag-fa">FOREVERAURAS</span>
        <span>WoW Forever 1.60.1 (Interface {FOREVER_TOC_VERSION})</span>
      </div>
    </div>
    <div id="main-pill-wrap" class="wago-pill-wrap">
      <button class="wago-pill" onclick="copyMainPack(this)">
        <span class="pill-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>
        </span>
        <span class="pill-label">COPY IMPORT STRING</span>
      </button>
      <button class="wago-help-btn" title="Как импортировать в игру?" onclick="toggleHelp()">?</button>
    </div>
  </div>

  <!-- HELP DRAWER -->
  <div id="help-drawer" class="help-drawer">
    <strong>Как установить в WoW Forever (3 шага):</strong><br/>
    1. Включите <strong>Blizzard Cooldown Manager</strong>: в игре <code>/cdm</code> (или Настройки → Улучшение игрового процесса → Cooldown Manager) — обязательно для работы проков и ДоТов в бою.<br/>
    2. Нажмите <strong>COPY IMPORT STRING</strong> выше (скопируется мастер-пак на все 3 спека, {master_len:,} символов).<br/>
    3. В игре введите <code>/fa</code> → <strong>Импорт</strong> → <code>Ctrl+V</code> → подтвердите. Слои переключаются сами при смене спека!
  </div>

  <!-- META CARD -->
  <div class="card wago-meta">
    <div class="meta-row">
      <div class="avatar" title="Shaman">
        <svg viewBox="0 0 24 24" width="26" height="26" fill="#fff"><path d="M13 2L3 14h7l-1 8 10-12h-7l1-8z"/></svg>
      </div>
      <div class="meta-block">
        <div class="line1">Создано для {AUTHOR_NAME}</div>
        <div class="line2">{build_date} [1.60.1 - WoW Forever • ForeverAuras {FOREVER_ADDON_VERSION}]</div>
      </div>
      <div class="meta-block">
        <div class="line1">{master_auras} аур • 4 модуля</div>
        <div class="line2">100% числовые Spell ID (ruRU) • Стабильные UID</div>
      </div>
    </div>
    <div class="badges-row">
      <button class="class-badge" onclick="openHudSpec('enhancement')" title="Показать Энха">⚡ Shaman</button>
      <button id="badge-elemental" class="class-badge" onclick="openHudSpec('elemental')">🔥 Elemental (Стихии)</button>
      <button id="badge-enhancement" class="class-badge active" onclick="openHudSpec('enhancement')">🌩 Enhancement (Совершенствование)</button>
      <button id="badge-restoration" class="class-badge" onclick="openHudSpec('restoration')">💧 Restoration (Исцеление)</button>
    </div>
  </div>

  <!-- TWO-COLUMN WAGO BODY -->
  <div class="wago-body">
    <nav class="side-nav">
      <button class="nav-btn active" onclick="openTab('tab-desc', this)">Описание и HUD</button>
      <button class="nav-btn" onclick="openTab('tab-packs', this)">Отдельные спеки (5)</button>
      <button class="nav-btn" onclick="openTab('tab-spells', this)">Состав и Spell ID</button>
      <button class="nav-btn" onclick="openTab('tab-install', this)">Как установить</button>
    </nav>

    <main class="card content-panel">
      <!-- TAB 1: DESCRIPTION & HUD PREVIEW -->
      <section id="tab-desc" class="tab-pane active">
        <div class="hud-toolbar">
          <button id="sbtn-enhancement" class="spec-btn active" onclick="setSpec('enhancement')">Совершенствование</button>
          <button id="sbtn-elemental" class="spec-btn" onclick="setSpec('elemental')">Стихии</button>
          <button id="sbtn-restoration" class="spec-btn" onclick="setSpec('restoration')">Исцеление</button>
          <div id="mw-box" class="mw-control">
            <label for="mw-range">Водоворот: <strong id="mw-val">5</strong>/5</label>
            <input id="mw-range" type="range" min="0" max="5" value="5" oninput="setMw(this.value)" />
          </div>
        </div>

        <div id="stage" class="stage"></div>
        <div id="tooltip" class="tooltip-bar">Наведите на любой элемент HUD, чтобы увидеть Spell ID и назначение</div>

        <div class="desc-copy">
          <strong>Что внутри единого пака «Шаман HUD» ({PACK_VERSION}):</strong>
          <ul>
            <li><strong>Общее (все 3 спека):</strong> заметный <strong>Тик автоатак</strong> (14px с таймером и искрой), полоса маны + 5-секундное правило (FSR), <strong>4 тотема + полоски их тиков</strong> (мгновенно исчезают вместе с тотемом), <strong>Радар дистанции тотемов справа</strong> (зелёный в радиусе / жёлтый край / красный «ОТОШЁЛ!»), чистое напоминание <strong>«Щит!»</strong> (полностью убирается при Водном / Молний / Земляном щите), напоминание о Чарке оружия, и 6 боевых утилит (без Волка и Возвращения).</li>
            <li><strong>Совершенствование (Энх):</strong> <strong>5/5 пипов Оружия Водоворота</strong> (<code>408505</code>) + яркая чистая <strong>иконка Молнии</strong> (без чёрной шторки, мелкий таймер под иконкой, цифра <code>5</code> в углу, свечение и звук <code>Empowered.ogg</code>), полоска Левой руки (OH для дуалов), авто-центрированный ряд КД (невыученная <em>Ярость предсказателя</em> скрывается без пустой клетки!), Шквал, Удар бури и дебаффы на цели.</li>
            <li><strong>Стихии (Элем):</strong> авто-центрированный ряд КД (Выброс лавы с Ready Glow, Кольцо огня, ЦМ, шоки, Покорение стихий), ДоТ Огненного шока на цели, Ясность мысли, Опустошение стихий.</li>
            <li><strong>Исцеление (Рестор):</strong> авто-центрированный ряд КД (Быстрина, Природная стремительность, Прилив маны, Цепное исцеление, волны), Приливные волны, ХоТ Быстрины на цели и блок 2×2 диспелов.</li>
            <li><strong>Совместимость с ruRU и боем:</strong> все триггеры работают строго по числовым <code>spellId</code> и через Modern Auras (<code>secretAura</code> / Blizzard CDM).</li>
          </ul>
        </div>
      </section>

      <!-- TAB 2: INDIVIDUAL PACKS -->
      <section id="tab-packs" class="tab-pane">
        <p style="margin-top:0;color:var(--muted);font-size:13px;">
          Кнопка <strong>COPY IMPORT STRING</strong> в самом верху страницы копирует <strong>Мастер-пак (все 3 спека)</strong>. Ниже можно скопировать или скачать любой модуль отдельно:
        </p>
        {cards_joined}
      </section>

      <!-- TAB 3: SPELL TABLE -->
      <section id="tab-spells" class="tab-pane">
        <div class="hud-toolbar">
          <button id="tbtn-enhancement" class="spec-btn active" onclick="setSpec('enhancement')">Совершенствование</button>
          <button id="tbtn-elemental" class="spec-btn" onclick="setSpec('elemental')">Стихии</button>
          <button id="tbtn-restoration" class="spec-btn" onclick="setSpec('restoration')">Исцеление</button>
        </div>
        <table>
          <thead><tr><th>Элемент</th><th>Слой</th><th>Тип</th><th>Spell ID</th><th>Описание</th></tr></thead>
          <tbody id="spec-table"></tbody>
        </table>
      </section>

      <!-- TAB 4: INSTALL GUIDE -->
      <section id="tab-install" class="tab-pane">
        <h3 style="margin-top:0;">Установка в WoW Forever (ruRU)</h3>
        <ol style="padding-left:20px;line-height:1.7;">
          <li>Установите аддон <strong>ForeverAuras</strong> (версия <code>1.4.71+</code>, актуальная <code>{FOREVER_ADDON_VERSION}</code>).</li>
          <li>Включите <strong>Blizzard Cooldown Manager</strong> в настройках игры (<code>/cdm</code> → Улучшение игрового процесса → Cooldown Manager). Это требование Secret API WoW Forever для отображения баффов, проков и ДоТов в бою.</li>
          <li>Нажмите красную кнопку <strong>COPY IMPORT STRING</strong> вверху этой страницы.</li>
          <li>В игре введите <code>/fa</code> → нажмите <strong>Импорт</strong> → вставьте строку (<code>Ctrl+V</code>) → подтвердите импорт.</li>
          <li>Если захотите подвинуть весь HUD вверх/вниз — в <code>/fa</code> выберите корневую группу <em>«Шаман HUD — Все спеки (WoW Forever)»</em> и измените координату <strong>Y</strong>.</li>
        </ol>
        <p style="color:var(--muted);font-size:13px;">
          При повторном импорте обновлённой версии с этого сайта ForeverAuras распознает стабильные <code>uid</code> и обновит ауры на месте без дублей.
        </p>
      </section>
    </main>
  </div>
</div>

<div id="toast" class="toast">Скопировано! Вставьте в игре: /fa → Импорт → Ctrl+V</div>

<script>
const ITEMS = {preview_json};
let currentSpec = 'enhancement';
let mwStacks = 5;
let toastTimer = null;

function showToast(msg) {{
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 2600);
}}

function toggleHelp() {{
  document.getElementById('help-drawer').classList.toggle('open');
}}

function openTab(tabId, btn) {{
  document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById(tabId).classList.add('active');
  if (btn) btn.classList.add('active');
}}

function openHudSpec(spec) {{
  setSpec(spec);
  const firstNav = document.querySelector('.nav-btn');
  openTab('tab-desc', firstNav);
}}

function setSpec(spec) {{
  currentSpec = spec;
  ['enhancement', 'elemental', 'restoration'].forEach(s => {{
    const active = (s === spec);
    const b1 = document.getElementById('sbtn-' + s);
    const b2 = document.getElementById('tbtn-' + s);
    const badge = document.getElementById('badge-' + s);
    if (b1) b1.classList.toggle('active', active);
    if (b2) b2.classList.toggle('active', active);
    if (badge) badge.classList.toggle('active', active);
  }});
  document.getElementById('mw-box').style.display = (spec === 'enhancement') ? 'flex' : 'none';
  render();
}}

function setMw(val) {{
  mwStacks = Number(val);
  document.getElementById('mw-val').textContent = String(mwStacks);
  render();
}}

function escapeHtml(s) {{
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}}

function render() {{
  const stage = document.getElementById('stage');
  const tbody = document.getElementById('spec-table');
  stage.innerHTML = '';
  tbody.innerHTML = '';

  const visible = ITEMS.filter(it => it.spec === 'common' || it.spec === currentSpec);
  const cx = 300;
  const cy = 200;

  for (const it of visible) {{
    const el = document.createElement('div');
    el.className = 'hud-item kind-' + it.kind;
    if (it.key === 'enh_mw_5_icon') {{
      el.classList.add('mw5');
      if (mwStacks < 5) el.classList.add('off');
    }}
    if (it.kind === 'pip') {{
      const idx = Number(it.short);
      if (idx > mwStacks) el.classList.add('off');
    }}
    el.style.left = (cx + it.x) + 'px';
    el.style.top = (cy - it.y) + 'px';
    el.style.width = it.width + 'px';
    el.style.height = it.height + 'px';
    el.style.background = it.kind === 'bar'
      ? 'linear-gradient(90deg, ' + it.color + ' 78%, rgba(10,14,24,0.9) 78%)'
      : (it.kind === 'swing'
        ? 'linear-gradient(90deg, ' + it.color + ' 62%, rgba(10,14,24,0.9) 62%)'
        : it.color + 'cc');

    if (it.kind === 'bar') {{
      el.innerHTML = '<span>4.2k</span><span>78%</span>';
    }} else if (it.kind === 'swing' && it.height >= 12) {{
      el.innerHTML = '<span>Автоатака</span><span>2.4</span>';
    }} else if (it.kind === 'radar') {{
      el.innerHTML = '<span style="color:#22c55e">● Огонь: 11м</span><span style="color:#facc15">● Земля: 26/30м</span><span style="color:#ef4444">● Вода: ОТОШЁЛ!</span>';
    }} else if (it.kind === 'fsr' || it.kind === 'tick') {{
      el.textContent = '';
    }} else {{
      el.textContent = it.short;
    }}

    el.addEventListener('mouseenter', () => {{
      const sid = it.spell_id ? (' • Spell ID: ' + it.spell_id) : '';
      document.getElementById('tooltip').textContent = it.label + sid + ' — ' + it.note;
    }});
    stage.appendChild(el);

    const tr = document.createElement('tr');
    const specRu = {{ common: 'Общее', elemental: 'Стихии', enhancement: 'Совершенств.', restoration: 'Исцеление' }}[it.spec] || it.spec;
    tr.innerHTML =
      '<td><strong>' + escapeHtml(it.label) + '</strong></td>' +
      '<td>' + specRu + '</td>' +
      '<td>' + escapeHtml(it.kind) + '</td>' +
      '<td>' + (it.spell_id ? it.spell_id : '—') + '</td>' +
      '<td>' + escapeHtml(it.note) + '</td>';
    tbody.appendChild(tr);
  }}
}}

function toggleBox(packKey) {{
  document.getElementById('ta-' + packKey).classList.toggle('open');
}}

async function writeClipboard(text, fallbackTa) {{
  if (navigator.clipboard && window.isSecureContext) {{
    try {{
      await navigator.clipboard.writeText(text);
      return true;
    }} catch (e) {{ /* fallback below */ }}
  }}
  const ta = fallbackTa || document.createElement('textarea');
  let ephemeral = !fallbackTa;
  let wasOpen = false;
  if (ephemeral) {{
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
  }} else {{
    wasOpen = ta.classList.contains('open');
    ta.classList.add('open');
  }}
  ta.focus();
  ta.select();
  ta.setSelectionRange(0, text.length);
  let ok = false;
  try {{ ok = document.execCommand('copy'); }} catch (e) {{ ok = false; }}
  if (ephemeral) {{
    document.body.removeChild(ta);
  }} else if (!wasOpen && ok) {{
    ta.classList.remove('open');
  }}
  return ok;
}}

async function copyMainPack(btn) {{
  const ta = document.getElementById('ta-00_shaman_master_all_specs');
  const ok = await writeClipboard(ta.value, null);
  const wrap = document.getElementById('main-pill-wrap');
  const label = btn.querySelector('.pill-label');
  if (ok) {{
    wrap.classList.add('copied');
    label.textContent = 'COPIED! ВСТАВЬТЕ В /fa';
    showToast('Мастер-пак скопирован! В игре: /fa → Импорт → Ctrl+V');
    setTimeout(() => {{
      wrap.classList.remove('copied');
      label.textContent = 'COPY IMPORT STRING';
    }}, 2400);
  }} else {{
    openTab('tab-packs', document.querySelectorAll('.nav-btn')[1]);
    ta.classList.add('open');
    ta.focus();
    ta.select();
    showToast('Строка выделена ниже — нажмите Ctrl+C');
  }}
}}

async function copyPack(packKey, btn) {{
  const ta = document.getElementById('ta-' + packKey);
  const ok = await writeClipboard(ta.value, ta);
  const label = btn.querySelector('.pill-label');
  if (ok) {{
    btn.classList.add('copied');
    label.textContent = 'COPIED!';
    showToast('Строка скопирована! В игре: /fa → Импорт → Ctrl+V');
    setTimeout(() => {{
      btn.classList.remove('copied');
      label.textContent = 'COPY IMPORT STRING';
    }}, 2000);
  }} else {{
    showToast('Строка выделена — нажмите Ctrl+C');
  }}
}}

render();
</script>
</body>
</html>
"""


def build() -> dict[str, Path]:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_PACKS_DIR.mkdir(parents=True, exist_ok=True)
    packs = build_all_packs()

    encoded_packs: dict[str, str] = {}
    leaf_counts: dict[str, int] = {}
    master_preview: list[PreviewItem] = []
    written: dict[str, Path] = {}

    for pack_key, (transmit, preview_items) in packs.items():
        wa_str = encode_wa_string(transmit)
        assert "\n" not in wa_str and "\r" not in wa_str
        encoded_packs[pack_key] = wa_str
        leaf_counts[pack_key] = sum(
            1 for ch in transmit.get("c", []) if ch.get("regionType") not in ("group", "dynamicgroup")
        )
        if pack_key == "00_shaman_master_all_specs":
            master_preview = preview_items

        out_txt = DIST_DIR / f"{pack_key}.txt"
        out_txt.write_text(wa_str, encoding="ascii")
        written[pack_key] = out_txt

        docs_txt = DOCS_PACKS_DIR / f"{pack_key}.txt"
        docs_txt.write_text(wa_str, encoding="ascii")

    guide_path = DIST_DIR / "IMPORT_GUIDE.txt"
    guide_path.write_text(IMPORT_GUIDE_TEXT, encoding="utf-8")
    written["guide"] = guide_path

    # Offline dist/preview.html
    preview_path = DIST_DIR / "preview.html"
    preview_path.write_text(
        _render_wago_html(encoded_packs, leaf_counts, master_preview, is_site=False),
        encoding="utf-8",
    )
    written["preview"] = preview_path

    # GitHub Pages docs/index.html + .nojekyll
    docs_index = DOCS_DIR / "index.html"
    docs_index.write_text(
        _render_wago_html(encoded_packs, leaf_counts, master_preview, is_site=True),
        encoding="utf-8",
    )
    written["docs_index"] = docs_index

    nojekyll = DOCS_DIR / ".nojekyll"
    nojekyll.write_text("", encoding="utf-8")
    written["docs_nojekyll"] = nojekyll

    zip_path = DIST_DIR / "shaman_foreverauras_bundle.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for pack_key in PACK_META:
            zf.write(DIST_DIR / f"{pack_key}.txt", arcname=f"ShamanForeverAuras/{pack_key}.txt")
        zf.write(guide_path, arcname="ShamanForeverAuras/IMPORT_GUIDE.txt")
        zf.write(preview_path, arcname="ShamanForeverAuras/preview.html")
    written["bundle_zip"] = zip_path

    return written


def main() -> None:
    written = build()
    print("Built Shaman ForeverAuras packs & Wago-style site successfully:")
    for key, path in written.items():
        print(f"  - {key:30s} -> {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
