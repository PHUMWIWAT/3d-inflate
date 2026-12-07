# Sand3D example programs — Sand3D Articraft

Real programs from the [Sand3D Articraft](https://huggingface.co/datasets/Sandflow/sand3d-articraft) dataset (Sand3D Articraft dataset by Sandflow, CC BY 4.0). Keep the header of each file when you copy
or adapt one: it carries the credit and the original object's attribution and licence.

Picked by `scripts/sand3d/dataset_tool.py examples` (filters: family=barrier_gate,retractable_bollard,sliding_security_gate,turnstile_gates,revolving_door,hinged_window_or_hatch,sliding_window,hingeddoor_cabinet,desk_with_drawer,drawer_cabinet_with_sliding_drawers,mailbox_with_front_access_door,service_access_panel,glove_compartment_door,pickup_tailgate,car_sunroof_cassette,windshield_wiper_assembly,ceiling_fan,ceiling_light_fixture,floor_lamp,floodlight_mast_with_tilt_head,cctv_mast_with_pantilt_camera_head,cash_register,candy_vending_machine,laptop_clamshell,padlock_with_shackle,treasure_chest_with_hinged_lid,tackle_box_with_simple_hinged_lid,simple_aframe_step_ladder,extension_ladder,wheelbarrow,swivel_bar_stool,playground_swing,dock_loading_ramp,flip_phone,stove_top, f-score>=1.0, chars<=3500, articulated), best score first,
then shortest, spread over families.

| File | Family | Joints | Chars | What it shows |
|------|--------|-------:|------:|---------------|
| [parking_barrier.py](parking_barrier.py) | barrier_gate | 1 (revolute) | 1664 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [candy_vending_machine.py](candy_vending_machine.py) | candy_vending_machine | 4 (continuous, revolute) | 2077 | `cut`, `cylinder`, `extrude`, `join`, `joint`, `local`, `rect` |
| [sunroof_cassette.py](sunroof_cassette.py) | car_sunroof_cassette | 1 (prismatic) | 1893 | `cut`, `extrude`, `join`, `joint`, `local`, `rect` |
| [countertop_cash_register.py](countertop_cash_register.py) | cash_register | 2 (prismatic, revolute) | 2098 | `Frame`, `box`, `cut`, `cylinder`, `extrude`, `join`, `joint`, `local` |
| [cctv_mast.py](cctv_mast.py) | cctv_mast_with_pantilt_camera_head | 3 (prismatic, revolute) | 2006 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [hvls_fan.py](hvls_fan.py) | ceiling_fan | 1 (continuous) | 1672 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [ceiling_light.py](ceiling_light.py) | ceiling_light_fixture | 1 (revolute) | 2179 | `circle`, `extrude`, `joint`, `local`, `rect`, `sphere` |
| [writing_desk.py](writing_desk.py) | desk_with_drawer | 1 (prismatic) | 2670 | `extrude`, `joint`, `local`, `rect`, `shell` |
| [edge_of_dock_lip_plate_leveler.py](edge_of_dock_lip_plate_leveler.py) | dock_loading_ramp | 2 (revolute) | 2227 | `Frame`, `extrude`, `joint`, `local`, `poly`, `rect` |
| [kitchen_drawer_unit.py](kitchen_drawer_unit.py) | drawer_cabinet_with_sliding_drawers | 3 (prismatic) | 2512 | `copy`, `cut`, `extrude`, `join`, `joint`, `local`, `rect` |
| [extension_ladder.py](extension_ladder.py) | extension_ladder | 2 (prismatic, revolute) | 2908 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [dual_screen_flip_phone.py](dual_screen_flip_phone.py) | flip_phone | 1 (revolute) | 2440 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [stadium_floodlight.py](stadium_floodlight.py) | floodlight_mast_with_tilt_head | 4 (revolute) | 2215 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [torchiere_floor_lamp.py](torchiere_floor_lamp.py) | floor_lamp | 1 (revolute) | 2119 | `circle`, `extrude`, `joint`, `local`, `revolve` |
| [glove_compartment.py](glove_compartment.py) | glove_compartment_door | 1 (revolute) | 1262 | `Frame`, `circle`, `cut`, `extrude`, `joint`, `local`, `rect` |
| [awning_window.py](awning_window.py) | hinged_window_or_hatch | 1 (revolute) | 1702 | `circle`, `cut`, `extrude`, `joint`, `local`, `rect` |
| [wall_cabinet.py](wall_cabinet.py) | hingeddoor_cabinet | 2 (revolute) | 2125 | `extrude`, `joint`, `local`, `rect` |
| [refined_laptop.py](refined_laptop.py) | laptop_clamshell | 1 (revolute) | 2317 | `cut`, `extrude`, `join`, `joint`, `local`, `rect` |
| [mailbox.py](mailbox.py) | mailbox_with_front_access_door | 2 (revolute) | 2091 | `Frame`, `arc`, `circle`, `extrude`, `join`, `joint`, `local`, `poly` |
| [security_padlock.py](security_padlock.py) | padlock_with_shackle | 1 (revolute) | 2213 | `circle`, `extrude`, `joint`, `local`, `loft`, `rect`, `spline`, `wire` |
| [pickup_tailgate.py](pickup_tailgate.py) | pickup_tailgate | 1 (revolute) | 2239 | `Frame`, `circle`, `cut`, `extrude`, `hole`, `join`, `joint`, `local` |
| [playground_swing.py](playground_swing.py) | playground_swing | 1 (revolute) | 2306 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [flush_mount_bollard.py](flush_mount_bollard.py) | retractable_bollard | 2 (continuous, prismatic) | 1584 | `circle`, `extrude`, `join`, `joint`, `local` |
| [revolving_door.py](revolving_door.py) | revolving_door | 1 (continuous) | 2017 | `Frame`, `circle`, `cut`, `extrude`, `join`, `joint`, `local`, `poly` |
| [service_access_panel.py](service_access_panel.py) | service_access_panel | 1 (revolute) | 1590 | `circle`, `cut`, `extrude`, `joint`, `local`, `rect` |
| [step_ladder.py](step_ladder.py) | simple_aframe_step_ladder | 1 (revolute) | 2267 | `circle`, `extrude`, `joint`, `local`, `rect` |
| [sliding_security_gate.py](sliding_security_gate.py) | sliding_security_gate | 1 (prismatic) | 2091 | `extrude`, `joint`, `local`, `rect` |
| [sliding_window.py](sliding_window.py) | sliding_window | 1 (prismatic) | 2089 | `Frame`, `extrude`, `join`, `joint`, `local`, `rect` |
| [gas_stove_top.py](gas_stove_top.py) | stove_top | 5 (continuous) | 1287 | `circle`, `cut`, `cylinder`, `extrude`, `joint`, `local`, `rect` |
| [pedestal_bar_stool.py](pedestal_bar_stool.py) | swivel_bar_stool | 1 (continuous) | 1442 | `circle`, `extrude`, `joint`, `local`, `revolve` |
| [tackle_box.py](tackle_box.py) | tackle_box_with_simple_hinged_lid | 1 (revolute) | 1016 | `box`, `join`, `joint`, `local`, `shell` |
| [wooden_treasure_chest.py](wooden_treasure_chest.py) | treasure_chest_with_hinged_lid | 1 (revolute) | 1602 | `Frame`, `arc`, `cut`, `extrude`, `joint`, `local`, `poly`, `rect` |
| [three_arm_turnstile_gate.py](three_arm_turnstile_gate.py) | turnstile_gates | 1 (continuous) | 2481 | `circle`, `extrude`, `joint`, `local`, `rect`, `transform` |
| [wheelbarrow.py](wheelbarrow.py) | wheelbarrow | 1 (continuous) | 1687 | `circle`, `extrude`, `join`, `joint`, `local`, `loft`, `rect`, `shell` |
| [windshield_wiper.py](windshield_wiper.py) | windshield_wiper_assembly | 2 (revolute) | 2123 | `circle`, `extrude`, `joint`, `local`, `rect` |
