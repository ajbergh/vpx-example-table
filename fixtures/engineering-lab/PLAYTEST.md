# Manual gameplay checklist & digest-bound sign-off

**Current status:** **NOT YET PLAYTESTED.** Static builds (`vpx-mcp --table-review build` / `check`) do not launch Visual Pinball X, execute `script.vbs`, or certify ball physics. Do not claim playability until an independent human tester completes this checklist against an exact reviewed candidate SHA-256 and records the result below.

## Manual gameplay checklist

### 1. Launch & Ball Release
- [ ] Table opens cleanly in Visual Pinball X (`10.9` build `7328`, Windows) with no VBScript compile or runtime errors on `Table1_Init`.
- [ ] Ball 1 spawns in `BallRelease` and settles in front of `Plunger1` in the shooter lane.
- [ ] Holding and releasing `PlungerKey` retracts and fires `Plunger1`, plays `fx_launch`, propels the ball through one-way `GateShooterExit`, clears `TriggerShooterLane`, and turns off `InsertShootAgain`.
- [ ] Ball does not fall back down the shooter lane through `GateShooterExit`.

### 2. Controls & Nudging
- [ ] `LeftFlipperKey` actuates `LeftFlipper` crisply and plays `fx_flipper`; releasing returns cleanly to rest angle.
- [ ] `RightFlipperKey` actuates `RightFlipper` crisply and plays `fx_flipper`; releasing returns cleanly to rest angle.
- [ ] `LeftTiltKey`, `RightTiltKey`, and `CenterTiltKey` apply gentle nudges without sticking or trapping the ball.
- [ ] After Ball 3 drains (`PRESS START` shown in `ScoreBox`), `StartGameKey` resets score to `0`, sets Ball `1 / 3`, and releases a new ball.

### 3. Scoring, Lighting & Playfield Mechanisms
- [ ] **GI & HUD:** All 6 `GILights` illuminate the playfield; `ScoreBox` updates live score and `BALL N / 3` status.
- [ ] **Bumpers:** `BumperTopLeft`, `BumperTopRight`, and `BumperBottom` rebound the ball, play `fx_bumper`, add `+1000`, and light `InsertBumperBonus`.
- [ ] **Slingshots:** `LeftSlingshot` and `RightSlingshot` rebound on the playfield-facing diagonal edge, play `fx_slingshot`, and add `+250`.
- [ ] **Target Bank:** Hitting `TargetLab1`–`TargetLab3` plays `fx_target`, adds `+500`, and lights `InsertTarget1`–`3`; completing all 3 awards `+5000` bank bonus, lights `InsertScoopLit`, and resets the target lights.
- [ ] **Spinner:** `SpinnerMain` spins smoothly on orbit shots, plays `fx_spinner`, and adds `+150` per spin.
- [ ] **Ramp:** `RampLeft` carries a strong left shot smoothly up and back via `TriggerRampReturn` into `WallLeftInlane`, plays `fx_target`, flashes `FlasherRamp`, lights `InsertRampLit`, and adds `+2500`.
- [ ] **Scoop Kicker:** `KickerScoop` catches the ball, awards `+1500` (or `+5000` if `InsertScoopLit` is lit), flashes `FlasherScoop`, and kicks out cleanly after ~650 ms without hanging.
- [ ] **Orbit Gate:** `GateLeftOrbit` allows clean one-way travel without blocking or trapping the ball.

### 4. Drain & Ball Lifecycle
- [ ] Ball falling between `LeftFlipper` and `RightFlipper` enters `Drain`, plays `fx_drain`, and is destroyed cleanly.
- [ ] Balls 1 and 2 advance `BallInPlay` (`2 / 3`, `3 / 3`), light `InsertShootAgain`, and release the next ball.
- [ ] Ball 3 drain ends the game (`GameActive = False`, HUD displays `PRESS START`).

## Digest-bound tester sign-off template

Every manual test sign-off applies **only** to the exact merged commit, candidate VPX SHA-256 (or proven extracted-tree equivalence), and deployment profile recorded below. Rebuilding or editing source invalidates prior sign-offs.

- **Tester role**: `<Desktop / Cabinet / VR / Secondary tester>`
- **Reviewed commit SHA (`main`)**: `<40-character lowercase SHA>`
- **Candidate VPX SHA-256**: `<64-character lowercase SHA-256>`
- **Extracted tree SHA-256**: `<64-character lowercase SHA-256>`
- **Deployment SHA-256** (if external sidecar roots apply): `<64-character lowercase SHA-256 or "embedded-only">`
- **Player build & platform**: `<e.g. 10.9 build 7328, windows>`
- **Result**: `<pass | partial | fail>`
- **Observations**:
  - Launch, drain, scoring, controls, ball travel, flippers, bumpers, ramps, lighting, and audio observed manually: `<details>`
- **Unresolved limitations / untested environments**:
  - `<e.g. VR and cabinet DOF not tested>`

Record passing sign-off entries in `fixtures/engineering-lab/release/table-release.json` under `manual_evidence` only after verifying `SHA256SUMS.txt`.
