# Sand3D example programs — Sand3D Objaverse

Real programs from the [Sand3D Objaverse](https://huggingface.co/datasets/Sandflow/sand3d-objaverse) dataset (Sand3D Objaverse dataset by Sandflow, CC BY 4.0). Keep the header of each file when you copy
or adapt one: it carries the credit and the original object's attribution and licence.

Picked by `scripts/sand3d/dataset_tool.py examples` (filters: f-score>=0.95, chars>=1500, chars<=4000), best score first,
then shortest, spread over families.

| File | Family | Joints | Chars | What it shows |
|------|--------|-------:|------:|---------------|
| [saucer.py](saucer.py) | aircraft or spacecraft | 0 | 1500 | `poly`, `revolve`, `scale` |
| [cage.py](cage.py) | animal gear | 0 | 1536 | `Frame`, `extrude`, `grid`, `join`, `polygon` |
| [panel.py](panel.py) | architectural element | 0 | 1502 | `box`, `copy`, `transform` |
| [towel_rail.py](towel_rail.py) | bathroom fixture | 0 | 1572 | `copy`, `cylinder`, `join`, `poly`, `revolve`, `transform` |
| [platform.py](platform.py) | building | 0 | 1500 | `box`, `extrude`, `poly`, `transform` |
| [platform_2.py](platform_2.py) | container | 0 | 1504 | `box`, `chamfer`, `copy`, `transform` |
| [paddle.py](paddle.py) | cookware | 0 | 1507 | `extrude`, `join`, `poly` |
| [display_stand.py](display_stand.py) | electronics | 0 | 1505 | `cut`, `extrude`, `poly`, `rect` |
| [clevis.py](clevis.py) | fastener or hardware | 0 | 1502 | `Frame`, `arc`, `box`, `copy`, `extrude`, `hole`, `poly`, `transform` |
| [icecream.py](icecream.py) | food and drink | 0 | 1590 | `box`, `copy`, `cut`, `extrude`, `intersect`, `offset`, `poly` |
| [panel_2.py](panel_2.py) | furniture | 0 | 1503 | `box`, `copy`, `cut`, `extrude`, `poly`, `transform` |
| [dock.py](dock.py) | garden or outdoor | 0 | 1515 | `copy`, `cylinder`, `extrude`, `fillet`, `grid`, `poly` |
| [knife.py](knife.py) | hand tool | 0 | 1500 | `extrude`, `join`, `loft`, `poly`, `station` |
| [radiator.py](radiator.py) | home appliance | 0 | 1501 | `Frame`, `copy`, `cylinder`, `extrude`, `grid`, `slot`, `transform` |
| [reducer.py](reducer.py) | kitchen appliance | 0 | 1584 | `poly`, `revolve` |
| [upright_set.py](upright_set.py) | lighting | 0 | 1500 | `cone`, `ellipse`, `extrude`, `join`, `pocket`, `scale`, `sphere` |
| [spool.py](spool.py) | machine or industrial | 0 | 1505 | `cylinder`, `poly`, `revolve` |
| [spherical_cage.py](spherical_cage.py) | measuring instrument | 0 | 1503 | `Frame`, `copy`, `poly`, `revolve`, `ring`, `transform` |
| [probe.py](probe.py) | medical or personal care | 0 | 1528 | `chamfer`, `cone`, `cylinder`, `ellipse`, `extrude`, `fillet`, `join` |
| [plunger.py](plunger.py) | musical instrument | 0 | 1546 | `cylinder`, `ellipse`, `extrude`, `poly`, `revolve`, `sphere`, `spline` |
| [bottle.py](bottle.py) | packaging | 0 | 1500 | `cone`, `cylinder`, `join`, `poly`, `revolve` |
| [housing.py](housing.py) | power tool | 0 | 2592 | `Frame`, `box`, `copy`, `cut`, `extrude`, `join`, `loft`, `pocket` |
| [dumbbell.py](dumbbell.py) | sports equipment | 0 | 1516 | `Frame`, `chamfer`, `copy`, `cylinder`, `extrude`, `join`, `polygon` |
| [trough_panel.py](trough_panel.py) | stationery | 0 | 1517 | `Frame`, `extrude`, `poly`, `shell`, `spline`, `stroke` |
| [goblet.py](goblet.py) | tableware | 0 | 1525 | `poly`, `revolve` |
| [tabbed_plates.py](tabbed_plates.py) | toy or game | 0 | 1520 | `box`, `extrude`, `hole`, `poly` |
| [platform_3.py](platform_3.py) | vehicle | 0 | 1519 | `extrude`, `join`, `poly` |
| [impeller.py](impeller.py) | watercraft | 0 | 1640 | `box`, `copy`, `cylinder`, `loft`, `poly`, `rect`, `revolve`, `transform` |
| [arrow.py](arrow.py) | weapon or armour | 0 | 1543 | `copy`, `extrude`, `loft`, `polygon`, `station`, `transform` |
