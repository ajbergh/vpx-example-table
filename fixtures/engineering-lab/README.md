# Engineering Lab

Original, buildable VPX 1072 fixture for collaborative pipeline, compatibility, and release rehearsals (`P7` — GT-14, GT-28–34, CI-23). It is separate from both the minimal [1072 baseline](../../src/table) and the isolated [1080 structural fixture](../generated-1080).

**Playability disclaimer:** This fixture has passed structural assembly, MAC, reference, and static compatibility checks only. **No Visual Pinball X runtime launch or manual gameplay test has been performed yet; playability is not claimed until tested** against the checklist in [PLAYTEST.md](PLAYTEST.md).

## Implemented playfield baseline (v0.1.0)

| Subsystem | Elements in `src/table` | Notes |
| --- | --- | --- |
| Flippers | `LeftFlipper`, `RightFlipper` | 1072 flippers with `MatMetal` + `MatRubber` |
| Bumpers | `BumperTopLeft`, `BumperTopRight`, `BumperBottom` | 3 upper-center pop bumpers (+1,000 each) |
| Slingshots | `LeftSlingshot`, `RightSlingshot` | Convex triangular walls with `is_slingshot: true` on inner faces (+250) |
| Ramp | `RampLeft`, `TriggerRampReturn` | Smooth elevated left return ramp feeding left inlane (+2,500) |
| Kickers | `Drain`, `BallRelease`, `KickerScoop` | Trough release, center drain, and timed scoring scoop (+1,500 / +5,000 lit) |
| Targets | `TargetLab1`, `TargetLab2`, `TargetLab3` | 3-target bank (+500 each, +5,000 completion bonus lights Scoop) |
| Spinner | `SpinnerMain` | Left orbit/ramp entry spinner (+150/spin) |
| Gates | `GateShooterExit`, `GateLeftOrbit` | One-way gates (`height: 60.0` VPU clearance) |
| Plunger & Guides | `Plunger1`, `TriggerShooterLane`, outer/apron/inlane walls | Non-self-intersecting wall polygons |
| GI & Inserts | `GIUpperLeft/Right`, `GIMidLeft/Right`, `GILowerLeft/Right`; 7 `Insert*` lights | `GILights` collection + scoring/state inserts |
| Flashers & HUD | `FlasherRamp`, `FlasherScoop`, `ScoopTimer`, `FlasherTimer`, `ScoreBox` | Timed flashers and backdrop score/ball HUD |
| Materials & Media | 5 legacy materials (`MatPlayfield`, `MatMetal`, `MatRubber`, `MatPlasticRed`, `MatPlasticBlue`), `PlayfieldLabGrid` PNG, 7 synthesized WAVs | 100% original/generated; zero ROMs or third-party assets |

## Explicitly tracked unfinished elements

1. **Manual VPX player runtime & physics calibration:** Flipper gap/strength, ramp entry elevation/velocity, slingshot rebound tuning, and scoop eject angle (`150°` at speed `12`) have not been run in Visual Pinball X yet.
2. **Visual & backglass polish:** Playfield uses a minimal 256x512 generated blueprint grid PNG without insert decals, custom primitives, apron graphics, or backglass artwork.
3. **Gameplay depth:** Multi-ball, timed skill-shot window, high-score persistence, and cabinet/DOF outputs are out of scope for the v0.1.0 baseline.

## Local validation

From the repository root:

```powershell
python scripts\pipeline.py validate --project fixtures\engineering-lab
python -m unittest tests\test_engineering_lab.py -v
```

## Related documents

- [Source & rights inventory](CREDITS.md)
- [Manual gameplay checklist & digest-bound sign-off](PLAYTEST.md)
- [Next isolated demonstration branches](DEMO_BRANCHES.md)
- [Distribution, protections & rollback](DISTRIBUTION.md)
- [Release manifest](release/table-release.json)
