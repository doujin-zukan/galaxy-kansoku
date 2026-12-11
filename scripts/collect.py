#!/usr/bin/env python3
"""Galaxy観測所フェーズ1収集（マスター＋フリマ）。

出典（2026-12-10 実測、research-sources.md 参照）:
  - master: ソフマップ買取「ラクウル」(raku-uru.sofmap.com) の
    Galaxy / Samsung キーワード検索。JAN単位でマスター化する
    （Pixel・モトローラと同方式）。"Galaxy" 検索は音楽・ゲーム・
    GALAX製グラボ・Watch/Tab/Buds/Ring/Fit 等のノイズが多いため、
    機種パターン（S/Z Fold/Z Flip/A/Note/Feel/M）で厳密に絞る。
    買取価格は画像化されているため価格は取らない（マスター専用）。
  - furima: Yahoo!フリマ (paypayfleamarket.yahoo.co.jp) の出品中相場。
    埋め込み JSON 正規表現で抽出する（既存観測所と同一手法）。
    容量で価格が大きく変わるため機種×容量グループで集計し、
    販売価格は中央値を prices(source='furima') に入れる。
    count=0 のグループも furima_stats に記録する（在庫0の表示判定は
    生成器側）。

cards 表は Pixel と同スキーマ:
  series/series_name = 系統（galaxy-s 等）/ card_code = 型番
  (SC-51E, SCG35, SM-S921Q 等) / part = キャリア / variant = 容量
発売日は data/release_dates.json（JAN -> YYYY-MM-DD）。

全出典に打ち切りガード（Guard）: 401/403 連続・429 連続・例外連続で
その出典を打ち切り、runs に ABORTED を記録する。既存データは消さない
ため、前回データで生成継続できる。
"""
import html as html_mod
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE, "data", "kansoku.db")
RAW_DIR = os.path.join(BASE, "data", "raw")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
INTERVAL = 1.2

SCHEMA = """
CREATE TABLE IF NOT EXISTS cards (
  code TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  rarity TEXT,
  series TEXT,
  series_name TEXT,
  card_code TEXT,
  part TEXT,
  parallel INTEGER NOT NULL DEFAULT 0,
  variant TEXT,
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  image_url TEXT
);
CREATE TABLE IF NOT EXISTS prices (
  code TEXT NOT NULL,
  source TEXT NOT NULL,
  date TEXT NOT NULL,
  price INTEGER,
  stock INTEGER,
  PRIMARY KEY (code, source, date)
);
CREATE TABLE IF NOT EXISTS furima_stats (
  code TEXT NOT NULL,
  date TEXT NOT NULL,
  mean INTEGER,
  median INTEGER,
  count INTEGER NOT NULL,
  min INTEGER,
  PRIMARY KEY (code, date)
);
CREATE TABLE IF NOT EXISTS runs (
  date TEXT NOT NULL,
  source TEXT NOT NULL,
  fetched INTEGER NOT NULL,
  stored INTEGER NOT NULL,
  note TEXT,
  PRIMARY KEY (date, source)
);
CREATE TABLE IF NOT EXISTS model_specs (
  model_key TEXT PRIMARY KEY,
  model_name TEXT,
  battery INTEGER,
  weight_g REAL,
  display_inch REAL,
  source TEXT,
  note TEXT
);
"""


def fetch(url, timeout=40):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "ja"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def record_run(conn, today, source, fetched, stored, note=""):
    conn.execute(
        "INSERT OR REPLACE INTO runs (date, source, fetched, stored, note)"
        " VALUES (?, ?, ?, ?, ?)", (today, source, fetched, stored, note))
    conn.commit()


class AbortSource(Exception):
    """出典単位の打ち切り（403・429・例外の連続）用。"""


class Guard:
    """出典単位の打ち切りガード。

    HTTP 401/403 が deny_limit 回連続、429 が rate_limit 回連続、
    または例外が err_limit 回連続したら AbortSource を投げ、
    その出典の収集を打ち切る（他出典・既存データには影響しない）。
    """

    def __init__(self, name, deny_limit=3, err_limit=5, rate_limit=3):
        self.name = name
        self.deny_limit = deny_limit
        self.err_limit = err_limit
        self.rate_limit = rate_limit
        self.deny = 0
        self.err = 0
        self.rate = 0

    def fetch(self, url, timeout=40):
        try:
            h = fetch(url, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                self.deny += 1
                self.err += 1
                print("%s: HTTP %d (deny=%d) %s"
                      % (self.name, e.code, self.deny, url), flush=True)
                if self.deny >= self.deny_limit:
                    raise AbortSource(
                        "%s: access denied x%d" % (self.name, self.deny))
                raise
            if e.code == 429:
                self.rate += 1
                self.err += 1
                print("%s: HTTP 429 (rate=%d) %s"
                      % (self.name, self.rate, url), flush=True)
                if self.rate >= self.rate_limit:
                    raise AbortSource(
                        "%s: rate limited x%d" % (self.name, self.rate))
                raise
            self.err += 1
            if self.err >= self.err_limit:
                raise AbortSource("%s: errors x%d" % (self.name, self.err))
            raise
        except AbortSource:
            raise
        except Exception:
            self.err += 1
            if self.err >= self.err_limit:
                raise AbortSource("%s: errors x%d" % (self.name, self.err))
            raise
        self.deny = 0
        self.err = 0
        self.rate = 0
        return h


# ---------- 機種同定 ----------
# model_key は正規化表示名の小文字。最長一致で Ultra/+/FE/edge 等を
# 分離する。対象は日本発売の Galaxy スマホ本体のみ:
#   S9以降 / Z Fold（初代Fold含む）/ Z Flip / A系 / Note9以降 /
#   Feel・Feel2 / M系。Watch/Tab/Buds/Ring/Fit/Book は対象外。
def _norm(name):
    s = (name or "").lower().replace("　", " ").replace("＋", "+")
    s = s.replace("ギャラクシー", "galaxy")
    s = re.sub(r"galaxy(?=[a-z0-9])", "galaxy ", s)
    s = re.sub(r"\s+", " ", s)
    return " " + s + " "


def model_key(name):
    """商品名から機種キーを返す。対象外は None。"""
    s = _norm(name)
    # Z Fold / Z Flip（"Galaxy Fold6" のような Z 省略表記も拾う）
    m = re.search(r"(?<![a-z])galaxy z ?fold ?(\d+) ?ultra\b", s)
    if m:
        return "galaxy z fold%s ultra" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy z ?fold ?(\d+)\b", s)
    if m:
        return "galaxy z fold%s" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy z ?flip ?(\d+)\b", s)
    if m:
        return "galaxy z flip%s" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy fold ?(\d+)\b", s)
    if m:
        return "galaxy z fold%s" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy flip ?(\d+)\b", s)
    if m:
        return "galaxy z flip%s" % m.group(1)
    if re.search(r"(?<![a-z])galaxy z ?fold\b", s) or re.search(r"(?<![a-z])galaxy fold\b", s):
        return "galaxy fold"
    if re.search(r"(?<![a-z])galaxy z ?flip\b", s) or re.search(r"(?<![a-z])galaxy flip\b", s):
        return "galaxy z flip"
    # Note
    m = re.search(r"(?<![a-z])galaxy note ?(\d+) ?ultra\b", s)
    if m:
        return "galaxy note%s ultra" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy note ?(\d+)\s*(?:\+|plus)(?![a-z])", s)
    if m:
        return "galaxy note%s+" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy note ?(\d+)\b", s)
    if m:
        return "galaxy note%s" % m.group(1)
    # S（Ultra / FE / edge / + を先に分離）
    m = re.search(r"(?<![a-z])galaxy s(\d+) ?ultra\b", s)
    if m:
        return "galaxy s%s ultra" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy s(\d+) ?fe\b", s)
    if m:
        return "galaxy s%s fe" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy s(\d+) ?edge\b", s)
    if m:
        return "galaxy s%s edge" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy s(\d+)\s*(?:\+|plus)(?![a-z])", s)
    if m:
        return "galaxy s%s+" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy s(\d+)\b", s)
    if m:
        return "galaxy s%s" % m.group(1)
    # Feel / A / M（A・M は 5G 表記を落として同一機種に寄せる）
    m = re.search(r"(?<![a-z])galaxy feel ?(\d)?\b", s)
    if m:
        return "galaxy feel%s" % (m.group(1) or "")
    m = re.search(r"(?<![a-z])galaxy a(\d+)\b", s)
    if m:
        return "galaxy a%s" % m.group(1)
    m = re.search(r"(?<![a-z])galaxy m(\d+)\b", s)
    if m:
        return "galaxy m%s" % m.group(1)
    return None


def is_target_model(key):
    """日本発売レンジ内か（旧機種・存在しない番号の誤拾いを弾く）。"""
    if not key:
        return False
    m = re.fullmatch(r"galaxy s(\d+)( ultra| fe| edge|\+)?", key)
    if m:
        return 9 <= int(m.group(1)) <= 27
    m = re.fullmatch(r"galaxy z fold(\d+)( ultra)?", key)
    if m:
        return 2 <= int(m.group(1)) <= 9
    if key == "galaxy fold":
        return True
    m = re.fullmatch(r"galaxy z flip(\d+)?", key)
    if m:
        return m.group(1) is None or 3 <= int(m.group(1)) <= 9
    m = re.fullmatch(r"galaxy note(\d+)(\+| ultra)?", key)
    if m:
        return 9 <= int(m.group(1)) <= 20
    m = re.fullmatch(r"galaxy a(\d+)", key)
    if m:
        return int(m.group(1)) in (
            7, 20, 21, 22, 23, 25, 26, 30, 32, 36, 41, 51, 52, 53, 54,
            55, 56, 57)
    if key in ("galaxy feel", "galaxy feel2"):
        return True
    m = re.fullmatch(r"galaxy m(\d+)", key)
    if m:
        return int(m.group(1)) in (23,)
    return False


SERIES = [
    (r"^galaxy z fold", "galaxy-z-fold", "Galaxy Z Fold"),
    (r"^galaxy fold$", "galaxy-z-fold", "Galaxy Z Fold"),
    (r"^galaxy z flip", "galaxy-z-flip", "Galaxy Z Flip"),
    (r"^galaxy s\d", "galaxy-s", "Galaxy S"),
    (r"^galaxy note", "galaxy-note", "Galaxy Note"),
    (r"^galaxy a\d", "galaxy-a", "Galaxy A"),
    (r"^galaxy feel", "galaxy-feel", "Galaxy Feel"),
    (r"^galaxy m\d", "galaxy-m", "Galaxy M"),
]


def series_of(key):
    for pat, series, series_name in SERIES:
        if re.search(pat, key):
            return series, series_name
    return "galaxy", "Galaxy"


def display_name(key):
    """model_key -> 表示名（例: Galaxy S24 Ultra / Galaxy Z Fold6）。"""
    s = key.title()
    s = s.replace("Galaxy Z Fold", "Galaxy Z Fold")
    s = re.sub(r"\bFe\b", "FE", s)
    s = re.sub(r"\bEdge\b", "edge", s)
    s = re.sub(r"Note(\d+)", r"Note\1", s)
    return s


NON_PHONE_WORDS = (
    "watch", "tab ", "tab\t", "tablet", "buds", "ring", "fit",
    "galaxy book", "chromebook", "ケース", "カバー", "バンド",
    "充電器", "アダプタ", "フィルム", "イヤホン", "ストラップ",
    "ホルダー", "レンズ", "スピーカー", "スタンド",
    "グラフィック", "geforce", "ssd", "メモリーカード",
)


def parse_storage_gb(text):
    """ストレージ容量を GB 数で返す。取れなければ None。"""
    if not text:
        return None
    m = re.search(r"メモリ/ストレージ：\d+\s*GB\s*/\s*(\d+)\s*(GB|TB)",
                  text, re.I)
    if m:
        return int(m.group(1)) * (1024 if m.group(2).upper() == "TB" else 1)
    # RAM/ストレージ併記（12GB/256GB, 8GB+128GB）は後ろがストレージ
    m = re.search(r"(\d+)\s*GB\s*[/+]\s*(\d+)\s*(GB|TB)", text, re.I)
    if m:
        return int(m.group(2)) * (1024 if m.group(3).upper() == "TB" else 1)
    cands = []
    for m in re.finditer(r"(\d+)\s*(GB|TB)\b", text, re.I):
        v = int(m.group(1)) * (1024 if m.group(2).upper() == "TB" else 1)
        if v >= 32:
            cands.append(v)
    if not cands:
        return None
    return cands[-1]


def storage_label(gb):
    if gb is None:
        return ""
    if gb >= 1024 and gb % 1024 == 0:
        return "%dTB" % (gb // 1024)
    return "%dGB" % gb


TYPE_CODE_RE = re.compile(
    r"(?<![A-Z0-9])(SC-\d{2}[A-Z]|SCG\d{2}|SCV\d{2}|SCSB[A-Z]\d"
    r"|SM-[A-Z]\d{3}[A-Z0-9]?)(?![0-9])")


def extract_type_code(name):
    m = TYPE_CODE_RE.search((name or "").upper())
    return m.group(1) if m else ""


def carrier_of(name, type_code=""):
    """商品名＋型番からキャリア（part）を判定する。"""
    n = name or ""
    if re.search(r"ドコモ|docomo", n, re.I):
        return "NTTドコモ"
    if re.search(r"ソフトバンク|softbank", n, re.I):
        return "ソフトバンク"
    if re.search(r"楽天|rakuten", n, re.I):
        return "楽天モバイル"
    if re.search(r"ワイモバイル|y!mobile|ymobile", n, re.I):
        return "ワイモバイル"
    if re.search(r"(?<![A-Za-z])uq(?![A-Za-z])", n, re.I):
        return "UQモバイル"
    if re.search(r"(?<![A-Za-z])au(?![A-Za-z])", n, re.I):
        return "au"
    if re.search(r"SIMフリー|国内版|量販版|メーカー版|simfree", n, re.I):
        return "SIMフリー"
    tc = (type_code or extract_type_code(n)).upper()
    if re.match(r"SC-\d", tc):
        return "NTTドコモ"
    if re.match(r"(SCG|SCV)\d", tc):
        return "au"
    if tc.startswith("SCSB"):
        return "ソフトバンク"
    return ""


# ---------- ラクウル（マスター） ----------
RAKUURU_PART = ("https://raku-uru.sofmap.com/search/contents/"
                "product_list_part.aspx?gid=&pno=%d&keyword=%s"
                "&product_type=ALL&dispcnt=100"
                "&order_by=ORDERLY_DISPLAY_DESC&image=only")
RAKUURU_KEYWORDS = ("Galaxy", "Samsung")


def parse_rakuuru_page(h):
    """商品ブロック [{jan, rsku, name, maker, release, image}] を返す。"""
    out = []
    for m in re.finditer(
            r'product_detail\.aspx\?rsku=(\d+)&(?:amp;)?jan=(\d+)', h):
        rsku, jan = m.group(1), m.group(2)
        seg = h[m.start():m.start() + 2500]
        name_m = re.search(r'class="product_name">([^<]+)</h4>', seg)
        maker_m = re.search(r'class="result_maker">([^<]*)</p>', seg)
        date_m = re.search(r'発売日：([0-9/]+)', seg)
        img_m = re.search(r'src="(https?://[^"]*product/[^"]+)"', seg)
        name = html_mod.unescape(name_m.group(1)).strip() if name_m else ""
        name = name.replace("　", " ")
        out.append({
            "jan": jan, "rsku": rsku, "name": name,
            "maker": maker_m.group(1).strip() if maker_m else "",
            "release": date_m.group(1) if date_m else "",
            "image": img_m.group(1) if img_m else None,
        })
    seen = {}
    for p in out:
        if p["name"]:
            seen[p["jan"]] = p
    return list(seen.values())


def classify_product(p):
    """(採用なら model_key, 除外なら理由文字列) を返す。"""
    low = " " + p["name"].lower() + " "
    if re.search(r"\bgalax\b", low):  # GALAX製グラボ（Galaxyとは別）
        return None, "non_phone_word:galax"
    for w in NON_PHONE_WORDS:
        if w in low:
            return None, "non_phone_word:%s" % w.strip()
    key = model_key(p["name"])
    if key is None:
        return None, "no_model_match"
    if not is_target_model(key):
        return None, "non_target_model:%s" % key
    return key, None


def collect_master(conn, today):
    guard = Guard("rakuuru")
    products = []
    aborted = None
    for kw in RAKUURU_KEYWORDS:
        for pno in range(1, 16):
            url = RAKUURU_PART % (pno, urllib.parse.quote(kw))
            try:
                h = guard.fetch(url)
            except AbortSource as e:
                aborted = str(e)
                break
            except Exception as e:
                # 最終ページの次は 500 が返ることがある（実測）。
                # そのキーワードはここで打ち切り、次へ進む。
                print("rakuuru: kw=%r page %d FAILED %s" % (kw, pno, e),
                      flush=True)
                break
            page_products = parse_rakuuru_page(h)
            print("rakuuru: kw=%r page %d -> %d products"
                  % (kw, pno, len(page_products)), flush=True)
            if not page_products:
                break
            products.extend(page_products)
            time.sleep(INTERVAL)
            if len(page_products) < 100:
                break
        if aborted:
            break
    uniq = {p["jan"]: p for p in products}
    products = list(uniq.values())
    phones, excluded = [], {}
    for p in products:
        key, reason = classify_product(p)
        if key:
            p["model_key"] = key
            phones.append(p)
        else:
            excluded[reason] = excluded.get(reason, 0) + 1
    if aborted and not phones:
        # 打ち切りで何も取れていない場合は既存マスターを壊さない
        record_run(conn, today, "master_rakuuru", len(products), 0,
                   "ABORTED %s / kept previous master" % aborted)
        print("master: ABORTED, kept previous (%s)" % aborted, flush=True)
        return []
    stored = 0
    release_dates = {}
    rel_path = os.path.join(BASE, "data", "release_dates.json")
    if os.path.exists(rel_path):
        try:
            with open(rel_path, encoding="utf-8") as f:
                release_dates = json.load(f)
        except Exception:
            release_dates = {}
    for p in phones:
        type_code = extract_type_code(p["name"])
        carrier = carrier_of(p["name"], type_code)
        if not carrier:
            carrier = {"SoftBank": "ソフトバンク", "au": "au",
                       "NTTドコモ": "NTTドコモ",
                       "ワイモバイル": "ワイモバイル"}.get(p["maker"], "")
        storage = storage_label(parse_storage_gb(p["name"]))
        series, series_name = series_of(p["model_key"])
        conn.execute(
            "INSERT INTO cards (code, name, rarity, series, series_name,"
            " card_code, part, parallel, variant, first_seen, last_seen,"
            " image_url) VALUES (?, ?, NULL, ?, ?, ?, ?, 0, ?, ?, ?, ?)"
            " ON CONFLICT(code) DO UPDATE SET name=excluded.name,"
            " series=excluded.series, series_name=excluded.series_name,"
            " card_code=excluded.card_code, part=excluded.part,"
            " variant=excluded.variant, last_seen=excluded.last_seen,"
            " image_url=excluded.image_url",
            (p["jan"], p["name"], series, series_name, type_code, carrier,
             storage, today, today, p["image"]))
        if p["release"]:
            d = p["release"].replace("/", "-")
            parts = d.split("-")
            if len(parts) == 3:
                d = "%04d-%02d-%02d" % tuple(int(x) for x in parts)
            release_dates[p["jan"]] = d
        stored += 1
    conn.commit()
    os.makedirs(RAW_DIR, exist_ok=True)
    with open(os.path.join(RAW_DIR, "rakuuru_products.json"), "w",
              encoding="utf-8") as f:
        json.dump({"phones": phones,
                   "excluded": [dict(p, reason=classify_product(p)[1])
                                for p in products
                                if not classify_product(p)[0]]},
                  f, ensure_ascii=False, indent=1)
    with open(rel_path, "w", encoding="utf-8") as f:
        json.dump(release_dates, f, ensure_ascii=False, indent=1,
                  sort_keys=True)
    excl_note = "; ".join("%s=%d" % (k, v)
                          for k, v in sorted(excluded.items()))
    models = len({p["model_key"] for p in phones})
    note = "phones=%d models=%d excluded=%d [%s]" % (
        len(phones), models, sum(excluded.values()), excl_note)
    if aborted:
        note = "ABORTED %s / " % aborted + note
    record_run(conn, today, "master_rakuuru", len(products), stored, note)
    print("master: fetched=%d stored=%d models=%d excluded=%s"
          % (len(products), stored, models, excluded), flush=True)
    return phones


# ---------- Yahoo!フリマ ----------
FURIMA_SEARCH = "https://paypayfleamarket.yahoo.co.jp/search/"
ACCESSORY_WORDS = ("ケース", "フィルム", "ガラス", "カバー", "充電器",
                   "ケーブル", "バンド", "ストラップ", "イヤホン", "保護",
                   "レンズ", "スタンド", "シール", "スキン", "アダプタ",
                   "ホルダー", "ポーチ", "リング", "ジャンク", "故障",
                   "画面割れ", "部品取り", "空き箱", "モックアップ",
                   "模型", "バンパー", "case", "スマホケース", "watch",
                   "buds", "tab", "ペン先", "sペン", "s pen")
OVERSEAS_WORDS = ("海外版", "韓国版", "グローバル版", "香港版", "台湾版",
                  "米国版", "dual sim", "dual-sim", "dualsim",
                  "シャッター音なし", "シャッター音無し", "sim2枚",
                  "esim+物理")
# 「ケース付き」本体をアクセサリ語で誤除外しないための前処理
BUNDLED_RE = re.compile(
    r"(ケース|カバー|フィルム|ガラスフィルム|充電器|ケーブル|ストラップ)"
    r"(付き|付|同梱|セット)")


def parse_furima_items(h):
    items = {}
    for im in re.finditer(
            r'\{"id":"(z\d+)","title":"((?:[^"\\]|\\.)*)","price":(\d+)',
            h):
        title = im.group(2)
        if "\\u" in title:
            title = re.sub(r"\\u([0-9a-fA-F]{4})",
                           lambda m: chr(int(m.group(1), 16)), title)
            title = title.replace('\\"', '"')
        items[im.group(1)] = (title, int(im.group(3)))
    return items


def query_name(key, storage):
    return ("%s %s" % (display_name(key), storage)).strip()


def title_model_storage(title):
    """フリマ出品タイトル → (model_key, storage_gb)。"""
    t = re.sub(r"[\s　]", "", title.lower())
    key = model_key(title)
    if key and not is_target_model(key):
        key = None
    gb = None
    m = re.search(r"(\d+)(gb|tb)", t)
    if m:
        v = int(m.group(1)) * (1024 if m.group(2) == "tb" else 1)
        if v >= 32:
            gb = v
    return key, gb


def collect_furima(conn, today):
    guard = Guard("furima", deny_limit=3, err_limit=6, rate_limit=3)
    cards = conn.execute(
        "SELECT code, name, variant FROM cards").fetchall()
    groups = {}  # (model_key, storage_label) -> [code]
    for code, name, variant in cards:
        key = model_key(name)
        if not key:
            continue
        groups.setdefault((key, variant or ""), []).append(code)
    group_keys = sorted(groups.keys())
    print("furima: %d groups" % len(group_keys), flush=True)
    all_items = {}
    queried = set()
    failed_queries = []
    aborted = None
    for key, storage in group_keys:
        q = query_name(key, storage)
        h = None
        try:
            h = guard.fetch(FURIMA_SEARCH + urllib.parse.quote(q))
        except AbortSource as e:
            aborted = str(e)
            break
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print("furima: %r 429, backoff 40s" % q, flush=True)
                time.sleep(40)
                try:
                    h = guard.fetch(FURIMA_SEARCH + urllib.parse.quote(q))
                except AbortSource as e2:
                    aborted = str(e2)
                    break
                except Exception as e2:
                    print("furima: query %r FAILED %s" % (q, e2),
                          flush=True)
                    failed_queries.append(q)
            else:
                print("furima: query %r FAILED %s" % (q, e), flush=True)
                failed_queries.append(q)
        except Exception as e:
            print("furima: query %r FAILED %s" % (q, e), flush=True)
            failed_queries.append(q)
        if h is None:
            time.sleep(INTERVAL)
            continue
        queried.add((key, storage))
        found = parse_furima_items(h)
        for iid, tp in found.items():
            all_items[iid] = tp
        print("furima: %r -> %d items" % (q, len(found)), flush=True)
        time.sleep(INTERVAL)
    group_prices = {g: [] for g in group_keys}
    models_with_storage = {g[0] for g in group_keys if g[1]}
    excl = {"small_price": 0, "accessory": 0, "overseas": 0,
            "no_model": 0, "other_storage": 0, "ambiguous_storage": 0}
    for _id, (title, price) in all_items.items():
        if price < 3000:
            excl["small_price"] += 1
            continue  # 本体ではあり得ない価格帯（小物・部品）を除外
        low = BUNDLED_RE.sub("", title).lower()
        if any(w in low for w in OVERSEAS_WORDS):
            excl["overseas"] += 1
            continue
        if any(w in low for w in ACCESSORY_WORDS):
            excl["accessory"] += 1
            continue
        tkey, tgb = title_model_storage(title)
        if not tkey:
            excl["no_model"] += 1
            continue
        owner = None
        if tgb is not None:
            g = (tkey, storage_label(tgb))
            if g in group_prices:
                owner = g
            elif tkey in models_with_storage:
                excl["other_storage"] += 1
                continue
            elif (tkey, "") in group_prices:
                owner = (tkey, "")
        else:
            specific = [g for g in group_keys if g[0] == tkey and g[1]]
            if (tkey, "") in group_prices:
                owner = (tkey, "")
            elif len(specific) == 1:
                owner = specific[0]
            else:
                excl["ambiguous_storage"] += 1
                continue
        if owner:
            group_prices[owner].append(price)
    stored_cards = 0
    empty_groups = []
    for g in group_keys:
        sel = group_prices[g]
        codes = groups[g]
        if not sel:
            if g in queried:
                # count=0 グループとして記録（prices 行は作らない）
                empty_groups.append(query_name(g[0], g[1]))
                for code in codes:
                    conn.execute(
                        "INSERT OR REPLACE INTO furima_stats"
                        " (code, date, mean, median, count, min)"
                        " VALUES (?, ?, NULL, NULL, 0, NULL)",
                        (code, today))
                    conn.execute(
                        "DELETE FROM prices WHERE code=? AND source='furima'"
                        " AND date=?", (code, today))
            continue
        mean = round(statistics.mean(sel))
        median = int(statistics.median(sel))
        lowest = min(sel)
        for code in codes:
            conn.execute(
                "INSERT OR REPLACE INTO furima_stats"
                " (code, date, mean, median, count, min)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (code, today, mean, median, len(sel), lowest))
            conn.execute(
                "INSERT OR REPLACE INTO prices"
                " (code, source, date, price, stock)"
                " VALUES (?, 'furima', ?, ?, NULL)", (code, today, median))
            stored_cards += 1
        print("furima: %s matched=%d median=%d -> %d cards"
              % (query_name(g[0], g[1]), len(sel), median, len(codes)),
              flush=True)
    conn.commit()
    note = ("groups=%d queried=%d empty=%d failed_queries=%d [%s] excl=%s"
            % (len(group_keys), len(queried), len(empty_groups),
               len(failed_queries), ",".join(failed_queries[:10]), excl))
    if aborted:
        note = "ABORTED %s / " % aborted + note
    record_run(conn, today, "furima", len(all_items), stored_cards, note)
    print("furima: items=%d stored_cards=%d empty=%d failed=%d excl=%s"
          % (len(all_items), stored_cards, len(empty_groups),
             len(failed_queries), excl), flush=True)


def main():
    import sqlite3
    today = time.strftime("%Y-%m-%d")
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "master"):
        collect_master(conn, today)
    if which in ("all", "furima"):
        collect_furima(conn, today)
    if which in ("all", "sale"):
        # 販売出典追加（にこスマ／ラクマ／ヤフオク）。失敗しても本体は続行
        try:
            import collect_sale
            collect_sale.collect_sale(conn, today)
        except Exception as e:
            print("sale: FAILED %s" % e, flush=True)
    n = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
    p = conn.execute(
        "SELECT COUNT(DISTINCT code) FROM prices").fetchone()[0]
    print("DB: cards=%d priced_cards=%d" % (n, p), flush=True)
    conn.close()


if __name__ == "__main__":
    main()
