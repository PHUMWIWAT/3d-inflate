# Sand3D example programs

Real programs from the [Sandflow/sand3d-nature](https://huggingface.co/datasets/Sandflow/sand3d-nature) dataset. Sand3D Nature dataset by Sandflow, CC BY 4.0: keep the header of each file
when you copy or adapt one.

Picked by `scripts/sand3d/dataset_tool.py examples` (filters: style=low-poly, tris<=5000, score>=0.9), best semantic score first,
spread over domains and families. Each file defines one entry function that returns
`s3d.assembly(...)`.

| File | Domain | Family | Tris | What it shows |
|------|--------|--------|-----:|---------------|
| [young_whip_coral_cluster.py](young_whip_coral_cluster.py) | algae-seaweed-corals | branching-corals | 618 | `Frame`, `hull`, `loft`, `noise`, `ring`, `scatter`, `snap`, `station` |
| [sea_palm_kelp.py](sea_palm_kelp.py) | algae-seaweed-corals | kelps-and-brown-seaweeds | 1352 | `ellipse`, `local`, `loft`, `ring`, `spline`, `station`, `sweep`, `vary` |
| [young_water_clover_swamp_patch.py](young_water_clover_swamp_patch.py) | aquatic-wetland-plants | floating-plants | 4182 | `Frame`, `Frames`, `along`, `bend`, `copy`, `extrude`, `hull`, `noise` |
| [fantasy_swamp_broad_leaved_pondweed.py](fantasy_swamp_broad_leaved_pondweed.py) | aquatic-wetland-plants | submerged-plants | 2596 | `Frame`, `extrude`, `hull`, `poly`, `ring`, `sphere`, `wire` |
| [bare_forked_branch_cluster.py](bare_forked_branch_cluster.py) | botanical-parts | branches-and-twigs | 1824 | `Frame`, `branches`, `hull`, `noise`, `ring`, `snap`, `vary`, `wire` |
| [alien_helicopter_seed_cluster.py](alien_helicopter_seed_cluster.py) | botanical-parts | cones-catkins-and-seed-heads | 720 | `Frame`, `hull`, `loft`, `station`, `vary`, `wire` |
| [dark_beach_walking_stick.py](dark_beach_walking_stick.py) | crafted-natural | handmade-wooden-tools | 146 | `join`, `loft`, `noise`, `station`, `wire` |
| [spring_tundra_snow_cluster.py](spring_tundra_snow_cluster.py) | crafted-natural | snow-and-ice-builds | 620 | `Frame`, `Frames`, `box`, `cone`, `copy`, `cut`, `hull`, `intersect` |
| [snow_covered_twig_litter.py](snow_covered_twig_litter.py) | deadwood-litter | forest-floor-litter | 1972 | `Frame`, `cylinder`, `displace`, `extrude`, `join`, `loft`, `noise`, `poly` |
| [lightning_split_stump.py](lightning_split_stump.py) | deadwood-litter | stumps | 1320 | `Frame`, `bbox`, `grid`, `hull`, `loft`, `ring`, `station`, `transform` |
| [spring_riverbank_liverwort.py](spring_riverbank_liverwort.py) | ferns-mosses-lichens | mosses-and-liverworts | 1796 | `Frame`, `Frames`, `chamfer`, `displace`, `extrude`, `hull`, `noise`, `poly` |
| [snow_covered_crustose_lichen.py](snow_covered_crustose_lichen.py) | ferns-mosses-lichens | lichens | 3328 | `Frame`, `grid`, `hull`, `noise`, `ring`, `snap` |
| [enoki_cluster.py](enoki_cluster.py) | fungi | cap-mushrooms | 1872 | `Frame`, `along`, `cone`, `loft`, `poly`, `revolve`, `ring`, `snap` |
| [rufous_rubber_cup.py](rufous_rubber_cup.py) | fungi | cup-and-jelly-fungi | 3638 | `Frame`, `Frames`, `bbox`, `cut`, `dome`, `hull`, `noise`, `ring` |
| [bamboo_culm_cross_section.py](bamboo_culm_cross_section.py) | grasses-reeds-cereals | bamboo-plants | 3604 | `Frame`, `Frames`, `body`, `displace`, `extrude`, `lay`, `local`, `loft` |
| [wet_wheat_grain.py](wet_wheat_grain.py) | grasses-reeds-cereals | small-grain-cereals | 282 | `Frame`, `Frames`, `body`, `chamfer`, `cut`, `dome`, `hull`, `snap` |
| [solitary_snakes_head_fritillary.py](solitary_snakes_head_fritillary.py) | herbaceous-flowers | bell-and-trumpet-flowers | 1010 | `Frame`, `Frames`, `along`, `cone`, `hull`, `loft`, `noise`, `ring` |
| [bunchberry.py](bunchberry.py) | herbaceous-flowers | woodland-flowers | 2208 | `Frame`, `Frames`, `cone`, `displace`, `dome`, `extrude`, `hull`, `local` |
| [solitary_wind_shaped_snowdrift.py](solitary_wind_shaped_snowdrift.py) | ice-snow | snow-forms | 70 | `hull`, `noise`, `smooth` |
| [young_ice_stalagmite.py](young_ice_stalagmite.py) | ice-snow | glacial-forms | 30 | `hull`, `noise`, `ring`, `scatter` |
| [dark_beach_nesting_scrape.py](dark_beach_nesting_scrape.py) | inert-animal-products | nests-and-eggs | 886 | `bend`, `cut`, `extrude`, `hull`, `noise`, `poly`, `ring`, `scatter` |
| [autumn_desert_chimney_mound_cluster.py](autumn_desert_chimney_mound_cluster.py) | inert-animal-products | mounds | 1184 | `Frame`, `cut`, `extrude`, `hull`, `loft`, `noise`, `poly`, `snap` |
| [low_poly_transverse_dune.py](low_poly_transverse_dune.py) | landforms-terrain | dunes-and-sand-forms | 770 | `box`, `displace`, `noise`, `smooth` |
| [young_faceted_hill.py](young_faceted_hill.py) | landforms-terrain | ridges-and-peaks | 3168 | `displace`, `extrude`, `noise`, `poly`, `ring` |
| [moss_overtaken_memory_tile.py](moss_overtaken_memory_tile.py) | manufactured | toys-and-games | 3760 | `Frame`, `Frames`, `chamfer`, `copy`, `cut`, `displace`, `extrude`, `hull` |
| [tundra_cup_lichen_desk_name_plaque.py](tundra_cup_lichen_desk_name_plaque.py) | manufactured | office-and-signage | 4734 | `Frame`, `Frames`, `box`, `chamfer`, `cut`, `displace`, `extrude`, `join` |
| [angular_air_plant_cluster.py](angular_air_plant_cluster.py) | other-plants | epiphytes-and-air-plants | 4524 | `loft`, `ring`, `scale`, `station`, `vary`, `wire` |
| [young_curly_dock.py](young_curly_dock.py) | other-plants | weeds-and-wayside-plants | 3144 | `Frame`, `cone`, `displace`, `grid`, `hull`, `local`, `loft`, `noise` |
| [parking_barrier.py](parking_barrier.py) | outdoor-props | street-and-park-fixtures | 2866 | `Frame`, `bbox`, `box`, `chamfer`, `cut`, `cylinder`, `displace`, `extrude` |
| [broken_dry_garden_fountain.py](broken_dry_garden_fountain.py) | outdoor-props | wells-pumps-and-fountains | 1918 | `Frame`, `Frames`, `bbox`, `cut`, `extrude`, `hole`, `hull`, `join` |
| [linseed.py](linseed.py) | produce-seeds | pods-and-seeds | 106 | `grid`, `hull`, `ring`, `smooth` |
| [mature_low_poly_genip.py](mature_low_poly_genip.py) | produce-seeds | tropical-fruits | 202 | `Frame`, `cone`, `cut`, `hull`, `noise`, `ring`, `snap` |
| [rough_opal_stone.py](rough_opal_stone.py) | rocks-minerals-crystals | gemstones | 48 | `hull` |
| [angular_basin_boulder.py](angular_basin_boulder.py) | rocks-minerals-crystals | boulders | 110 | `bbox`, `cut`, `hull`, `noise`, `ring`, `smooth`, `vary` |
| [hedge_crescent.py](hedge_crescent.py) | shrubs-hedges | hedges | 1348 | `Frame`, `displace`, `extrude`, `hull`, `poly`, `scatter`, `wire` |
| [euphorbia_obesa_cluster.py](euphorbia_obesa_cluster.py) | succulents-cacti | globular-cacti | 4748 | `Frame`, `cone`, `loft`, `poly`, `ring`, `snap`, `vary` |
| [lithops_desert_colony.py](lithops_desert_colony.py) | succulents-cacti | odd-succulents | 1290 | `Frame`, `copy`, `hull`, `loft`, `noise`, `ring`, `scale`, `scatter` |
| [charred_stump_cluster.py](charred_stump_cluster.py) | trees | dead-and-ancient-trees | 1646 | `Frame`, `Frames`, `along`, `branches`, `cylinder`, `extrude`, `hull`, `loft` |
| [compact_raft_style_bonsai.py](compact_raft_style_bonsai.py) | trees | bonsai-and-dwarf-trees | 2544 | `Frame`, `extrude`, `hull`, `noise`, `poly`, `ring`, `scatter`, `snap` |
| [low_poly_fjord.py](low_poly_fjord.py) | water-features | shorelines-and-tide-pools | 2542 | `box`, `copy`, `cut`, `delete`, `displace`, `extrude`, `fill`, `join` |
| [angular_sand_bed_stream.py](angular_sand_bed_stream.py) | water-features | streams | 776 | `copy`, `cut`, `extrude`, `hull`, `join`, `noise`, `poly`, `transform` |
