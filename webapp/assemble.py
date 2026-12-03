# -*- coding: utf-8 -*-
"""データダウンロードページ webapp/data.html と配布ファイル webapp/_dl/ を、
data/ の実ファイルから生成する。GitHub Actions から呼ばれる。ローカルでは
`python webapp/assemble.py` で実行する。
"""
import argparse
import codecs
import csv
import gzip
import html
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEBAPP = ROOT / "webapp"

# ファイル名 → (見出し, 説明, ライセンス, 出典)
CATALOG = {
    'craters_subset.csv': ('クレーターの緯度経度・直径・形', '月クレーターDB（Robbins 2019）から直径8km以上を抽出。離心率・扁平率で円からのずれがわかる。', 'パブリックドメイン（NASA PDS / USGS）', 'Robbins, S. J. (2019), JGR Planets 124, 871–892. NASA PDS Annex / USGS Astrogeology'),
    'craters_3d.csv': ('クレーターの直径と深さ', '3D形態情報つきカタログ（Wang ほか 2021）から直径10km以上を抽出し、列名を変えて CSV にした（値は未加工）。', 'CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)', 'Wang, Y., Wu, B., Xue, H., Li, X. & Ma, J. (2021), JGR Planets 126, e2020JE006728. データ: Zenodo 10.5281/zenodo.4983248'),
    'deepcraters.csv': ('クレーターの推定地質年代', '嫦娥1・2号データから機械学習で抽出し、地質年代（1=最古〜5=最新）を推定したカタログ。Aged サブセット（Age列つき）を抽出した。', 'CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)', 'Yang, C., Zhao, H., Bruzzone, L. ほか (2020), Nature Communications 11, 6358. データ: figshare 10.6084/m9.figshare.12768539'),
    'diviner_global.csv.gz': ('月面の温度（現地時間0〜23時の1日のカーブ）', 'LRO Diviner の瞬間温度の分布24枚を現地時間にそろえ、1日の温度変化に再構成したもの。全球0.5度間隔。', 'パブリックドメイン（NASA）', 'UCLA Diviner チーム level-4 製品。背景: Williams, J.-P. ほか (2017), Icarus 283, 300–325'),
    'lola_polar_illumination.csv': ('月の南極・北極の日照率・永久影率・傾斜', 'LOLA チームが公開している日照率と永久影の地図（LOLA の地形から Mazarico ほか (2011) の手法で計算されたもの）と、傾斜の地図（GDR 240m 基線, LDSM）を、約1 km の間隔に平均して整理。南北緯82.96〜90度。', 'パブリックドメイン（NASA）', 'LRO LOLA Team (NASA GSFC / MIT)。日照: Mazarico ほか (2011), Icarus 211。傾斜: LOLA GDR LDSM (PDS)'),
    'maria_boundaries.csv': ('月の海・大洋 23件の中心座標と半径', 'USGS / IAU 地名辞典から抽出した海と大洋の中心座標と近似半径。', 'パブリックドメイン', 'USGS / IAU Gazetteer of Planetary Nomenclature'),
    'moon_geology_grid.csv': ('月全体の相対地質年代・海陸の区分（1度グリッド）', 'USGS の月統合地質図（1:5,000,000）を1度格子（64,800点）に割り当てた相対地質年代と海陸の区分。', 'パブリックドメイン（USGS）', 'Fortezzo, C. M., Spudis, P. D. & Harrel, S. L. (2020), Unified Geologic Map of the Moon 1:5,000,000（51st LPSC, #2760）. USGS'),
    'diviner_nighttime.csv.gz': ('月面の夜の最低温度と、その緯度平均からのずれ（異常）', 'Diviner の夜の最低温度（temp_min_K）と、緯度平均を引いた異常（temp_min_anomaly_K）。異常が正＝夜も冷めにくい＝岩が多い（熱物性の代理）。「周りと違うふるまいの場所」を探す手がかりになります。', 'パブリックドメイン（NASA）', 'UCLA Diviner チーム level-4 製品。背景: Williams, J.-P. ほか (2017), Icarus 283'),
    'isochron_reference.csv': ('クレーター密度 → 絶対年代 の参照表', '各年代（0.5〜4.3 Ga）で期待されるクレーター密度を、Neukum の生産関数と月の編年関数（Neukum et al. 2001）から計算した表。', '参考文献ベースの計算値（式は Neukum et al. 2001）', 'Neukum, G., Ivanov, B. A., Hartmann, W. K. (2001), Space Science Reviews 96'),
    'site_environment.csv': ('月全体の環境指標（1度グリッド。海陸・温度・地球の見えかた）', '月全体を同じ指標で比べるための1度格子。海陸、相対年代、1日の温度の最大・最小・差、夜の最低温度、正午の太陽高度、地球の仰角、傾斜、標高。', 'パブリックドメイン（USGS / NASA 由来）＋幾何計算', 'moon_geology_grid.csv（USGS 統合地質図）＋ diviner_global/diviner_nighttime（UCLA Diviner）＋ 幾何計算。tools/build_site_environment.py'),
    'candidate_regions.csv': ('8つの地域の緯度経度の範囲', '地域名と緯度経度の範囲（最小・最大）の表。site_environment から地域ごとに値を切り出すための手キュレーション表。経度180度をまたぐ地域は lon_max を180より大きい値で書いています（182 は −178 と同じ）。', 'パブリックドメイン（USGS 座標）＋各ミッション文献', "USGS / IAU Gazetteer ＋ 各ミッション・構想（Artemis III / LCRT / Chang'e 4,6 ほか）"),
}

# ファイル名 → 適用限界
LIMITS = {
    'craters_subset.csv': '直径8 km未満のクレーターは含まない。直径と形は、リムに円と楕円を当てはめた値である。',
    'craters_3d.csv': '直径10 km未満は含まない。深さは現在の地形の値であり、形成時の深さではない。',
    'deepcraters.csv': '対象はおおむね緯度±65度の範囲である。年代は機械学習による推定であり、区分ごとの個数は論文本文の値と異なる。元データの説明は、直径が実際よりやや大きいとしている。',
    'diviner_global.csv.gz': '緯度±70度より極側では、1日の変化の形が崩れる。整数時への補間のため、日の出と日の入りの付近は元データと差がある。',
    'lola_polar_illumination.csv': '値は約1 km間隔の平均であり、地点の最大値は表せない。傾斜は極点から0.7度以内が欠測である。',
    'maria_boundaries.csv': '海を円で近似しているため、面積の計算には向かない（円の合計は地質図の海の面積より大きい）。',
    'moon_geology_grid.csv': '各格子の中心の区分だけを表すため、境界付近の混在は表せない。',
    'diviner_nighttime.csv.gz': '夜の温度の異常は岩の多さと関係する指標であり、岩の量を直接測った値ではない。',
    'isochron_reference.csv': '公表された式による計算値であり、観測値ではない。実際の年代推定には、二次クレーターや数える範囲の影響を考える必要がある。',
    'site_environment.csv': '温度の列は緯度±70度より極側で信頼できない。傾斜は緯度85度以上が欠測である。太陽高度と地球の仰角は、地形と秤動を考えない。',
    'candidate_regions.csv': '矩形で設定した範囲であり、公式の着陸候補域ではない。',
}

DATA = list(CATALOG)


def _fmt_bytes(n: int) -> str:
    x = float(n)
    for unit in ("B", "KB", "MB"):
        if x < 1024 or unit == "MB":
            return f"{x:.0f} {unit}" if unit == "B" else f"{x:.1f} {unit}"
        x /= 1024
    return f"{x:.1f} MB"


def _preview_rows(path: pathlib.Path, gz: bool, n: int = 6):
    opener = gzip.open if gz else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        header = next(r)
        rows = [next(r, None) for _ in range(n)]
    return header, [x for x in rows if x is not None]


def _table_html(header, rows) -> str:
    th = "".join(f"<th>{html.escape(c)}</th>" for c in header)
    trs = ""
    for row in rows:
        tds = "".join(f"<td>{html.escape(c)}</td>" for c in row)
        trs += f"<tr>{tds}</tr>"
    return f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def write_data_catalog() -> None:
    """webapp/data.html を実データから生成する。"""
    sections = []
    for fname, (title, desc, lic, src) in CATALOG.items():
        gz = fname.endswith(".gz")
        srcfile = ROOT / "data" / fname
        header, rows = _preview_rows(srcfile, gz)
        size = srcfile.stat().st_size
        n_rows = sum(1 for _ in (gzip.open(srcfile, "rt", encoding="utf-8") if gz
                                 else open(srcfile, "rt", encoding="utf-8"))) - 1

        # data.html はサイト直下、CSV 実体も /data/ に直接置く
        dl = f'<a class="dl" href="./data/{fname}" download>{fname}（{_fmt_bytes(size)}）</a>'
        if gz:
            plain = fname[:-3]  # .gz を外した名前（assemble が content に展開して置く）
            with gzip.open(srcfile, "rb") as fz:
                plain_size = sum(len(b) for b in iter(lambda: fz.read(1 << 20), b""))
            dl = (f'<a class="dl" href="./data/{plain}" download>{plain}（展開版・{_fmt_bytes(plain_size)}）</a>'
                  f'<a class="dl alt" href="./data/{fname}" download>{fname}（{_fmt_bytes(size)}・gzip圧縮）</a>')

        sections.append(f"""
  <section>
    <h2>{html.escape(title)}</h2>
    <p class="desc">{html.escape(desc)}</p>
    <p class="desc"><strong>適用限界：</strong>{html.escape(LIMITS[fname])}</p>
    <p class="meta">{n_rows:,} 行 ／ {len(header)} 列 ／ ライセンス：{html.escape(lic)}<br>
       出典：{html.escape(src)}</p>
    <p class="dls">{dl}</p>
    <details><summary>先頭の数行を見る</summary>
    {_table_html(header, rows)}
    </details>
  </section>""")

    template = (WEBAPP / "data.template.html").read_text(encoding="utf-8")
    (WEBAPP / "data.html").write_text(
        template.replace("<!--SECTIONS-->", "\n".join(sections)), encoding="utf-8")
    print(f"wrote {WEBAPP / 'data.html'}")


def stage_downloads(dl_dir: pathlib.Path) -> None:
    """データ一覧ページから直接落とせる CSV を用意する。Diviner は gz と展開版の両方を置く。"""
    if dl_dir.exists():
        shutil.rmtree(dl_dir)
    dl_dir.mkdir(parents=True)
    for name in DATA:
        data = (ROOT / "data" / name).read_bytes()
        if not name.endswith(".gz") and not data.isascii():
            # 日本語を含む CSV は、Excel で直接開いても化けないように BOM を付ける
            # （配るコピーだけ。data/ の原本は変えない）
            data = codecs.BOM_UTF8 + data.removeprefix(codecs.BOM_UTF8)
        (dl_dir / name).write_bytes(data)
        if name.endswith(".gz"):
            with gzip.open(ROOT / "data" / name, "rb") as fi, \
                 open(dl_dir / name[:-3], "wb") as fo:
                shutil.copyfileobj(fi, fo)
    print(f"staged downloads -> {dl_dir}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dl-out", default=str(WEBAPP / "_dl"), help="配布ファイルの出力先")
    args = ap.parse_args()
    write_data_catalog()
    stage_downloads(pathlib.Path(args.dl_out).resolve())


if __name__ == "__main__":
    main()
