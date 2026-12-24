# Model library

Load any of these in a shot with `add("name")`. This page is written by `build_library.py` and `add_model.py`.

## Characters

| Preview | Name | What it is | Parts you can move or edit |
|---|---|---|---|
| <img src="previews/driver.jpg" width="140"> | **driver** | Old auto driver, torso up. Kept for Episode 1. Use driver_v2. | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot` |
| <img src="previews/driver_full.jpg" width="140"> | **driver_full** | Old auto driver, whole body. Use driver_v2. | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot`, `DRIVER_leg_L_pivot`, `DRIVER_leg_R_pivot`, `DRIVER_root`, `Driver_mouth_pivot` |
| <img src="previews/driver_v2.jpg" width="140"> | **driver_v2** | The auto driver. Blinks, brows, elbows, knees, towel, watch. Four expressions with driver_expression(); sits in an auto with seat_driver(). | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot`, `DRIVER_leg_L_pivot`, `DRIVER_leg_R_pivot`, `DRIVER_root`, `Driver_brow0_pivot`, `Driver_brow1_pivot`, `Driver_elbow_L_pivot`, `Driver_elbow_R_pivot`, `Driver_knee_L_pivot`, `Driver_knee_R_pivot`, `Driver_lid0_pivot`, `Driver_lid1_pivot`, `Driver_mouth_pivot` |
| <img src="previews/guttu.jpg" width="140"> | **guttu** | The host. Four expressions, moving beak, eyelids, wings, goggles and tiffin. | `Beak_low_pivot`, `Beak_top_pivot`, `DABBA_sponsor_slot`, `Foot`, `Goggles_pivot`, `Head_pivot`, `Kadhai_pivot`, `Wing_L_pivot`, `Wing_R_pivot` |
| <img src="previews/pigeon.jpg" width="140"> | **pigeon** | Background bird at three detail levels. Wings flap by themselves. | whole model only |

## Props

| Preview | Name | What it is | Parts you can move or edit |
|---|---|---|---|
| <img src="previews/auto.jpg" width="140"> | **auto** | Auto-rickshaw. Wheels turn. Has the old driver inside: swap him with seat_driver(). | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot`, `DRIVER_root`, `Plate text`, `WHEEL_front_pivot`, `WHEEL_rear_pivot` |
| <img src="previews/break_a.jpg" width="140"> | **break_a** | Breakable building, coral, 3 storeys. Closed until its upper parts slide or tip east (+x). | `BREAKA_top2_pivot`, `BREAKA_top_pivot` |
| <img src="previews/break_b.jpg" width="140"> | **break_b** | Breakable building, teal, wide, 4 storeys. Closed until its upper parts slide or tip east (+x). | `BREAKB_top2_pivot`, `BREAKB_top_pivot` |
| <img src="previews/break_c.jpg" width="140"> | **break_c** | Breakable building, mango, narrow, 5 storeys. Closed until its upper parts slide or tip east (+x). | `BREAKC_top2_pivot`, `BREAKC_top_pivot` |
| <img src="previews/cloud.jpg" width="140"> | **cloud** | One cartoon cloud. | whole model only |
| <img src="previews/counter.jpg" width="140"> | **counter** | Five-digit spinning counter. | `WHEEL1_pivot`, `WHEEL2_pivot`, `WHEEL3_pivot`, `WHEEL4_pivot`, `WHEEL5_pivot` |
| <img src="previews/earth_brake.jpg" width="140"> | **earth_brake** | Toy Earth with India in front, held by a giant red brake. Turn EARTH_spin_pivot +z for west to east; slide the pads to x = -3.4 / 3.4 to clamp. | `DELHI_point`, `EARTH_brake_pivot`, `EARTH_pad_L_pivot`, `EARTH_pad_R_pivot`, `EARTH_spin_pivot` |
| <img src="previews/express_banner.jpg" width="140"> | **express_banner** | KABOOT-ER EXPRESS banner on a rod. Unroll: BANNER_sheet_pivot scale z 0.12 to 1 with BANNER_roll_pivot z -0.34 to -2.1, same frames and easing. | `BANNER_roll_pivot`, `BANNER_sheet_pivot`, `BANNER_text_bottom`, `BANNER_text_top` |
| <img src="previews/logo.jpg" width="140"> | **logo** | Kaboot-er logo: winged map pin in a kadhai. | `Pin kadhai` |
| <img src="previews/phone.jpg" width="140"> | **phone** | Phone. Any PNG goes on the screen. | whole model only |
| <img src="previews/scale.jpg" width="140"> | **scale** | Weighing scale with a live number. | `LED` |
| <img src="previews/seesaw.jpg" width="140"> | **seesaw** | Seesaw. Tilt SEESAW_pivot to launch things. | `SEESAW_pivot` |
| <img src="previews/speedometer.jpg" width="140"> | **speedometer** | Toy half-dial speedometer with a live number. Turn SPEEDO_needle_pivot about y: -80 degrees is 0, +80 is full. | `SPEEDO_needle_pivot`, `SPEEDO_text` |
| <img src="previews/splat.jpg" width="140"> | **splat** | Bird splat. Pop its scale to land it. | whole model only |
| <img src="previews/tower.jpg" width="140"> | **tower** | Mobile tower with a platform to stand on. | whole model only |
| <img src="previews/weight.jpg" width="140"> | **weight** | Weight on a string with a live number. | `Weight text` |

## Sets

| Preview | Name | What it is | Parts you can move or edit |
|---|---|---|---|
| <img src="previews/delhi_street.jpg" width="140"> | **delhi_street** | Delhi street: two-storey house (roof z=6), long road to the east, rubbish heap (seat z=1, x=40). | `HEAP_pivot`, `HOUSE_pivot` |
| <img src="previews/sea_coast.jpg" width="140"> | **sea_coast** | Toy coast from above: sea in the west, beach, houses and palms in the east. Slide SEA_wave_pivot x from -6 to 6 to flood the land. | `COAST_house0_pivot`, `COAST_house1_pivot`, `COAST_house2_pivot`, `COAST_house3_pivot`, `COAST_house4_pivot`, `COAST_house5_pivot`, `COAST_house6_pivot`, `COAST_house7_pivot`, `COAST_house8_pivot`, `COAST_palm0_pivot`, `COAST_palm10_pivot`, `COAST_palm1_pivot`, `COAST_palm2_pivot`, `COAST_palm3_pivot`, `COAST_palm4_pivot`, `COAST_palm5_pivot`, `COAST_palm6_pivot`, `COAST_palm7_pivot`, `COAST_palm8_pivot`, `COAST_palm9_pivot`, `SEA_wave_pivot` |
| <img src="previews/skyline.jpg" width="140"> | **skyline** | City seen from above. Lower its root to go higher. | whole model only |
| <img src="previews/studio.jpg" width="140"> | **studio** | Grid studio for facts. Any two colours. | whole model only |
| <img src="previews/terrace.jpg" width="140"> | **terrace** | Rooftop with washing line, buildings and clouds. | whole model only |
