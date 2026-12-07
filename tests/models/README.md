# Test models

Five finished props built from `tests/images/19-23` by `tests/run_inflate_tests.py` (cases 19-23),
kept here as sample output. All pass `check_mesh.py`.

| File | Preset | Size (m) | Tris |
|---|---|---|---|
| 19_burger.glb | food | 0.14 x 0.09 x 0.11 | 474 |
| 20_police_badge.glb | sticker, flat | 0.12 x 0.12 x 0.005 | 280 |
| 21_cat_plush.glb | plush | 0.30 x 0.19 x 0.45 | 724 |
| 22_cactus_pot.glb | plush | 0.45 x 0.26 x 0.90 | 816 |
| 23_shop_sign.glb | sign | 1.80 x 0.03 x 1.14 | 1552 |

Rebuild: `python tests/make_test_images.py` then `python tests/run_inflate_tests.py --only 19,20,21,22,23`.
