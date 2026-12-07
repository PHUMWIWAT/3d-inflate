# Sand3D example programs — Sand3D Nature

Real programs from the [Sand3D Nature](https://huggingface.co/datasets/Sandflow/sand3d-nature) dataset (Sand3D Nature dataset by Sandflow, CC BY 4.0). Keep the header of each file when you copy
or adapt one: it carries the credit.

Picked by `scripts/sand3d/dataset_tool.py examples` (filters: style=low-poly, tris<=5000, score>=0.9), best score first,
then shortest, spread over domains and families.

| File | Family | Joints | Chars | What it shows |
|------|--------|-------:|------:|---------------|
| [young_whip_coral_cluster.py](young_whip_coral_cluster.py) | branching-corals | 0 | 3519 | `Frame`, `hull`, `loft`, `noise`, `ring`, `scatter`, `snap`, `station` |
| [young_water_clover_swamp_patch.py](young_water_clover_swamp_patch.py) | floating-plants | 0 | 4914 | `Frame`, `Frames`, `along`, `bend`, `copy`, `extrude`, `hull`, `noise` |
| [bare_forked_branch_cluster.py](bare_forked_branch_cluster.py) | branches-and-twigs | 0 | 2919 | `Frame`, `branches`, `hull`, `noise`, `ring`, `snap`, `vary`, `wire` |
| [dark_beach_walking_stick.py](dark_beach_walking_stick.py) | handmade-wooden-tools | 0 | 1947 | `join`, `loft`, `noise`, `station`, `wire` |
| [snow_covered_twig_litter.py](snow_covered_twig_litter.py) | forest-floor-litter | 0 | 6590 | `Frame`, `cylinder`, `displace`, `extrude`, `join`, `loft`, `noise`, `poly` |
| [spring_riverbank_liverwort.py](spring_riverbank_liverwort.py) | mosses-and-liverworts | 0 | 4695 | `Frame`, `Frames`, `chamfer`, `displace`, `extrude`, `hull`, `noise`, `poly` |
| [enoki_cluster.py](enoki_cluster.py) | cap-mushrooms | 0 | 4036 | `Frame`, `along`, `cone`, `loft`, `poly`, `revolve`, `ring`, `snap` |
| [bamboo_culm_cross_section.py](bamboo_culm_cross_section.py) | bamboo-plants | 0 | 8856 | `Frame`, `Frames`, `body`, `displace`, `extrude`, `lay`, `local`, `loft` |
| [solitary_snakes_head_fritillary.py](solitary_snakes_head_fritillary.py) | bell-and-trumpet-flowers | 0 | 4831 | `Frame`, `Frames`, `along`, `cone`, `hull`, `loft`, `noise`, `ring` |
| [solitary_wind_shaped_snowdrift.py](solitary_wind_shaped_snowdrift.py) | snow-forms | 0 | 1565 | `hull`, `noise`, `smooth` |
| [dark_beach_nesting_scrape.py](dark_beach_nesting_scrape.py) | nests-and-eggs | 0 | 4231 | `bend`, `cut`, `extrude`, `hull`, `noise`, `poly`, `ring`, `scatter` |
| [low_poly_transverse_dune.py](low_poly_transverse_dune.py) | dunes-and-sand-forms | 0 | 3447 | `box`, `displace`, `noise`, `smooth` |
| [moss_overtaken_memory_tile.py](moss_overtaken_memory_tile.py) | toys-and-games | 0 | 6672 | `Frame`, `Frames`, `chamfer`, `copy`, `cut`, `displace`, `extrude`, `hull` |
| [angular_air_plant_cluster.py](angular_air_plant_cluster.py) | epiphytes-and-air-plants | 0 | 3723 | `loft`, `ring`, `scale`, `station`, `vary`, `wire` |
| [parking_barrier.py](parking_barrier.py) | street-and-park-fixtures | 0 | 4744 | `Frame`, `bbox`, `box`, `chamfer`, `cut`, `cylinder`, `displace`, `extrude` |
| [linseed.py](linseed.py) | pods-and-seeds | 0 | 2316 | `grid`, `hull`, `ring`, `smooth` |
| [rough_opal_stone.py](rough_opal_stone.py) | gemstones | 0 | 2490 | `hull` |
| [hedge_crescent.py](hedge_crescent.py) | hedges | 0 | 3296 | `Frame`, `displace`, `extrude`, `hull`, `poly`, `scatter`, `wire` |
| [euphorbia_obesa_cluster.py](euphorbia_obesa_cluster.py) | globular-cacti | 0 | 2975 | `Frame`, `cone`, `loft`, `poly`, `ring`, `snap`, `vary` |
| [charred_stump_cluster.py](charred_stump_cluster.py) | dead-and-ancient-trees | 0 | 6515 | `Frame`, `Frames`, `along`, `branches`, `cylinder`, `extrude`, `hull`, `loft` |
| [low_poly_fjord.py](low_poly_fjord.py) | shorelines-and-tide-pools | 0 | 3820 | `box`, `copy`, `cut`, `delete`, `displace`, `extrude`, `fill`, `join` |
| [sea_palm_kelp.py](sea_palm_kelp.py) | kelps-and-brown-seaweeds | 0 | 4225 | `ellipse`, `local`, `loft`, `ring`, `spline`, `station`, `sweep`, `vary` |
| [fantasy_swamp_broad_leaved_pondweed.py](fantasy_swamp_broad_leaved_pondweed.py) | submerged-plants | 0 | 7754 | `Frame`, `extrude`, `hull`, `poly`, `ring`, `sphere`, `wire` |
| [alien_helicopter_seed_cluster.py](alien_helicopter_seed_cluster.py) | cones-catkins-and-seed-heads | 0 | 3023 | `Frame`, `hull`, `loft`, `station`, `vary`, `wire` |
| [spring_tundra_snow_cluster.py](spring_tundra_snow_cluster.py) | snow-and-ice-builds | 0 | 3951 | `Frame`, `Frames`, `box`, `cone`, `copy`, `cut`, `hull`, `intersect` |
| [lightning_split_stump.py](lightning_split_stump.py) | stumps | 0 | 6629 | `Frame`, `bbox`, `grid`, `hull`, `loft`, `ring`, `station`, `transform` |
| [snow_covered_crustose_lichen.py](snow_covered_crustose_lichen.py) | lichens | 0 | 6258 | `Frame`, `grid`, `hull`, `noise`, `ring`, `snap` |
| [rufous_rubber_cup.py](rufous_rubber_cup.py) | cup-and-jelly-fungi | 0 | 4333 | `Frame`, `Frames`, `bbox`, `cut`, `dome`, `hull`, `noise`, `ring` |
| [wet_wheat_grain.py](wet_wheat_grain.py) | small-grain-cereals | 0 | 2562 | `Frame`, `Frames`, `body`, `chamfer`, `cut`, `dome`, `hull`, `snap` |
| [bunchberry.py](bunchberry.py) | woodland-flowers | 0 | 5451 | `Frame`, `Frames`, `cone`, `displace`, `dome`, `extrude`, `hull`, `local` |
| [young_ice_stalagmite.py](young_ice_stalagmite.py) | glacial-forms | 0 | 1839 | `hull`, `noise`, `ring`, `scatter` |
| [autumn_desert_chimney_mound_cluster.py](autumn_desert_chimney_mound_cluster.py) | mounds | 0 | 4504 | `Frame`, `cut`, `extrude`, `hull`, `loft`, `noise`, `poly`, `snap` |
| [young_faceted_hill.py](young_faceted_hill.py) | ridges-and-peaks | 0 | 4049 | `displace`, `extrude`, `noise`, `poly`, `ring` |
| [tundra_cup_lichen_desk_name_plaque.py](tundra_cup_lichen_desk_name_plaque.py) | office-and-signage | 0 | 7897 | `Frame`, `Frames`, `box`, `chamfer`, `cut`, `displace`, `extrude`, `join` |
| [young_curly_dock.py](young_curly_dock.py) | weeds-and-wayside-plants | 0 | 5985 | `Frame`, `cone`, `displace`, `grid`, `hull`, `local`, `loft`, `noise` |
| [broken_dry_garden_fountain.py](broken_dry_garden_fountain.py) | wells-pumps-and-fountains | 0 | 7262 | `Frame`, `Frames`, `bbox`, `cut`, `extrude`, `hole`, `hull`, `join` |
| [mature_low_poly_genip.py](mature_low_poly_genip.py) | tropical-fruits | 0 | 2370 | `Frame`, `cone`, `cut`, `hull`, `noise`, `ring`, `snap` |
| [angular_basin_boulder.py](angular_basin_boulder.py) | boulders | 0 | 2629 | `bbox`, `cut`, `hull`, `noise`, `ring`, `smooth`, `vary` |
| [lithops_desert_colony.py](lithops_desert_colony.py) | odd-succulents | 0 | 4700 | `Frame`, `copy`, `hull`, `loft`, `noise`, `ring`, `scale`, `scatter` |
| [compact_raft_style_bonsai.py](compact_raft_style_bonsai.py) | bonsai-and-dwarf-trees | 0 | 7279 | `Frame`, `extrude`, `hull`, `noise`, `poly`, `ring`, `scatter`, `snap` |
| [angular_sand_bed_stream.py](angular_sand_bed_stream.py) | streams | 0 | 4875 | `copy`, `cut`, `extrude`, `hull`, `join`, `noise`, `poly`, `transform` |
