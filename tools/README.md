# tools — 前処理スクリプト

公開データから `data/` の CSV を作る手順です。取得元と値の復元式は [`../data/SOURCES.md`](../data/SOURCES.md) にまとめています。

| スクリプト | 生成物 |
|---|---|
| `build_crater_catalogs.py` | `craters_subset.csv`、`craters_3d.csv`、`deepcraters.csv` |
| `build_diviner_curve.py` | `diviner_global.csv.gz` |
| `build_diviner_nighttime.py` | `diviner_nighttime.csv.gz` |
| `build_lola_illum.py` | `lola_polar_illumination.csv` の日照率と永久影率 |
| `build_slope.py` | `lola_polar_illumination.csv` の傾斜 |
| `build_geology_grid.py` | `moon_geology_grid.csv` |
| `build_site_environment.py`、`build_global_slope.py`、`build_global_elevation.py` | `site_environment.csv` |
| `build_isochron.py` | `isochron_reference.csv` |

`maria_boundaries.csv` と `candidate_regions.csv` は手作業で作成しました。生データは `tools/_cache/` に置き、コミットしません。
