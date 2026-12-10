#!/usr/bin/env python3
"""Galaxy観測所：機種スペック収集（フェーズ1）。

対象はマスター（cards）に実在する機種のみ。battery / weight_g /
display_inch を model_specs 表へ入れる。

出典の優先順位:
  1. 価格.com (kakaku.com) 機種モデルページ。日本発売モデルの
     スペック表（画面サイズ・重量・バッテリー容量）が構造化
     テキストで取れる。検索結果から機種名が完全一致する
     モデルページだけを採用する（他機種の値を流用しない）。
     ※ページは Shift_JIS (cp932)。
  2. Samsung公式JP は /jp/smartphones/<slug>/specs/ がシリーズ
     ページへリダイレクトされ、機種単位の構造化テキストが
     通常HTTPでは取れなかった（2026-12-10 実測）ため使わない。
  3. Wikipedia（英語版）Infobox。価格.comで取れない機種・項目の
     補完。グローバル版の値である可能性があるため source に
     明記し、note にも残す（日本版≠グローバル版の注意）。

出典が取れない値は無理に埋めず NULL のままにし、欠落を
runs と標準出力に明示する。
"""
import html as html_mod
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collect import (AbortSource, Guard, INTERVAL, SCHEMA,  # noqa: E402
                     display_name, model_key, record_run)
import db_io  # noqa: E402

TODAY = time.strftime("%Y-%m-%d")
WIKI_UA = "GalaxyKansokuBot/1.0 (price observatory; specs collection)"
WIKI_API = ("https://en.wikipedia.org/w/api.php?action=parse&redirects=1&page=%s"
            "&prop=wikitext&format=json")


def fetch_bytes(url, guard=None, ua=None, timeout=45):
    headers = {"Accept-Language": "ja"}
    if ua:
        headers["User-Agent"] = ua
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def to_text(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html_mod.unescape(t))


# ---------- 価格.com ----------
def kakaku_queries(key):
    name = display_name(key)
    qs = [name]
    # Fold/Flip は「Galaxy Z Fold 6」表記のことがある
    spaced = re.sub(r"(Fold|Flip)(\d+)", r"\1 \2", name)
    if spaced != name:
        qs.append(spaced)
    if re.match(r"galaxy a\d+$", key):
        qs.append(name + " 5G")
    return qs


def kakaku_specs(key, guard):
    """価格.comモデルページから (battery, weight, display) を返す。"""
    for q in kakaku_queries(key):
        url = "https://search.kakaku.com/" + urllib.parse.quote(q) + "/"
        try:
            raw = fetch_bytes(url, ua=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429):
                guard.deny += 1
                if guard.deny >= guard.deny_limit:
                    raise AbortSource("kakaku: HTTP %d x%d"
                                      % (e.code, guard.deny))
            print("kakaku search %r FAILED %s" % (q, e), flush=True)
            time.sleep(INTERVAL)
            continue
        except Exception as e:
            guard.err += 1
            if guard.err >= guard.err_limit:
                raise AbortSource("kakaku: errors x%d" % guard.err)
            print("kakaku search %r FAILED %s" % (q, e), flush=True)
            time.sleep(INTERVAL)
            continue
        guard.deny = guard.err = 0
        time.sleep(INTERVAL)
        h = raw.decode("cp932", errors="ignore")
        model_url = None
        for m in re.finditer(
                r'href="(https://kakaku\.com/keitai/smartphone/model/'
                r'M\d+/)"[^>]*>(.*?)</a>', h, re.S):
            anchor = to_text(m.group(2)).strip()
            if anchor and model_key(anchor) == key:
                model_url = m.group(1)
                break
        if not model_url:
            continue
        try:
            raw = fetch_bytes(model_url, ua=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"))
        except Exception as e:
            print("kakaku model %s FAILED %s" % (model_url, e), flush=True)
            time.sleep(INTERVAL)
            continue
        time.sleep(INTERVAL)
        txt = to_text(raw.decode("cp932", errors="ignore"))
        battery = weight = disp = None
        m = re.search(r"バッテリー容量\s*(\d[\d,]*)\s*mAh", txt)
        if m:
            battery = int(m.group(1).replace(",", ""))
        m = re.search(r"(?:本体)?重量\s*約?\s*(\d{2,3}(?:\.\d+)?)\s*g\b", txt)
        if m:
            weight = float(m.group(1))
        m = re.search(r"画面サイズ\s*(\d(?:\.\d{1,2})?)\s*インチ", txt)
        if m:
            disp = float(m.group(1))
        if battery or weight or disp:
            return battery, weight, disp, model_url
    return None, None, None, None


# ---------- Wikipedia（補完） ----------
def wiki_titles(key):
    name = display_name(key)  # Galaxy S24 Ultra 等
    titles = ["Samsung " + name]
    m = re.fullmatch(r"galaxy z (fold|flip)(\d+)( ultra)?", key)
    if m:
        titles.append("Samsung Galaxy Z %s %s%s"
                      % (m.group(1).title(), m.group(2),
                         " Ultra" if m.group(3) else ""))
    m = re.fullmatch(r"galaxy note(\d+)(\+| ultra)?", key)
    if m:
        titles.append("Samsung Galaxy Note %s" % m.group(1))
    m = re.fullmatch(r"galaxy s(\d+)(\+| ultra| fe| edge)?", key)
    if m and m.group(2) in ("+", " ultra"):
        titles.append("Samsung Galaxy S%s" % m.group(1))
    if key == "galaxy a7":
        titles.append("Samsung Galaxy A7 (2018)")
    if re.fullmatch(r"galaxy (a|m)\d+", key):
        titles.append("Samsung " + name + " 5G")
    seen = []
    for t in titles:
        if t not in seen:
            seen.append(t)
    return seen


def field_of(wikitext, field):
    m = re.search(r"\|\s*%s\s*=(.*?)(?=\n\|\s*[a-z_0-9]+\s*=|\n\}\})"
                  % field, wikitext, re.S)
    return m.group(1) if m else ""


def pick_values(field_text, key):
    """'''Label:''' value 形式から機種ラベルに対応する値を返す。

    Japan ラベルがあれば日本版の値を優先する。ラベル照合は
    トークン単位（A20e を A20 と誤認しない）。ラベル無しの
    前置き値があればそれを使う。
    """
    parts = re.split(r"'''", field_text)
    entries = []
    for i in range(1, len(parts) - 1, 2):
        entries.append((parts[i].strip().rstrip(":").strip(),
                        parts[i + 1] if i + 1 < len(parts) else ""))
    if not entries:
        return [field_text]
    out = []
    for label, val in entries:
        if label.lower() in ("japan", "japanese", "日本", "日本版"):
            out.append(val)
    name = display_name(key).lower()
    short = name.replace("galaxy ", "").replace(" ", "")
    for label, val in entries:
        lab = label.lower().replace("galaxy ", "")
        tokens = [t.strip().replace(" ", "")
                  for t in re.split(r"[&/,]| and ", lab)]
        if short in tokens or lab.replace(" ", "") == name.replace(" ", ""):
            out.append(val)
    # 日本版が5Gモデルで、Infoboxが4G/5Gラベル分けの機種
    if key in ("galaxy a22", "galaxy a32", "galaxy a51"):
        for label, val in entries:
            if label.lower() == "5g":
                out.append(val)
    preamble = parts[0]
    if re.search(r"\d", preamble):
        out.append(preamble)
    if len(entries) == 1:
        out.append(entries[0][1])
    return out


def clean(text):
    return text.replace("&nbsp;", " ").replace("[[", "").replace("]]", "")


def val_weight(text):
    text = clean(text)
    m = re.search(r"\{\{convert\|(\d+(?:\.\d+)?)(?:-\d+(?:\.\d+)?)?\|g",
                  text)
    if m:
        return float(m.group(1))
    m = re.search(r"\{\{convert\|(\d+(?:\.\d+)?)\|oz\|g", text)
    if m:
        return round(float(m.group(1)) * 28.3495)
    m = re.search(r"(\d{2,3}(?:\.\d+)?)\s*g\b", text)
    return float(m.group(1)) if m else None


def val_battery(text):
    text = clean(text)
    m = re.search(r"(\d[\d,]*)\s*mAh", text)
    if not m:
        # 3500 [[Ampere hour|mAh]] 形式
        m = re.search(r"(\d[\d,]*)[^0-9]{0,30}?mAh", text)
    return int(m.group(1).replace(",", "")) if m else None


def val_display(text, is_foldable):
    text = clean(text)
    vals = []
    for m in re.finditer(
            r"\{\{convert\|(\d(?:\.\d{1,2})?)\|in|(\d\.\d{1,2})\s*"
            r"(?:in\b|inches)", text):
        vals.append(float(m.group(1) or m.group(2)))
    if not vals:
        return None
    return max(vals) if is_foldable else vals[0]


# 日本専用モデル。英語版記事は別機種（A21s等）か存在しないため使わない
WIKI_SKIP = {"galaxy a21", "galaxy feel2"}


def wiki_specs(key, cache, guard):
    if key in WIKI_SKIP:
        return None, None, None, None
    is_foldable = "fold" in key or "flip" in key
    for title in wiki_titles(key):
        if title not in cache:
            try:
                raw = fetch_bytes(
                    WIKI_API % urllib.parse.quote(title.replace(" ", "_")),
                    ua=WIKI_UA)
                d = json.loads(raw.decode("utf-8", errors="ignore"))
                cache[title] = d["parse"]["wikitext"]["*"]
                guard.deny = guard.err = 0
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    guard.rate += 1
                    print("wiki 429 (rate=%d), backoff 45s" % guard.rate,
                          flush=True)
                    if guard.rate >= guard.rate_limit:
                        raise AbortSource("wikipedia: 429 x%d" % guard.rate)
                    time.sleep(45)
                cache[title] = ""
            except Exception as e:
                print("wiki %s FAILED %r" % (title, e), flush=True)
                cache[title] = ""
            time.sleep(3.0)  # Wikimedia robot policy 配慮
        wt = cache[title]
        if not wt:
            continue
        def first_val(field, fn):
            for seg in pick_values(field_of(wt, field), key):
                v = fn(seg)
                if v:
                    return v
            return None
        battery = first_val("battery", val_battery)
        weight = first_val("weight", val_weight)
        disp = first_val("display",
                         lambda seg: val_display(seg, is_foldable))
        if battery or weight or disp:
            return battery, weight, disp, title
    return None, None, None, None


def main():
    conn = sqlite3.connect(db_io.DB_PATH)
    conn.executescript(SCHEMA)
    keys = sorted({model_key(name) for (name,) in
                   conn.execute("SELECT name FROM cards") if model_key(name)})
    print("specs: %d models" % len(keys), flush=True)
    kakaku_guard = Guard("kakaku")
    wiki_guard = Guard("wikipedia")
    wiki_cache = {}
    stored = full = 0
    missing = []
    kakaku_aborted = wiki_aborted = None
    for key in keys:
        battery = weight = disp = None
        sources = []
        notes = []
        if not kakaku_aborted:
            try:
                b, w, d, url = kakaku_specs(key, kakaku_guard)
                if b or w or d:
                    battery, weight, disp = b, w, d
                    sources.append("kakaku")
                    notes.append(url)
            except AbortSource as e:
                kakaku_aborted = str(e)
                print("kakaku ABORTED %s" % e, flush=True)
        if not (battery and weight and disp) and not wiki_aborted:
            try:
                b, w, d, title = wiki_specs(key, wiki_cache, wiki_guard)
                if b or w or d:
                    battery = battery or b
                    weight = weight or w
                    disp = disp or d
                    sources.append("wikipedia")
                    notes.append("wiki:%s(グローバル版値の可能性)" % title)
            except AbortSource as e:
                wiki_aborted = str(e)
                print("wikipedia ABORTED %s" % e, flush=True)
        lack = [n for n, v in (("battery", battery), ("weight", weight),
                               ("display", disp)) if not v]
        if battery or weight or disp:
            conn.execute(
                "INSERT OR REPLACE INTO model_specs"
                " (model_key, model_name, battery, weight_g,"
                "  display_inch, source, note)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (key, display_name(key), battery, weight, disp,
                 "+".join(sources),
                 "; ".join(notes + (["欠落:" + ",".join(lack)]
                                    if lack else []))))
            stored += 1
            if not lack:
                full += 1
            else:
                missing.append("%s(%s)" % (key, ",".join(lack)))
        else:
            missing.append("%s(all)" % key)
        print("%s: battery=%s weight=%s display=%s (%s)%s"
              % (key, battery, weight, disp, "+".join(sources) or "-",
                 " 欠落:" + ",".join(lack) if lack else ""), flush=True)
        conn.commit()
    note = ("充足 %d/%d機種(全項目 %d)。欠落: %s"
            % (stored, len(keys), full, ",".join(missing)))
    if kakaku_aborted:
        note = "kakaku ABORTED %s / " % kakaku_aborted + note
    if wiki_aborted:
        note = "wikipedia ABORTED %s / " % wiki_aborted + note
    record_run(conn, TODAY, "specs", len(keys), stored, note)
    conn.close()
    print("specs stored=%d full=%d missing=%s" % (stored, full, missing),
          flush=True)


if __name__ == "__main__":
    main()
