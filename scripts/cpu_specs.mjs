// CPU・モデム比較データ（2026-12-12 社長指示で追加）
// 搭載SoCは日本国内モデルの公表仕様に基づく対応表。裏取りできない機種は入れない（空欄）。
// Geekbench 6 スコアは NanoReview「Smartphone Processors Ranking」のSoC平均値
// （シングル/マルチ、2026-12-12取得 https://nanoreview.net/en/soc-list/rating ）。
// 機種・冷却・ファームウェアで実測は前後する。出典に無いSoCはスコア空欄。
// モデム名・理論最大下り速度はSoCベンダーの公表仕様。対応バンド・実速度は
// キャリアモデルと回線条件で変わるため、バンド一覧は載せない。
export const CPU_SPECS = {
 "z-fold8-ultra": {
  "chip": "Snapdragon 8 Elite Gen 5",
  "gbSingle": 3639,
  "gbMulti": 11047,
  "modem": "Snapdragon X85 5G",
  "fiveG": true,
  "downGbps": 12.5
 },
 "z-fold8": {
  "chip": "Snapdragon 8 Elite Gen 5",
  "gbSingle": 3639,
  "gbMulti": 11047,
  "modem": "Snapdragon X85 5G",
  "fiveG": true,
  "downGbps": 12.5
 },
 "z-flip8": {
  "chip": "Snapdragon 8 Elite Gen 5",
  "gbSingle": 3639,
  "gbMulti": 11047,
  "modem": "Snapdragon X85 5G",
  "fiveG": true,
  "downGbps": 12.5
 },
 "a57": {
  "chip": "Samsung Exynos 1680",
  "gbSingle": 1382,
  "gbMulti": 4477,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "s26-ultra": {
  "chip": "Snapdragon 8 Elite Gen 5",
  "gbSingle": 3639,
  "gbMulti": 11047,
  "modem": "Snapdragon X85 5G",
  "fiveG": true,
  "downGbps": 12.5
 },
 "s26-plus": {
  "chip": "Snapdragon 8 Elite Gen 5",
  "gbSingle": 3639,
  "gbMulti": 11047,
  "modem": "Snapdragon X85 5G",
  "fiveG": true,
  "downGbps": 12.5
 },
 "s26": {
  "chip": "Snapdragon 8 Elite Gen 5",
  "gbSingle": 3639,
  "gbMulti": 11047,
  "modem": "Snapdragon X85 5G",
  "fiveG": true,
  "downGbps": 12.5
 },
 "z-fold7": {
  "chip": "Snapdragon 8 Elite",
  "gbSingle": 3013,
  "gbMulti": 9287,
  "modem": "Snapdragon X80 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "z-flip7": {
  "chip": "Samsung Exynos 2500",
  "gbSingle": 2285,
  "gbMulti": 7874,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "a36": {
  "chip": "Snapdragon 6 Gen 3",
  "gbSingle": 1013,
  "gbMulti": 3000,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "a25": {
  "chip": "Samsung Exynos 1280",
  "gbSingle": 956,
  "gbMulti": 2082,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.55
 },
 "s25-ultra": {
  "chip": "Snapdragon 8 Elite",
  "gbSingle": 3013,
  "gbMulti": 9287,
  "modem": "Snapdragon X80 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "s25": {
  "chip": "Snapdragon 8 Elite",
  "gbSingle": 3013,
  "gbMulti": 9287,
  "modem": "Snapdragon X80 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "s24-fe": {
  "chip": "Samsung Exynos 2400e",
  "gbSingle": 2045,
  "gbMulti": 6397,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": null
 },
 "z-fold6": {
  "chip": "Snapdragon 8 Gen 3",
  "gbSingle": 2203,
  "gbMulti": 6511,
  "modem": "Snapdragon X75 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "z-flip6": {
  "chip": "Snapdragon 8 Gen 3",
  "gbSingle": 2203,
  "gbMulti": 6511,
  "modem": "Snapdragon X75 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "a55": {
  "chip": "Samsung Exynos 1480",
  "gbSingle": 1137,
  "gbMulti": 3437,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 5.1
 },
 "s24-ultra": {
  "chip": "Snapdragon 8 Gen 3",
  "gbSingle": 2203,
  "gbMulti": 6511,
  "modem": "Snapdragon X75 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "s24": {
  "chip": "Snapdragon 8 Gen 3",
  "gbSingle": 2203,
  "gbMulti": 6511,
  "modem": "Snapdragon X75 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "s23-fe": {
  "chip": "Snapdragon 8 Gen 1",
  "gbSingle": 1662,
  "gbMulti": 4188,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "z-fold5": {
  "chip": "Snapdragon 8 Gen 2",
  "gbSingle": 2004,
  "gbMulti": 5311,
  "modem": "Snapdragon X70 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "z-flip5": {
  "chip": "Snapdragon 8 Gen 2",
  "gbSingle": 2004,
  "gbMulti": 5311,
  "modem": "Snapdragon X70 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "a54": {
  "chip": "Samsung Exynos 1380",
  "gbSingle": 1008,
  "gbMulti": 2710,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 3.79
 },
 "s23-ultra": {
  "chip": "Snapdragon 8 Gen 2",
  "gbSingle": 2004,
  "gbMulti": 5311,
  "modem": "Snapdragon X70 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "s23": {
  "chip": "Snapdragon 8 Gen 2",
  "gbSingle": 2004,
  "gbMulti": 5311,
  "modem": "Snapdragon X70 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "a23": {
  "chip": "MediaTek Dimensity 700",
  "gbSingle": 690,
  "gbMulti": 1736,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "z-fold4": {
  "chip": "Snapdragon 8+ Gen 1",
  "gbSingle": 1761,
  "gbMulti": 4688,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "z-flip4": {
  "chip": "Snapdragon 8+ Gen 1",
  "gbSingle": 1761,
  "gbMulti": 4688,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "a53": {
  "chip": "Samsung Exynos 1280",
  "gbSingle": 956,
  "gbMulti": 2082,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.55
 },
 "s22-ultra": {
  "chip": "Snapdragon 8 Gen 1",
  "gbSingle": 1662,
  "gbMulti": 4188,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "s22": {
  "chip": "Snapdragon 8 Gen 1",
  "gbSingle": 1662,
  "gbMulti": 4188,
  "modem": "Snapdragon X65 5G",
  "fiveG": true,
  "downGbps": 10
 },
 "m23": {
  "chip": "Snapdragon 750G",
  "gbSingle": 601,
  "gbMulti": 1882,
  "modem": "Snapdragon X52 5G",
  "fiveG": true,
  "downGbps": 3.7
 },
 "a22": {
  "chip": "MediaTek Dimensity 700",
  "gbSingle": 690,
  "gbMulti": 1736,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.77
 },
 "z-fold3": {
  "chip": "Snapdragon 888",
  "gbSingle": 1500,
  "gbMulti": 3537,
  "modem": "Snapdragon X60 5G",
  "fiveG": true,
  "downGbps": 7.5
 },
 "z-flip3": {
  "chip": "Snapdragon 888",
  "gbSingle": 1500,
  "gbMulti": 3537,
  "modem": "Snapdragon X60 5G",
  "fiveG": true,
  "downGbps": 7.5
 },
 "a52": {
  "chip": "Snapdragon 750G",
  "gbSingle": 601,
  "gbMulti": 1882,
  "modem": "Snapdragon X52 5G",
  "fiveG": true,
  "downGbps": 3.7
 },
 "s21-ultra": {
  "chip": "Snapdragon 888",
  "gbSingle": 1500,
  "gbMulti": 3537,
  "modem": "Snapdragon X60 5G",
  "fiveG": true,
  "downGbps": 7.5
 },
 "s21": {
  "chip": "Snapdragon 888",
  "gbSingle": 1500,
  "gbMulti": 3537,
  "modem": "Snapdragon X60 5G",
  "fiveG": true,
  "downGbps": 7.5
 },
 "s21-plus": {
  "chip": "Snapdragon 888",
  "gbSingle": 1500,
  "gbMulti": 3537,
  "modem": "Snapdragon X60 5G",
  "fiveG": true,
  "downGbps": 7.5
 },
 "a32": {
  "chip": "MediaTek Dimensity 720",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.34
 },
 "a51": {
  "chip": "Samsung Exynos 980",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "5Gモデム内蔵",
  "fiveG": true,
  "downGbps": 2.55
 },
 "z-fold2": {
  "chip": "Snapdragon 865+",
  "gbSingle": 1254,
  "gbMulti": 3297,
  "modem": "Snapdragon X55 5G（外付け）",
  "fiveG": true,
  "downGbps": 7.5
 },
 "a21": {
  "chip": "Samsung Exynos 7884B",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "note20-ultra": {
  "chip": "Snapdragon 865+",
  "gbSingle": 1254,
  "gbMulti": 3297,
  "modem": "Snapdragon X55 5G（外付け）",
  "fiveG": true,
  "downGbps": 7.5
 },
 "s20-ultra": {
  "chip": "Snapdragon 865",
  "gbSingle": 1169,
  "gbMulti": 3191,
  "modem": "Snapdragon X55 5G（外付け）",
  "fiveG": true,
  "downGbps": 7.5
 },
 "a41": {
  "chip": "Samsung Exynos 7904",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "s20-plus": {
  "chip": "Snapdragon 865",
  "gbSingle": 1169,
  "gbMulti": 3191,
  "modem": "Snapdragon X55 5G（外付け）",
  "fiveG": true,
  "downGbps": 7.5
 },
 "s20": {
  "chip": "Snapdragon 865",
  "gbSingle": 1169,
  "gbMulti": 3191,
  "modem": "Snapdragon X55 5G（外付け）",
  "fiveG": true,
  "downGbps": 7.5
 },
 "z-flip": {
  "chip": "Snapdragon 855+",
  "gbSingle": 1031,
  "gbMulti": 2864,
  "modem": "LTE（5Gは外付けモデム機のみ）",
  "fiveG": false,
  "downGbps": null
 },
 "fold": {
  "chip": "Snapdragon 855",
  "gbSingle": 968,
  "gbMulti": 2731,
  "modem": "LTE（5Gは外付けモデム機のみ）",
  "fiveG": false,
  "downGbps": null
 },
 "a20": {
  "chip": "Samsung Exynos 7884B",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "note10-plus": {
  "chip": "Samsung Exynos 9825",
  "gbSingle": 1035,
  "gbMulti": 2528,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "a7": {
  "chip": "Samsung Exynos 7885",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "a30": {
  "chip": "Samsung Exynos 7904",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "s10": {
  "chip": "Samsung Exynos 9820",
  "gbSingle": 1008,
  "gbMulti": 2710,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "s10-plus": {
  "chip": "Samsung Exynos 9820",
  "gbSingle": 1008,
  "gbMulti": 2710,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "feel2": {
  "chip": "Samsung Exynos 7885",
  "gbSingle": null,
  "gbMulti": null,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "note9": {
  "chip": "Samsung Exynos 9810",
  "gbSingle": 744,
  "gbMulti": 1863,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "s9-plus": {
  "chip": "Samsung Exynos 9810",
  "gbSingle": 744,
  "gbMulti": 1863,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 },
 "s9": {
  "chip": "Samsung Exynos 9810",
  "gbSingle": 744,
  "gbMulti": 1863,
  "modem": "LTE",
  "fiveG": false,
  "downGbps": null
 }
};
