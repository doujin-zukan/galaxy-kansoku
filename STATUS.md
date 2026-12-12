# Galaxy観測所 出典調査 STATUS

- 2026-12-10 12:52 調査開始。前例（モトローラ research-sources.md / ttp-applesama.md）を読了。
- 調査方針：全て通常HTTP（curl相当/urllib、ブラウザUA、間隔1秒以上）。ブラウザ巡回なし。
- 項目：1) ラクウルでGalaxyマスター実測 2) 買取7社のGalaxy掲載確認 3) Yahoo!フリマ実測 4) スペック出典確認
- 2026-12-10 12:55 ディスク確認（追加指示①）：`df -h` で /home/hatch は 150G中73G使用・空き77G（49%）。目安の空き30GBを大きく上回るため調査を継続。galaxy-kansoku は調査開始時点で 4.0K。
- 追加指示②③を反映：raw/生成物は検証後に削除し、research-sources.md に使用量見込み（画像総量・DB概算）を必ず記載する。
- ラクウル実測スクリプト実行中（Galaxy/Samsung/Galaxy S/Z/A/Note、間隔1.2秒）。
- 2026-12-10 13:00 ラクウル実測完了： "Galaxy" 863 JAN（dispcnt=100×9ページ）／"Samsung" 319 JAN（SSD等が大半）。合算957 JANからスマホ判定（Galaxy S/Z/A/Note/Feel/M系＋型番）で **525 JAN・正規化61機種**。内訳 S206/A123/Fold系99/Flip系74/Note17/Feel3/M2。発売日は全件付きだが対象は2018年以降中心（S9以降。S8以前・Note8以前はカタログに無し＝モトローラの旧機種漏れと同型）。「Galaxy」検索は音楽・ゲーム・グラボ等のノイズが多くメーカー/機種パターンでの絞り込みが必須。
- 2026-12-10 13:20 買取7社実測完了：**7社全てGalaxy掲載あり・通常HTTP取得可**（ゲスト現行36行/102 JAN＋旧68行型番照合、リンクサス592行、携帯空間スマホ約90カード、楽園62商品、ドラゴン40商品、トゥインクル15 JAN、ルデヤ21商品）。イオシスは買取・販売とも403（モトローラと同じ）。
- 2026-12-10 13:25 フリマ実測完了：埋め込みJSON方式が無改造で動作。6クエリ実測（S24中央値¥71,900/70件、Fold6 ¥98,000/59件等）。注意＝Ultra等の他機種混入、A系のアクセサリ比率の高さ、海外版混入。
- 2026-12-10 13:30 スペック出典確認：Samsung公式JP（重量・電池容量の構造化テキストあり）◎、価格.comモデルページ◎、GSMArenaは一覧可・個別ページは要追加確認△。日本版≠グローバル版の注意を明記。
- 2026-12-10 13:35 成果物 research-sources.md 完成（使用量見込み：サイト全体 約100〜150MB、1年後も200MB未満の推測を含む）。追加指示②に従い raw データ（HTML/JSON 約5.2MB分）は検証完了後に全削除。残すのは STATUS.md と research-sources.md のみ。
- 結論：構築可能。機種数見込み 525 JAN／61機種、買取7社、想定ページ数 約210〜260（推測）。

- 2026-12-10 23:22 フェーズ2生成器担当開始。手本は pixel-kansoku（generate_site.mjs 1534行・verify_site.mjs・deploy_ftp.py・daily.yml・README）。galaxy側に collect.py / data/ はまだ無いため、機種同定は research-sources.md の機種範囲（S9〜S26無印/+/Ultra/FE/edge、Z Fold2〜8+Fold8 Ultra、Z Flip〜8、Note9/10+/20 Ultra、A7/A20〜A57、Feel2、M23）から実装し、modelKey() を明示関数として後でフェーズ1と整合確認できる形にする。
- IndexNowキー（新規生成・32桁hex）: 7ca158fbdaff261927df5615f825f0eb （生成器が dist ルートへ <key>.txt として出す。公開前提の値で秘密情報ではない）

- 2026-12-10 23:22 フェーズ1データ基盤 実装開始（collect/collect_buy/collect_specs/db_io、Pixel・モトローラ流用）。リポジトリ/デプロイはしない。

## アイコン候補（2026-12-10 23:22、アイコン担当）

- 公式キャラ調査：Galaxy専用の単一公式マスコットは無いが、Samsung Electronics公式バーチャルアバター G·NUSMAS（青い宇宙人・触角・大きな黒目、2022年発表）と、中南米公式デジタルインフルエンサー SAM（茶ボブ・青目・左目下ほくろ・そばかす・イヤーカフ、2022年公式採用）が存在。候補の軸はこの公式デザイン。
- 候補3案を icon-candidates/ に作成（顔アップ・無地背景・WebP、支出ゼロ）：A candidate-a-gnusmas.webp（G·NUSMAS風、極小サイズ判別性◎）／B candidate-b-sam.webp（SAM風アニメ調）／C candidate-c-galaxy-star.webp（銀河＋縦3連カメラ＋Sペンのオリジナル）。
- 詳細・出典URLは icon-candidates/README.md。社長選定待ち。リポジトリ/デプロイ等は未実施。

- 2026-12-10 23:30 フェーズ2生成器 実装完了（Pixel生成器流用・Galaxy適応）。
  - `scripts/generate_site.mjs`（約1600行）: サイト名「Galaxy買取＆販売価格観測所」、ORIGIN https://galaxy.kurousagi-investor.com、IndexNowキー 7ca158fbdaff261927df5615f825f0eb をdistルートへ `<key>.txt` 出力。トップ機種カードは販売最安＋買取最高の2行ペア、機種ページ `/galaxy/<slug>/`（例 s24-ultra / z-fold7 / note10-plus）、容量グループ、JANページ、ランキング、ポートフォリオ `/mylist/`（localStorage `galaxy-mylist`、合計・外す→元に戻す・共有URL）、検索 `/search/`、2台比較、業者7社ページ＋一覧、固定ページ（about/privacy/contact/pr）。
  - 機種同定 `modelKey()`: Ultra/+/FE/edge分離、Z Fold/Flip・Note・A・Feel・M対応、末尾5Gは機種名に含めない（例 Galaxy A55 5G→`galaxy a55`）。単体テスト19件PASS。**フェーズ1 collect.py の model_key と出力文字列の照合が統合時の必須確認**（関数冒頭コメントにも明記）。
  - 買取7社の表示名マップ（guestmobile/keitaispace/twinkle/mobileone/linxas/rakuen/rudeya）。DBに未知sourceがあっても落ちず業者として動的追加し警告を出す（価格を黙って落とさない）。表・release_dates.json が無くても生成可。
  - 手動広告スロット9533069498（ca-pub-9549524315892885、auto＋全幅レスポンシブ、main冒頭 div.ad-slot）を既定値で全ページ出力（Secrets非依存）。ヘッダー非追従・下部固定ナビ・姉妹サイト（既存8＋Pixel＋Galaxy＋本家＋ポイ活ラボ）と法務/連絡先はサイドバー内のみ。.hero-price分離＋line-height明示、表は720px以下で横スクロール。在庫0は販売NULL・直近在庫あり価格＋記録日、フリマ最安は中央値35%未満除外、未取得ラベルなし。PWAマニフェスト/sitemap/robots出力。assets/icon/*.b64・header.webp.b64 は有る場合のみ組み込む自動切替（無くても生成・検証PASSを実証）。
  - `scripts/verify_site.mjs`: Pixel版＋Galaxy追加（リンク切れ0、広告全ページ、sticky 0件、下部ナビ/マニフェスト/検索/ポートフォリオ全ページ、sitemap一致、インラインJS構文、姉妹Galaxy/Pixel、表スクロールCSS、galaxy-mylistキー）。
  - `.github/workflows/daily.yml`: cron `45 21 * * *`（06:45 JST）、workflow_dispatch、permissions contents:write、timeout 120分、収集→生成→FTP→IndexNow→DBコミット。collect_specs.py は日次で回さない。
  - `scripts/deploy_ftp.py`（Pixel流用）、`README.md`。
  - 検証: フェーズ1のDB（data/kansoku.db）が未完成のため、合成DB（13機種・14JAN・7社＋未知source1・フリマ在庫0/小物最安含む）でステージング生成60ページ・verify ALL PASS・リンク切れ0を確認。資産有り/無し両方で生成PASS。ステージング一式は削除済み。**実DBでの統合検証は親が後で実施**（data/には触れていない）。
- 2026-12-10 23:3x マスター収集完了: ラクウル957 JANからスマホ本体524 JAN・60機種を採用（S207/A123/Fold99/Flip74/Note16/Feel3/M2）。除外433件は理由別に runs へ記録。容量表記あり221件・型番あり408件・キャリア判定508件。
- 2026-12-10 23:4x 買取7社収集完了: ゲスト235行/784価格行・携帯空間165件/654・トゥインクル15/12・ドラゴン73/312・リンクサス694行/748・楽園62/45・ルデヤ21/14（価格行は新品+中古）。フリマ収集へ。
- 2026-12-10 23:51 ランタイム再起動でスペック収集が15/60機種で中断。DB実物で確認し、Wikipedia抽出修正（Japanラベル優先等）のうえ再実行する。フリマは完了済み（510 JANに中央値、count=0グループ3）。
- 2026-12-11 00:1x フェーズ1データ基盤 完了。
  - 実装: scripts/collect.py（マスター＋フリマ）/ collect_buy.py（買取7社）/ collect_specs.py（価格.com優先＋Wikipedia補完）/ db_io.py（Pixel流用）。全出典に打ち切りガード（401/403連続3・429連続3・例外連続5で出典打ち切り、runsにABORTED記録、既存行は消さない）。買取価格上限50万円ガード（店側桁ミス対策）と同日・同出典行の置換を実装。
  - マスター: ラクウル957 JAN→スマホ本体524 JAN・60機種（S207/A123/Z Fold99/Z Flip74/Note16/Feel3/M2）。除外433件（Watch83/Tab45/SSD77/音楽・ゲーム等208/他）。容量表記221件・型番408件・キャリア判定508件・画像491件・発売日524件（release_dates.json）。
  - 買取カバー: 482/524 JAN（92.0%）・60/60機種。出典別価格行（新品/中古）: ゲスト388/392・携帯空間327/327・リンクサス374/374・ドラゴン161/151・楽園49/0・ルデヤ14/0・トゥインクル12/0。
  - フリマ: 108グループ全クエリ成功、510 JANに中央値、count=0は3グループ14 JAN（S23 FE容量不明/Z Flip8 512GB/Z Flip8容量不明）。59/60機種。価格付き全体522/524（99.6%）。
  - スペック: 58/60機種（全項目55）。価格.com18機種・Wikipedia40機種（source明記、Japanラベル優先）。欠落: A21・Feel2は全項目（日本専用で出典なし）、A20/A7 display、Z Flip5 weight。Samsung公式JPはシリーズページへリダイレクトされ機種単位テキストが取れず不採用。
  - 異常監査: ①ゲストS26 Ultra 1TB新品2,100,500円は店側桁ミスと特定し上限ガードで除外・再収集済み。②楽園の次商品JAN誤拾い（A25に110,000円）を特定しJAN探索を自商品価格より前に限定して再収集済み。③used>new逆転17件は店側データ自体の逆転（ゲストA57 docomo行 61,500/75,000等）で、忠実に記録。④買取最高/フリマ中央値>2倍が16 JAN（S20+/Flip3/M23等、旧機種の未使用プレミアムとみられJAN直接照合でも同値）、<0.4倍は1 JAN（リンクサスS23 Ultra SIMフリー行が店側で一律30,500円）。誤対応と断定できるものは上記②のみで修正済み。
  - data/kansoku.sql ダンプ（4,202行・444,516バイト）＋別DB復元で全表件数一致を確認。data/kansoku.db保持、raw削除済み。
  - 残課題: 容量表記なし303 JAN（買取は型番照合で補完、フリマは容量不明グループの中央値）、キャリア不明16 JAN、画像なし33 JAN、A21/Feel2スペック出典なし、S23 FEフリマcount=0、リンクサス収集71ページで約5分（日次運用時は要時間確認）。

## 統合検証（2026-12-11 00:1x JST、親担当）
- フェーズ1（データ基盤）・フェーズ2（生成器）・アイコン候補3案を統合確認。
- model_key整合: collect.py と生成器 modelKey() は60機種で一致。ただし
  「GalaxyS10+ Olympic Games Edition」（空白なし表記）が生成器で同定漏れ
  だったため、生成器側で galaxy 直後の英字に空白を補う正規化を追加して解消。
- source名整合: DBの source（guestmobile/keitaispace/twinkle/mobileone/
  linxas/rakuen/rudeya、_used=中古）は生成器の表示名マップと一致。
- 実DBでステージング生成: **710ページ（60機種・524 JAN・業者7社）**、
  verify_site.mjs **ALL PASS**（リンク切れ0、広告スロット9533069498全ページ、
  position:sticky 0件、姉妹Galaxy/Pixel、表スクロールCSS、.hero-price等）。
- スマホ幅390px実レンダリング目視（トップ／Galaxy S24 Ultra機種ページ／
  ランキング）: 文字重なりなし、表のはみ出しなし、機種カード2行ペア表示OK。
  機種カード画像はソフマップ外部URL参照（URL自体は200確認済み。
  ヘッドレス撮影時はlazy-loadで未表示だったが実URLは有効）。
- 検証用 site-build/dist は削除済み。再生成は node scripts/generate_site.mjs。
- 明日の公開手順（社長作業は2点のみ）:
  1. アイコン候補A/B/Cから選択（icon-candidates/README.md）
  2. FTPパスワード入力（サブドメイン galaxy 追加・無料SSL・FTPアカウント・
     Secrets登録フォーム準備は親が実施し、パスワード欄だけ社長入力）
  その後: リポジトリ作成・ファイル投入（daily.ymlはApp権限の都合で
  ブラウザ作成が確実）、daily-update初回実行、本番で広告タグ＋配信確認、
  Search Consoleサイトマップ送信・登録リクエスト、既存観測所の姉妹サイトへ
  Galaxy追加、日報対象へ galaxy.kurousagi-investor.com 追加。

### ads.txt 欠落修正（2026-12-11）
- 本番 /ads.txt が500（生成器が ads.txt を出力していなかった）。ラブカ・ホロカのみ生成器出力ありで200、他観測所は全て同じ欠陥だった。
- 修正：scripts/generate_site.mjs の robots.txt 出力直後に ads.txt 出力を追加（google.com, pub-9549524315892885, DIRECT, f08c47fec0942fa0）。
- 公開完了条件に ads.txt 200確認を含める（再発防止）。

### フェーズ3 完了（2026-12-11 08:3x JST、公開準備の最終化）
- アイコン確定：社長が当初B案（SAM風）を選択後、C案（銀河モチーフ、
  candidate-c-galaxy-star.webp）へ変更。B案資産は未作成のため作り直しなし。
- アイコン一式を生成（scripts/make_icon.py、C案・顔中心クロップ
  (160,140)-(1440,1420)、maskableは全面）: assets/icon/ に
  favicon.ico/png・icon-192・icon-512・icon-maskable-512・
  apple-touch-icon の .b64。素材は icon-candidates/icon-source-c.webp.b64
  に保全。プレビュー icon-candidates/icon-preview-512.png / -48.png。
- ヘッダーバナー生成（scripts/make_header.py、2240x1120、キャラ左＋
  「Galaxy／買取＆販売価格観測所」右、Samsungブルー#1428a0→深紫紺
  グラデーション＋星、金アンダーライン）: assets/header.webp.b64。
  プレビューは icon-candidates/header-preview.png（社長確認用）。
- ads.txt出力は生成器に組込済みを確認（robots.txt直後、
  google.com, pub-9549524315892885, DIRECT, f08c47fec0942fa0）。
  生成dist/ads.txt の内容一致も確認。
- 再生成・検証: 710ページ（60機種・524 JAN・業者7社）、リンク切れ0、
  verify_site.mjs ALL PASS（広告スロット9533069498全ページ、
  position:sticky 0件、姉妹Galaxy/Pixel、表スクロールCSS等）。
  アイコン・ヘッダー・マニフェスト組込を確認（favicon/header.webp/
  icon-512 参照あり）。スマホ幅390pxでトップ／機種（Galaxy S24 Ultra）／
  ランキングを実レンダリング目視し、文字重なり・表のはみ出しなし。
  機種カード画像はソフマップ外部URL参照（ヘッドレス撮影時はlazy-loadで
  未表示、URL自体は以前200確認済み）。検証用distは削除済み。
- アップロード対象（リポジトリ投入用、22件）:
  .github/workflows/daily.yml（毎日06:45 JST開始＝cron 45 21 UTC、
  workflow_dispatch付き。App権限の都合でブラウザ作成が確実）、
  README.md、STATUS.md、data/kansoku.sql、data/release_dates.json、
  scripts/collect.py、scripts/collect_buy.py、scripts/collect_specs.py、
  scripts/db_io.py、scripts/deploy_ftp.py、scripts/generate_site.mjs、
  scripts/verify_site.mjs、scripts/make_icon.py、scripts/make_header.py、
  assets/header.webp.b64、assets/icon/apple-touch-icon.png.b64、
  assets/icon/favicon.ico.b64、assets/icon/favicon.png.b64、
  assets/icon/icon-192.png.b64、assets/icon/icon-512.png.b64、
  assets/icon/icon-maskable-512.png.b64、
  icon-candidates/icon-source-c.webp.b64。
  除外: data/kansoku.db（daily.ymlがkansoku.sqlから復元）、
  research-sources.md、icon-candidates/ の候補webp・プレビューpng。
- 残（親が実施）: リポジトリ作成・ファイル投入、サブドメイン
  galaxy.kurousagi-investor.com 追加・無料SSL、FTPアカウント、
  Secrets（FTP_HOST/FTP_USERは親、FTP_PASSWORDは社長入力）登録、
  daily-update初回実行、本番で広告タグ＋配信＋ads.txt 200確認、
  Search Consoleサイトマップ送信・登録リクエスト、
  既存観測所の姉妹サイトへGalaxy追加、日報対象へ追加。
- アップロード対象合計: 22件・約2.61MiB（2,732,116バイト、STATUS.md追記前実測）。

- 2026-12-11：存在しないURLが404でなく500になる欠陥の横展開修正。404.html生成が無かったため生成を追加し、生成器に `writePage(".htaccess", "ErrorDocument 404 /404.html\n")` をads.txt出力直後へ追加（node --check OK）。本番反映はdaily-update実行後。

## 2026-12-11 広告枠3枠化
- 社長指示（PVを下回る表示回数のサイトは広告数を増やし本家並みに近づける）を受け、生成器のlayoutに中盤枠（本文のh2区切り・約45%地点）と下部枠（フッター直前）を追加。main冒頭枠と合わせて1ページ3枠。ユニットは既存9533069498を再利用、追従型は使わない。ホロカのカードページ下部枠9754032555は維持し重複させない。ラブカは表示回数が本家並み（約3.9回/ページ）のため対象外。

## 2026-12-11 verify欠陥横展開修正（デジモンdaily #2失敗の横展開）
- verify_site.mjs: ad-slot正規表現を /class="ad-slot[ "]/ へ（3枠化の ad-slot-top 等に一致）、sitemap判定をページ数-1（404除く）へ。generate_site.mjs: 中盤広告がcompareページのscript内h2へ挿入されJSを壊していたため、script範囲内のh2を除外。ローカル生成＋verify ALL PASS確認後 push 84fe4e9。
- daily.yml の manifest git add 分離（存在時のみ追加）はローカル修正済みだが、コネクタにworkflows権限が無く未push（ブラウザ編集が必要）。リモートに data/deploy-manifest.json は存在するため現状のgit addは失敗しない。

## 2026-12-11 販売価格の出典追加（社長指示「販売が圧倒的に弱い」）
- 販売出典がYahoo!フリマのみだったため、にこスマ／楽天ラクマ／ヤフオク（即決・固定価格のみ）を
  scripts/collect_sale.py として追加。collect.py all から自動実行（ワークフロー変更なし）。
  通常HTTPのみ、403/429で出典打ち切り、SOLD・ジャンク・アクセサリ除外。
- 表示：機種・容量・JANページに「販売価格（出典別）」表（最安・中央値・件数・記録日・出典リンク）、
  トップの販売価格は全出典の最安＋出典名。sale_statsテーブル新設。
- 取得不可：イオシス403、じゃんぱら停止中、ゲオ403、メルカリ静的取得不可、
  ハードオフはrobotsで検索禁止、ブックオフはスマホ本体取扱なし。

## 2026-12-12 CPU・モデム比較（社長指示）
- 性能ランキングに「CPU性能（Geekbench 6 マルチコア順）」表を追加。搭載SoC（日本国内モデル仕様の対応表 scripts/cpu_specs.mjs）・Geekbench 6シングル/マルチ（NanoReview SoC平均、2026-12-12取得、出典リンク明記）・モデム名・理論最大下り速度（SoCベンダー公表値）・買取最高値を表示。CPUランキング52機種（全60機種中、スコア出典なし8機種は表外）。
- 2台比較と機種ページのスペック表にもCPUスコア・モデムを追加。対応バンドはキャリアモデルで変わるため一覧は載せず、公式仕様確認の注記を付けた。推測値は入れず、出典の無い項目は空欄。
- ローカル生成＋検証（verify ALL PASS、モトローラは生成器のリンク/ヒーローガード異常0）確認後push。本番反映はdaily-update手動実行が必要。

## 2026-12-12 フリマ・値動きランキング削除（社長指示）
- ランキングページから「フリマ最安ランキング」と「値動きランキング（買取最高値・前日比）」の2セクションを削除。トップの案内文とランキングページのメタ説明も「逆転・性能・バッテリー容量など」に更新。逆転ランキング・性能ランキング（CPU・モデム比較）は維持。
- ローカル生成＋verify ALL PASS、生成HTMLに削除対象見出し0件を実測。生成物は削除済み。本番反映はdaily-update手動実行が必要。
