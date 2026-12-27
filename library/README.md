# Model library

Load any of these in a shot with `add("name")`. This page is written by `build_library.py` and `add_model.py`.

## Characters

| Preview | Name | What it is | Parts you can move or edit |
|---|---|---|---|
| <img src="previews/doctor.jpg" width="140"> | **doctor** | 1830s doctor: frock coat, round glasses, side whiskers. Blinks, brows, elbows, wrists. Parent a spoon or pill to DOCTOR_hold (his right hand, screen left). | `DOCTOR_arm_L_pivot`, `DOCTOR_arm_R_pivot`, `DOCTOR_body_pivot`, `DOCTOR_head_pivot`, `DOCTOR_hold`, `DOCTOR_leg_L_pivot`, `DOCTOR_leg_R_pivot`, `Doctor_brow0_pivot`, `Doctor_brow1_pivot`, `Doctor_elbow_L_pivot`, `Doctor_elbow_R_pivot`, `Doctor_hand_L_pivot`, `Doctor_hand_R_pivot`, `Doctor_lid0_pivot`, `Doctor_lid1_pivot`, `Doctor_mouth_pivot` |
| <img src="previews/brain.jpg" width="140"> | **brain** | Tiny worried brain with arms and legs. | `BRAIN_arm_L_pivot`, `BRAIN_arm_R_pivot`, `BRAIN_body_pivot`, `BRAIN_leg_L_pivot`, `BRAIN_leg_R_pivot`, `BRAIN_mouth_pivot` |
| <img src="previews/driver.jpg" width="140"> | **driver** | Old auto driver, torso up. Kept for Episode 1. Use driver_v2. | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot` |
| <img src="previews/driver_full.jpg" width="140"> | **driver_full** | Old auto driver, whole body. Use driver_v2. | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot`, `DRIVER_leg_L_pivot`, `DRIVER_leg_R_pivot`, `DRIVER_root`, `Driver_mouth_pivot` |
| <img src="previews/driver_v2.jpg" width="140"> | **driver_v2** | The auto driver. Blinks, brows, elbows, knees, towel, watch. Four expressions with driver_expression(); sits in an auto with seat_driver(). | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot`, `DRIVER_leg_L_pivot`, `DRIVER_leg_R_pivot`, `DRIVER_root`, `Driver_brow0_pivot`, `Driver_brow1_pivot`, `Driver_elbow_L_pivot`, `Driver_elbow_R_pivot`, `Driver_knee_L_pivot`, `Driver_knee_R_pivot`, `Driver_lid0_pivot`, `Driver_lid1_pivot`, `Driver_mouth_pivot` |
| <img src="previews/guttu.jpg" width="140"> | **guttu** | The host. Four expressions, moving beak, eyelids, wings, goggles and tiffin. | `Beak_low_pivot`, `Beak_top_pivot`, `DABBA_sponsor_slot`, `Foot`, `Goggles_pivot`, `Head_pivot`, `Kadhai_pivot`, `Wing_L_pivot`, `Wing_R_pivot` |
| <img src="previews/patient.jpg" width="140"> | **patient** | 1830s townsman: messy ginger hair, round belly, suspenders. Blinks, brows, elbows, hands, knees, feet; bends at the waist with PATIENT_body_pivot. | `PATIENT_arm_L_pivot`, `PATIENT_arm_R_pivot`, `PATIENT_body_pivot`, `PATIENT_head_pivot`, `PATIENT_leg_L_pivot`, `PATIENT_leg_R_pivot`, `Patient_brow0_pivot`, `Patient_brow1_pivot`, `Patient_elbow_L_pivot`, `Patient_elbow_R_pivot`, `Patient_foot_L_pivot`, `Patient_foot_R_pivot`, `Patient_hand_L_pivot`, `Patient_hand_R_pivot`, `Patient_knee_L_pivot`, `Patient_knee_R_pivot`, `Patient_lid0_pivot`, `Patient_lid1_pivot`, `Patient_mouth_pivot` |
| <img src="previews/lion.jpg" width="140"> | **lion** | Sitting cartoon lion. Lids, brows, jaw and tail move; aim the eyes with LION_gaze0 and 1. | `LION_brow0_pivot`, `LION_brow1_pivot`, `LION_gaze0`, `LION_gaze1`, `LION_head_pivot`, `LION_lid0_pivot`, `LION_lid1_pivot`, `LION_mouth_pivot`, `LION_tail_pivot` |
| <img src="previews/ostrich.jpg" width="140"> | **ostrich** | Ostrich with giant eyes. Neck, wings, hips, knees, beak and lids move; aim the eyes with OSTRICH_gaze0 and 1. | `OSTRICH_body_pivot`, `OSTRICH_gaze0`, `OSTRICH_gaze1`, `OSTRICH_head_pivot`, `OSTRICH_knee_L_pivot`, `OSTRICH_knee_R_pivot`, `OSTRICH_leg_L_pivot`, `OSTRICH_leg_R_pivot`, `OSTRICH_lid0_pivot`, `OSTRICH_lid1_pivot`, `OSTRICH_mouth_pivot`, `OSTRICH_neck_pivot`, `OSTRICH_wing_L_pivot`, `OSTRICH_wing_R_pivot` |
| <img src="previews/pigeon.jpg" width="140"> | **pigeon** | Background bird at three detail levels. Wings flap by themselves. | whole model only |

## Props

| Preview | Name | What it is | Parts you can move or edit |
|---|---|---|---|
| <img src="previews/auto.jpg" width="140"> | **auto** | Auto-rickshaw. Wheels turn. Has the old driver inside: swap him with seat_driver(). | `DRIVER_arm_L_pivot`, `DRIVER_arm_R_pivot`, `DRIVER_head_pivot`, `DRIVER_root`, `Plate text`, `WHEEL_front_pivot`, `WHEEL_rear_pivot` |
| <img src="previews/binoculars.jpg" width="140"> | **binoculars** | Binoculars. Narrow ends face the camera, so Guttu holds them backwards. | whole model only |
| <img src="previews/break_a.jpg" width="140"> | **break_a** | Breakable building, coral, 3 storeys. Closed until its upper parts slide or tip east (+x). | `BREAKA_top2_pivot`, `BREAKA_top_pivot` |
| <img src="previews/break_b.jpg" width="140"> | **break_b** | Breakable building, teal, wide, 4 storeys. Closed until its upper parts slide or tip east (+x). | `BREAKB_top2_pivot`, `BREAKB_top_pivot` |
| <img src="previews/break_c.jpg" width="140"> | **break_c** | Breakable building, mango, narrow, 5 storeys. Closed until its upper parts slide or tip east (+x). | `BREAKC_top2_pivot`, `BREAKC_top_pivot` |
| <img src="previews/bush.jpg" width="140"> | **bush** | One small dry bush, too small to hide a lion. | whole model only |
| <img src="previews/cloud.jpg" width="140"> | **cloud** | One cartoon cloud. | whole model only |
| <img src="previews/counter.jpg" width="140"> | **counter** | Five-digit spinning counter. | `WHEEL1_pivot`, `WHEEL2_pivot`, `WHEEL3_pivot`, `WHEEL4_pivot`, `WHEEL5_pivot` |
| <img src="previews/earth_brake.jpg" width="140"> | **earth_brake** | Toy Earth with India in front, held by a giant red brake. Turn EARTH_spin_pivot +z for west to east; slide the pads to x = -3.4 / 3.4 to clamp. | `DELHI_point`, `EARTH_brake_pivot`, `EARTH_pad_L_pivot`, `EARTH_pad_R_pivot`, `EARTH_spin_pivot` |
| <img src="previews/express_banner.jpg" width="140"> | **express_banner** | KABOOT-ER EXPRESS banner on a rod. Unroll: BANNER_sheet_pivot scale z 0.12 to 1 with BANNER_roll_pivot z -0.34 to -2.1, same frames and easing. | `BANNER_roll_pivot`, `BANNER_sheet_pivot`, `BANNER_text_bottom`, `BANNER_text_top` |
| <img src="previews/fries_pile.jpg" width="140"> | **fries_pile** | Mountain of fries on a plate, taller than Guttu. Shake FRIES_heap_pivot. FRIES_ketchup_pivot scale 0 hides the sauce; pour it by growing wide first, then down: (0.8, 0.8, 0.25), (1, 1, 0.6), (1, 1, 1). Four loose fries. | `FRIES_heap_pivot`, `FRIES_ketchup_pivot`, `FRIES_loose0_pivot`, `FRIES_loose1_pivot`, `FRIES_loose2_pivot`, `FRIES_loose3_pivot` |
| <img src="previews/ketchup_bottle.jpg" width="140"> | **ketchup_bottle** | Plain squeeze bottle, blank front panel. Squeeze: BOTTLE_body_pivot scale (1.12, 0.6, 1), keep z at 1. Ketchup starts at BOTTLE_tip. | `BOTTLE_body_pivot`, `BOTTLE_cap_pivot`, `BOTTLE_tip` |
| <img src="previews/eyeball_horse.jpg" width="140"> | **eyeball_horse** | Loose horse eyeball, radius 1. Turn EYEBALL_pivot to roll it. | `EYEBALL_gaze0`, `EYEBALL_pivot` |
| <img src="previews/eyeball_human.jpg" width="140"> | **eyeball_human** | Loose human eyeball, radius 1. Turn EYEBALL_pivot to roll it. | `EYEBALL_gaze0`, `EYEBALL_pivot` |
| <img src="previews/eyeball_ostrich.jpg" width="140"> | **eyeball_ostrich** | Loose ostrich eyeball, radius 1. Turn EYEBALL_pivot to roll it. | `EYEBALL_gaze0`, `EYEBALL_pivot` |
| <img src="previews/logo.jpg" width="140"> | **logo** | Kaboot-er logo: winged map pin in a kadhai. | `Pin kadhai` |
| <img src="previews/ostrich_skull.jpg" width="140"> | **ostrich_skull** | See-through ostrich skull with two eye sockets and a small gap for a brain. Sizes are in models.py. | `SKULL_jaw_pivot` |
| <img src="previews/phone.jpg" width="140"> | **phone** | Phone. Any PNG goes on the screen. | whole model only |
| <img src="previews/safari_hat.jpg" width="140"> | **safari_hat** | Safari hat for Guttu: parent to Kadhai_pivot. HAT_brim_pivot flops the front brim. | `HAT_brim_pivot` |
| <img src="previews/scale.jpg" width="140"> | **scale** | Weighing scale with a live number. | `LED` |
| <img src="previews/seesaw.jpg" width="140"> | **seesaw** | Seesaw. Tilt SEESAW_pivot to launch things. | `SEESAW_pivot` |
| <img src="previews/speed_camera.jpg" width="140"> | **speed_camera** | Speed camera with a live number. Pop SPEEDCAM_flash_pivot to flash. | `SPEEDCAM_flash_pivot`, `SPEEDCAM_head_part`, `SPEEDCAM_text` |
| <img src="previews/speedometer.jpg" width="140"> | **speedometer** | Toy half-dial speedometer with a live number. Turn SPEEDO_needle_pivot about y: -80 degrees is 0, +80 is full. | `SPEEDO_needle_pivot`, `SPEEDO_text` |
| <img src="previews/splat.jpg" width="140"> | **splat** | Bird splat. Pop its scale to land it. | whole model only |
| <img src="previews/tower.jpg" width="140"> | **tower** | Mobile tower with a platform to stand on. | whole model only |
| <img src="previews/weight.jpg" width="140"> | **weight** | Weight on a string with a live number. | `Weight text` |

## Sets

| Preview | Name | What it is | Parts you can move or edit |
|---|---|---|---|
| <img src="previews/clinic.jpg" width="140"> | **clinic** | 1830s Ohio doctor's room for 9:16. Door on the right: CLINIC_door_pivot rotation z 0 is shut, -100 degrees is open (swings outwards). Doorway x 1.65 to 3.35, wall face y=5.5. | `CLINIC_door_pivot` |
| <img src="previews/delhi_street.jpg" width="140"> | **delhi_street** | Delhi street: two-storey house (roof z=6), long road to the east, rubbish heap (seat z=1, x=40). | `HEAP_pivot`, `HOUSE_pivot` |
| <img src="previews/savanna.jpg" width="140"> | **savanna** | Dry grassland with acacias and hills. Sand patch in front, clear lane along +y to y = 34. | whole model only |
| <img src="previews/sea_coast.jpg" width="140"> | **sea_coast** | Toy coast from above: sea in the west, beach, houses and palms in the east. Slide SEA_wave_pivot x from -6 to 6 to flood the land. | `COAST_house0_pivot`, `COAST_house1_pivot`, `COAST_house2_pivot`, `COAST_house3_pivot`, `COAST_house4_pivot`, `COAST_house5_pivot`, `COAST_house6_pivot`, `COAST_house7_pivot`, `COAST_house8_pivot`, `COAST_palm0_pivot`, `COAST_palm10_pivot`, `COAST_palm1_pivot`, `COAST_palm2_pivot`, `COAST_palm3_pivot`, `COAST_palm4_pivot`, `COAST_palm5_pivot`, `COAST_palm6_pivot`, `COAST_palm7_pivot`, `COAST_palm8_pivot`, `COAST_palm9_pivot`, `SEA_wave_pivot` |
| <img src="previews/skyline.jpg" width="140"> | **skyline** | City seen from above. Lower its root to go higher. | whole model only |
| <img src="previews/studio.jpg" width="140"> | **studio** | Grid studio for facts. Any two colours. | whole model only |
| <img src="previews/terrace.jpg" width="140"> | **terrace** | Rooftop with washing line, buildings and clouds. | whole model only |
