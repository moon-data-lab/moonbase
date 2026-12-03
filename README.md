# 月データ探索教材

月の公開データを共通の座標系にそろえ、ブラウザで地点の環境を参照し、表データを取得できる教材です。

| ページ | URL |
|---|---|
| 3次元Webアプリケーション | https://moon-data-lab.github.io/moonbase/ |
| データダウンロードページ | https://moon-data-lab.github.io/moonbase/data.html |

## 構成

| フォルダ | 内容 |
|---|---|
| `data/` | 共有データ基盤（CSV 11種）。取得元と前処理は `data/SOURCES.md`、ライセンスは `data/LICENSES.md` |
| `tools/` | 公開データから `data/` の CSV を作る前処理スクリプト |
| `webapp/react/` | 3次元Webアプリケーション（React、TypeScript、Three.js、Vite） |
| `webapp/assemble.py` | データダウンロードページの生成 |

## データ

| ファイル | 内容 |
|---|---|
| `craters_subset.csv` | クレーターの緯度経度・直径・形 |
| `craters_3d.csv` | クレーターの直径と深さ |
| `deepcraters.csv` | クレーターの推定地質年代 |
| `diviner_global.csv.gz` | 月面の温度（現地時間0〜23時の1日のカーブ） |
| `lola_polar_illumination.csv` | 月の南極・北極の日照率・永久影率・傾斜 |
| `maria_boundaries.csv` | 月の海・大洋 23件の中心座標と半径 |
| `moon_geology_grid.csv` | 月全体の相対地質年代・海陸の区分（1度グリッド） |
| `diviner_nighttime.csv.gz` | 月面の夜の最低温度と、その緯度平均からのずれ（異常） |
| `isochron_reference.csv` | クレーター密度 → 絶対年代 の参照表 |
| `site_environment.csv` | 月全体の環境指標（1度グリッド。海陸・温度・地球の見えかた） |
| `candidate_regions.csv` | 8つの地域の緯度経度の範囲 |

各データの適用限界は、データダウンロードページに記しています。

## 手元でのビルド

```
cd webapp/react
npm ci
npm run build
cd ../..
python webapp/assemble.py
```

## ライセンス

コードと文書は Apache License 2.0 です。データと画像には、それぞれ元のライセンスが適用されます。
`data/LICENSES.md` と `NOTICE` を参照してください。
