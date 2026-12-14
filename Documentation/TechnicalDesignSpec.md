# ProjectBopis — Technical Design Spec

> The implementation-facing translation of the design. Split out of
> `Design Document/GameDesignDocument.md` on 2026-08-31, when that document
> was rewritten as a non-technical pitch piece. Everything here is jargon,
> parameters, and architecture — the *why* in plain English lives in the
> design document, and the *in-what-order* lives in
> [ProjectPlan.md](ProjectPlan.md).
>
> Three documents, three jobs:
> - **GameDesignDocument.md** — what the game is, for humans who don't read code.
> - **TechnicalDesignSpec.md** (this file) — what that asks of the codebase.
> - **ProjectPlan.md** — the ordered build sequence, worked one item at a time.
> - **ProgressLog.md** — dated session history and decisions.

---

## Contents

- [Setting change 2026-09-13 — implications](#setting-change-2026-09-13--implications)
- [Combat: the shooting model — Max Payne 1/2 (2026-10-15)](#combat-the-shooting-model--max-payne-12-2026-10-15)
  - [Firing — hold the trigger (increment 1)](#firing--hold-the-trigger-increment-1)
  - [Accuracy — spread (increment 2)](#accuracy--spread-increment-2)
  - [Enemy firing pattern — per weapon (increment 2b)](#enemy-firing-pattern--per-weapon-increment-2b)
  - [Configured values (2026-10-15, written through the bridge)](#configured-values-2026-10-15-written-through-the-bridge)
  - [Ammo values](#ammo-values)
  - [Trace source — two-stage (rewritten 2026-10-03)](#trace-source--two-stage-rewritten-2026-10-03)
  - [Weapon raised vs lowered — hip-fire (2026-10-04)](#weapon-raised-vs-lowered--hip-fire-2026-10-04)
  - [Crouch — a stationary stance (2026-10-05)](#crouch--a-stationary-stance-2026-10-05)
  - [Muzzle obstruction](#muzzle-obstruction)
- [Rendering target](#rendering-target)
  - [Current state vs. target](#current-state-vs-target)
  - [What switching actually costs](#what-switching-actually-costs)
  - [Implications for gameplay work](#implications-for-gameplay-work)
- [Weapons: data, not code](#weapons-data-not-code)
  - [Projectile vs hitscan](#projectile-vs-hitscan)
  - [Impact effects — per surface (2026-10-09)](#impact-effects--per-surface-2026-10-09)
  - [Weapon sounds (2026-10-23)](#weapon-sounds-2026-10-23)
  - [Footsteps (2026-10-23)](#footsteps-2026-10-23)
  - [Weapon wheel (2026-10-23)](#weapon-wheel-2026-10-23)
  - [Weapon Blueprint names (2026-10-30)](#weapon-blueprint-names-2026-10-30)
  - [Pack cleanup (2026-10-30)](#pack-cleanup-2026-10-30)
  - [Adding a weapon — intake checklist (2026-10-25)](#adding-a-weapon--intake-checklist-2026-10-25)
- [Ammo](#ammo)
  - [Shared ammo pool (2026-10-08)](#shared-ammo-pool-2026-10-08)
  - [Pickups and the backpack (2026-10-08)](#pickups-and-the-backpack-2026-10-08)
  - [Equip animation (2026-10-08)](#equip-animation-2026-10-08)
  - [Fire result](#fire-result)
  - [Reload](#reload)
  - [Directional hit indicator (2026-10-16)](#directional-hit-indicator-2026-10-16)
  - [Shell casings (2026-10-16)](#shell-casings-2026-10-16)
  - [Magazine drops (2026-10-26)](#magazine-drops-2026-10-26)
  - [Pellets and damage falloff (2026-10-03)](#pellets-and-damage-falloff-2026-10-03)
- [Explosives (2026-10-19)](#explosives-2026-10-19)
- [Encounter triggers, ambushes and spawning (2026-10-19)](#encounter-triggers-ambushes-and-spawning-2026-10-19)
- [Background music (2026-10-24)](#background-music-2026-10-24)
- [Level exit (2026-10-24)](#level-exit-2026-10-24)
- [Walk-around sections: no combat (2026-11-16)](#walk-around-sections-no-combat-2026-11-16)
- [Checkpoints (2026-11-25)](#checkpoints-2026-11-25)
- [Kill cam (2026-10-30)](#kill-cam-2026-10-30)
- [Damage flash (2026-10-30)](#damage-flash-2026-10-30)
- [HUD: cinematic minimal (2026-10-31; bars, layout, background and font built, rest of the strip to do)](#hud-cinematic-minimal-2026-10-31-bars-layout-background-and-font-built-rest-of-the-strip-to-do)
- [NPC characters (CC2)](#npc-characters-cc2)
- [Enemies](#enemies)
  - [Built so far (2026-10-09) — steps 1–3, user-confirmed in PIE](#built-so-far-2026-10-09--steps-13-user-confirmed-in-pie)
  - [Taking bullets and dying — step 4a (2026-10-09/10, user-confirmed in PIE)](#taking-bullets-and-dying--step-4a-2026-10-0910-user-confirmed-in-pie)
  - [Hit reactions while alive — step 4b (2026-10-10, built while the user was away; user-confirmed in PIE)](#hit-reactions-while-alive--step-4b-2026-10-10-built-while-the-user-was-away-user-confirmed-in-pie)
  - [Corpse limit — step 4c, part 1 (2026-10-10, user-confirmed in PIE)](#corpse-limit--step-4c-part-1-2026-10-10-user-confirmed-in-pie)
  - [Weapon drop — step 4c, part 2 (2026-10-10, user-confirmed in PIE)](#weapon-drop--step-4c-part-2-2026-10-10-user-confirmed-in-pie)
  - [Focus refill on kills — step 4c, part 3 (2026-10-10)](#focus-refill-on-kills--step-4c-part-3-2026-10-10)
  - [Enemy shooting — step 5 (2026-10-13, user-confirmed in PIE)](#enemy-shooting--step-5-2026-10-13-user-confirmed-in-pie)
  - [Player death — Phase 5 (2026-10-13, user-confirmed in PIE)](#player-death--phase-5-2026-10-13-user-confirmed-in-pie)
  - [Enemy shooting v2 — the hit-chance model (2026-10-13, user-confirmed in PIE)](#enemy-shooting-v2--the-hit-chance-model-2026-10-13-user-confirmed-in-pie)
  - [Gunman behaviour v1 — work order (2026-10-13, done 2026-10-14)](#gunman-behaviour-v1--work-order-2026-10-13-done-2026-10-14)
  - [Room encounters — holding enemies (2026-10-16)](#room-encounters--holding-enemies-2026-10-16)
  - [Searching with the gun down (2026-10-17)](#searching-with-the-gun-down-2026-10-17)
  - [Three families](#three-families)
  - [What the design buys us](#what-the-design-buys-us)
  - [Two-layer health — required, not cosmetic](#two-layer-health--required-not-cosmetic)
  - [Vocalization system](#vocalization-system)
  - [Readability layers by distance](#readability-layers-by-distance)
- [Animation architecture (AnimBP) — 2026-10-04, logic moved to C++ 2026-10-05](#animation-architecture-animbp--2026-10-04-logic-moved-to-c-2026-10-05)
  - [Logic — UProjectBopisAnimInstance (C++, 2026-10-05)](#logic--uprojectbopisaniminstance-c-2026-10-05)
  - [AnimGraph (top level, in evaluation order)](#animgraph-top-level-in-evaluation-order)
  - [Left-hand IK history (2026-10-06)](#left-hand-ik-history-2026-10-06)
  - [One-handed pistol (2026-10-07)](#one-handed-pistol-2026-10-07)
  - [Lean into turns (2026-10-23)](#lean-into-turns-2026-10-23)
  - [Gait — slower cadence with stride warping (2026-10-07)](#gait--slower-cadence-with-stride-warping-2026-10-07)
  - [Procedural recoil (2026-10-07)](#procedural-recoil-2026-10-07)
  - [Turn-in-place (2026-10-05)](#turn-in-place-2026-10-05)
  - [Slots](#slots)
  - [Sync groups](#sync-groups)
  - [Decided against](#decided-against)
  - [Open](#open)
- [Combat abilities — dual-wield, shootdodge, Focus (slow motion)](#combat-abilities--dual-wield-shootdodge-focus-slow-motion)
  - [Dual pistols — built 2026-10-04 (demo)](#dual-pistols--built-2026-10-04-demo)
  - [Dual spread (2026-10-07)](#dual-spread-2026-10-07)
  - [Dual pistols in the dive: off-hand montages and recoil (2026-10-18, user-confirmed)](#dual-pistols-in-the-dive-off-hand-montages-and-recoil-2026-10-18-user-confirmed)
  - [Shootdodge](#shootdodge)
  - [Dodge roll and the moves around it (2026-10-14 / 15)](#dodge-roll-and-the-moves-around-it-2026-10-14--15)
  - [Prone as a transient state](#prone-as-a-transient-state)
  - [Focus (slow motion) — built 2026-10-09](#focus-slow-motion--built-2026-10-09)
- [Levels](#levels)
- [Narrative](#narrative)
- [Architecture principles](#architecture-principles)
  - [Animation feedback data belongs to the animator, not the weapon](#animation-feedback-data-belongs-to-the-animator-not-the-weapon)
  - [Render-affecting properties need their setters](#render-affecting-properties-need-their-setters)
  - [First-person projection is a separate rendering path — *historical*](#first-person-projection-is-a-separate-rendering-path--historical)
- [Character rig (third person, 2026-09-30 →)](#character-rig-third-person-2026-09-30-)
  - [Historical: the first-person rig (2026-08-30 → 2026-09-30)](#historical-the-first-person-rig-2026-08-30--2026-09-30)
- [Current state](#current-state)
  - [Vendor content](#vendor-content)
- [Environment art packs (2026-11-02)](#environment-art-packs-2026-11-02)
  - [Prep pass (applied 2026-11-02)](#prep-pass-applied-2026-11-02)
  - [AsiaSlum's building prefabs are high-rises](#asiaslums-building-prefabs-are-high-rises)
  - [Kit list for the slum arena (`Arena_Slums_Layout.html`)](#kit-list-for-the-slum-arena-arena_slums_layouthtml)
  - [`Lvl_BackAlleys_Arena`: first build (2026-11-02)](#lvl_backalleys_arena-first-build-2026-11-02)
- [Arena mode: 3 maps × 5 levels (planned 2026-11-08)](#arena-mode-3-maps--5-levels-planned-2026-11-08)
- [Test starts](#test-starts-2026-11-11-built-not-yet-used)
- [Build tooling](#build-tooling)
- [Engineering gotchas](#engineering-gotchas)
  - [Full list (from ProjectPlan.md, 2026-10-24)](#full-list-from-projectplanmd-2026-10-24)
- [Changelog](#changelog)

---

## Setting change 2026-09-13 — implications

The premise changed from 2098 sci-fi/cyberpunk to **Philippines, 2002, noir
narrative, John Woo action, authored protagonist**. Full canon is in
`Design Document/Lore_And_Design_Notes.md` PART 1. What that does to this file:

**Carried, unchanged.** Everything built so far is setting-agnostic systems
work and stays: `AWeaponBase` + data-driven weapons, the bloom model and its
parameters (replaced by the Max Payne shooting model 2026-10-15), fire-rate
cap, full-auto, per-weapon anim selection, ammo
(magazine/reserve/timer reload), `AProjectileBase`, the composable HUD, the
first-person rig (since replaced by the third-person one, 2026-09-30), the
rendering target, and every gotcha below. None of it is
*canon* any more — it's the test bed the new direction gets evaluated against
— but none of it needs to be torn out either.

**Superseded — rationale gone, code stays.**
- The close-range rifle's projectile was justified as a coilgun with
  fragmenting rounds. That justification is discarded. The projectile system
  is general and works; what (if anything) fires a visible projectile in 2002
  — grenades, thrown weapons, something else — is a design decision. Until
  then the close-range rifle keeps its projectile configuration as a test bed.
- Enemies are no longer synthetics. **Superseded again on 2026-09-28** by the
  horror pivot: they are now mature Aswang, ferals and (rarely) humans — see
  the Enemies section. The composable data-driven architecture applies
  throughout; the "emissive panels read against baked lighting" note does not.
- The "no conversation system" rule was derived from the neutral
  protagonist. The protagonist is now authored, and dialogue choices are
  design-open. Don't build a conversation system yet; don't rule it out.
- Weapon *assets* were re-pointed 2026-09-21 from `SciFiWeapDark` to
  `MilitaryWeapSilver` (conventional firearms: `Pistols_A`,
  `Assault_Rifle_A`, `Sniper_Rifle_A`, with matching `Fire_*_W` animations,
  sounds and muzzle-flash FX). The sci-fi pack is removed. Weapon *roles*
  (pistol / close-range full-auto / scoped semi-auto) were designed for the
  old premise and are still open to revision. The 2002 arsenal is a design
  decision; the military pack is what the test bed uses meanwhile.

**Action-direction candidates.** Dual-wielding, dive/slide gunfire and
bullet-time were **designed on 2026-09-30** — see *Combat abilities* below.
Still unscheduled, but no longer unexamined. The remainder:
- "Destructible-feeling" is cosmetic first (particles, decals, physics
  props) and only becomes a system if design asks for mechanical destruction.
- Large shootouts are the strongest argument for the baked-lighting target:
  enemy count is where the performance headroom gets spent.
- Standoffs are a scripting/encounter concern, not a system.

**Under reconsideration, per the design doc** (neither confirmed nor
dropped): hip-fire-first accuracy model, linear campaign structure,
mini-sandbox arenas, weapons-dictate-playstyle. The code makes no assumption
that depends on any of these being decided either way.

*Enemy readability-at-a-glance came off this list on 2026-09-28 — resolved,
see Enemies. The campaign's coup plot was dropped the same day; the story is
being rewritten, so nothing downstream of it should be planned yet.*

---

## Combat: the shooting model — Max Payne 1/2 (2026-10-15)

**User decision, 2026-10-15:** "I'm happy to rework the whole shooting model,
those were designed for FPS… make it more to fit a Max Payne 1, 2 type." The
Halo: Reach bloom model (trigger discipline as the skill) is **retired**; the
skill is now positioning, Focus and the dodges. Built in four increments, each
compiled; the values are Claude's proposal, approved by the user, not yet
playtested.

**Unchanged rules:**
- **Aiming never touches accuracy.** `bIsAiming` is a camera/speed state; zoom
  is a separate per-weapon flag (`bHasZoom`), so a scope can't grant accuracy.
- **Enemies don't use any of this.** Their shots are placed by the hit-chance
  model and fired with `Fire(…, bExact = true)`, which skips the spread (see
  *Enemy shooting v2*). Their timing comes from the weapon's `AIFiring` (below).
- **Reticle:** a static 6 px white dot (2026-10-07). `WBP_Reticle` draws a
  fixed *Rounded Box* brush, 6×6, centre-anchored; the Tick chain is gone.
  `UReticleWidget::GetCurrentBloom` was **removed** 2026-10-15 (nothing
  referenced it). **Removed 2026-10-16:** `FCrosshairSettings`, the weapons'
  `Crosshair` property, `AWeaponBase::` / `UReticleWidget::GetCrosshairSettings`
  and the `M_Reticle` / `M_Reticle_Corners` materials (deleted after the weapon
  BPs were re-saved and nothing referenced them). `UReticleWidget` stays as an
  empty parent class for `WBP_Reticle`.

### Firing — hold the trigger (increment 1)

- **Every weapon fires while the trigger is held**, at its
  **`TimeBetweenShots`** (the gun's rate of fire; 0 = no limit). Pulling
  faster gains nothing: `CanFire()` enforces it for taps and holds alike —
  **except the semi-autos since 2026-11-01** (below).
- **Tap faster than the hold (2026-11-01).** User: "Let these weapons fire
  quicker than the firerate if the player pulls the trigger repeatedly faster
  than if you were holding the trigger"; duals included.
  - **Setting:** `AWeaponBase::TapTimeBetweenShots` (0 = no tap bonus) is the
    shortest gap for a **fresh pull**. `CanFire(bFreshPull)` uses
    `min(Tap, TimeBetweenShots)` for a fresh pull and `TimeBetweenShots`
    otherwise.
  - **Plumbing:** `Fire(…, bExact, bFreshPull)` and
    `UWeaponHolderComponent::FireEquippedWeapon(bFreshPull)` pass it through.
    The character's `DoFire` is now `PullTrigger(true)`, `DoFireHeld` calls
    `PullTrigger(false)`, and `PullTrigger` holds what was `DoFire`'s body.
  - **Enemies:** they call `CanFire()` / `Fire(…, true)` with no fresh pull,
    so they're unchanged.
  - **Values:** the user picked 0.6× the hold rate over a flat 0.06 s. A
    truly unlimited tap was discussed and not chosen (macros, a fire bound to
    the mouse wheel, animation and sound smear).

    | Gun | Hold `TimeBetweenShots` | Tap `TapTimeBetweenShots` |
    |---|---|---|
    | `BP_Pistol45` | 0.22 | 0.13 |
    | `BP_DualPistol45` | 0.18 | 0.11 |
    | `BP_Pistol9mm` | 0.19 | 0.11 |
    | `BP_DualPistol9mm` | 0.15 | 0.09 |
    | `BP_Revolver` | 0.45 | 0.27 |
    | `BP_AutoShotgun` | 0.35 | 0.21 |

  - **Tested (user, 2026-11-01): "48 is good".**
  - **Burst and kick:** taps inside `TimeBetweenShots` count as one burst
    (`BurstTime`), so the burst spread wander still builds. The fire
    montage's play rate and kick still scale by `TimeBetweenShots`, and a
    faster tap just restarts them.
- **Removed:** `EWeaponFireMode` (Semi/Auto), `FireMode`,
  `IntendedTimeBetweenShots` and the over-cadence bloom penalty.
- **Input:** `FireAction` `Started` → `DoFire`, `Triggered` → `DoFireHeld`,
  which now just calls `DoFire` every frame; the weapon paces it. The press
  frame fires both events; the second is rejected by `CanFire()`.
- **A held trigger doesn't break into a reload** — `DoFireHeld` returns while
  the weapon `IsReloading()`. Only a fresh pull (`Started`) interrupts a
  `PerRound` reload; otherwise a tube-fed shotgun would fire each shell the
  moment it went in.
- **Dry fire** still resets `TimeSinceLastShot`, so an empty gun clicks at its
  rate, not every frame.

### Accuracy — spread (increment 2)

> **Superseded 2026-12-06 by bloom (below, *Bloom up to Max Payne's numbers*):** the burst wander
> (`SustainedSpread`, `SustainedSpreadTime`, `BurstTime`, `BurstBreakTime`) is gone and `Spread` is now the
> cap. The moving multiplier and Focus stay. Kept below as history.

A shot went out in a cone of `AWeaponBase::GetCurrentSpread()` degrees:

`(Spread + SustainedSpread × burst) × moving × Focus`

| Setting (`Weapon|Accuracy`) | Meaning |
|---|---|
| `Spread` | The base cone, degrees. Max Payne's guns are accurate: keep it small. |
| `MovingSpreadMultiplier` | ×1 standing still → this at `MovingSpreadFullSpeed` (400 cm/s; the run is 500), linear by the holder's 2D speed. **Not while a shootdodge `IsDodging()`**: a dive is as true as standing. |
| `SustainedSpread` / `SustainedSpreadTime` | Extra cone a long burst wanders to, reached after this long of unbroken fire. 0 for pistols and shotguns. |
| Focus `FocusSpreadMultiplier` | On the **Focus component** (renamed from `FocusMaxBloomMultiplier`); applies during any Focus, the dive's included. **Default 0 (2026-10-16): dead on in Focus** — the rename had dropped the user's BP value and left 1 (no effect); user: "It should hit where the crosshair is, like previously". |

- **Bursts:** `BurstTime` grows by `TimeSinceLastShot` while shots follow
  within `TimeBetweenShots + BurstBreakTime` (0.15 s, a file-scope constant);
  a longer gap (the trigger let go) resets it. Computed **before** the shot's
  spread, so the first shot of a burst is clean.
- **Pellets:** the spread moves the pattern's centre; `PelletSpreadAngle`
  fans the pellets around it at a fixed width.
- **Removed:** `BaseSpreadAngle`, `MaxSpreadAngle`, `BloomPerShot`,
  `BloomDecayRate`, `BloomDecayDelay`, `CurrentBloom` and its decay in `Tick`.

### Dual spread from Max Payne's ratios (2026-11-15)

User: "adjust all the dual weapons to have more spread, use Max Payne internal numbers as basis",
"relative to its single weapon spread". The numbers are the games' own `BULLETSPREAD` defines
(`shooting.h`, stored as plain text in `x_data.ras` and `MP2_Init.ras` in the user's installs),
which the projectiles' `Accuracy` reads. Retail turns it into a random offset of up to
`Accuracy / 2500` added to the aim, so it's a relative scale, not degrees.

| Game | Single | Dual | Dual ÷ single |
|---|---|---|---|
| MP1 Beretta | 100 | 200 | ×2.0 |
| MP1 Ingram | 300 | 400 | ×1.33 |
| MP2 Beretta | 100 | 150 | ×1.5 |
| MP2 Desert Eagle | 25 | 250 | ×10 |
| MP2 Ingram | 250 | 375 | ×1.5 |

The user's call: **only ever widen**. MP2's ratio where it's wider than what the duals had,
otherwise the old value. The .45 is matched with the Desert Eagle.

| Dual | Single | Before | Now |
|---|---|---|---|
| `BP_DualPistol9mm` | 0.4° | 1.5° (×3.75) | 1.5°, unchanged (×1.5 would be 0.6°) |
| `BP_DualPistol45` | 0.4° | 1.5° | **4.0°** (×10) |
| `BP_DualMachinePistol` | 1.2° (+1.5° burst) | 1.7° (+1.8°) | **1.8° (+2.25°)** (×1.5 both) |

Set on the class defaults through the bridge and saved. `FocusSpreadMultiplier` is still 0,
so in Focus and in dives the duals still fire dead on whatever their spread. Max Payne's
duals keep their spread in bullet time.

### Every gun's spread from Max Payne 2 (2026-12-02)

User: "adjust the gun spreads to match max payne", "not the shotguns". Offered the choice, they picked
**MP2's own scale** and **kept** our extras (burst wander, moving multiplier), which Max Payne doesn't have.

- **Scale:** `Spread` = atan(`BULLETSPREAD` / 2500) in degrees, read as the cone's half-angle. This
  takes the "offset of up to Accuracy / 2500" reading above literally. It hasn't been checked against the
  game's executable.
- **Pairing:** the .45 and the .357 both take the Desert Eagle's number. The AKS-74U takes the
  Kalashnikov's, the M4 the Colt Commando's, the SVD the Dragunov's, and the machine pistols the Ingram's.
- **Not touched:** the shotguns (by the user's say) and the grenade launcher (no spread).
- **Enemies aren't affected:** they fire `bExact` (see *Enemy shooting*).
- **Set on the class defaults** through the bridge, compiled and saved. Not tested in play.

| Blueprint | MP2 gun (value) | Spread before | Now |
|---|---|---|---|
| `BP_Pistol9mm` | Beretta (100) | 0.40° | **2.29°** |
| `BP_DualPistol9mm` | Dual Beretta (150) | 3.0° | **3.43°** |
| `BP_Pistol45`, `BP_Pistol45_EnemyOnly` | Desert Eagle (25) | 0.40° | **0.57°** |
| `BP_DualPistol45` | Dual Desert Eagle (250) | 4.0° | **5.71°** |
| `BP_Revolver` | Desert Eagle (25) | 0.30° | **0.57°** |
| `BP_MachinePistol` | Ingram (250) | 1.2° (+1.5° burst) | **5.71°** (+1.5°) |
| `BP_DualMachinePistol` | Dual Ingram (375) | 1.8° (+2.25°) | **8.53°** (+2.25°) |
| `BP_AssaultCarbine` | Kalashnikov (75) | 1.5° (+4°) | **1.72°** (+4°) |
| `BP_AssaultRifle` | Colt Commando (14) | 0.6° (+2°) | **0.32°** (+2°) |
| `BP_SniperRifle` | Dragunov (17) | 0.15° | **0.39°** |

The moving multipliers are unchanged: ×1.5, the AKS-74U ×1.8 and the SVD ×2. The dual table above is superseded.

**Focus stays tighter than Max Payne (user, 2026-12-02):** "you shoot straighter in focus". This departs from
Max Payne on purpose: there, the spread holds in bullet time. `FocusSpreadMultiplier` stays at 0, so every gun
fires dead on in Focus and in dives.

### Bloom up to Max Payne's numbers (2026-12-06)

User: "The spread model will not work, it has to be bloom, with the MP numbers as they are right now as
maximums". Applied and rebuilt clean; not tested in play.

`GetCurrentSpread()` = `Spread × min(bloom × moving, 1) × Focus`.

| Setting (`Weapon|Accuracy`) | Default | Meaning |
|---|---|---|
| `Spread` | per gun (table above) | The cap: the widest the cone gets. |
| `BloomPerShot` | 0.25 | Each shot opens the cone by this share of `Spread`, so it's wide open from the 5th quick shot. |
| `BloomDecayDelay` | 0.15 s | Rest after a shot before it starts closing. |
| `BloomDecayRate` | 1.5 /s | Then it closes at this many shares a second (wide open → shut in ≈ 0.67 s). |
| `MovingSpreadMultiplier` | ×1.5 (AKS ×1.8, SVD ×2) | The bloom counts this much more at full speed. Never past the cap, and not in a dive. |

- **A rested gun fires dead on.** The bloom is the share of the cap the cone is open (0–1). It is stored as
  of the last shot (`BloomAtLastShot`, `LastShotWorldTime`), and `GetCurrentBloom()` works out how far it
  has closed since. Nothing ticks. World time is used because a dry-fire click resets `TimeSinceLastShot`,
  and because it slows in Focus.
- **Order in `Fire`:** the shot goes out at the bloom so far, then adds `BloomPerShot`.
- **Duals** share one bloom (one weapon actor).
- **Removed:** the burst wander (`SustainedSpread`, `SustainedSpreadTime`, `BurstTime`, `BurstBreakTime`).
  The bloom does its job, though the user had chosen to keep it on 2026-12-02. The values that
  `BP_MachinePistol`, `BP_DualMachinePistol`, `BP_AssaultCarbine` and `BP_AssaultRifle` stored for it
  are dropped on load.
- **Unchanged:** the shotguns' pellet fan sits on top of the bloom. Enemies fire `bExact` and skip all of
  it. Focus stays at ×0.
- **Tuning:** the three bloom values are the C++ defaults on every gun so far. Tune them per Blueprint after
  play.

### Enemy firing pattern — per weapon (increment 2b)

User: enemy timing "should be based on weapon type, ie bursts of very fast
weapons, but constant shots on others", with room for **harder variants**
later ("bigger bursts, less pauses").

- **On the weapon:** `FAIFiringPattern AIFiring` (`Weapon|AI`):
  `BurstShotsMin/Max` (1–1 = single shots), `ShotInterval` (spacing inside a
  burst; 0 = the weapon's rate), `BurstPauseMin/Max` (after each burst, or
  each shot). C++ defaults are the old enemy pattern: 3–5, 0, 0.5–1.5 s.
- **On the enemy:** `BurstShotsMultiplier` and `BurstPauseMultiplier`
  (`Enemy|Shooting|Bursts`, both ×1) — the knobs for tougher variants. The
  burst multiplier is rounded and **only applies when the weapon's
  `BurstShotsMax` > 1**, so a pistol stays a single-shot gun.
- **`UpdateShooting`:** pause, then `ShotIntervalLeft`, then a new burst is
  rolled; after each fired shot, either the pause (× `BurstPauseMultiplier`)
  or the next interval. A shot still never beats the weapon's own
  `TimeBetweenShots`.
- The enemy's own `BurstShotsMin/Max` / `BurstPauseMin/Max` were **removed**
  (their values on `BP_EnemyBase` / `BP_Enemy_Test` were dropped).
- For a single-shot weapon the **warning burst** is one shot.

### Configured values (2026-10-15, written through the bridge)

Damage, magazines, ranges and pellet cones unchanged; Focus ×1.

| Weapon | Rate (s) | Spread | Moving × | Burst wander | Enemy: burst / interval / pause (s) |
|---|---|---|---|---|---|
| `BP_Pistol` | 0.22 | 0.4° | 1.5 | — | 1 / — / 0.35–0.8 |
| `BP_Pistol_EnemyOnly` | 0.22 | 0.4° | 1.5 | — | 1 / — / 0.35–0.8 |
| `BP_DualPistols` | 0.12 (alternating) | 0.7° | 1.5 | — | 2–4 / rate / 0.5–1.0 |
| `BP_Shotgun` (semi-auto) | 0.35 | 0.3° (+ 8 × 2°) | 1.5 | — | 1 / — / 0.6–1.1 |
| `BP_PumpShotgun` | 0.9 | 0.3° (+ 8 × 1.5°) | 1.5 | — | 1 / — / 1.0–1.6 |
| `BP_BattleRifle` (sniper slot) | 0.6 | 0.15° | 2.0 | — | 1 / — / 1.0–2.0 |
| `BP_CloseRangeRifle` (assault) | 0.10 | 0.6° | 1.5 | +2° over 1 s | 4–8 / rate / 0.6–1.2 |

Before this pass: pistol 0.30, enemy-only pistol 0.125, duals 0.15, shotgun
0.30, pump 1.0, battle rifle 0.20, assault rifle 0.12; every `Spread` at the
0.5° default.

**History:** Phase 2 (2026-08-12) built the Reach model — `BaseSpreadAngle`
→ `MaxSpreadAngle` by a 0–1 bloom, `BloomPerShot`, decay after a delay, and a
cadence penalty for firing inside `IntendedTimeBetweenShots` (the "two limits
must differ" rule). The Phase 2/3 entries in `ProjectPlan.md` describe it.

### Ammo values

First tuning pass by the user, 2026-08-31. Close-range rifle confirmed to
feel good in play; the other two are untested against real combat.

| Field | Pistol | Close-range rifle | Battle rifle |
|---|---|---|---|
| `MagazineSize` | 12 | 30 | 12 |
| `StartingReserveAmmo` | 60 | 60 | 60 |
| `MaxReserveAmmo` | 120 | 120 | 120 |
| `ReloadDuration` | 2.0 | 2.2 | 2.2 |
| `bAutoReloadWhenEmpty` | false | false | false |

`ReloadDuration` matches each weapon's montage — `AM_Pistol_Reload` is 2.0s,
`AM_Rifle_Reload` 2.2s. Keep them in step when either changes: the timer is
authoritative, so a shorter duration refills ammo before the hands finish and
a longer one leaves the weapon idle at the end of the animation.

### Trace source — two-stage (rewritten 2026-10-03)

**The camera decides WHAT you hit; the muzzle decides WHERE the shot comes
from.** Single-stage camera firing is correct in first person, where the camera
*is* the eye. In third person the camera sits behind and beside the character,
so firing along its ray sends shots through cover the character is standing
behind.

`UWeaponHolderComponent::FireEquippedWeapon`:

1. Deprojects screen centre via
   `APlayerController::DeprojectScreenPositionToWorld`.
2. Traces that ray to `AWeaponBase::GetMaxRange()` to find the aim point,
   **starting level with the character** (2026-11-12), so nothing between the
   camera and the character counts, the same as the pose's aim point.
3. Clamps the converge distance to at least **`MinConvergenceDistance`** (50 cm)
   **past the muzzle**, along the ray. Against a near wall the muzzle can sit
   *past* the hit point, and converging on it would aim the shot backwards. The
   point is taken along the ray rather than from `ImpactPoint` precisely so it
   can be clamped.
   - **Changed 2026-11-12.** The user, in a doorway with the camera past the
     open leaf: "from this position, the bullet goes to the wood behind me". The
     trace started at the camera and hit the leaf a few cm in front of the
     lens. The leaf ignores the camera channel, so the boom swings through it.
     The clamp (200 cm from the camera) didn't help: when aiming, the camera is
     140 cm back and 65 cm to the side, so 200 cm out is still beside the
     character. At hip it's 300 cm back, so the clamp never came into play.
   - Built 2026-11-12 (applied by Claude, "apply and build"). Not tested yet.
4. Checks the muzzle is where it looks — see below.
5. Fires `Fire(MuzzleLocation, (AimPoint - MuzzleLocation).Normalized)`.

Spread (bloom until 2026-10-15) applies to the handed-in direction, so it
works off the muzzle→aim line for free. Projectiles spawn at `TraceStart`, which is now the
muzzle, so they leave the barrel.

**This does not reintroduce the August muzzle-socket problem.** That revert was
because the weapon mesh's local axes are not reliably the barrel axis. Here
only the socket's *location* is used; direction comes from the aim point, and
nothing reads the weapon's rotation.

`CrosshairViewportPositionY` stays `0.5`. It was originally `0.667` (Halo's
reticle position) but that permanently disagreed with zoom about where "centre"
was, since FOV narrows around the camera's true optical centre.

### Weapon raised vs lowered — hip-fire (2026-10-04)

**Behaviour.** Not aiming and not firing: weapon **lowered**, character in
`FreeRun` (faces travel, jog locomotion). A trigger pull **raises** the
weapon: the character snaps its yaw to the camera *before* the shot leaves
(`SetActorRotation` in `DoFire` — snapped, not interpolated, because the
shot is that frame; rotating the actor moves the muzzle socket with it), and
switches to the `Aiming` stance (strafe). After `LowerWeaponDelay` seconds
(default 1.5) without a trigger pull, it lowers and returns to `FreeRun`.

**State.** `TimeUntilWeaponLowered` counts down in `Tick`; every trigger
pull with a weapon equipped resets it — including dry clicks, rate-limited
presses and pulls mid-reload (intent, not outcome). `IsWeaponRaised()` =
`bIsAiming || TimeUntilWeaponLowered > 0`, `BlueprintPure` alongside
`IsAiming()`. **The AnimBP's lowered/raised blend reads `IsWeaponRaised`;**
`IsAiming` is for camera/ADS-specific things.

**Stance is now pull-style**, like the camera: `UpdateMovementStance()` runs
every `Tick` and derives the stance from `IsWeaponRaised()`, applying it only
on change. `DoAimStart`/`DoAimEnd` just set `bIsAiming`. `AnimationDriven`
is never overridden by this — it's entered and left explicitly.

**Speed follows the aim button, not the stance.** `ApplyMovementStance` owns
rotation rules only; `MaxWalkSpeed` is set every frame from `bIsAiming`
(`AimingSpeed` 250 vs `FreeRunSpeed` 500). Hip-fire strafes at full speed.
Per-frame because aiming can start while already in the strafe stance, which
is no stance change.

**Camera:** unchanged by hip-fire — only `bIsAiming` moves/zooms it.

**Animation (built 2026-10-04).** Lowered: per-weapon locomotion facing travel. Raised (hip-fire or aim): strafe blend spaces with orientation warping, plus the hip-fire idle upper body under the montage slot (`UpperBodyAlpha`). Lyra 4-way jog clips at 500 for hip-fire strafing — the earlier plan to layer shotgun-pack upper bodies over Lyra legs was dropped with the move back to Lyra. Full graph in *Animation architecture*.

### Crouch — a stationary stance (2026-10-05)

Design (Lore notes, 2026-10-05): constant motion in fights; crouch is momentary
cover or reload cover. So crouch only applies while standing still.

- **Request vs state.** `DoCrouchStart`/`DoCrouchEnd` only set
  `bCrouchRequested` (toggle or hold per `bCrouchIsToggle`). `UpdateCrouch()`
  (Tick, before `UpdateMovementStance`) calls `Crouch()` when requested AND no
  movement input (`GetCurrentAcceleration()` ≈ 0 — input, not velocity, so it
  reacts the same frame) AND on the ground; otherwise `UnCrouch()`. Moving
  therefore always stands the character up and moves exactly as standing
  (free-run, or strafe while aiming); stopping re-crouches.
- **`bMovementCancelsCrouch`** (default false, `BlueprintReadWrite`): true makes
  moving clear the request, so stopping leaves the character standing — and a
  crouch press while moving does nothing, which is where a slide-to-prone would
  hook in if it's ever confirmed (`DoCrouchStart` with movement input).
- **Camera stays put.** Crouching shrinks the capsule and drops its centre; the
  boom rides the capsule. `UpdateCameraTransition` sets the boom Z every frame
  to `BoomBaseHeight + (DefaultCapsuleHalfHeight − current half-height) +
  CurrentCrouchCameraOffset` — the capsule part instant (else the camera dips
  and floats back), `CrouchCameraOffset` (default 0) eased at
  `CameraTransitionSpeed` for an optional deliberate lowering.
  **Not** via `OnStartCrouch`/`OnEndCrouch` deltas: the engine's early-out paths
  report 0 adjustments, so start/end don't always pair and accumulating them
  drifted the camera out of the map.
- `CrouchedSpeed` is now only used if a ceiling blocks the uncrouch (the
  movement component keeps retrying it).

### Muzzle obstruction

`bBlockShotWhenMuzzleObstructed` (default on) traces from the **actor centre**
to the muzzle and returns `EFireResult::Blocked` if that short path is
obstructed — stopping the player firing through a wall they are pressed
against. Traced from the actor rather than the camera deliberately: the camera
sits behind the character and would cross its own body and any cover, giving
constant false positives.

No consumer switches exhaustively on `EFireResult`, so `Blocked` falls through
silently wherever it is not explicitly handled.

**Planned refinement — lower the weapon instead of blocking (noted
2026-10-03).** Suppressing the shot is correct but gives the player no visible
reason. The better answer is the one most shooters use: lower or angle the
weapon when the muzzle is obstructed, so the block is *shown* rather than
merely felt.

That changes where the check lives. It currently runs **on demand, inside
`FireEquippedWeapon`**. A weapon-lower needs the obstruction known
**continuously**, so it would move to a per-frame (or throttled) check exposing
`bIsMuzzleObstructed` as state for the AnimGraph to blend a lowered pose from.
Keep the fire-time check as the authority regardless — the animation is
feedback, not the gate. Needs a lowered-weapon pose, so it is Step 7 territory
or later.

---

## Rendering target

**Revised 2026-10-27 (user): Xbox 360 / Max Payne 3 fidelity, 60 fps.** The
targets are in the design notes (Part 4, *Fidelity and performance
targets*): the **GTX 1650 at 1080p High 60** is the real target; the **Steam
Deck LCD at 800p native, High, 60** is the test machine (the only hardware
available) and the baseline everything is tuned on; **Low** serves the GTX
1050 Ti (900p 60) and 750 Ti (720p 30), estimated and untested. Supersedes
the Halo 1–2 target of 2026-08-31.

**One renderer on every tier:** baked lighting, no Lumen, no Nanite, no ray
tracing. None of the target GPUs has ray-tracing hardware, Lumen at 1080p60
doesn't fit a 1650, and one lighting model means one look to light and
art-direct. Tiers differ only in quality values.

**The Deck stands in for the 1650:** about 1.9× the Deck's GPU for 2× its
pixels, so roughly the same cost per pixel. Leave headroom on the Deck
(**GPU ≈ 13 ms at High, 800p**) because the 1650 can't be measured.

### Renderer switch (step 1)

| Setting | Now | Target | Note |
|---|---|---|---|
| `r.DynamicGlobalIlluminationMethod` | `1` (Lumen) | `0` (none) | GI from lightmaps |
| `r.ReflectionMethod` | `1` (Lumen) | `0` (captures only; was `2`, SSR, until the user dropped it 2026-10-27) | Reflection captures and the sky |
| `r.Lumen.HardwareRayTracing` | `True` | `False` | |
| `r.RayTracing`, `…RayTracingProxies.ProjectEnabled`, `r.PathTracing` | `True` | `False` | |
| `r.Shadow.Virtual.Enable` | `1` | `0` | Classic shadow maps (cascades for the sun) |
| `r.Nanite.ProjectEnabled` | `True` | `False` | Nanite meshes fall back; they need real LODs |
| `r.AllowStaticLighting` | `False` | `True` | Nothing can bake until it is; editor restart |
| `r.GenerateMeshDistanceFields` | `True` | `False` | The blood chunks' Niagara collision moves to the depth buffer |
| `r.AntiAliasingMethod` | `0` (none) | `1` (FXAA; was `2`, TAA, until 2026-10-27) | Clean, no temporal blur; the era's method (user) |
| Kept, measured on the Deck | | | Substrate (on, blendable GBuffer), sky atmosphere, virtual textures (audit in step 4) |
| Shader formats | DX12 SM6, DX11 SM5 | unchanged | DX11 covers the 750 Ti |

**Applied 2026-10-27** (user: "go ahead"). The 11 lines were edited in
`DefaultEngine.ini` and the editor restarted. About 4,000 shaders
recompiled in about 3 minutes, and the log confirms the settings (ray
tracing disabled, `r.Nanite.ProjectEnabled 0`, `r.AllowStaticLighting 1`,
Lumen hardware ray tracing 0). Fallout:
- **Nanite** was on for only 15 meshes:
  - 10 `LevelPrototyping` greybox shapes (cubes, ramps, cylinders, plane,
    doors);
  - the Kamz demo's `SM_Cube`;
  - `SM_TargetBaseMesh`;
  - 3 in the unused `Content/Weapons`.

  All are simple shapes whose fallback is the mesh itself, so nothing to do.
- **Blood chunks:** `NS_ImpactBlood` → BloodChunks1 → Collision uses
  **Distance Field**, now gone. Set it to **Depth Buffer** (user, Niagara
  editor). That also lets chunks land on people.
- **Levels:** both have one movable sun, a sky light, sky atmosphere,
  volumetric clouds and height fog, with no reflection captures. Shade and
  interiors are flat (an unoccluded sky ambient, screen-space AO only) until
  step 3. The volumetric clouds are the main remaining cost; a static sky
  replaces them.

### Quality tiers (starting values, to be confirmed on the Deck)

| | High (Deck, 1650, 1660 Super) | Low (1050 Ti, 750 Ti) |
|---|---|---|
| Texture cap | 2K | 1K |
| Texture pool | ~2 GB | ~1 GB (~700 MB on the 750 Ti's 2 GB) |
| Shadows | 2 cascades, 2048, ~40 m | 1 cascade, 1024, ~25 m |
| Ambient occlusion | Full resolution | Half resolution or off |
| Reflections | Captures | Captures |
| Anti-aliasing | FXAA (quality 3) | FXAA (quality 0) |
| Skin, effects, view distance | Full | Cheaper skin, fewer particles, shorter distance |

A High setting that misses 60 on the Deck gets cut or moved to Low; the Deck
doesn't get a lower frame rate. A Deck device profile picks High at native
800p with a 60 fps lock (detected by Steam's `SteamDeck=1`); PCs start from
the hardware benchmark, later a graphics menu.

**Applied 2026-10-27 (step 2, "apply and run"):**
- **`Config/DefaultScalability.ini`:** High = engine level 2, Low = level 0.
  Only differences from `BaseScalability.ini` are listed; Medium and Epic
  are the engine's own and aren't targets.
  - **Shadow pop-in (2026-11-13; user: "make a deck build too, reduced shadow pop in with it"):** High now has
    `r.Shadow.RadiusThreshold` **0.02** (engine High 0.04, Epic 0.01) and `r.Shadow.CSM.TransitionScale` **1.0**
    (engine High 0.8).
    - **Cause:** casters under the threshold's share of the screen are left out of the shadow maps. Small props,
      wires, signs and far enemies lost their shadows at a distance and got them back up close. With the Stationary
      sun, small static pieces inside the dynamic shadow distance had no shadow at all until they passed the
      threshold, then the baked one took over beyond it.
    - It's likely the Deck shows it and a strong PC doesn't because the Deck is forced to High and a PC's benchmark
      usually picks Epic.
    - Also applies to PCs on High. Not yet traced on the Deck: more shadow-depth drawing. 0.03 is the middle way if
      it costs too much.
  - **High:** `r.ShadowQuality` 3, 2 cascades (2048 is the engine's),
    `r.Shadow.DistanceScale` 1.0, no volumetric fog; one
    AO level (the bake carries the large-scale shading); texture pool
    2000 MB.
  - **Low:** keeps sun shadows (`r.ShadowQuality` 2, 1 cascade at 1024 —
    the engine's Low turns them off); the tonemapper at 3 keeps grain and
    vignette; textures one mip down (`r.Streaming.MipBias` 1, so 2K shows
    as 1K), pool 1000 MB, anisotropy 2.
  - Hard texture caps (smaller builds) come in step 4.
  - **2K cap applied (2026-11-16; user: "Add a 2k cap please, I dont ever plan on using 4k textures in
    game"):** `Config/DefaultDeviceProfiles.ini`, `[Windows]` and `[Linux]` profiles, `MaxLODSize` 2048 on
    the World, Character, Weapon, Vehicle (each with its normal and specular groups), Cinematic and Effects
    groups. Low's mip bias makes that 1K. The Deck runs the Windows build, and PIE uses `WindowsEditor`, which
    inherits from Windows. Each entry replaces the engine's whole group entry, so every field is copied from
    the engine's `[GlobalDefaults]`. Left uncapped: UI, Lightmap and Shadowmap (baked lighting), Skybox,
    render targets and the data groups. The cause was the PIE pool warning (about 700 MB over at the editor's
    Epic level, 1000 MB pool), mostly the vehicle packs' 4096² sets. Textures without mips (non-power-of-two
    imports) can't be capped; virtual textures (the AsiaSlum land and decal sets) use their own pool.
- **Suns:** Dynamic Shadow Distance (movable) **4000** on both levels'
  directional lights (user). That gives High 40 m and Low about 24 m (the
  engine's 0.6 scale).
- **`UBopisGameInstance`** (`GameInstanceClass` in `DefaultEngine.ini`).
  On first launch, outside the editor (`GIsEditor`), it runs the hardware
  benchmark and applies its pick; the first run is detected by
  `GetLastCPUBenchmarkResult() < 0`. On the Steam Deck (`SteamDeck=1`, set
  by Steam and passed through by Proton) it then sets level 2, 1280×800
  fullscreen, a 60 fps cap and VSync. After that the player's settings
  stand.
- **Editor preview:** the editor defaults to Epic, which isn't tuned; set
  Engine Scalability Settings to **High** to see the Deck and 1650 picture.

**Characters on screen (user, 2026-10-27).**
- **Fights:** at most **6 enemies** (`AEncounterDirector::MaxAlive` 6) plus
  the player.
- **Walk-around sections, with civilians you can interact with:** at most
  **12 NPCs**, never during fights. That case has no combat AI, ragdolls
  or effects, but 12 CC bodies' draw calls, shadows and animation. It needs
  its own Deck test scene once it exists.

**No level art yet.** The levels are greybox, so today's quiet GPU time
(~12 ms on the Deck) is mostly fixed costs with almost no environment.
Real level art has to fit in what's left, so the fixed costs come down
first: the volumetric clouds, sun shadows (stationary + baked), SSR and AO.
Re-measure when art arrives. The bake (step 3) is a pipeline test until
then.

**Native resolution, always (user, 2026-10-27: "a clean image 100% render
than any post processing stuff that would try to fake good graphics").**
The first Deck build rendered at **71%**. On first run the hardware
benchmark sets `sg.ResolutionQuality` from the GPU index
(`PerfIndexValues_ResolutionQuality` 50/71/87/100), separately from the
quality levels, and our level-2 setting didn't touch it. Now
`DefaultEngine.ini` `[SystemSettings]` has **`r.ScreenPercentage=100`**,
which outranks the scalability value and any saved settings, on every
machine including the Deck's saved 71%. No upscaling and no dynamic
resolution: performance has to come from real cuts. Post effects:
- **Off:** motion blur, lens flare, auto exposure (project defaults).
- **On:** bloom, one-level SSAO, the tonemapper.
- **Decided (user, 2026-10-27): FXAA, keep bloom and AO, no SSR.** Max
  Payne 3 predates TAA: FXAA or MSAA on PC. MSAA needs UE5's forward
  renderer (no SSR, fewer overlapping shadowed lights, often cheaper on
  weak GPUs). It's a possible later experiment, not a toggle.
  `r.AntiAliasingMethod` 1, `r.ReflectionMethod` 0, and the High SSR
  override was removed from `DefaultScalability.ini`.
- **Reverted to deferred + FXAA (2026-11-01, user: "switch it back to
  deferred. I saw a bunch of graphical issues I didnt like").** Forward was
  traced first (see *Forward + MSAA Deck trace*). The record below is kept
  for reference. `r.ForwardShading` False and `r.AntiAliasingMethod` 1 are
  back as committed.
- *(Rejected)* **Forward renderer + MSAA (2026-11-01, user: "lets switch to
  forward renderring now"):** `r.ForwardShading` True,
  `r.AntiAliasingMethod` 3 (MSAA), `r.MSAACount` 4. Needs an editor restart and
  a full shader recompile.
  - **Expected losses:** subsurface skin shades without the screen-space blur;
    screen-space AO is reduced; capsule and contact shadows are limited.
  - **Unchanged:** translucency, which Unreal draws forward in both renderers.
  - **To check after the restart:** the log for Substrate and forward warnings;
    CC skin, eyes, hair cards (MSAA alpha-to-coverage) and DBuffer decals;
    then a Deck trace against trace 8.
  - **Revert:** set those two lines back (`False`, `1`).
  - Reasoning and expected costs:
    [CC_Character_Performance.md](CC_Character_Performance.md).

**CPU:** game thread ≤ ~14 ms on the Deck (its 4-core CPU is likely the real
limit at 60); ≤ 8 ms on the 1660 Super's class for 120. Enemy count,
animation update rates (Animation Budget Allocator) and the ragdoll cap are
tuned against it.

### Plan (ProjectPlan item 34)
1. Renderer switch (above), then fix the fallout: Nanite meshes, blood
   chunks' collision, unlit levels until step 3.
2. Scalability: High and Low values, the Deck device profile.
3. Lighting: lightmap UVs, static lights (dynamic per case), GPU Lightmass
   bake of `Lvl_Sandbox` and `Lvl_Linear`, reflection captures, **capsule
   shadows** for characters.
4. Content budgets: CC characters (2–3 LODs, fewer materials, 1K/2K
   textures, cheaper skin), enemy animation budget, ragdoll cap, effect
   overdraw, Nanite/VT audit; guns keep their budget.
5. Deck build: a Windows build run through Proton, PSO precaching + a
   bundled PSO cache (no shader compiles mid-fight), a worst-case benchmark
   map, `stat unit` / `stat gpu` / Unreal Insights. First build after step 2,
   again after 3 and 4.

### Deck test builds (step 5, from 2026-10-27)
- **Showcase builds (2026-11-10, user: "I want to show the game to someone, I want a build with no
  debug messages. Starting from the main menu"):** `Tools/BuildDeck.ps1 -Configuration Shipping`
  builds to `ProjectBopis_Builds/Showcase` (log `Saved/Logs/BuildShowcase.log`); plain runs are still
  Development to `DeckTest` (log now `BuildDeckTest.log`).
  - **`-Maps` (2026-11-13; user: "Include the main menu but backalley only, no need to add the linears yet"):** maps
    named on the command line are passed to BuildCookRun as `-map=A+B+C`. The cooker then skips the packaging
    settings' `MapsToCook`, which it reads only when no maps are given, so `DefaultGame.ini` stays as it is. Bare
    names are under `/Game/ThirdPerson`.
  - The PC Showcase: `-Configuration Shipping -ArchiveName Showcase_PC -Maps Lvl_MainMenu,Lvl_MenuScene_BackAlley,
    Lvl_BackAlleys_Arena`. The menu only opens `Lvl_BackAlleys_Arena` (`WBP_MainMenu`), so nothing points at an
    uncooked map.

  Shipping compiles out every on-screen debug
  message (`UEngine::DrawOnscreenDebugMessages`' body), the map warnings ("LIGHTING NEEDS TO BE
  REBUILT", `DrawMapWarnings` under `!UE_BUILD_SHIPPING`), Print String (`UKismetSystemLibrary`),
  `DrawDebug*` (`ENABLE_DRAW_DEBUG` 0), logging and the console. Ours: the Deck settings message is
  already `#if !UE_BUILD_SHIPPING`; the left-hand grip readout is behind a cvar, off.
- **Gotcha: no Character Customizer content from a C++ constructor (2026-11-10).** The first Showcase
  cook failed (exit 25, "1 error"): `LogProperty: Error: … CCMH_Body_AnimBP … AnimGraphNode_RetargetPoseFromMesh.
  Unknown structure`, with `/Script/IKRig` "not found" for `MH_IK_Rig`, `CC_IK_Rig`, `MH_Retargeter`.
  Cause: `AInspectPoint`'s constructor had a `ConstructorHelpers::FClassFinder` for `BP_Player_Cutscene`
  (2026-11-08), which loads it while the game module builds its default objects, before the IK Rig
  plugin's module is up; the CC character's AnimBP then can't load. The editor logged the same error
  at every start since. Fix: `DoubleClass` is a `TSoftClassPtr` with only the path in the constructor,
  loaded at `BeginPlay`. Any asset that pulls in CC content stays out of constructors (soft
  references, loaded later). **For cooking `Lvl_01_Slum` later:** a soft default that's left unchanged
  isn't saved on the placed actor, so the cooker won't follow it: add `BP_Player_Cutscene` to the cook
  (e.g. `DirectoriesToAlwaysCook` for its folder) or set it on each Inspect Point.
- **Packaging** (`DefaultGame.ini`, `ProjectPackagingSettings`):
  - Development (console and `stat` readouts; Shipping strips them);
  - pak + IoStore, compressed;
  - **Default map:** the game starts on `Lvl_MainMenu` since 2026-11-07 (`GameDefaultMap`); the
    editor still opens `Lvl_BackAlleys_Arena` (`EditorStartupMap`). Before: `Lvl_BackAlleys_Arena`
    for both from 2026-11-06, `Lvl_Sandbox` before that.
  - **`MapsToCook`: `Lvl_Sandbox`, `Lvl_Linear`, `Lvl_BackAlleys_Arena` (added
    2026-11-06), `Lvl_MainMenu` and `Lvl_MenuScene_BackAlley` (added 2026-11-07) only**. The menu
    scene is loaded by soft reference as a level instance, and the menu's levels by name, so
    every map the menu can reach is listed. Before, there were
    no settings, so all 16 maps, vendor demos included, were cooked.
  - The code loads nothing by path at runtime (only editor sprites), so
    cooking from the maps is safe. Add any map that's opened by name.
- **Build:** `RunUAT BuildCookRun -platform=Win64 -clientconfig=Development
  -build -cook -stage -pak -iostore -compressed -archive`, archived to
  `ProjectBopis_Builds/DeckTest/` beside the project (outside git).
  Both shader sets cook (DX12 SM6, DX11 SM5). **Close the editor first.**
  With it open, two things fail: the `-build` step refuses to rebuild the
  editor binaries while Live Coding holds them ("Unable to build while Live
  Coding is active"; `-nocompileeditor` skips that when they are current);
  and the cook process loads the MCP bridge plugin, which can't bind port
  8000 while the editor has it. The cooker fails the whole cook on that one
  logged error, even with every package cooked (2026-10-27: 3,888 packages,
  1 error).
- **Shaders:** UE5's PSO precaching is on by default. Judge hitching on a
  second run, since Proton keeps its own cache. A recorded, bundled PSO
  cache comes before release.
- **Getting it on the Deck:** Developer Mode on the Deck; Valve's SteamOS
  Devkit Client on the PC, paired over the network. Upload the build's
  `Windows` folder, Steam Play (Proton) on. **Start command
  `ProjectBopis/Binaries/Win64/ProjectBopis.exe Lvl_Linear
  -ExecCmds="stat fps,stat unit"`**, the real game binary. Leave the map out (or pass
  `Lvl_MainMenu`) to start on the main menu, the default since 2026-11-07. The
  top-level `ProjectBopis.exe` is only a launcher that checks for the
  Visual C++ 2015–2022 runtime the Windows way and stops ("redistributable
  required") under Proton, which supplies those DLLs itself (2026-10-27).
  The build doesn't include UE's prerequisite installer; add it
  (packaging: include prerequisites) only if the real binary turns out to
  lack the DLLs.
- **Reading it:**
  - First check that the game is fullscreen 1280×800 and capped at 60, so
    the Deck detection fired.
  - Then note Frame / Game / GPU ms at three moments: walking, the biggest
    fight, and slow-motion with a grenade and blood.
  - Budgets: GPU ≤ ~13 ms, Game ≤ ~14 ms, Frame steady at 16.6.
  - Note any stutters, first run against second.
### First Deck measurement (2026-10-27)
After step 2: High, 800p, the movable sun not yet baked, volumetric clouds
still on. The build runs (via the real binary; see above).

| | Measured | Budget |
|---|---|---|
| FPS | mostly 60; ~45 at level start/load; ~50 mid-fight, mostly right after a kill | 60 locked |
| GPU | 12–20 ms | ≈ 13 |
| Game | 8–18 ms | ≈ 14 |
| Draw | 5–18 ms | — |

- **GPU** is about on budget when quiet and over in fights; it needs the pass
  breakdown.
- **Game and Draw spike together after kills** (the user: "I have a feeling
  the npc loading is hitching the fps"). Two suspects in the code:
  1. **Respawns:** `AEncounterDirector::TrySpawnOne` brings in a
     replacement 1–3 s after each death (`RespawnDelayMin`/`Max`), building
     a CC character (body, apparel, weapon) in one frame, plus first-time
     shader preparation for new outfit materials.
  2. **The ragdoll start:** `ABopisCharacterBase::StartRagdoll` calls
     `SetPhysicsAsset(RagdollPhysicsAsset, true)` at death, which rebuilds
     every body and constraint of the CC body.
- **Level start** is streaming plus first-use shaders; a bundled PSO cache
  fixes that later.
- **Next: an Unreal Insights trace** over Wi-Fi to confirm before fixing.
  1. On the PC (192.168.1.43), run Unreal Insights or `UnrealTraceServer.exe
     fork` (port 1981; allow it through the Windows firewall).
  2. Add `-trace=default,gpu,loadtime -tracehost=192.168.1.43` to the Deck
     start command.
  3. Play: level start, a fight with several kills, slow motion with a
     grenade. Then quit.
  4. Claude exports the timings from the trace store
     (`%LOCALAPPDATA%\UnrealEngine\Common\UnrealTrace\Store`) with Insights'
     command line, and reads the spikes and GPU passes.
  5. **Close Unreal Insights afterwards.** While it's open, every editor
     session and packaging run auto-connects and records into the store
     (log: "Unreal Insights instance detected, auto-connecting to local
     trace server"). On 2026-10-27, leaving it open filled about 22 GB in
     one evening, with editor sessions at 1 to 6.5 GB each.
  6. **Clearing the store:** `Tools/ClearTraces.ps1` deletes every
     `.utrace` / `.ucache` file, after checking Insights and the editor
     are closed. The user runs it. The first two Deck traces are gone
     (2026-10-28); their findings are in the sections below.
- **Likely fixes,** depending on what the trace shows: spawn wave enemies
  ahead (pooled or pre-spawned hidden at encounter start) or stagger and
  preload them; keep one physics asset from the start instead of swapping
  at death; for the GPU, step 3 (stationary sun, static sky) and shadow,
  SSR and effects tuning.

### First Deck trace (2026-10-27)
**The trace.** Unreal Insights over Wi-Fi: 6 min 5 s on the Deck, 766 MB,
`Store/001/20261027_204240.utrace`. The build had FXAA, 100% resolution and
no SSR; the levels were greybox with the movable sun.

**How to read one.** Export from the command line:
- open with `UnrealInsights.exe -OpenTraceFile=<utrace>
  -ExecOnAnalysisCompleteCmd=@=<rsp> -AutoQuit`;
- `-NoUI` silently skips the commands, so leave it off;
- unquoted paths in the `.rsp` file;
- export commands: `TimingInsights.ExportThreads` / `ExportTimers` /
  `ExportTimerStatistics <csv> -threads=…` / `ExportTimingEvents <csv>
  -threads=… -timers=… -columns=…`;
- thread names are `GameThread`, `RenderThread 0` and `GPU0-Graphics0`.

**Starting the trace server.** The trace server only runs while a sponsor
process lives: the editor or Unreal Insights. `UnrealTraceServer fork` and
`daemon` fail from Claude's shell, so open Insights instead.

**GPU (average per frame).**
- The whole frame averages ~18 ms (about 55 fps); the scene render ~14 ms.
- **`VolumetricCloud` 6.1 ms**: the biggest single cost. On some frames
  `RenderCloud` adds ~2.4 ms more.
- **The sky light's real-time capture** (`CaptureConvolveSkyEnvMap`):
  0.85 ms every frame.
- Cloud composite 0.38 ms; sky atmosphere LUTs 0.34 ms.
- The rest of the frame:

  | Pass | Average |
  |---|---|
  | Lighting | ~1.1 ms |
  | Base pass | ~1.0 ms |
  | Post | ~1.0 ms |
  | Screen-space AO | ~0.9 ms |
  | Translucency | 0.7 ms (peaks 10) |
  | Subsurface | 0.3 ms |
  | Shadow projection | 0.3 ms |

- **Effects** (`FXSystemPreRender`): usually 0, peaks at 31 ms.
- Decals: one 86 ms spike.

**Game thread.**
- **Level reloads.** Dying calls `RestartLevel` → `OpenLevel(current)`, a
  full map reload. That's 9 freezes in 6 min, each ~400–490 ms of sync
  loading, 50–70 ms of GC, then 7 construction scripts. That's loading, not
  a gameplay hitch; a fade or checkpoint hides it later.
- **Enemy spawns (the "after a kill" drop).** A replacement 1–3 s after a
  death costs **~8–12 ms in one frame**: the construction script plus ~4
  CC2 `Set Apparel` calls. There's no loading, since the assets are already
  in memory. Up to ~34 ms when three spawn in the same second.
- **The ragdoll physics-asset swap is ruled out:** at most 1.6 ms
  (`USkeletalMeshComponent::OnCreatePhysicsState`).
- **Periodic GC:** 15–20 ms (`IncrementalPurgeGarbage`).
- **Constant:** CC2's `CC_SkelMesh_C` takes ~0.55 ms a frame (~77 calls a
  frame), plus the player CC Blueprint's tick at ~0.3 ms.

**Fixes, in order:**
1. **Sky.** Remove the volumetric clouds and take the sky light off
   real-time capture (capture once). That saves ~7 ms of GPU, which takes
   the greybox to 60 and leaves room for level art. Later, an art sky: a
   sky sphere or HDRI. **Done 2026-10-27 (bridge):** `VolumetricCloud_0`
   removed from both levels; `SkyLight_0` `bRealTimeCapture` off in both.
   The sky atmosphere stays.
   - **Bridge gotcha:** in a one-file-per-actor level (`Lvl_Sandbox`),
     `SceneTools.save_actor` / `save_assets` fail with "Asset does not
     exist" for the actor packages. The user saves with Ctrl+S, which also
     deletes removed actors' files. `Lvl_Linear` (actors in the map) saves
     over the bridge.
2. **Spawn cost.** Pre-spawn replacement enemies hidden, spread over frames
   ahead of need, and wake them on respawn; or cheaper CC2 setup.
3. **Effects GPU spikes:** measure again after 1.
4. **GC tuning,** CC2 component ticks, and a fade on level restart.
### Second Deck trace (2026-10-27, 23:18)
**The trace.** `Store/001/20261027_231806.utrace` (900 MB), 7 min on
`Lvl_Linear`, with 3 level loads (the start and 2 death restarts). The build
had encounter reserves, controller aiming, the black screen and body LODs
cut to 3. Exports are in the scratchpad (`trace2/`).

- **Frames are steady:** outside the 5 s after loads, the game thread runs
  at p50 16.7, p90 17.6 and p99 20.0 ms.
- **GPU has headroom:** `SceneRender` averages 9.6 ms. The GPU "Frame" (16.7)
  includes the VSync present wait.
- **Level start:** settled within about 1 s of each load (the first frame
  100–115 ms, then ≤ 31 ms, then 17). The black screen covers it.
  - The death-restart load frame is 660–690 ms and sits on the old level's
    last frame. A fade-out before the reload is still to do.
  - The sky light's one-off capture (~9 ms of GPU) and the load-time GC
    (65–86 ms) fall inside the load.
- **Periodic GC:** now about 2 ms slices, which is fine.
- **Remaining hitches: room spawns.** `Lvl_Linear` has no
  `AEncounterDirector`; its rooms are 6 `AEncounterTrigger`s, which build
  their wave enemies when triggered (`SpawnOne`). That costs 8–10 ms of
  construction script plus about 4 CC2 `Set Apparel` calls per enemy.
  - The result is frames of 34–66 ms: 7 builds per run, repeated each
    attempt, worst with 2–3 in the same moment.
  - The reserves fix covered only the director, which `Lvl_Sandbox` uses.
  - **Fix:** the same approach for triggers. Build every wave enemy asleep
    at level load and wake it on its spawn time.
  - **Built 2026-10-27 ("apply and run"):**
    - `AEncounterTrigger::BeginPlay` builds every `Spawns` and `Waves` entry
      asleep at the trigger's location (`BuildReserves` / `BuildEnemy`).
      They're keyed in `Reserves` (`TMap<FIntPoint(WaveIndex, Index),
      TWeakObjectPtr>`, with `INDEX_NONE` for `Spawns`).
    - `SpawnOne` wakes the reserve on its point, or builds one as before if
      there's none, then applies tag, voice, ambush, hold, patrol and
      `WaitForTrigger` as before.
    - A blocked spawn point no longer refuses a woken reserve, the same as
      the director.
    - `BuildEnemy` mirrors `AEncounterDirector::BuildEnemy`. They could
      merge into one on `AEnemyBase`.
    - Every loop over all enemies was checked: sleepers aren't alerted,
      have no collision, and get their tag only when they wake.
  - **Sleepers showed at the triggers (user test, 2026-10-28).** CC2's
    `CharacterCustomizer` component hides its character, loads the outfit
    over a few frames (async loads, Delay, timers), then calls `Set Actor
    Hidden In Game (false)`, which un-hid each sleeper one by one.
    - **Fix:** `AEnemyBase` overrides `SetActorHiddenInGame` (virtual on
      `AActor`, no `UFUNCTION` on the override) to
      `Super(bNewHidden || bAsleep)`. Blueprint calls route to it, so
      nothing can show a sleeper.
    - CC2 still finishes the outfit while it sleeps. The director's
      sleepers had the same problem out of view.
- **`Lvl_Sandbox` first group not chasing (2026-10-28).** The director's first
  group stood until it saw the player; replacements chased.
  - **Cause:** the navmesh actor had `bForceRebuildOnLoad`, the 2026-10-16
    workaround for nav not saving. The whole navmesh rebuilt at every load
    (about 7 s in the editor), so the first group's moves failed with no
    navmesh.
  - **Fix (user, editor):** untick it, Build Paths, Save All. Unticking dirties
    the actor, so the save writes the fresh tiles. Saved 00:33; the flag is
    gone from the package. If the navmesh ever reverts again, change any
    navmesh-actor setting before Save All. `Lvl_Linear` saves its nav in the
    map and was never affected.

### Third Deck trace (2026-10-28, 11:15)
**The trace.** `20261028_111551.utrace` (422 MB), 3 min on `Lvl_Linear` with
4 loads (the start and 3 death restarts). The build (10:59) had trigger
reserves, sleepers kept hidden, the black screen, the one-button roll/kneel
and the fire delay. Exports are in the scratchpad (`trace3/`).

- **Room spawns fixed:** 0 construction scripts and 0 `Set Apparel` calls
  outside the loads. Each load builds its 14 trigger enemies at about
  7–8 ms each, behind the black screen.
- **Gameplay frames:** p50 16.7, p90 17.9, p99 20.7 ms. Only 2 frames over
  33 ms (worst 34 ms), down from 17 in the second trace.
- **After each load:** the first frame is 90–110 ms, then a few 25–36 ms
  frames for about 1–2.5 s. CC2 applies its outfits about a second after the
  load (Delay). Mostly under the black screen; a stray 25 ms frame can land
  in the fade.
- **Death restart freeze:** the load frame is now 800–830 ms (660–690
  before), because more enemies are built at load. It sits on the old
  level's last frame. A fade-out before the reload (on the later list) hides
  it.
- **GPU:** `SceneRender` 11.0 ms average (9.6 last time; different play).
- **GC:** small periodic slices, with 62–85 ms inside the loads.

### Fourth Deck trace (2026-11-01, `Lvl_Sandbox`)
User: "the sandbox drops to 42 fps", then "make another steamdeck build,
sandbox trace it this time and tell me whats the overhead".

**The trace.**
- **File:** `20261101_012237.utrace` (524 MB), 200 s on **`Lvl_Sandbox`**,
  with 5 death restarts.
- **Build:** includes the hit pulse off when idle.
- **Settings:** forced to Deck config with `-ResX=1280 -ResY=800
  -fullscreen` and `-ExecCmds="scalability 2,t.MaxFPS 60,…"`, since the
  first-run detection only applies once.
- **Exports:** in the scratchpad (`trace4/`).
- **Shell gotcha:** `-threads=RenderThread 0` splits on the space; use
  `RenderThread*`.

**Findings.**
- **GPU-bound.** Frames p50 17.7 / p90 21.1 / p99 24.9 ms. In the 43–50 fps
  stretches the GPU frame is 20–23 ms alongside the game frame, against
  16.7 at 60. The game thread isn't the limit.
- **The drops follow translucency.** `RenderTranslucency` (particles, blood,
  smoke) is 2.4–2.8 ms per frame at 60 fps and 7.4–8.2 ms in the
  44–47 fps seconds: +5 ms, the whole gap.
- **A constant ~3.3 ms that `Lvl_Linear` (third trace) didn't have**, on
  98.6% of frames from level start:
  - **`Distortion` 2.2 ms:** refraction, including the `Rough` refraction
    blur chain (`SceneColorMip*`) and a `TAA` pass with the same event count.
  - **`TranslucencyLightingVolume` ~0.95 ms** (0.09 on Linear).
  - **Source:** a refractive translucent material that's almost always on
    screen. Since the pass runs wherever the camera points, it's probably
    on or attached to the player (the gun in hand or the character), not a
    placed prop. Not yet identified.
- **Not a settings difference.** Both levels have one sun, height fog, sky
  light and sky atmosphere, and no post-process volume. Their changed
  settings match: the sun's light-shaft occlusion, distance-field shadows,
  shadow distance and intensity, and the fog density. Only Linear's sky
  light adds lower-hemisphere-black. Sandbox's placed content is greybox
  (`LevelPrototyping` meshes, `MI_Colorway` / `MI_PrototypeGrid_Gray`)
  plus `ThirdPerson` Blueprints.
- **Other per-frame GPU (ms):** `FXSystemPreRender` 3.9 (2.3 on Linear),
  base pass 1.9, post 1.8 (FXAA 0.4), decals 1.6, lights 1.6, AO and
  reflections ~1.0, shadows ~0.6, light shafts 0.2 (Sandbox's sun comes into
  view).
- **The HUD is cheap.** The whole UI pass (`SlateUI`), including the new HUD
  and the icon outline, is **0.12 ms** per frame (0.06 on 10-28). UI
  materials can't refract, so the HUD isn't the `Distortion` source (user
  asked: "the weapon hud icon maybe?").
- **Freezes:** the 5 death restarts, ~960 ms each (~480 ms
  `FlushAsyncLoading`, ~100 ms GC, construction scripts); the same reload
  cost as before.

**Next.**
1. **Find the refraction source — found and fixed (2026-11-01).**
   - **How:** PIE on the PC, then in the console `r.EmitMeshDrawEvents 1`,
     `r.ShowMaterialDrawEvents 1` and `ProfileGPU` (typed by the user; the
     bridge can't run console commands). The log's `Distortion` →
     `Distortion::Accumulate` held one draw: **`MID_MI_Glass_Dark_0
     Glasses`**, the protagonist's **aviator lenses** (user: "aviator
     glasses").
   - **Why it costs so much:** the lens material,
     `CharacterCustomizer/Base_Materials/M_Base_Material_Glass_Reflective`
     via `MI_Glass_Dark`, has `BlendMode` Translucent, `RefractionMethod`
     PixelNormalOffset, `TranslucencyLightingMode` Surface (the
     translucency lighting volume) and translucent SSR on. The refraction
     alone switches on the full-screen rough-refraction chain (scene-color
     copy, an 18-level mip chain, H and V blurs, TAA), on every frame the
     glasses are in view.
   - **`MI_Opaque_Glass` doesn't fix it:** it doesn't override the blend
     mode, so it's still translucent and refractive.
   - **New material (bridge, saved):**
     `Base_Materials/Material_Instances/MI_Glass_Dark_Opaque` (parent
     `MI_Glass_Dark`, `BasePropertyOverrides` blend mode → **Opaque**). It
     cooks its own opaque shaders.
   - **First attempt, wrong item:** the male `Glasses_Aviator` mesh's
     `M_Glass` slot was pointed at it. The fifth trace (below) still showed
     the `Distortion` chain at 2.20 ms, unchanged, for two reasons:
     - **The creator ignores the mesh's slots.** Its apparel tables
       (`DT_Apparel_M_Headwear` and ApparelPack_01's
       `DT_Apparel_M_Headwear+`) give each row's colours a `Material
       Override` per slot.
     - **The player doesn't wear the aviators.** `BP_Player_CC` uses the
       **`Sunglasses_01`** row: the `Glasses_01/Glasses` mesh, which is the
       "Glasses" in the dump (draw events read material + mesh), with
       `MI_Glass_Dark` lenses. The user had called them "aviator glasses".
     - The aviator slot change is harmless and kept. The `Aviator_Glasses`
       row overrides its lens with `MI_Opaque_Glass`, which despite the name
       is still translucent and refractive, and a child of `MI_Glass_Dark`.
   - **The fix (bridge, saved):** in both male headwear tables, the
     `Sunglasses_01` row's two colours (Black, Tortoise) now override the
     lens with `MI_Glass_Dark_Opaque` (was `MI_Glass_Dark`). Every wearer
     gets it, enemies included.
   - **Revert:** set those two overrides back to `MI_Glass_Dark`.
   - **Not changed:** `Aviator_Glasses` (`MI_Opaque_Glass`), the female
     tables, clear-lens glasses (`MI_Glass_Light`).
   - **Expected on the Deck:** about −2.2 ms (refraction) plus some
     translucent-SSR and lighting-volume time.
   - **Lesson:** for character-creator apparel, change the apparel table
     row, not the mesh.
2. **Cut fight translucency:** overdraw and lit translucency on the impact,
   blood and smoke effects (cheaper lighting mode, fewer and smaller
   particles, particle cutouts). `ProfileGPU` showed `M_Smoke1`
   (`NS_ImpactConcrete`) in the translucency passes.

### Stationary lighting setup (2026-11-01)
User: "I have movable sun, which I dont want"; Claude recommended Stationary
over Static, so characters keep sun shadows; "do steps 1-3 on both levels";
then "im gonna use GPU lightmass". The Max Payne 3 recipe: a baked world with
dynamic characters.
- **Both levels** (`Lvl_Sandbox`, `Lvl_Linear`):
  - **Sun** (`DirectionalLight_0.LightComponent0`): **Stationary**,
    `DynamicShadowDistanceStationaryLight` **3000** (0 by default, which
    leaves moving objects with per-object shadows only). The movable sun had
    `DynamicShadowDistanceMovableLight` 20000 with 4 cascades.
  - **Sky light:** **Stationary**. *`Lvl_01_Slum` (2026-11-09): a Static
    sky didn't stop the bake running out of the GPU's shared memory, so it
    went back to Stationary. Instead every lit piece's lightmap there is
    33% of its own size (component override = own x 0.33, to a multiple
    of 4: 512 -> 168, 256 -> 84, 128 -> 44, 64 -> 20): 618 M -> 67 M
    texels (half, 154 M, crashed; a quarter, 39 M, baked). One factor for all,
    so neighbouring pieces keep their proportions; sizing by area gave
    walls bands and was reverted.*
  - *Volumetric lightmap only was tried (2026-11-09) and dropped: with a
    2 m cell no shadows show. `Lvl_01_Slum` is back to surface lightmaps
    at the meshes' own sizes (515.6 M texels after the cull), baked with
    CPU Lightmass, which uses system RAM, not the GPU's shared memory.*
  - *Unseen geometry is removed (user rule, 2026-11-09): a line-of-sight
    test from every camera position over the walkable area
    (`Tools/LevelGen/analysis/cull_unseen_ue.py`) lists what nobody can
    see; in `Lvl_01_Slum` 1,725 pieces (roofs, back walls, cores, lids,
    house floors) went, about 12.5 M lightmap texels.*
  - **`LightmassImportanceVolume_Play`** over the play area plus margin:
    - Sandbox: the nav-mesh bounds ±5 m;
    - Linear: the greybox bounds, without the sky sphere, ±3 m.
  - **Sphere reflection captures:** Sandbox has one in the middle (2900).
    Linear has three along the corridor at x −100 / 3600 / 7300 (3000 each).
  - **`SM_SkySphere`** (`StaticMeshActor_0`, scaled ×400, a 32 km sphere):
    **Movable, Cast Shadow off**. As a Static shadow caster it made Lightmass
    treat the scene as 32 km across, and a CPU bake went to **22 GB of
    RAM**.
  - **Sandbox's World Settings had `bForceNoPrecomputedLighting` on**; the
    log said "Skipping Lighting Build!". Now off; Linear's was already off.
- **Bakes use CPU Lightmass from 2026-11-09** (user: "ill use cpu lighmass
  from now on"): **Build → Build Lighting Only**, quality from the Build
  menu, run by Swarm on the CPU and system RAM. GPU Lightmass ran out of the
  GPU's shared system memory on `Lvl_01_Slum` (15.5 GB, half the RAM) at
  143 M texels and up. CPU Lightmass's settings are World Settings →
  Lightmass; the GPU Lightmass notes below (tile pool, start-cancel-start
  for the volumetric bricks) no longer apply to bakes.
- **GPU Lightmass** (no longer used for bakes, kept for reference):
  - **Plugin:** on in the `.uproject` (user).
  - **Ray tracing:** it needs Support Hardware Ray Tracing
    (`r.RayTracing=True`, user, then a restart and a big shader compile).
    Skin cache shaders and DX12 were already on.
  - **No runtime cost:** so the packaged game doesn't build ray-tracing
    structures (the Deck supports ray tracing), `DefaultEngine.ini` sets
    `r.RayTracing.Enable=0` in `[SystemSettings]` and `=1` in a new
    `[SystemSettingsEditor]` section, applied in the editor only. UE 5.8 has
    no `EnableInGame` CVar; `r.RayTracing.EnableOnDemand` is 1.
- **Bridge gotchas:**
  - In a one-file-per-actor level, `ObjectTools.set_properties` doesn't mark
    the actor's file as changed, so Ctrl+S skips it. Unsaved changes are also
    dropped silently by `SceneTools.load_level`. Re-setting the actor's
    transform (`set_actor_transform`, same value) marks it changed.
  - `World Settings` lives in the main map file, so `save_assets` saves it
    even for `Lvl_Sandbox`.
  - **Several sessions at once are fine** (2026-11-01). The plugin keeps a
    list of sessions, and only a DELETE removes one. Each Claude session runs
    its own `.claude/unreal-mcp-proxy.mjs` with its own editor session, and
    the proxy survives editor rebuilds.
  - **What does drop a session's bridge:** a shell `cd` out of the project
    root. It moves the session's working directory, and Claude Code unloads
    the root `.mcp.json` servers ("Closing MCP server stdin" in
    `%LOCALAPPDATA%/claude-cli-nodejs/Cache/<project>/mcp-logs-unreal-mcp/`).
    Only a new session gets it back, so use absolute paths.
  - **Proxy fix (2026-11-01):** the client's `server/discover` probe gets a
    400 MethodNotFound from the editor. The proxy took every 400/404 for a
    dead session, opened two fresh editor sessions per connect and then
    errored. Now only replies that mention a session count as expired;
    other errors pass straight through. Tested against a fake upstream.
  - **Proxy fix (2026-11-07), "connected, 0 tools":** the client gives `tools/list` 30 s, and the proxy waited
    on the editor before answering. A busy editor answered late, the client logged "Failed to fetch tools:
    Request timed out" and then "a response for an unknown message ID" with the list, and the session sat
    connected with no tools until a manual reconnect. Now `tools/list` answers from the snapshot at once
    (`.claude/unreal-mcp-tools.json`, the three meta-tools) and refreshes it in the background; only with no
    snapshot does it wait, up to 20 s. Tested against an upstream that never answers: 54 ms, 3 tools. The
    client's log for a session is `%LOCALAPPDATA%/claude-cli-nodejs/Cache/<project>/mcp-logs-unreal-mcp/`,
    one file per connect, with the session id on every line.
  - `find_actors` needs `name`, `tag` and `collision_channels`.
- **First GPU bake: blocky checkerboard lightmaps** (user: "some artifacts
  on the ground", screenshot of the quarter-cylinder pit).
  - **Not resolution:** the prototype meshes are 512, which gives 1–8 cm
    texels at their sizes.
  - **The cause:** `SM_Cube`, `SM_QuarterCylinder`, `SM_Ramp` and
    `SM_Cylinder` (`Content/LevelPrototyping/Meshes`) had
    **`LightMapCoordinateIndex` 0**, so they baked into the overlapping,
    tiled texture UVs.
  - **Fix (bridge, saved):** `LightMapCoordinateIndex` → **1** (the meshes
    have a second UV set). If channel 1 isn't a clean unwrap, turn on
    *Generate Lightmap UVs* (0 → 1) in each mesh's Build Settings. The
    bridge can't read or write `SourceModels`.
  - **The floor:** `SM_Template_Map_Floor` is an **engine** asset
    (`/Engine/MapTemplates`). Claude briefly set its `LightMapResolution`
    to 512 and **saved it into the engine install** (02:43), then put it back
    to 128 and saved again. Verify the install in the Epic launcher for a
    byte-identical file.
  - **The floor's real fix:** a per-actor override on Sandbox's `Floor_0`
    (`bOverrideLightMapRes`, `OverriddenLightMapRes` 512; was 128, ~31 cm
    texels over 40 m).
  - **Rule:** check a mesh's package path before editing it; anything under
    `/Engine/` gets a per-actor override, never an asset edit.
- **Sandbox baked (2026-11-01, user: "saved and rebaked. Let only do
  sandbox for now"):**
  - **GPU Lightmass needs both settings:** ray tracing **and path tracing**
    support (`r.PathTracing=True`); the plugin says "path tracing is
    required" otherwise.
  - **Results only reach disk after a commit:** "Bake What You See" holds
    them in memory until *Save and Stop Building*, then Save All.
  - **Output:** `Lvl_Sandbox_BuiltData` went from 1.6 to 13.6 MB (02:47:16).
  - **Checked with a viewport capture** from the same angle as the
    artifact: the quarter-cylinder pit and the curved sides are clean, and
    the sun shadows are crisp.
- **Still to do:**
  - `Lvl_Linear` (later, user's call); it uses the same fixed meshes and
    may need the floor override too;
  - check the lightmap UV warnings in the build log;
  - measure on the Deck;
  - capsule shadows;
  - re-bake whenever the greybox changes.

### Muzzle flash (2026-11-01, compiled; not playtested)
The Sixth Deck trace's per-shot costs, removed in `AWeaponBase`.
- **Pooled:** `PlayMuzzleFlash` spawns `MuzzleFlash` with
  `EPSCPoolMethod::AutoRelease`.
- **Smoke, rate-limited:** emitters whose name contains
  `MuzzleSmokeEmitterMatch` ("Smoke") are enabled only when
  `MuzzleSmokeInterval` (0.35 s) has passed since the last puff. They're set
  on every shot, since a pooled system keeps its last user's switches. The
  clock is per weapon, so a dual pair shares one. Emitter names:
  - pistol and rifle: "FlashCore Smoke", "Smoke Residual";
  - sniper: "FlashCoreSmoke", "Smoke Residual";
  - shotgun: "Smoke".
- **One light per gun:** a `MuzzleLight` point-light component, re-lit by
  each shot (never stacked) at the muzzle that fired, for
  `MuzzleLightDuration` 0.05 s:
  - no shadows, `bAffectTranslucentLighting` off;
  - 15 cd, 62.5 cm, colour 255/184/107 (user, 2026-11-04: a quarter of the
    original 60 cd, 250 cm). 3 cd at 250 cm was tried the same night and reverted
    ("revert the muzzleflash to the last push"). A shorter radius also dims the
    light near the gun, so 15 cd at 250 cm would be about 3x brighter at 50 cm than
    15 cd at 62.5 cm. Set in the `AWeaponBase` constructor; the 14 weapon Blueprints
    have read back whatever it sets, so none overrides them;
  - enemies light the scene only within `EnemyMuzzleLightDistance` (1500 cm)
    of the camera.
- **Asset lights off:** `spawnFraction` 0 on the `ParticleModuleLight`s of
  `P_Pistol_MuzzleFlash_01`, `P_AssaultRifle_MuzzleFlash` (_0 and _1),
  `P_Shotgun_MuzzleFlash_01` and `P_SniperRifle_MuzzleFlash_01`
  (`/Game/MilitaryWeapSilver/FX`). `P_Grenade_MuzzleFlash_01` has no light.
  Every gun's shot light now comes from `MuzzleLight`.
- **`Pop` is on (as the pack shipped it):** each of those five flash assets has a
  `Pop` emitter, a glowing sphere mesh (`St_Sphere_01`, `M_GlowSphere_01`) at the
  muzzle for 0.02–0.05 s. It reads as a floating orange disc, and no `MuzzleLight`
  setting affects it. Turned off and restored on 2026-11-04 at the user's request.
  - **To switch one off:** `DetailModeBitmask` 0 on the emitter, so the system
    never creates an instance of it (`reset_properties` restores it). The bridge
    can't write `bEnabled` on a `ParticleLODLevel`.
- **Risk:** `SetEmitterEnable` runs after the spawn has activated. If Cascade
  emits its first burst during activation, smoke still shows every shot. The
  fix would be to spawn with auto-activate off, set the emitters, then
  `Activate`.
- **Open (content):**
  - smoke is still world space at its original size and lifetime
    (shorter, or local space, is a taste call);
  - the shotgun's "sparks", "Embers" and "EmbersAltColor" aren't
    rate-limited;
  - impact effects (smoke plus a decal per hit, lights on `NS_ImpactMetal`
    and `NS_ImpactElectronics`) are the rest of the fight translucency.
- **2026-11-11:** the flame itself is now our own mesh flash on most guns (next
  section). On those guns the pack's flame emitters, `Pop` included, are switched
  off from code; its smoke, streaks, sparks and embers stay.

### Muzzle flash mesh (2026-11-11, tested)
**Why:** the user: "the muzzle flash looks flat, like a billboard ... They looks
worse especially in Focus slo mo", and "I need it so that It doesnt look awful in
slo mo". Each pack flash was one barrel-aligned card holding a single random frame
for 0.05–0.08 s; at Focus's 0.3 it hung as a still card for 12–16 frames.

**The flash:** `UMuzzleFlashComponent` (a `UStaticMeshComponent`,
`Weapons/MuzzleFlashComponent.h/.cpp`), two per gun: `FlashComponent` on the
weapon mesh and `OffhandFlashComponent` on the off-hand mesh.
- **Mesh:** 3 side cards crossed through the barrel axis (60° apart), plus one
  front card 0.06 of the length out. 8 triangles, 100 cm long and wide, scaled per
  shot. Each card fades as it turns edge-on (`FacingMin`/`FacingMax` on
  |camera · normal|), so every view shows the cards that suit it.
- **Per shot (`Fire`):**
  - its own length and width, picked in the gun's `FlashSettings` ranges;
  - a random roll about the barrel;
  - custom primitive data: 0 `Age`, 1 `Seed`, 2 `Petals` (3–6 star spikes),
    3 `Brightness` (×0.85–1.15).
- **Every frame while showing:**
  - it grows from 45% length / 60% width to full over the first 30% of its life,
    eased out;
  - it hands the material `Age` (0 → 1 over `Duration`), and the material does
    the rest: the noise flows out along the flame, a threshold rising with age burns
    it away from the thin edges inward, and the colour cools from Hot through Mid to
    Cool;
  - the frame it fires on is skipped (`GFrameCounter`), so the bang always gets a
    whole frame.
- **Slow motion:** `DeltaTime` is game time, so in Focus the flash plays slowed
  but keeps changing every frame. `SlowMotionMaxStretch` (0 = off) caps how much
  longer it can stay on screen.
- **Cheap when idle:** it ticks only while showing; no collision, shadow, decals
  or reflection captures. Absolute scale, so sizes are cm whatever the gun's own
  scale.
- **Attached at `BeginPlay`** to `MuzzleSocketName` (a per-Blueprint default,
  `SnapToTargetNotIncludingScale`), the off-hand one only for `bDualWield` guns.

**On `AWeaponBase`:**
- `FlashMesh`: set means the flash mesh is the flame; empty means the pack flash
  plays whole, as before.
- `FlashSettings` (`FMuzzleFlashSettings`): `Length` and `Width` (cm ranges),
  `Duration` (0.06 s), `Brightness`, `SlowMotionMaxStretch`.
- `FlashEmitterNames` (`Flash Core`, `FlashCore Smoke`, `FlashCore Diagonals`,
  `Pop`, `Core`): the pack's flame emitters, switched off while `FlashMesh` is
  set. `PlayMuzzleFlash` sets every emitter on every shot, since pooled systems are
  shared between guns: replaced ones off, smoke only when a puff is due, the rest on.
- The muzzle light now fades with the square of its time left, from the
  Blueprint's intensity (`MuzzleLightIntensity`, read at `BeginPlay`).

**Material** (`M_MuzzleFlash`, additive, unlit, two-sided, about 283
instructions): one Custom HLSL node fed by UV, vertex colour (R: front card; G:
which side card), the camera vector, the vertex normal, the CPD scalars and the
parameters below. The noise is `T_Explosion_Macro_01` sampled at a fixed mip (no
seam at the front card's angle wrap). It's multiplied by a `DepthFade` (6 cm), so
a shot point-blank into a wall shows no hard line.
- **Looks** (`Spikes`, 0–1):
  - **0, round base:** the front card is a ragged disc (radius 0.42 of the width),
    and the side cards get a ball on the muzzle under the flame tongue;
  - **1, star:** the front card has 3–6 spikes and the side cards plain pointed
    petals.
  - The user: "I would prefer a circular looking base than the spiky leaf", then
    "the rifles can retain the spiky star actually".
- **Instances:**
  - `MI_MuzzleFlash` (`Spikes` 0) on `SM_MuzzleFlash`;
  - `MI_MuzzleFlash_Star` (`Spikes` 1) on `SM_MuzzleFlash_Star`, the same cards.
  A gun picks its look with its `FlashMesh`, so pistols and rifles tune apart.
- **Parameters to tune:** `Intensity` 1, `Softness` 0.12 (the burning edge),
  `Flow` 0.6, `FacingMin` 0.12, `FacingMax` 0.55, `DepthFade` 6, `Spikes`, and the
  colours `HotColour` (40, 28, 14), `MidColour` (30, 8, 1.5), `CoolColour`
  (6, 0.8, 0.1), linear HDR (the pack's flash peaks at about 40 red).

**Per gun:**

| Gun | Look | Length (cm) | Width (cm) | Duration |
|---|---|---|---|---|
| .45, 9mm, machine pistol (singles, duals, enemy .45) | round | 18–26 | 11–15 | 0.06 |
| Revolver | round | 26–34 | 16–21 | 0.06 |
| M4 (`BP_AssaultRifle`) | star | 34–46 | 20–26 | 0.06 |
| AK (`BP_AssaultCarbine`) | star | 38–50 | 24–30 | 0.06 |
| Pump and auto shotgun | round | 45–60 | 32–40 | 0.07 |

- **Kept from the pack:** pistol `Streaks`; the shotguns' `Streaks`,
  `StreaksAltColor`, `sparks`, `Embers`, `EmbersAltColor`; every gun's smoke
  (rate-limited as before).
- **Not done:**
  - **Sniper: stays on its pack flash** (user, 2026-11-11: "leave the sniper"). For
    reference, should it change: the pack flash has side blasts for a muzzle brake
    (`Flash Left`, `Flash Right`), and its flame emitters are `Flash Core`,
    `FlashCoreSmoke` (no space), `Pop`, so it would need its own
    `FlashEmitterNames`.
  - **Grenade launcher:** `P_Grenade_MuzzleFlash_01`, unchanged.

**The tool** (`Tools/FX/MuzzleFlash/`; `design.py` holds the look, the rest is
built from it):
- `bl_mesh.py`: the cards, in Blender, to `SM_MuzzleFlash.fbx`.
- `make_ue.py`: headless (`RunUnreal.ps1 ... -Render`). Builds `M_MuzzleFlash`
  (its HLSL formatted from `design.py`), both instances and both meshes. **Close the
  editor first** if it has them loaded.
- `set_guns_ue.py`: headless, editor closed; puts the rifles on the star mesh.
- `verify_ue.py`: read-only. Shader statistics, meshes, instances, `Spikes`, and
  two guns' settings.
- `preview.py`: a numpy ray-trace of the same cards and HLSL (Blender's bundled
  Python). `preview.py compare` draws the star above the round base.

**Tested** (user, 2026-11-11, in Play): "tested, all good". No tuning needed
so far; the instances stay at the defaults above.

### Seventh Deck trace (2026-11-01, `Lvl_Sandbox`, after step-4 work)
- **The trace:** `20261101_150419.utrace`, 250 s of play. It's compared to
  the sixth with the same method: GPU `Frame` events ≥ 1 ms, the first
  15 s skipped, seconds ranked by GPU time.
- **Overall:** GPU p50 17.7 → **16.7**, p90 23.7 → **21.5**, p99 32.8 →
  30.1 ms. Seconds at ≥58 fps: 29% → **56%**; under 50: 30% → **6%**.
  The busiest 20% of seconds: 44 → **51 fps** (GPU 26.2 → 19.7 ms). Calm
  play is unchanged at 16.5 ms.
- **What moved (ms/frame, all / busy):**
  - sun lighting (`DirectLighting`) 2.84 / 3.45 → **1.20 / 1.22**, the
    inset shadows gone;
  - `ShadowDepths` 0.73 / 0.93 → 0.56 / 0.58;
  - decals ~1.7 → ~1.44 (roughly flat, so mostly a fixed DBuffer cost;
    the cap only trims it);
  - post 1.80 → 1.66 (bloom now 0.07).
- **Still left in fights (the user: "some slowdown with multiple enemies"):**
  - **Translucency 4.46 ms busy** (0.56 calm): impact and muzzle particles.
  - **A refraction chain:** `Distortion` runs on 16% of frames, **2.16 ms
    each time** (`Rough` 0.84 + `TAA` 0.48 busy).
    - **Not the impact particles.** A first guess blamed `M_Smoke1` and
      `M_Fleks1`–`4`, but a bridge check found all of them already at
      `RefractionMethod` None. A "Refraction" string in a `.uasset` is
      only the input's name; the real marker is **`bUsesDistortion`**.
    - Only six materials in the project have `bUsesDistortion`: the water
      materials (`NS_ImpactWater`), the knife ribbon trail, the explosion
      shockwave, and **`M_Base_Material_Glass_Reflective`**, the creator's
      glass. `MI_Glass_Dark` and `MI_Glass_Light` are children of it, used
      by most glasses, goggles and the female wristwatch.
    - **Likely cause: enemies' glasses.** `DT_Outfits_PH_M` / `_F` give
      enemies `Aviator_Glasses`, `Glasses_01`, `Glasses_Agent`,
      `Sunglasses_01` and `Glasses_Cat_Eyes`. Only the player's
      `Sunglasses_01` row was made opaque. That fits "slowdown with
      multiple enemies": the chain runs whenever a bespectacled enemy is on
      screen.
      (Checked 2026-11-01: the sunglasses fix only reached the male headwear
      tables. `DT_Apparel_F_Headwear`/`+` still used `MI_Glass_Dark`/`Light`,
      `DT_Apparel_M_Headwear+` had one `MI_Glass_Light` row, and some glasses
      meshes default to the glass MIs.)
    - **Fix (done 2026-11-01, bridge, saved 16:28):** `RefractionMethod`
      `RM_PixelNormalOffset` → `RM_None` on
      `M_Base_Material_Glass_Reflective`. It's still translucent and
      `bUsesDistortion` is gone from the saved file. Neither MI overrides it.
      Every lens and watch face stays see-through but no longer refracts.
      Not yet traced on the Deck.
  - The impact materials are almost all **lit translucent**
    (`MSM_DefaultLit`, `TLM_VolumetricNonDirectional`). They're why the
    translucency lighting volume (0.98 ms) runs every frame.
  - ~~None of the impact systems has a Niagara Effect Type~~ (wrong:
    they all used the pack's `NFX_Impact`: spawn-only, 50 m, 40 instances,
    no per-system cap, no off-screen cull).
  - **`EFT_Impacts` (done 2026-11-01, bridge, saved 17:14; not yet
    traced):**
    - `/Game/ThirdPerson/FX/EFT_Impacts`, duplicated from `NFX_Impact`
      (the bridge can't create a `UNiagaraEffectType` from scratch).
    - Spawn-only, deactivate immediate, all quality levels.
    - **40 m** distance cull, **32** instances in total, **16** per
      system, off-screen cull at spawn (`MaxTimeOutsideViewFrustum` 0).
    - Assigned to the 23 systems `DA_ImpactEffects` uses. `NFX_Impact`
      and the unused `NS_ImpactLeaves1`–`3` are left as they were.
  - CC characters: GPU skin cache 0.3 ms busy, base pass +0.2. Small next
    to the particles. Worth its own look after.
- **Impact size and smoke (done 2026-11-01, rebuilt clean; not yet traced
  or playtested):**
  - `EffectScale` 1.5 → **1.0** in `DA_ImpactEffects` (bridge, saved).
    Translucent cost grows with area, so 1.5× was about 2.25× the pixels.
  - **Smoke interval** (`UImpactEffectsData::SpawnImpact`). The user
    didn't want a plain count cap: "an smg burst will render smoke on the
    first 8 shots".
    - With no puff alive, a hit always puffs.
    - Otherwise the next puff waits a random `SmokeIntervalMin`–`Max`
      (0.25–0.5 s) after the last one, so a full magazine spreads its smoke
      across the burst.
    - `MaxSmokePuffs` 8 is a hard ceiling; `SmokePuffLifetime` 2 s is how
      long a puff counts as alive.
    - Uses world time, so Focus slow-mo stretches it too. One clock for
      every weapon (`mutable` on the shared data asset, like
      `LastNearMissTime`).
  - Mechanism: bursts spawn inactive. Every emitter handle whose name
    contains "Smoke" (`ConcreteSmoke`, `BrickSmoke001`, …) gets
    `SetEmitterEnable(false)` when no puff is allowed, then `Activate(true)`.
    The pool clears emitter overrides in `OnPooledReuse`. The pack's assets
    are untouched. `NS_ImpactWater`'s `WaterMist` isn't matched.
- **Impact-particle plan (proposed):** 1) ~~refraction off in `M_Smoke1`
  and `M_Fleks1`–`4`~~ (already off; the refraction was the glass above,
  now fixed); 2) an `EFT_Impacts` effect type on the impact systems
  (instance cap, distance cull); 3) then smaller or shorter impact smoke,
  or unlit, as a taste call.

### Eighth Deck trace (2026-11-01)
**The trace.** `Store/001/20261101_173022.utrace`: 876 MB, 310 s, same
start command as trace 7. Changes since trace 7: glass refraction off,
`EffectScale` 1.0, smoke on intervals, `EFT_Impacts`. Exports are in the
scratchpad's `t8/`.

| | Trace 7 | Trace 8 |
|---|---|---|
| GPU p50 / p90 / p99 | 16.7 / 21.5 / 30.1 ms | 16.5 / 23.4 / 32.1 ms |
| Seconds ≥58 fps | 56% | 44% |
| Slowest 20% of seconds | 50 fps | 48 fps |
| Translucency, busy frames | 4.50 ms | **1.75 ms** |
| Distortion chain, busy | 0.92 ms | **0** |
| BasePass, busy | 2.73 ms | 3.21 ms |
| ParallelDraw (lighting), busy | 3.10 ms | 3.74 ms |
| Velocities / shadow depths, busy | 0.54 / 0.59 | 0.74 / 0.72 |

- **The fixes worked:** about **−3.7 ms of GPU** on fight frames
  (translucency −2.75, distortion −0.92).
- **The fight was heavier.** Character-scaled passes rose: base pass,
  lighting draws, velocities, shadows. On the game thread, whole-trace
  character work rose about 30% (`CharMoveComp`, `CharacterMesh0`,
  `WeaponMesh`, `SK_P1911` 2×). So the totals don't compare one for one.
- **New finding: fights are game-thread-bound too.**
  - In the slowest 20% of seconds of *both* traces, `UWorld_Tick` takes
    about **15 ms of a 20 ms frame** (6.5–9 ms in calm seconds).
  - Most of that is `ProcessUntilTasksComplete`, ≈13 ms: the parallel
    ticks.
  - It averages **167 skinned-mesh ticks** and **47 parallel anim
    evaluations per frame**. Every CC part (body, head, apparel) is its
    own skinned mesh. This is the CC-characters item, now measured.
  - The GPU is also over budget in fights (scene render ≈19 ms), so both
    need to come down.
- **Next options:**
  - **CC characters:** leader-pose followers with no tick of their own;
    anim update rate optimisation (URO) by distance; merge apparel
    meshes; turn off tick on parts that don't animate.
  - **Low-resolution translucency:** `r.SeparateTranslucencyScreenPercentage`
    (`ECVF_Scalability`, renders after-DOF translucency at a fraction of
    the resolution, then upsamples). It's global, not per material.
- **Ninth trace (`20261101_174800`, 149 s):** the same build, plus
  `r.SeparateTranslucencyScreenPercentage 50` in `-ExecCmds`.
  - Fight translucency 1.75 → 0.91 ms; scene render about the same.
  - **Floor is 50:** `r.SeparateTranslucencyUpsampleMode 1`
    (nearest-depth) only works at exactly 50. Anything else falls back to
    bilinear, with halos past edges.
  - Not in the ini yet.
- **`NS_ImpactConcrete` scale 1 → 0.25** (user, editor, 2026-11-01). Its
  smoke was the "abnormal huge puffs". Concrete is the greybox's main
  surface, so it's most hits. Only the smoke emitter (`ConcreteSmoke`) was
  scaled (Scale Sprite Size › Uniform Curve Scale); the sparks and chips
  are unchanged.
- **Big-particle audit (read-only, 2026-11-01).** Found by decoding the
  `.uasset` files.
  - Smoke at or above `ConcreteSmoke`'s old 75 cm:
    - Glass, Grass, Metal, Rock and Wood smoke: **125**;
    - Dirt/Sand `DirtSmoke`: 100;
    - Asphalt, Brick (×2) and Tile smoke: 75.
  - Short splashes and debris: Metal 150–200, Sand `DirtDebris` 200, Rock
    130, Dirt 100. Water `WaterSplash` reads 600×200; check that in the
    editor.
  - **User: leave them for now.** Revisit when real level art brings
    those surfaces in. The fix is Uniform Curve Scale 0.25 on the smoke
    emitters.
  - Data: the bridge session's scratchpad `audit3.txt`.
- **Metal smoke, 2026-11-08** (user: "the smoke is absurdly large when
  hitting metal"). The surfaces are in the levels now (wall patches,
  shutters, gates report Metal since 2026-11-07). Checked in code and data,
  read headless: `SpawnImpact` scales a burst only by the surface's `Scale`
  × `EffectScale`, and for Metal both are 1.0, with no extra layers; the
  smoke gate only decides how often a puff goes off. So the size is the
  pack's own `MetalSmoke` emitter (125 cm). Every surface reads 1.0 except
  Blood (0.25). The fix is the concrete one, on `MetalSmoke` (and
  `WoodSmoke`, `GlassSmoke`, also 125 cm): Uniform Curve Scale 0.25, or
  0.15 to match concrete.

### Facial animation Deck trace (2026-12-02, `Lvl_BackAlleys_Arena`)
- **The trace:** `20261202_163226.utrace`, 707 MB, 251 s of fights with Tagalog barks, face clips, Focus during lines and kills.
  Build: Development, `-Maps Lvl_MainMenu,Lvl_MenuScene_BackAlley,Lvl_BackAlleys_Arena` (3.6 GB, 0 errors). Compared with trace 26
  (`20261106_030058`, same map; the file is gone, its numbers are in the progress log).
- **Overall:** median 60 fps; busiest 20% of seconds 55 fps (trace 26: fights 54-60); 80% of seconds at 58+, none under 50. World
  tick busy 12.2 ms (13-14), average 9.2. GPU `SceneRender` about 12.5 ms a frame. No regression from the facial work.
- **Faces (ms per frame, all threads):** `ABP_CCHead_Bopis_C` 0.17 (0.08 on the game thread), the head components (`CCMH_Head_Male`)
  0.34 (0.25 game thread, mostly tick overhead). The estimate was 0.02-0.05 for our part; it's about three times that, still small.
  `AudioComponent` 0.04 (the lip sync callbacks included); `BarkSubsystem` nothing measurable. CC2's `CC_SkelMesh_C` 1.25 is the
  biggest character cost, as before.
- **Stalls (not facial):** one 865 ms frame at 38 s inside `P_Pistol_MuzzleFlash_01` (`MilitaryWeapSilver`, Cascade) in the
  end-of-frame render update: a first-use cost, once. Two 2.6-2.7 s frames at 117 s and 250 s: the arena restart (map reload, ~1 s
  of `FlushAsyncLoading`), as expected.
- **Not traced:** a cutscene with two talking characters (none has voiced lines with face clips yet).

### Forward + MSAA Deck trace (2026-11-01, 20:48)
**The trace.** `20261101_204849.utrace`, 323 MB, `Lvl_Sandbox`, same start
command as traces 7–8. 110 s analysed (first 15 s skipped).
- **Build:** forward shading, 4× MSAA (`Tools/BuildDeck.ps1`), plus
  everything built since trace 8 (bullet-hole cap, the smoke changes).
- **Exports:** this session's scratchpad (`t10/`). Trace 8 was re-exported
  with the same commands (`t8/`) for the comparison.
- **Load:** about the same as trace 8 (8.9 vs 8.4 characters moving per
  frame), with more effects (Niagara components 19.6 vs 8.5 per frame).

| | Trace 8 (deferred, FXAA) | Forward + 4× MSAA |
|---|---|---|
| Scene render, all / busiest 20% / calm | 15.05 / 16.81 / 14.10 ms | **14.74 / 16.62 / 13.86** |
| GPU frame p50 / p90 / p99 | 16.5 / 23.4 / 32.1 ms | 16.5 / 24.3 / 35.2 |
| Busiest 20% of seconds | 48 fps | 50 fps |
| `UWorld_Tick`, busiest 20% | 15.6 ms | 16.2 ms |

- **Net GPU: a wash** (scene −0.3 ms).
- **Gone with deferred, about −5.8 ms (whole-trace averages):**
  - sun lighting 1.32;
  - reflection environment 1.19;
  - translucency lighting volume 1.05;
  - velocities 0.55;
  - FXAA 0.44;
  - height fog 0.42 (now per vertex in the base pass);
  - subsurface scattering 0.40;
  - light shafts 0.24;
  - stochastic lighting 0.17.
- **Added by forward and MSAA, about +4.5 ms:**
  - translucency **+1.8** (1.15 → 2.95: it now blends into the 4× MSAA
    target and lights per pixel);
  - base pass **+1.45** (2.9 → 4.4: the sun and reflections are shaded here
    now, on 4× depth samples);
  - full depth prepass +0.46;
  - screen-space AO +0.36;
  - scene-colour copy +0.2.
- **Not every saving shows in the scene time.** Decals (≈1.8 ms, before the
  base pass in both) and shadow depths are unchanged.
- **Fights are now game-thread-bound.** In the busiest seconds both the GPU
  frame and the game frame are ≈20 ms, with `UWorld_Tick` ≈16 ms. The CC
  game-thread fixes (URO, empty-slot ticks, the head AnimBP;
  [CC_Character_Performance.md](CC_Character_Performance.md)) matter as much
  as the GPU now.
- **Next tests (cvars in `-ExecCmds`, no rebuild):**
  - `r.MSAACount 2`: MSAA is most of the translucency and base-pass increase.
  - `r.SeparateTranslucencyScreenPercentage 50`: halved deferred fight
    translucency in trace 9. It's untested with MSAA and may not apply.

**2× MSAA + half-res translucency trace (`20261101_205559`, 126 s
analysed).** Same build, with `r.MSAACount 2,r.SeparateTranslucencyScreenPercentage 50`
added to `-ExecCmds`. Similar load: 8.4 characters moving per frame, Niagara
components 16.4 per frame. Exports in `t11/`.

| | Deferred, FXAA (trace 8) | Forward, 4× MSAA | **Forward, 2× MSAA + 50% translucency** |
|---|---|---|---|
| Scene, all / busiest 20% / calm | 15.05 / 16.81 / 14.10 | 14.74 / 16.62 / 13.86 | **13.33 / 15.18 / 12.17** |
| Translucency, all / busy | 1.18 / 1.79 | 3.05 / 3.87 | **1.33 / 1.95** |
| Base pass, all | 2.94 | 4.36 | 4.35 |
| GPU frame p50 / p90 / p99 | 16.5 / 23.4 / 32.1 | 16.5 / 24.3 / 35.2 | **15.9 / 23.0 / 32.4** |
| Seconds ≥58 fps / under 50 | 44% / 8% | 38% / 8% | **61% / 2%** |
| Busiest 20% of seconds | 48 fps | 50 fps | **53 fps** |
| `UWorld_Tick`, busiest / calm | 15.6 / 10.8 | 16.2 / 10.9 | 14.8 / 9.0 |

- **Best result so far:** −1.7 ms of scene time against deferred, −1.9 ms in
  calm play. Calm scene time is 12.2 ms, under the 13 ms Deck target.
- **Half-res translucency works with MSAA:** translucency fell from 2.95 to
  1.27 ms.
- **2× instead of 4× didn't change the base pass** (4.35): its cost is the
  forward lighting, not the samples.
- **Fights are game-thread-bound:** `UWorld_Tick` ≈15 ms and the game frame
  ≈19 ms in the busiest seconds, against 15.2 ms of scene time.
- **Not yet in the config:** both values are only in `-ExecCmds` so far.
- **Outcome: forward rejected (user, same evening):** "I saw a bunch of
  graphical issues I didnt like". The config is back to deferred + FXAA.
  What carries over to deferred:
  - half-res translucency (`r.SeparateTranslucencyScreenPercentage 50`,
    trace 9);
  - the CC game-thread fixes, since fights are game-thread-bound either way.

### Deferred optimization pass (2026-11-01, user: "do all of these optmization to the end")
The list is in [CC_Character_Performance.md](CC_Character_Performance.md)
and the Max Payne 3 comparison. None of it is traced yet; the next deferred
Deck build measures it all together.
- **`DefaultScalability.ini`:**
  - `[EffectsQuality@0/2]`: `r.SubsurfaceScattering 0`,
    `r.SeparateTranslucencyScreenPercentage 50`,
    `r.SeparateTranslucencyUpsampleMode 1`;
  - `[ViewDistanceQuality@2]`: `r.SkeletalMeshLODBias 1` (check the player's
    close-up silhouette).
- **`DefaultEngine.ini`: `r.Substrate` False** (legacy G-buffer).
  - A search of all `Content` found no `MaterialExpressionSubstrate*`
    nodes, so every material is legacy and converts back unchanged.
  - Needs an editor restart and a full shader recompile.
  - Replaces the 2026-10-27 "kept" decision; the trace decides.
- **C++ (applied by Claude at the user's request, each approved; compiled
  clean in the Deck build 21:47):**
  - **URO on enemy bodies:** `AEnemyBase` constructor,
    `bEnableUpdateRateOptimizations` true;
  - **`ABopisCharacterBase::StopEmptyPartTicks()`** (renamed
    `StopIdlePartTicks` on 2026-11-02, which also stops leader-posed followers):
    called at the end of
    `BeginPlay`. It turns off tick on every skeletal mesh component other
    than the body that has no mesh asset (CC's empty slots).
- **Deck build 21:47:** deferred, Substrate off, the scalability changes,
  both C++ changes. 3,879 packages, no errors.
- **Trace (`20261101_220312`, 104 s analysed, exports `t12/`) vs trace 8:**
  - **Scene:** all 15.05 → **14.28**, busiest 20% 16.81 → **15.71**, calm
    14.10 → 13.57 ms.
  - **Seconds ≥58 fps:** 44% → **65%**; under 50 fps: 8% → 3%.
  - **Busiest 20% of seconds:** 48 → 50 fps.
  - **GPU moves (ms/frame):** SSS −0.40, translucency −0.32 (busy 1.79 →
    1.28), base pass −0.15, reflections −0.15, AO −0.15, velocities −0.14,
    skin cache −0.12.
  - **Substrate off on its own:** about −0.3 to −0.4 across base pass,
    reflections and AO. Small.
  - **Game thread:** `UWorld_Tick` in the busiest seconds 15.6 → 14.3 ms.
    Body anim 1.89 → 1.58 incl (URO). The head AnimBP's game-thread time
    0.17 → 0.07 (now multithreaded).
  - **The empty-slot pass did nothing:** `CC_SkelMesh_C` still ticks ≈22
    times per character. CC most likely creates its slot components after
    `BeginPlay` (it applies outfits about a second later), so the pass finds
    none.
- **BUG (user, same trace): a ragdolled enemy's head detaches from the
  body.**
  - **Prime suspect: `r.SkeletalMeshLODBias 1`.** The body is now never at
    LOD0, and `CC_Body_LODSettings` removes bones from LOD1 up. The bone
    filter likely includes the neck helper bones (`neck_01_wt` /
    `neck_02_wt`) that the head mesh's neck is skinned to.
    - The body stops updating removed bones, and the head copies its pose
      from the body. In a ragdoll, the neck then stays behind while the head
      bone falls with the body.
    - The same would have happened before at body LOD1+ (beyond ≈4 m),
      where it's harder to see.
  - **Bisect in PIE at High:** `r.SkeletalMeshLODBias 0` vs `1`; then
    `a.URO.Enable 0`, in case it's URO instead.
  - **Result (user): it's URO.** URO interpolation on the ragdolling body
    left the head, which copies its pose from the body, out of step.
  - **Fix (applied by Claude, "go apply it"; compiled with Live Coding,
    user-tested: "head fixed"):**
    `StartRagdoll` sets `Body->bEnableUpdateRateOptimizations = false`
    before the physics takes over. Living enemies keep URO.
  - **Then (user): "it detaches and snaps back sometimes"** on living
    enemies, in the partly physical states.
  - **Fix 2 (applied by Claude, "apply yourself"; compiled with Live
    Coding, user-tested: "head fixed"):**
    `AEnemyBase::Tick`, before the `IsDead()` check, sets
    `Body->bEnableUpdateRateOptimizations = !Body->IsAnySimulatingPhysics()`.
    URO only while fully animated. The `StartRagdoll` line stays for the
    ragdoll's first frame.
  - If a flicker remains at the moment of impact, set the flag where hit
    reactions start.
- **Deck build 22:23 (both head fixes) traced: `20261101_222821`, 208 s
  analysed, exports `t13/`.**

  | | Trace 8 | 22:03 run | **22:28 run** |
  |---|---|---|---|
  | Scene, all / busiest 20% / calm | 15.05 / 16.81 / 14.10 | 14.28 / 15.71 / 13.57 | **14.41 / 16.14 / 13.52** |
  | GPU frame p50 / p90 / p99 | 16.5 / 23.4 / 32.1 | 16.1 / 23.1 / 31.7 | 16.3 / 23.0 / 31.7 |
  | Seconds ≥58 fps / under 50 | 44% / 8% | 65% / 3% | **60% / 4%** |
  | Busiest 20% of seconds | 48 fps | 50 fps | 49 fps |
  | `UWorld_Tick`, busiest / calm | 15.6 / 10.8 | 14.3 / 10.0 | 15.3 / 9.4 |
  | Body anim / parallel anim wait (GT) | 1.89 / 1.07 | 1.58 / 0.98 | 1.60 / 0.88 |

  - **The gains hold:** −0.6 ms scene against trace 8; 60% of seconds at
    58+ fps instead of 44%.
  - **Fights gained less on the game thread than in the 22:03 run.**
    Enemies being shot are partly physical, and URO is now off then (the
    head fix), so URO mostly helps calm stretches (calm `UWorld_Tick` 10.8 →
    9.4).
  - **Busy GPU frames:** scene 16.1 ms. Fights are bound by both the GPU and
    the game thread (≈15 ms world tick + ≈6 ms of the rest of the frame).
- **Medium test (engine-stock scalability 1, 100% res;
  `20261101_224237`, 150 s, exports `t14/`) vs the 22:28 High run:**
  - **Scene:** all 14.41 → 14.45, busiest 16.14 → 15.56, calm 13.52 →
    13.99 ms.
  - **Seconds ≥58 fps:** 60% → 68%. Busiest seconds 49 → 51 fps. This run
    had half the effects (Niagara 9.0 vs 18.9 per frame), so it flatters
    Medium.
  - **Medium is cheaper on:**
    - translucency lighting volume **−1.0** (1.15 → 0.14; the engine's
      Medium uses a smaller volume, `r.TranslucencyLightingVolumeDim`);
    - shadow depths −0.3;
    - light shafts −0.25 (off);
    - FXAA −0.13.
  - **Medium is dearer on:**
    - ambient occlusion **+1.5** (our High's AO overrides are cheaper than
      the engine's Medium);
    - subsurface scattering +0.39 (back on);
    - full-resolution translucency +0.37.
  - **Conclusion:** stock Medium isn't a better tier. Its one big win (the
    smaller lighting volume) can go into High on its own: keeps particles
    lit, about −1 ms.
  - **Applied to High (user: "Both"), `DefaultScalability.ini`:**
    - `[EffectsQuality@2]`: `r.TranslucencyLightingVolume.Dim 32` (engine
      High 48) and `r.TranslucencyLightingVolume.Blur 0`;
    - `[PostProcessQuality@2]`: ~~`r.LightShaftQuality 0`~~. User: "can
      you just have lower quality lightshaft?" Instead, shafts stay on with
      `r.LightShaftDownSampleFactor 4` (engine 2),
      `r.LightShaftBlurPasses 2` (3) and `r.LightShaftNumSamples 8` (12).
    - Expected about −1.1 to −1.2 ms.
  - **Traced (`20261101_225746`, 191 s, exports `t15/`), vs the 22:28 run:**
    - **Scene:** all 14.41 → **13.90**, busiest 16.14 → **15.08**, calm
      13.52 → 13.42 ms.
    - **Seconds ≥58 fps:** 60% → **72%** (trace 8: 44%); under 50 fps: 3%.
    - **Busiest 20% of seconds:** 49 → **52 fps**.
    - **Translucency lighting volume:** 1.15 → 0.15 (blur pass 0.66 → 0,
      inject 0.49 → 0.15). As predicted.
    - **Light shafts didn't get cheaper** (0.25 → 0.29): the downsample,
      blur-pass and sample settings bought nothing. **User: "Back to
      defaults".** The three lines were removed from
      `[PostProcessQuality@2]`; shafts are at the engine's High (≈0.25 ms).
    - **Weapon meshes** still tick ≈72 times per frame (≈1.05 ms of game
      thread). That's the next target.
- **Unlit impact effects (2026-11-01, user: "ok try the unlin style
  effects", Max Payne 3 alignment; bridge, saved 23:3x):**
  - All 16 lit translucent materials in `ImpactsVFXVol1/Materials` are now
    `MSM_Unlit`:
    - `M_Smoke1`, `M_SmokeRing`;
    - Dirt ×4;
    - `M_Fleks1`–`4`, `M_Sand`;
    - `M_MeshEmitWater_MASTER`, `M_WaterCloud`, `M_WaterRipple`,
      `M_WaterSplash`, `M_Water_Test_01`.
  - **Each graph gained:**
    - a scalar parameter **`Unlit Brightness`** (group Unlit, default 1.0);
    - a Multiply: what fed BaseColor × the scalar → EmissiveColor.
    - `M_MeshEmitWater_MASTER` already had emissive: its old emissive + the
      new term through an Add.
    - BaseColor stays wired (ignored by Unlit).
  - Compiled with no errors. Backup: git (all 16 tracked).
  - **Look:** effects no longer darken in shade or brighten in sun. Tune
    `Unlit Brightness` per material (or in an MI) if they read too dark or
    too bright.
  - **What still uses the lighting volume:** only CC's eyelashes
    (`M_Simple_Translucent`) and eye water (`MI_Eye_Water_Master`). With LOD
    bias 1, eye water is disabled at every LOD in use.
    `r.TranslucentLightingVolume 0` would save the remaining ≈0.15 ms; the
    lashes would lose volume lighting.
  - **PIE check (user): "fleks are bright".** `Unlit Brightness` on
    `M_Fleks1`–`4` lowered to 0.5 (bridge, saved 23:38). Then **0.25**
    (user, 2026-11-02, bridge). The others stay at 1.0.
  - Deck build started 23:39.
  - **Traced (`20261101_234349`, 273 s, exports `t16/`) vs the 22:57 run:**
    - **Translucency:** 0.64 → **0.48** ms average, busiest seconds 0.84 →
      0.59; per-frame p90 1.05 → 0.68, p99 1.81 → 1.47.
    - **Unlit saves ≈0.15–0.25 ms,** within the run-to-run noise of the
      whole frame. Scene all 13.90 → 13.95, busiest 15.08 → 15.40, calm
      13.42 → 13.27.
    - **Seconds ≥58 fps:** 72% → 62%; busiest seconds 52 → 49 fps. The
      run-to-run difference is as large as the change, so this isn't a
      regression: this run was longer, with slightly more effects.
    - **Light shafts at defaults:** 0.22 ms, the same as with the cheap
      settings, which confirms those did nothing.
    - **Fights are still bound by both the GPU and the game thread** (game
      frame ≈21.7 ms, `UWorld_Tick` ≈14.7). The weapon meshes still tick
      ≈72 times per frame (1.06 ms): the next target.
- **Lit again, per vertex (2026-11-12, user: "I think impact needs to be lit", then
  "Per-vertex lit"; bridge, saved):**
  - The same 16 materials: `MSM_DefaultLit` and
    `TLM_VolumetricPerVertexNonDirectional` (they were
    `TLM_VolumetricNonDirectional` when lit before 2026-11-01). Lighting comes
    from the volume at each vertex, so the pixel cost stays near unlit; the
    volume is 32 cells across, so per pixel would add little detail on small
    sprites.
  - `Unlit Brightness` 0 on all 16 (the flecks were 0.25, the rest 1), so the
    emissive term is gone and the colour goes through the lighting.
    `M_MeshEmitWater_MASTER` keeps its own emissive. The parameter stays in the
    graphs, so unlit is two settings away.
  - `r.TranslucencyLightingVolume=0` removed from `[EffectsQuality@2]`; Dim 32 and
    Blur 0 stay. CC's eyelashes get the volume back too.
  - Not changed: `M_ImpactPaper` and `M_ImpactPosterBits` (unlit, shading baked
    into their frames).
  - **Seen in Play (user):** "keep the impact lit for now"; "smoke is ok actually,
    blood is bright even on shade" (an orange glowing splash on an enemy in a dark room).
  - **Blood splash glow off (2026-11-12, user: "go ahead with option 1"; bridge, saved
    14:08):** `NS_ImpactBlood` is `M_Fleks4` (one of the 16) plus
    `M_ImpactSplashSubUV`, which is lit and masked and was never touched. Its colour is
    all particle colour: `T_BloodVarious` is a white 8×8 mask sheet. Base Color =
    particle colour × mask, and **Emissive was the particle colour straight**, so every
    visible blood pixel glowed whatever the light, and bloom made it orange. Now Emissive
    = the Base Color input × a new `Unlit Brightness` (group Unlit, default **0**), the
    same knob as the other 16. Only `NS_ImpactBlood` uses the material. No compile
    errors. If the lit splash is orange, not red, the particle colour in `NS_ImpactBlood`
    is next.
  - **Then 0.15 (user: "the look black", then "go ahead"; bridge, saved 14:27).** Lit with
    no glow, the splash read as black in a dim room. 0.15 of the old glow gives a dark red
    floor, with the lighting on top.
  - **Then 0.35 (user: "still too dark", then "go set it"; bridge).** The lit part alone
    barely shows: the splash's colour is all particle colour, likely a dark red. Auto-exposure
    lifts any glow in dark rooms, which is why 1.0 shone orange. In sun the glow fades under
    the lighting. If the knob can't get it right, the other route is a lighter blood colour
    in `NS_ImpactBlood` (`BloodChunks1` → Initialize Particle / Color), so the lighting does
    more.
  - **Estimate (Deck, not traced):** about 0.2 ms a frame: the volume 0.15 ms
    every frame (trace 15) plus a little shading. Full per-pixel lit would be
    about 0.3 ms, 0.5 ms in the heaviest fights, scaled from the 2026-11-01
    lit/unlit traces (shading 0.16 ms average, 0.25 busiest) to trace 26's
    unlit translucency (0.40 ms average, 0.81 in its busiest 5 s). Fights' GPU
    `Scene` in trace 26: 15.4 ms average, p90 18.8.
- **`Lvl_Linear` trace (2026-11-02, `20261102_000532`, 278 s, exports
  `t17/`; build 00:03 with the user's fresh `Lvl_Linear` light bake):**
  - **Seconds ≥58 fps: 91%**, under 50: 1%.
  - **Busiest 20% of seconds: 56 fps** (GPU frame 18.1, `UWorld_Tick`
    10.9).
  - **GPU frame** p50 / p90 / p99: 16.4 / 19.0 / 25.8 ms.
  - **Scene** all / busy / calm: 13.61 / 14.61 / 13.18 ms.
  - **Fewer characters than the Sandbox runs** (5.8 moving per frame vs
    8.2), so the game thread is lighter.
  - **Sun lighting 2.6 ms vs the Sandbox's 1.3: shadow projection 1.83 vs
    0.48.** That's the inset (per-object) shadows Sandbox had removed on
    2026-11-01. "`Lvl_Linear`'s sun still needs the same change" is still
    open.
    - **Fix:** `bUseInsetShadowsForMovableObjects = false` on
      `Lvl_Linear`'s `DirectionalLight_0` → `LightComponent0`.
    - **Expected:** about −1.3 ms.
  - **Corpses (user, 2026-11-02): "for the deck, we set the max number of
    corpse to 3".** `AProjectBopisGameMode::MaxCorpses` is 5 today on every
    platform, with the user's rule ("everything after will be pending
    removal till it goes out of vision") already built in (`TrimCorpses`).
    A Deck-only limit of 3 was proposed as C++. **User: "leave it like that
    actually"**, so `MaxCorpses` stays 5 everywhere; nothing changed.
- **Next-target batch (2026-11-02, user: "do all of them, I give you
  permissions"):**
  - **`Lvl_Linear` sun:** `bUseInsetShadowsForMovableObjects` false on
    `DirectionalLight_0.LightComponent0` (bridge; `Lvl_Linear.umap` saved
    09:48:11, and the flag is now stored there). Expected about −1.3 ms of
    shadow projection. Not yet traced.
  - **Lighting volume off** (back on 2026-11-12, impacts lit per vertex): `r.TranslucencyLightingVolume=0` in
    `[EffectsQuality@2]`. Only CC's eyelashes and eye water still read it
    since the impacts went unlit; the lashes lose volume lighting. About
    −0.15 ms.
  - **Weapon mesh ticks** (`AWeaponBase`): ≈75 `WeaponMesh` + ≈52
    `OffhandMesh` ticks per frame (trace 9, about 24 guns).
    - An empty offhand mesh (not a dual) has its tick switched off in
      `BeginPlay`.
    - Otherwise the meshes tick at `RestMeshTickInterval` (0.25 s, enough
      to keep LOD current) and wake to full rate in `WakeMeshes()`. That
      happens for each shot animation and each new rest pose
      (`UpdateRestPoses`).
    - `Tick` drops them back once neither mesh `IsPlaying()`, plus 2
      frames for a new rest pose to be evaluated.
    - **Waking needs the tick switched off and on (fixed 2026-11-02).**
      User: "the sound does not trigger correctly" when tapping semi-autos.
      - Why: in UE 5.8 `SetComponentTickInterval` only stores the interval.
        A resting mesh sat out the rest of its 0.25 s cooldown first, so the
        shot animation and its `Fire` notify (the sound) lagged. A second tap
        in that window restarted the animation before the notify fired, and
        that shot was silent. The late tick's delta also covered the whole
        rest, so the slide's motion was skipped.
      - Fix: `WakeMeshes()` turns a resting mesh's tick off and on.
        `SetTickFunctionEnable(false)` drops the cooldown and resets
        `LastIntervalTickSeconds`, so the mesh ticks next frame with that
        frame's delta.
      - `SetComponentTickIntervalAndCooldown` reschedules, but keeps the
        whole-rest delta.
    - Socket and muzzle transforms read the cached bones, so aiming and
      the flash are unaffected.
  - **CC part ticks** (`StopEmptyPartTicks` → **`StopIdlePartTicks`**):
    - The empty-slot version didn't cut the count (still ≈166/frame), so
      most of those ticks are *filled* parts.
    - The engine's `USkinnedMeshComponent::UpdateLODStatus_Internal`
      returns early for a leader-posed follower. The leader updates its
      followers' LOD itself, so a follower's own tick does nothing useful.
      (The 2026-10-27 "busted clothes" came from LOD counts, not from
      ticks.)
    - ~~Now stops empty parts, and leader-posed parts without active
      cloth.~~ **Wrong, reverted 2026-11-02.** On the Deck the clothes froze
      and didn't follow the body (user: "its messed up on the deck").
      - The leader does drive followers' LOD.
      - Taking the body's pose on screen still happens in the follower's
        own tick.
      - **Gotcha: never turn off tick on a CC part that has a mesh.**
    - Now: empty slots only, run once the character is dressed (see
      trace 18 below).
  - **Bullet holes as meshes:** not done; it's a look and content
    decision. See *Bullet holes: decals vs meshes* below.
  - Rebuild and Deck trace pending.

### Bullet holes: decals vs meshes (proposal, 2026-11-02)
- **Today:** the only decals in the game are bullet holes
  (`UImpactEffectsData::SpawnImpact`, plus the `HitDecalMaterial` fallbacks).
  The levels place none. The decal passes cost a fixed ≈1.9 ms on the Deck,
  mostly the DBuffer setup, not the count.
- **The saving only comes with `r.DBuffer=0`** (a project setting that needs
  a restart). Mesh holes alone would leave the DBuffer passes running.
  That also rules out DBuffer decals in future level art (grime, blood
  pools); GBuffer decals can't darken baked lighting.
- **Work:**
  - a small quad mesh;
  - a Surface-domain masked material (opacity from the hole texture,
    pixel depth offset to avoid z-fighting), with an MI per hole texture
    (5–10 per surface);
  - spawn pooled static mesh components instead of decals, capped like
    `UBulletHoleSubsystem`.
- **Look:** holes no longer wrap around corners or edges, and can float on
  curved surfaces. Max Payne 3 used decals.
- **Trace 18 (`20261102_112048`, `Lvl_Sandbox`, 249 s, exports in this
  session's scratchpad `t18/`), the batch above vs trace 16:**
  - **Weapons worked:** `WeaponMesh` 1.06 → 0.51 ms/frame (72 → 28 ticks),
    `OffhandMesh` 0.21 → 0.07, `SK_P1911` 0.46 → 0.13. About −0.75 ms of
    game thread.
  - **CC parts didn't:** `CC_SkelMesh_C` 164 → 180 ticks/frame,
    0.66 → 0.71 ms.
    - **Why:** at `BeginPlay` CC hasn't dressed the character yet (it fills
      the meshes and shows the character once the outfit loads), so every
      part is empty and gets switched off, then switched back on when
      filled.
    - **Fix (applied 2026-11-02, "Apply it yourself"; rebuilt clean 11:32,
      not yet traced):**
      `StopIdlePartTicks` moved from the end of `BeginPlay` to
      `ABopisCharacterBase::Tick`. It runs once (`bIdlePartTicksStopped`),
      the first frame the actor isn't hidden and the body has a mesh.
      Sleepers are hidden, so they're handled after `Wake`.
  - **Lighting volume:** 0.16 → 0 ms.
  - **Overall:** about the same as trace 16. Busiest seconds 48 fps
    (against 49), `UWorld_Tick` busy 15.4 (against 14.7), with about 8% more
    characters moving (8.9 against 8.2 `CharMoveComp` per frame).
    Translucency 0.49 (half res via `-Deck`, as trace 16 had from the ini).
- **Native 100% rescinded (2026-11-02, user: "recind the 100% decision, go
  with what percentage the Deck deems ok"):**
  - `r.ScreenPercentage=100` is removed from `[SystemSettings]` in
    `DefaultEngine.ini`. Resolution now follows `sg.ResolutionQuality`:
    the benchmark's pick on first run (71% on the Deck, FXAA plus a spatial
    upscale), then the saved settings.
  - **Catch:** `SetOverallScalabilityLevel(2)` and the `scalability 2`
    console command set ResolutionQuality to the High level's own **87%**
    (`PerfIndexValues_ResolutionQuality` = 50 71 87 100 100). That replaces
    the benchmark's 71. The Deck branch of `ApplyFirstRunGraphics` does
    exactly that after the benchmark, and so does the trace start command.
  - **Fix (applied 2026-11-02, "Apply it yourself"; not yet compiled):**
    the Deck branch of `UBopisGameInstance::ApplyFirstRunGraphics` reads the
    benchmark's scale (`GetResolutionScaleInformationEx`) before
    `SetOverallScalabilityLevel(2)`, then restores it
    (`SetResolutionScaleValueEx`).
  - **Superseded by trace 19** (`20261102_120035`). Without
    `scalability 2` the Deck ran **Epic at 100%**: lighting volume 2.22 ms
    and SSS 1.13 ms, both off on High. The first-run Deck branch never
    applied, either because the saved settings were kept or because
    `SteamDeck=1` doesn't arrive through the Devkit launch.
  - **Now (2026-11-02, user: "Yes, apply it"; not yet compiled):**
    - The Deck branch moved out of `ApplyFirstRunGraphics`, which is now
      the benchmark only, for PCs' first run.
    - It lives in `UBopisGameInstance::ApplyDeckOverrides()`, which runs
      every start when `SteamDeck=1` or `-Deck` (never in the editor).
    - It sets `SetOverallScalabilityLevel(2)`, then
      `SetResolutionScaleValueEx(DeckResolutionScale = 71)`, 1280×800
      fullscreen, a 60 fps cap and vsync, then `ApplySettings` + save. The
      half-res translucency follows.
    - Saved settings and launch method no longer matter. **Trace start
      command: keep `-Deck`; no `scalability 2`.**
    - **Gotcha (fixed 2026-11-02):** called from `Init()`, it read back
      "effects quality 3, screen 100%" on the Deck. That's because
      `UGameUserSettings::ApplyNonResolutionSettings` skips
      `Scalability::SetQualityLevels` until `GEngine->IsInitialized()`.
      `Init()` runs inside `UGameEngine::Init`, before that flag is set.
      Now called from `UBopisGameInstance::OnStart()`. A green on-screen
      line ("Deck settings applied: effects quality N, screen N%",
      non-Shipping) reads the result back. **Confirmed on the Deck
      2026-11-02: "Quality 2, 71%".**
    - **Back to 100% (user, 2026-11-02).** Trace 21 at 71% showed ≈1.7 ms
      less GPU (scene 13.95 → 12.23), but fights are game-thread-bound
      (busy `UWorld_Tick` ≈15.7 ms), so no fps gain. `DeckResolutionScale`
      is 100. Drop it to 71 again when GPU-heavy level art arrives.

### Game-thread targets (trace 21, 2026-11-02)
The Deck runs **2 foreground task workers**. In fights the game thread
waits ≈10 ms on parallel tick and anim tasks (`ProcessUntilTasksComplete`
9.9 incl, `WaitForTasks` 2.4); busy `UWorld_Tick` is ≈15.7 ms.

| # | Target | Cost per frame | Fix |
|---|---|---|---|
| 1 | Enemy body anim (`CharacterMesh0`, `ABP_Player`) | ≈4–5 ms workers + 1.8 game thread | Tighter URO thresholds, **Deck only** |
| 2 | HUD (Slate tick + draw + prepass) | ≈2.2 ms game thread | Event-driven widgets instead of per-frame bindings; Invalidation Boxes |
| 3 | Impact Niagara on CPU (mostly concrete) | ≈1.4 ms workers | GPU sim, or fewer particles |
| 4 | Character movement | 1.3 ms for 9 characters | Cheaper enemy movement settings |
| 5 | `PhysicalAnimation` ticking on every enemy | 0.25 ms | Tick only during a reaction |

Not ours: `UpdateTimeAndHandleMaxTickRate` (≈2 ms) is frame-cap waiting,
and `Slate::TickPlatform` (0.45 ms) is message pumping under Proton.

**URO is switchable (2026-11-02):** `bopis.EnemyAnimRateOptimization`,
default off (PCs animate every enemy every frame), set on by
`ApplyDeckOverrides`. `AEnemyBase::Tick` reads it every frame, so it can
be toggled live from the console.

**#1, tighter URO (2026-11-02; applied by Claude, not yet compiled):**
- `AEnemyBase::AnimRateScreenSizes` = **{0.5, 0.25}** (engine default
  0.24, 0.12), `EditDefaultsOnly` under *Enemy|Performance*.
- Applied through `OnAnimUpdateRateParamsCreated` (bound in `BeginPlay`)
  to `FAnimUpdateRateParameters::BaseVisibleDistanceFactorThesholds`.
- Screen size above 0.5: every frame. 0.25–0.5: every 2nd frame. Below
  0.25: every 3rd. Interpolated in between. Off screen: every 4th (engine
  `BaseNonRenderedUpdateRate`).
- Only matters where URO is on, i.e. the Deck. Expected ≈ −2 ms of worker
  anim time in fights. If mid-range enemies look steppy, lower the values
  in `BP_EnemyBase`.

**#2–#5 (2026-11-02, user: "go finish up to #5 all the way"; applied by
Claude):**
- **#2 HUD:** no Blueprint bindings or BP ticks; the HUD is C++
  `NativeTick`.
  - Each frame it called `SetText` with a new `FText`, so Slate re-laid
    out the text every frame.
  - Now set only on a change: `UAmmoWidget` (`ShownMagazine` /
    `ShownReserve`), `UHUDCountWidget` (`ShownCount`), `UHUDBarWidget`
    (material `Fill` / `Length` / `Height` only on change),
    `UGameMessageWidget` (`IdenticalTo`).
  - Not done: Slate global invalidation (`Slate.EnableGlobalInvalidation 1`),
    worth an `-ExecCmds` A/B on the Deck.
- **#3 impacts:** **`EFT_Impacts`' scalability entry had
  `qualityLevelMask` -5, which leaves out High (bit 2).** On the Deck none of
  its culls applied (≈37 concrete systems alive against a cap of 32).
  - Now -1 (all levels), plus `bAllowPreCullingByViewFrustum` (bridge,
    saved 12:54).
  - Not reachable by bridge: `ConcreteSmoke` to GPU sim (an editor click:
    emitter Sim Target GPU, fixed bounds), ≈0.4 ms of workers.
- **#4 movement** (`AEnemyBase` constructor): `bEnablePhysicsInteraction`
  false (enemies no longer shove corpses, casings or pickups), and
  `bAlwaysCheckFloor` false (no floor sweep when standing still).
- **Player push on loose props (2026-11-07,** `AProjectBopisCharacter`
  constructor): `bPushForceScaledToMass` true, `InitialPushForceFactor` 150,
  `PushForceFactor` 1200.
  - User: "the chairs go flying when you walk to them. cap their velocity".
  - The engine default pushes with 750,000 whatever the mass, about
    +50 m/s a frame on a 2.5 kg chair. Its velocity scaling
    (`bScalePushForceToVelocity`) compares an unnormalised dot product
    with 1, so it almost never applies.
  - Scaled to mass, the factors become 150 cm/s at first touch and then
    1,200 cm/s² while in contact, so a prop tops out at about the
    player's speed.
  - A body can't cap its own straight-line speed as a setting (only C++:
    `FPhysicsInterface::SetMaxLinearVelocity_AssumesLocked`). The level's
    physical props cap pop-out at 150 cm/s and spin at 720°/s
    (`Tools/LevelGen/LESSONS.md`).
- **Random prop colour on moving props (2026-11-07):**
  - **The problem:** the Philippine Markets master `MM_BasicProp` picks a random colour by world position (`MF_PerInstanceColor`), so a physical prop changes colour as it moves.
  - **The fix:** `MF_PerInstanceColor` now has `Colour From Spawn Seed?` (off by default). On, it reads the palette cell from custom primitive data 0 (`Spawn Seed`), set once per component.
  - **Using it:** any prop on this master that becomes physical gets an instance with the switch on, plus a seed in `CustomPrimitiveData`.
  - **Pieces spawned at runtime** would set it in code: `UPrimitiveComponent::SetCustomPrimitiveDataFloat(0, FMath::FRand())`.
- ~~**#5 physical animation**: tick only while any body simulates.~~
  **Reverted 2026-11-02.** The player spazzed when hit: the reaction
  simulates and applies motors in the same frame, while the component's
  tick was still off, so the limbs ran unpowered for a frame or more.
  **Gotcha: keep `UPhysicalAnimationComponent` ticking.**
- **Trace 22 finding:** #1 did nothing (anim evaluations 13.0 → 12.8 per
  frame). Under #5, `PhysicalAnimation` still ticked about 9 times per
  frame, so enemies seem to always have a simulating body. Then
  `AEnemyBase::Tick`'s `!IsAnySimulatingPhysics()` keeps URO off for good.
  **Found (2026-11-02): free-arm physics.** A raised one-handed pistol puts
  the left arm on physics (`UpdateFreeArmPhysics` / `WantsFreeArmPhysics`).
  Pistol enemies hold their guns up all fight, so their arm is nearly
  always simulating. The body physics asset (`PA_CCMH_Bopis`) and the
  enemy Blueprints have no always-simulated bodies.
**Shell casings and the navmesh (trace 24, `Lvl_BackAlleys_Arena`, Deck, 2026-11-06).** World tick 8.1 ms hidden, 34.0 ms spotted (42.0 ms at the worst stretch). The difference is `Nav Tick Time`: 0.03 ms hidden, 20.5 ms spotted, 29.4 ms at worst, nearly all of it `STAT_RecastNavMeshGenerator_GatherGeometry` on the game thread, about 6.7 ms a tile and 3-4 tiles a frame.
- **Trigger:** in the spotted stretch `ShellCasing` (5,221), `UpdateOverlaps` (5,244) and `Component UpdateNavData` (5,232) match one to one; none of them run while hidden. So it scales with how many are shooting.
- **Why:** `UShapeComponent` can affect navigation by default, and the casing's `PhysicsActor` box still blocks the Vehicle channel, so ignoring Pawn doesn't take it out. Each one moved by physics dirties the navmesh, and Dynamic generation rebuilds those tiles. Dense level collision is what makes a tile this expensive.
- **Ruled out in the same trace (hidden, spotted, ms a frame):** `PhysicalAnimation` 0.22, 0.28; physics blend 0.07, 0.12; `Char Movement Total` 1.62, 1.54; `StateTree` 0.12, 0.13; `Recast: pathfinding` 0.07 spotted. The stat-event names need `-statnamedevents`, which traces before this one didn't have, and that hid it. The 2026-11-02 estimate that casings cost at most 0.05 ms was wrong for this reason.
- **Fix (compiled 2026-11-06, traced):** `Body->SetCanEverAffectNavigation(false)` on `AShellCasing` and `AWeaponDrop`, the same on `AProjectileBase`'s `CollisionComponent`.
- **Result (trace 25, `20261106_012411`):** whole-trace `Nav Tick Time` 46.3 s to 0.8 s, tile rebuilds 6,368 to 60, `Component UpdateNavData` gone. Spotted (10 s): world tick 13.2 ms, frame 18.1 ms, 55 fps; hidden: 7.2 ms, 60 fps. Worst fight stretch 52 fps (was 19).
- **Left, a hitch:** 13 one-frame spikes of 42-50 ms in about 70 s of fighting, each 4 tiles (about 37 ms in `GatherGeometry`). `Unregistering Nav Octree Element` matches `DirtyArea` (69 each), so a nav element is being removed. 11 of the 13 come 1.1-2.3 s before a dropped gun settles, which puts them at about the kill; 2 come right after a pickup event. The trace's call stacks name it: `FitMagazine`'s runtime `UStaticMeshComponent` on a gun. A dying enemy pushes the oldest corpse over the limit, the corpse's guns are destroyed, and each fitted magazine's unregister dirties the navmesh, despite `NoCollision`. A pickup's new gun reaches the same removal in `BeginPlay`. **Fix 1 (compiled 2026-11-06, traced):** `Magazine->SetCanEverAffectNavigation(false)` before `RegisterComponent`. The 180 ms and 292 ms frames are at what look like a level start and restart.
- **Result (trace 26, `20261106_030058`, about 5 minutes):** 26 corpses trimmed with no rebuild, so the kill hitch is gone. Worst 5-second fight stretches 54 fps, world tick 14 ms. Whole-trace rebuilds: 6 of 4 tiles each, at level start, restart, and 4 in fights. Those 4 fight frames are 42-44 ms of world tick, 33-36 ms of it in the rebuild, and every one is a gun pickup: it follows `BeginPlay` registering the magazine by 14-16 ms (1 entry for a single gun, 2 for duals).
- **Why pickups remain:** `UStaticMeshComponent::SetStaticMesh` calls `FNavigationSystem::UpdateComponentData`. `FitMagazine` called it before setting the flag and before `NoCollision`, while the component still had default collision, so `IsNavigationRelevant()` was true. That also answers why a `NoCollision` mesh counted as a nav element. The component isn't attached yet at that point, so it should be at the world origin. That part is inference: it fits every rebuild being 4 tiles with about the same four costs (about 6, 7, 10 and 12 ms) wherever the player is. Reading the engine code (`PrimitiveComponent.cpp`, about line 745), the flag also skips `OnComponentUnregistered` on destroy, so fix 1 leaves that entry behind.
- **Fix 2 (applied by Claude and compiled 2026-11-06, not yet traced):** `SetCanEverAffectNavigation(false)` first in `FitMagazine`, above `SetStaticMesh`.
- **Smaller frames in trace 26:** the 26 ms frame at 67.9 s includes a 12 ms `FMemory::Trim` in garbage collection; the one at 185.3 s isn't examined. The 181 ms frame at 7 s is the level start, and the 261 ms frame at 126 s is a level restart (about 11,000 nav registrations in the second before it).
- **What limits the frame now:** spotted, `WaitForTasks` 3.9 ms (hidden 1.0), `TG_EndPhysics` 5.4 ms (hidden 1.4). GPU `Scene` 15.8 ms (hidden 14.3), so the GPU has little room left at 60.

  - **Enemy animation options (estimates from trace 23; paused by the user
    2026-11-02):** body anim ≈4.9 ms all threads (≈11.7 body evaluations
    at ≈0.4 ms, plus ≈10 cheaper head evaluations). The frame gains about
    half to two-thirds of a worker saving.
    1. LOD Threshold 1 on Leg IK / Stride / Orientation Warping: ≈0.5–0.8
       ms all threads, ≈0.3–0.5 frame.
    2. Animation Budget Allocator (Deck, ~2.5 ms cap): up to ≈2 ms in the
       heaviest fights, ≈1–1.3 frame.
    3. URO 0.7/0.35: ≈1.0–1.2 all threads, ≈0.6–0.8 frame.
    4. Head as a leader-pose follower: ≈0.8, ≈0.4–0.5 frame.
    5. Bone reduction at LOD1/2: ≈0.4–0.6, risky for clothes (follower
       bones).
  - **Fix (applied by Claude 2026-11-02; built, Deck-tested in trace 23):**
    `AEnemyBase::WantsFreeArmPhysics()` override
    returns false while `bopis.EnemyAnimRateOptimization` is on (the Deck).
    PCs keep the dangling arm.
- **Half-res translucency is Deck-only (2026-11-02, user: "can we make the half
  res for the particles a deck only setting?"):**
  - Removed from `[EffectsQuality@2]`, so PCs on High render full
    resolution. `[EffectsQuality@0]` (Low) keeps it.
  - `UBopisGameInstance::ApplyDeckOverrides()` runs every start (not only
    the first). When `SteamDeck=1` is in the environment, or `-Deck` is on
    the command line, it sets `r.SeparateTranslucencyScreenPercentage 50`
    with `ECVF_SetByCode`. That outranks scalability, so a later change of
    quality level can't undo it.
  - The upsample mode stays at the engine default, 1 (nearest-depth).
  - Not in the editor (`GIsEditor`).
  - Add `-Deck` to the Deck start command until `SteamDeck=1` is confirmed
    to arrive through the Devkit launch.
  - Other High-tier lines that were Deck decisions could move there the
    same way: SSS off, lighting volume.
- **Decision (user, 2026-11-02): "Keep decals".** DBuffer decals stay,
  capped at 48 by `UBulletHoleSubsystem`. The ≈1.9 ms is accepted as a
  fixed cost.
  - **Next levers for fights:**
    - the CC part ticks (`CC_SkelMesh_C`, still ≈166 per frame);
    - decals (1.9 ms, a fixed cost);
    - post (2.1);
    - the lighting volume (1.15, kept: particles stay lit).
- **Bridge batch (approved, run 2026-11-01):**
  - **Vertex counts:** done. They're in
    [CC_Character_Performance.md](CC_Character_Performance.md).
  - **Head AnimBP and head sections:** not reachable. The bridge resolves an
    AnimBP to its class defaults; *Use Multi Threaded Animation Update* is
    on the Blueprint asset, and per-LOD section flags are in render data.
    These are editor clicks for the user.
- **Lit volumetric translucency** (the reason the translucency lighting
  volume runs), read from the files:
  - 15 impact materials: `M_Smoke1`, `M_SmokeRing`, `M_Fleks1`–`4`,
    `M_Sand`, Dirt ×4, Water ×4 + `M_MeshEmitWater_MASTER`;
  - CC's `M_Simple_Translucent` (eyelashes) and `MI_Eye_Water_Master`.

  `r.TranslucentLightingVolume 0` needs all of them made unlit (colour
  through emissive) or surface-lit first.
  **User: "keep them lit".** The volume stays (≈1 ms).
- **Editor changes (user, 2026-11-01, saved 21:26–21:37):**
  - **`CCMH_Head_AnimBP`:** multithreaded update on. The `False` override is
    gone from the saved file. No `LODThreshold` was saved for the pose-blend
    nodes.
  - **`CCMH_Head_Male/Female`:** sections and shadow flags, as listed in the
    review:
    - Cast Shadow off on eyes and teeth (the translucent eye water, eye AO
      and lashes don't cast anyway);
    - eye water and eye AO disabled at LOD1+, lashes at LOD2+.
  - **`Beard_01`–`04`:** re-saved (LOD1 reduction); counts not re-checked.
- **Waiting on the user's look decisions:** sky swap, reflection captures,
  bullet holes as meshes instead of DBuffer decals.

### Bullet holes, bloom, SSAO (2026-11-01, built; not traced)
- **Bullet-hole cap:** `UBulletHoleSubsystem` (a world subsystem in
  `ImpactEffectsData.h`, modelled on `UShellCasingSubsystem`). Every decal
  from `UImpactEffectsData::SpawnImpact` registers with it. Past
  `MaxBulletHoles` (48) the oldest is destroyed; `DecalLifeSpan` 10 s still
  applies. The `HitDecalMaterial` fallbacks in `AWeaponBase` and
  `AProjectileBase` aren't capped, since every gun uses `ImpactEffects`.
- **Why a cap, not shorter decals:** the traces show decals at a steady
  ~1.6–1.7 ms, and it isn't known how much of that grows with the count
  versus the fixed DBuffer cost. The cap bounds the worst case either way.
  The re-trace tells which.
- **DBuffer stays on:** with baked lighting, GBuffer decals can't darken
  lightmapped surfaces (static light is added in the base pass, before
  them).
- **High tier** (`DefaultScalability.ini`, `[PostProcessQuality@2]`):
  - `r.BloomQuality` 5 → 3 (≈ 0.3 ms);
  - `r.AmbientOcclusionMaxQuality` 100 → 50, with
    `r.AmbientOcclusionLevels` 1 kept. The bake now carries most of the
    occlusion.

### Sixth Deck trace (2026-11-01, `Lvl_Sandbox`, baked + opaque sunglasses)
- **The trace:** `20261101_031933.utrace`, 127 s.
- **The build:** Stationary sun, GPU Lightmass bake, `Sunglasses_01` lenses
  opaque, `r.RayTracing.Enable=0` (only an empty `RayTracingGeometry`
  marker in the trace; nothing ray traced).
- **Overall:** GPU p50 17.6 / p90 23.4 ms. 32% of seconds at ≥58 fps, 56%
  under 55. Not better than before, because:
  - **Gone:** the glasses' `Distortion` chain (−2.2 ms). Translucency
    4.10 → 2.11 ms, now just particles.
  - **New cost: the Stationary sun's shadows.** Shadow-depth renders
    (`Atlas` / `RenderDepthForLight`) went from **1.00 to 2.83 per frame**.
    Shadow projection 0.38 → **1.63**, shadow depths 0.26 → 0.71, the sun's
    `UnbatchedLights` 1.09 → **2.29**: about +2.5 ms in all.
  - **Why:** a Stationary light gives moving objects per-object (inset)
    shadows on top of the 30 m dynamic cascade, so each character, gun or
    prop pays its own shadow.
  - **Fix (done 2026-11-01, not yet traced):**
    - `bUseInsetShadowsForMovableObjects = false` on Sandbox's
      `DirectionalLight_0` → `LightComponent0`, so movables get only the
      cascade (`DynamicShadowDistanceStationaryLight` 3000).
    - `SetCastShadow(false)` on the meshes of `AShellCasing`,
      `AAmmoPickup`, `AWeaponPickup` and `AWeaponDrop` (user: "All three").
      The saving is small now that the inset shadows are gone. The price:
      guns on the floor have no shadow to ground them.
    - `Lvl_Linear`'s sun still needs the same change when it's baked.
- **Remaining costs (ms per frame):**
  - sun lighting and shadows ~5.8;
  - base pass 2.5;
  - translucency 2.1, plus the translucency lighting volume ~1.5
    (`TranslucencyLightingVolume` 0.98 + inject 0.44 + filter 0.53 by
    sub-pass);
  - post 1.9 (bloom quality 5, FXAA 0.4);
  - decals 1.7;
  - SSAO 1.3;
  - reflection environment 1.1;
  - fog 0.4;
  - velocities 0.36;
  - light shafts 0.25;
  - effects pre-render 0.5 (3.9 in the fourth trace; different play).
- **The muzzle flash's share, for the next session's work:**
  - **Particle translucency:** 0.16 ms in the calmest 20% of seconds, **4.73
    ms in the busiest 20%** (those average 50 fps; worst second 8.67 ms).
  - **Particle lights** (`BatchedLights`, every muzzle flash plus metal
    impacts): **1.34 ms** on the 26% of frames that have any, up to 6.86
    ms.
  - **Spawning cost on the game thread:** ~0.06 ms per frame, so pooling is
    a tidiness win, not a speed one.
  - **Estimated saving** from the muzzle-flash work (smoke rate-limited and
    smaller, lights smaller or capped): **~2.5–4 ms in fights**, more on
    peak frames, nothing in calm play.
  - The split of fight smoke between muzzle and impact isn't measured. A
    `ProfileGPU` with material draw events during a PIE fight would settle
    it.

### Fifth Deck trace (2026-11-01, `Lvl_Sandbox`, after the aviator change)
- **The trace:** `20261101_015541.utrace`, 95 s. The trace store had been
  wiped (`ClearTraces.ps1`) after a stray recording: with Insights open, the
  packaging run and the relaunched editor auto-recorded 1.4 GB.
- **Distortion unchanged:** 2.20 ms, with `Rough` 2.05 and `TAA` 1.18 on
  98% of frames. So the aviator-mesh change did nothing, since the player
  wears `Sunglasses_01` (see above).
- **Otherwise a lighter run:** GPU p50 16.7 / p90 21.8 (17.1 / 22.9 before).
  Under 55 fps for 26 of 94 s, under 50 for 10 (before: 90 and 30 of 199).
  The less busy fighting shows as translucency 3.6 vs 4.1 ms.
- **Next:** repackage with the `Sunglasses_01` table fix and measure again.
- **Gotcha:** don't leave Unreal Insights open between runs. Everything that
  starts meanwhile (packaging, the editor) records into the store. Close
  Insights before reopening the editor or packaging.

### Level-start black screen (2026-10-27)
**Revised 2026-10-28 (no pause; waits for the outfits).** User on the Deck:
"the black screen is too quick still, I see the player pop in from nowhere,
I see the weapon floating first then the player pops in".
- **Cause:** the Character Customizer hides each character while it loads
  the outfit on its own Delay/timers, then shows it. Paused, those don't run
  (latent actions and timers stop with the world), so the outfits only went
  on after the fade. The third trace has every `Set Apparel` about 1 s after
  each load. The gun is its own actor, so it showed alone.
- **Now:**
  - The game isn't paused; the player pawn's input is off instead
    (`DisableInput(this)` each black tick, `EnableInput` at the fade).
  - `SteadyFor` only counts while `IsSceneReady()`: the player and every
    awake, alive `AEnemyBase` is not hidden and has a skeletal mesh asset.
    Sleepers are skipped.
  - The outfits' own hitch then falls under the black.
  - `MaxBlackTime` is 4 s (was 3).
  - The AI and animation warm-up now also happens under the black.
- **Enemies held until the fade is complete (2026-10-28).** User: "complete
  the fade before activating any enemies"; "they moved on me before the fade
  is done". New `ULevelStartSubsystem` (`UWorldSubsystem`, `Gameplay/`) with
  `IsHolding()`, `SetHolding()` and a one-off `OnReleased` delegate.
  - **On:** in the player controller's `PostInitializeComponents` (curtain
    on, game world). That runs before the level's actors begin play, so the
    director's start-up group is held too.
  - **Off:** when the fade completes (`TickCurtain`), or in `BeginPlay` if no
    curtain was made.
  - **While on:**
    - `ABopisAIController::StartBehaviour` queues itself on `OnReleased`
      (`bWaitingForLevelStart`), so no StateTree runs and nobody moves.
    - `AEnemyBase::Tick` returns after the death check: no aim, turn, patrol,
      shoot or ally alert.
    - Alerts still register; reaction time and the ally-alert countdown wait.
  - Player input still returns as the fade starts.
- **Build note:** a lambda parameter named `Character` failed with C4458
  (shadows `AController::Character`), which Unreal builds treat as an error.
  Renamed it `Person`.
- The original description below is the 2026-10-27 version (paused).

**Why:** on the Deck, each level start climbed from 0 to 60 fps over about
2 s. The spawns aren't the cause, since reserves are built before the first
frame. It's the engine warming up: shaders (plus Proton's own pass) and texture
streaming. The user asked for a black screen ("2 seconds maybe").

**`AProjectBopisPlayerController`** (`BeginPlay`, for the local player):
- **The black:** a Slate `SImage` (`WhiteBrush` tinted black) at viewport
  Z-order 1000, so it covers the HUD too. The game is paused
  (`SetGamePaused`), so enemies don't act and input does nothing.
- **Timing:** an `FTSTicker` callback (`TickCurtain`) runs in real time, even
  while paused.
  - **Hold:** until frames have stayed at or under `SteadyFrameTime` (0.022 s,
    1/45) for `SteadyTime` (0.5 s) in a row, within `MinBlackTime` 0.5 s and
    `MaxBlackTime` 3 s.
  - **Long frames:** a long frame counts for 0.25 s at most, because the
    first frame's delta includes the load.
  - **Fade-in:** unpause, then fade the black out over `FadeInTime` 0.4 s and
    remove it.
- **Cleanup:** `EndPlay` removes the ticker and the black.
- **Restarts:** death restarts are level loads, so they get it too.
- **Turning it off:** `bLevelStartCurtain` on `BP_PlayerController`.
- **Watch for:** if part of the warm-up is game-thread work (AI or animation
  starting up), it happens after the unpause and may show as a dip during
  the fade-in.

### Controller aiming: stick turning and soft lock (2026-10-27)
**Why it was stiff.** The stick fed `AddControllerYaw/PitchInput` per frame:
degrees per frame, scaled by the legacy ×2.5 (`bEnableLegacyInputScales=True`
in `DefaultInput.ini`, pitch −2.5). So it ran slow, depended on the frame
rate, and was linear.

**New: `UGamepadAimComponent`** (`Gameplay/`), on `AProjectBopisCharacter` as
`GamepadAim`.
- **Stick turning (`ApplyStick`).** Degrees per **real** second
  (`FApp::GetDeltaTime`, so Focus doesn't slow aiming), set straight onto the
  control rotation; the camera manager still clamps pitch.
  - **Speeds:** `YawSpeed` 250, `PitchSpeed` 160, × `AimSpeedScale` 0.55
    while aiming.
  - **Response curve:** push^`ResponseExponent` (2).
  - **Boost:** `BoostYawSpeed` +180 after `BoostDelay` 0.25 s held hard
    sideways (|X| ≥ 0.9), ramping over `BoostRampTime` 0.3 s.
  - **Pitch sign:** the mapping negates Y, so up arrives as −1;
    `bInvertPitch` flips it.
  - **Mouse:** `LookInput` → `DoAim` is untouched.
- **Soft lock** (`bSoftLock`).
  - **Only when assisting:** the last look input came from the stick
    (`SetUsingGamepad`; the mouse's `LookInput` clears it), a gun is held,
    the player is alive and the wheel is shut.
  - **Targets:** alive, not asleep, within `MaxRange` 4000, in sight from the
    camera (ignoring both guns), and aimed at `TargetBone` `spine_03`.
  - **Snap** (`SnapToTarget`, from `DoAimStart`): onto the enemy nearest the
    crosshair within `SnapAngle` 12°, over `SnapTime` 0.12 s of real time.
    It turns the shortest way round.
  - **Slowdown:** within `SlowdownAngle` 6°, the stick speed is ×(1 −
    `SlowdownStrength` 0.5 × closeness).
  - **Follow:** within `FollowAngle` 6°, each tick (world time) the view
    turns `FollowStrength` 0.5 × the line of sight's angular rate. That rate
    is worked out from the two velocities, not last frame's direction, so
    the camera's own turning doesn't feed back.
- **User:** set any `Scalar` on the gamepad look mapping in `IMC_Default` to 1,
  since speeds now live in code. Keep the Dead Zone and Negate.
- **Mid-dive:** pulling LT snaps, as when standing. The dive's own framing
  overrides the aim's arm length and shoulder offset, so there's no shoulder-in.
  A magnifying gun's `ZoomedFOV` still applies mid-dive; the user kept it
  ("if it snaps already, its fine"). The fix, if wanted: `!bDodgeCamera` on the
  FOV branch of `UpdateCameraTransition`.
- **Tested in the editor (2026-10-27):** "autoaim works". The Deck is next.

### Encounter reserves: no building mid-fight (2026-10-27)
The Deck trace showed each replacement enemy costing ~8–12 ms in one frame
(the CC construction script + `Set Apparel`). User: "Still hitches on new
enemies"; "apply and run".
- **`AEncounterDirector`**:
  - At `BeginPlay`, after filling `MaxAlive`, it builds the rest of the
    fight **asleep** at its own location: `TotalEnemies − spawned`, or
    **`MaxReserves`** (20, new) for an endless fight, capped by
    `MaxReserves`.
  - `TrySpawnOne` pops a reserve and **`Wake`s** it on the spawn point,
    building only when none is left. The spawn code moved to
    **`BuildEnemy(Where, bAsleep)`**: a sleeper spawns `AlwaysSpawn` with
    `AutoPossessAI = Disabled`, set before `FinishSpawning`, so it gets no
    AI controller.
- **`AEnemyBase::Sleep`:**
  - hidden, actor collision off, actor tick off;
  - every ticking component's tick off, remembered in `SleepingTickers`;
  - the equipped gun hidden, since it's a separate attached actor.
- **`AEnemyBase::Wake(Where)`:**
  - teleport, then `HomeLocation` set to the spawn point;
  - shown, collision on, ticks restored, gun shown;
  - `SpawnDefaultController()`: possession starts the StateTree, via
    `ABopisAIController::OnPossess`.
- **Kept out of the fight:** `Alert` ignores sleepers (allies pass alerts by
  radius), and `FindSpot`'s ally spacing skips them. The other all-enemy
  loops are harmless: sight ignores allies, and the ally-down bark and
  grenade warning need an alerted enemy.
- **Setup unchanged:** nothing else references the director; triggers and
  events are untouched.
- **Cost:**
  - load ~10 ms per sleeper (Sandbox: 20 − 6 = 14, ~0.15 s);
  - memory ~1–3 MB each, estimated: shared assets aren't duplicated, only
    per-character components, animation instance and physics;
  - nothing per frame.
- **Later, for big levels:** build each arena's reserve on approach (an
  optional distance on the director, no new trigger), spread over frames,
  and free it after the arena.
- **No draw on waking (2026-11-12).** User: "When you activate the enemy via
  a encounter trigger, if they are nearby, you can hear them equip their
  weapons, giving away their presence."
  - **Why:** during `FinishSpawning`, `UWeaponHolderComponent::BeginPlay`
    equips the starting weapon, and `PlayEquipAnimation` starts the equip
    montage. `Sleep` turns the ticks off partway through it, and `Wake`
    turns them back on, so the montage finishes and `AnimNotify_WeaponSound`
    plays the `EquipSound` where the enemy appears. The director's reserves,
    the triggers' reserves and enemies built fresh all drew with the sound.
  - **Fix:** `AEnemyBase::ShouldSkipEquipAnimation()` returns true, so an
    enemy comes into play gun in hand. Enemies only ever equip their starting
    weapon: weapon switching is the player's, and pickups go to the player.
  - **Side effect:** firing waits on `IsEquipAnimating()`, so a woken enemy
    can shoot once its `ReactionTimeMin/Max` is up, with no draw first. Raise
    the reaction time if it's too quick.
  - Applied by the slum-level session ("Apply it yourself"); built 2026-11-12
    01:00. Not tested yet.

### CC clothing LOD fix (2026-10-27)
User: clothes "busted" on far enemies, alive or dead, only on the Deck.
- **Cause:** CC2 apparel follows the body by **leader pose**
  (`CharacterCustomizer` → `SetLeaderPoseComponent`), so it takes the
  body's LOD. The bodies and heads had **5** LODs; most apparel has **4**
  (126 of 183 CCMH meshes; 20 have 3; 33 have 5). At body LOD4 (603
  vertices), which drops bones, the clothes stay at their LOD3 and use bones
  the body no longer updates, so they stretch.
- **Why only the Deck:** at 800p, far characters reach LOD4; the Low tier's
  `r.SkeletalMeshLODBias 2` would push them there too.
- **Confirmed** with `r.SkeletalMeshLODBias` in play-in-editor: breaks at 4
  (shirt and pants), fine at 3.
- **Fix (user, editor):** LOD4 removed from `CCMH_Body_Male` and
  `CCMH_Body_Female`. Bridge check: 4 LODs each, LOD3 ~1,090 vertices,
  saved. Removed rather than given a far screen size, because the LOD bias
  would still reach it.
- **Body LOD3 removed too (2026-10-27).** The second Deck run showed `Chinos_01`
  (3 LODs) breaking at distance. The user set both bodies' Number of LODs to 3.
  Bridge check: Male 7,273 / 5,412 / 3,088 vertices, Female 7,241 / 5,367 /
  3,043, saved. All 20 three-LOD clothing pieces are covered now. A far enemy's
  body is LOD2 (about 3,000 vertices instead of about 1,090). That's small at
  6 enemies or 12 civilians, and the body is mostly under clothes.
- **Rule (the follower LOD limit):** every clothing piece needs at least as many
  LODs as the body (now 3). The sweep found 4 with fewer: `Bikini_01_Top` and
  `_Bottom` (2 LODs), male `Swim_Briefs_01` and female `Sports_Jersey_01` (1).
  Keep them out of NPC outfits, or fix the piece if one is ever needed.
  Raising Number of LODs doesn't restore authored LODs; it generates new ones
  from LOD0, which may lose the body-shape morphs. The originals (5 LODs) are
  in git at `6efc1724`.
- **Why only the Deck showed it:** the High preset brings character LODs in
  closer than Epic (the editor's setting).
- The bridge can't read `LODInfo` (bones to remove, screen sizes); counts
  come from `SkeletalMeshTools.get_lod_count` / `get_vertex_count`.

### Carried over from 2026-08-31
- `AllowStaticLighting` needs an editor restart and changes how every asset
  is lit; meshes need lightmap UVs (vendor content may lack a second UV
  channel; Unreal can generate them, quality varies); levels need relighting
  and a light build.
- **Policy 2026-10-09 (user): dynamic lights are allowed**, decided per case.
  Muzzle flashes and impacts read through emissive materials and particles; a
  per-shot point light only where it earns it, never shadow-casting.
- The 2002 setting suits it: fluorescent interiors, wet concrete and neon
  read on strong shapes and colour.

---

## Weapons: data, not code

Weapons are one class differentiated by data, not per-weapon custom firing
logic.

- Shared `AWeaponBase`, differentiated by fire mode, the bloom table, damage,
  range, zoom flag, ammo, and anim type.
- Shared ammo model rather than bespoke per-weapon reload logic.
- `UWeaponHolderComponent` built with a **configurable** carry capacity, not
  hardcoded to 2, since the carry limit is design-undecided.

### Projectile vs hitscan

**Direction change (user decision, 2026-10-08): every weapon becomes a
projectile weapon.** Bullets are hidden at normal speed and shown in slow
motion. Started: `BP_Cal45Bullet` (`Content/ThirdPerson/Blueprints/`, `cal45_Full`
mesh, decal `MI_Generic`) on `BP_DualPistols`. The other weapons are still
hitscan until the user converts them.

**Status 2026-10-09:**
- **Done:** items 1 (splash opt-in, default 0), 4 (`SetSourceWeapon` →
  `GetDamageAtDistance` from the spawn point; hits use `ApplyPointDamage`) and 5
  (`bShowOnlyInSlowMotion`, threshold 0.9, `bKeepEffectsVisible` on).
- **Speeds:** the user preferred **9,000 cm/s** over 40–90k, so the rounds read
  in bullet time.
- **Radius:** 1 on both bullet BPs.
- **Still to do:** convert the remaining weapons (single pistol, shotguns —
  pellets as projectiles — battle rifle).

**Original backlog list** — `AProjectileBase` defaults predated this decision:
1. **Fragmentation is on for every round.** The C++ default is 150 cm radius,
   10 damage, swept on every hit with no skip. Make it opt-in: defaults 0, skip
   when 0. `BP_RifleProjectile` relies on the defaults today.
2. **Speed default 3000 cm/s (30 m/s).** Bullets want realistic per-BP speeds:
   .45 ≈ 25,000 cm/s; rifles 70,000–90,000.
3. **Collision sphere radius 5.** Bullets want ≈1. The visual mesh should be
   *NoCollision*.
4. **Damage falloff exists only on the hitscan path.** Projectile pellets deal
   flat damage. The weapon should pass `FalloffStartRange`/`EndRange`/min
   fraction to the projectile at spawn, measured from the spawn point.
5. **Visibility rule.** `bShowOnlyInSlowMotion` + `SlowMotionThreshold`
   on the projectile:
   - visual components hidden while `GetActorTimeDilation()` ≥ threshold;
   - collision is never touched;
   - needs no link to the future bullet-time code, which slows the world and
     keeps the player at normal speed via `CustomTimeDilation`;
   - testable now with `slomo`.

   Open: whether tracers also hide at normal speed.

Previously: `AProjectileBase` (real movement + collision + on-hit damage) was
assigned to the **close-range rifle** as a test bed; pistol and battle rifle
were hitscan.

**Setting change note:** the original reason for a projectile here — a
coilgun firing fragmenting rounds — is discarded with the 2098 premise. The
system is kept because it works and because 2002 has obvious uses for it
(grenades, thrown weapons); which weapon, if any, uses it is a design
decision. Until that lands the configuration below stays so the system
keeps getting exercised.

On-hit behaviour is a small-radius damage burst centred on the impact point
rather than a single point-damage hit.

Projectile defaults: 3000 u/s (~30 m/s, watchable and dodgeable at 25m
range), gravity disabled, 5s lifespan, 150-unit burst radius at 10 damage.

**Spawn origin:** projectiles spawn at `TraceStart` — the deprojected
crosshair point, the same origin the hitscan trace uses. This makes projectile
and hitscan weapons agree exactly on where a shot goes, applies bloom
identically to both, and removes the weapon's grip orientation from the
trajectory entirely. An earlier muzzle-socket spawn was reverted: the weapon
mesh's local axes are not reliably the barrel axis, and deriving direction
from the actor transform produced shots 40+cm off-axis.

**Self-collision:** projectiles must never hit their firer. A one-way
`IgnoreActorWhenMoving` is **not sufficient** — both sides sweep, so the other
actor's movement can still generate the blocking hit. `AProjectileBase` keeps
an explicit `IgnoredActors` list, ignores in both directions, and is told who
to ignore explicitly by the weapon at spawn rather than inferring from
`Instigator`/`Owner`. `OnHit` returns before `Destroy()` for ignored actors,
so a stray self-hit doesn't consume the round.

### Impact effects — per surface (2026-10-09)

Every hit, hitscan or projectile, spawns a **Niagara burst + a bullet-hole
decal chosen by the physical surface struck**. User-confirmed in PIE.

- **Data:** `UImpactEffectsData` (`UDataAsset`, `Weapons/ImpactEffectsData.h`)
  - `Surfaces`: `TMap<EPhysicalSurface, FImpactEffect>`;
  - `Default`: used for unlisted surfaces and hits with no physical material;
  - `DecalLifeSpan` 10.
  - `FImpactEffect`: `System` (Niagara), `Decal` (material), `DecalSize` (5,5,5).
    Either part may be empty.
- **Spawn:** `SpawnImpact(WorldContext, Hit)`. `GetSurfaceType(Hit)`, then
  `SpawnSystemAtLocation` at `ImpactPoint`, rotated to `ImpactNormal`,
  **pooled** (`ENCPoolMethod::AutoRelease`). The decal gets
  `SetFadeScreenSize(0)` as before.
- **Wiring:**
  - `AWeaponBase::ImpactEffects` (`Weapon|Impact`, `GetImpactEffects()`).
  - Hitscan sets `bReturnPhysicalMaterial` on the trace.
  - Projectiles set `bReturnMaterialOnMove` on the collision sphere and use
    the **source weapon's** asset.
  - The old `HitDecalMaterial` (weapon and projectile) is now only the
    fallback when no asset is set.
- **Modules:** `Niagara` and `PhysicsCore` added to `ProjectBopis.Build.cs`.
- **Surface types:** `DefaultEngine.ini` → `[/Script/Engine.PhysicsSettings]`,
  SurfaceType1–24 named to match the `ImpactsVFXVol1` physical materials:
  Dirt, Rock, Sand, Water, Glass, Cloth, Metal, Wood, Grass, Carpet, Concrete,
  Snow, Tile, Asphalt, Brick, Cardboard, Clay, Plastic, Electronics, Sheetrock,
  Plaster, Leaves, Blood, Rubber. The pack's Rubber material was set to
  SurfaceType24.
- **Scalability:** `ImpactsVFXVol1/Niagara/NFX_Impact` is an effect type
  (cull distance 5000, max 40 instances, distance significance) assigned to
  all 26 `NS_Impact*` systems.
- **Asset:** `ThirdPerson/Blueprints/DA_ImpactEffects`, set on all six weapon
  BPs.
  - Each surface uses its matching `NS_Impact*` and the `_1` variant of the
    nearest `UWC_Bullet_Holes` folder.
  - Rubber uses the Plastic burst, because the pack has none.
  - Water, Glass, Snow, Leaves and Blood are burst only. The glass holes are
    mesh decals, and decals on skinned characters look wrong.
  - `Default` is the Concrete burst + `MI_Generic_1`.
- **Level side:** a surface reacts only once its material (or instance) has a
  **Phys Material**. Otherwise it gets `Default`.
- **Characters (2026-10-24):** the Mesh of `BP_EnemyBase` and
  `BP_PlayerCharacter` has **Phys Material Override = `ImpactsVFXVol1/…/Blood`**
  (SurfaceType23, friction 0.7, restitution 0.3); the CC children inherit it.
  A component override reaches every physics-asset body (engine:
  `FBodyInstance::GetSimplePhysicalMaterial` — body override > component
  override > body setup > material > default). So a hit on a person plays the
  Blood entry (`NS_ImpactBlood`, no decal, no sound yet; **Scale 0.25**
  as read from the asset 2026-11-08 (it was 0.5, user 2026-10-24: "scale
  the blood particles down") × the asset's `EffectScale` 1.0; tune it there
  live in PIE). Before, no character
  had a physical material: body hits got `Default` (concrete burst +
  `MI_Generic_1`), and the hole projected onto every CC piece (body, head,
  clothes all receive decals). Safety net in code: `SpawnImpact` never spawns a
  decal on an `ACharacter`. Set through the bridge (object reference →
  restart before PIE); verified live on `BP_Enemy_CC` and `BP_Player_CC`.
- **`NS_ImpactBlood`, trimmed by the user (2026-10-24).** Size: the DA
  Scale only scales the component, which this system's sprite sizes
  ignore, so the user cut emitters/modules in the Niagara editor instead
  (Blood's DA Scale stays 0.5). **Floating chunks:** BloodChunks1 froze at
  the hit height, on an invisible copy of the floor raised by that height
  (slopes too). Cause: the emitter simulated in **Local Space**, and its
  Collision module put particles in the wrong space; **Local Space off**
  fixed it (user-confirmed). Collision Type is **Distance Field**, which
  ignores skinned meshes, so chunks drop through people. Things tried and
  ruled out on the way: a fixed small collision radius, and a "Debris"
  trace channel with CPU ray-trace collision (built, then rolled back
  entirely: config, Blueprint responses and docs). **Gotcha:** a Niagara
  emitter with collision that behaves as if the world is offset by the
  spawn point → check Local Space first.
- **Hit and near-miss sounds (2026-10-24, user: "we have the assets, just
  need the system").** Pack: `Real_Recorded_Guns/Cues/Bullet_Imacts_Flybys`
  (one wave per cue, no attenuation of their own).
  - **Hits:** `FImpactEffect::Sound` + **`SoundVariants`**, one picked at
    random (`PickSound`, like the decal pool). A character hit on a bone in
    **`HeadBones`** (`head`; both CC physics assets have that body) plays
    one of **`HeadshotSounds`** instead. All impact sounds use
    **`SoundAttenuation`** = `/Game/Audio/Weapons/ATT_BulletImpact`
    (duplicate of `ATT_WeaponFoley`: full within 600 cm, silent by 3600)
    at **`SoundVolume`**.
  - **Mapping** (8 variations each, flesh 10): Concrete/Asphalt/Brick/
    Plaster/Default → Concrete; Rock/Tile → Rocks; Dirt/Sand → Dirt; Metal →
    Metal_hard; Plastic/Electronics → Metal_light; Wood → Wood_Hard;
    Cardboard/Sheetrock → Wood_Light; Cloth/Carpet/Clay/Rubber → Mud; Glass
    → Glass_Close; Grass/Leaves → Grass; Snow; Water; Blood → Body_Flesh.
    Unused for now: Body_armor (a future armoured enemy), Glass_far.
  - **Near misses:** `UImpactEffectsData::PlayNearMiss(From, To, Shooter,
    HitActor)`, called from `AWeaponBase::FireHitscan` after every round's
    trace. It takes the point of the round's path nearest the player's head
    (`GetPawnViewLocation`); only if the round got past him (not stopped
    short, not started beside him), wasn't his, didn't hit him, and passed
    within **`NearMissRadius`** 250 cm. Plays one of **`NearMissSounds`**
    (10 flybys) there, so it's directional, at **`NearMissVolume`**, at most
    once per **`NearMissMinInterval`** 0.12 s (platform time, shared by every
    weapon), so bursts and shotgun pellets don't stack. Hitscan only; rockets
    and grenades make none.
  - *(Tested by the user 2026-10-24: "sounds work".)*

**Exaggeration pass (2026-10-09, user-confirmed in PIE).** The goal is
John Woo-scale hits.
- `FImpactEffect` gains:
  - `ExtraSystems`: Niagara layers spawned with the main burst;
  - `Scale`: per surface;
  - `DecalVariants`: randomly picked together with `Decal`;
  - `Sound`: `PlaySoundAtLocation`, which follows Focus's global pitch drop.
- `UImpactEffectsData::EffectScale` multiplies every burst's scale.
- Decals get a **random roll** around the normal.
- The decal pool is a `TInlineAllocator<8>` local, so there's no heap
  allocation per hit.

**Data:**
- `EffectScale` **1.5**, cut to **1.0** on 2026-11-01 for Deck performance
  (see *Seventh Deck trace*).
- `DecalVariants` cover every `UWC_Bullet_Holes` variant in each folder: 10
  for Wood, Concrete, Ceramics and Bricks, 5 elsewhere.
- Per-surface `Scale` is 1, `ExtraSystems` is empty, and there are no sounds.

**Open:**
- **Impact sounds:** no bullet-impact assets in the project yet. The only
  candidate is `Knife_ImpactSurface_Cue`; `ProjectileImpact_att` is the
  attenuation.
- **Boosted Niagara copies as layers:** duplicate the `NS_Impact*` systems into
  our own folder and raise counts, velocity and lifetime. Never edit the pack.
- `ExtraSystems` is Niagara-only. The weapon pack's Cascade
  `P_Impact_*_Large_01` effects would need it widened to `UFXSystemAsset`.
- Bigger impacts during Focus.

**`NS_ImpactPaper` (2026-11-06):** falling sheets for paper hits ("slowly
dropping paper like in John Woo films"). All in `/Game/ThirdPerson/FX`; the
pack isn't touched.
- **On posters, not as a surface** ("use the wall's impact and sound"). Shots
  go through a poster and hit the wall, which keeps its burst, sound and hole. In
  `SpawnImpact`, unless the hit is on a character, a short trace on `ECC_Paper`
  (`ECC_GameTraceChannel2`), 10 cm out from the hit and 2 cm in, asks whether a
  poster is there. If so, `PaperBurst` goes off too.
- **Collision:** the `Paper` trace channel ignores everything by default. The
  `PosterPaper` preset (query only) ignores every channel except `Paper`, so it
  doesn't affect shots, pawns, cameras or the nav mesh. The 300 posters use it, with
  `bUseDefaultCollision` off, or the preset is ignored.
- **Limits on `DA_ImpactEffects`:** `PaperBurst` is `NS_ImpactPaper`.
  `PaperMinInterval` 0.2 game seconds: a magazine spreads its paper over the burst,
  and a shotgun's pellets throw one burst.
- **`EFT_ImpactPaper`:** a copy of `EFT_Impacts` with 10 instances (total and per
  system). Paper lives 5–8 s, and in the shared 32 it could crowd out wall impacts.
- Built and checked by trace and by reading the saved settings. Not yet seen in play.
- **Two variations (user, 2026-11-06):** "I want bits of the poster, not actual
  paper. We can have 2 variations, one is for actualy stacks of paper and another
  for just bits." `NS_ImpactPaper` stays as whole sheets for stacks of paper; none
  are in a level yet, so nothing throws it once `PaperBurst` moves to the bits.
- **`NS_ImpactPosterBits`:** a copy of `NS_ImpactPaper` with `M_ImpactPosterBits`
  and `T_ImpactPosterBits`: scraps cut from the poster images, torn to white at
  the edge, plain backs. Four scraps of 16 frames each, so a scrap hands over to the
  next at the moment it's edge-on. `ArtSource/VFX/Paper/ExportPosterImages_ue.py`,
  then `RenderPosterBitsFlipbook.py`; run both again if the images change.
- **Bits sizes:** "the clothes one is the most similar in terms of size". `NS_ImpactCloth`
  has Sprite Size 1–10 and about 13 chips a hit (8 x 0.1–1 chunks, 8 x 0.1–2 fleks), which
  fill about the same share of their frame as these scraps. So Sprite Size 1–10,
  Spawn Count 8–16, Lifetime 4–6; the rest as in the table above.

**How a hit picks its surface (2026-11-06):** shots and projectiles query simple
collision, so the order is the body's `PhysMaterialOverride`, the mesh body setup's
physical material, then the material: material slot 0, or each triangle's own
material on a complex-as-simple mesh. A material instance's `PhysMaterial` counts
only with `bOverridePhysMaterial` on; otherwise it reports its parent's. Footsteps
read the same surfaces.

**`Lvl_BackAlleys_Arena` surfaces (2026-11-06):** 45 material instances corrected, read back
from disk. The earlier surface pass had not ticked the override.
- **Override ticked, surface as already set:** `MI_wooden_part_01` (274 terrace
  planks), the `MI_wood*` and `MI_wooden_beam_01` roof beams and awning frames, metal
  doors, rails, shutters, AC units and pipes, `MI_Glass_A_001` (53 windows), barrels
  (Plastic), tarps (Cloth), `MI_BackAlleys_Ground` (Asphalt) and
  `MI_BackAlleys_Interior` (Plaster).
- **Surface changed, judged from the textures:** balconies and the stall front to
  Metal (were Concrete), `MI_Window_02` and `MI_Windows_02` to Metal (were Glass),
  `MI_Slate_01` to Metal and `MI_MainBorderBright_01` to Concrete (had none, so Brick),
  meter boxes to Electronics (were Metal), `MI_Windows_grill_01` to Metal.
- **By piece:** the 8 gallery pillars, Concrete through `phys`, as their material is
  shared with the street lamps.
- **Left:** `MI_PrototypeGrid_Gray` on 98 lids and spawn-door cubes (no surface, so
  `Default`, a concrete burst), and 374 other pack instances with the same flaw that this
  level doesn't use.
- `T_ImpactPaper`: 1024, 8 x 8, one seamless tumble of three turns, rendered by
  `ArtSource/VFX/Paper/RenderPaperFlipbook.py`. 64 frames because Focus plays
  them at 0.3x, and 16 would step visibly.
- `M_ImpactPaper`: a copy of `M_Fleks4` with that sheet, translucent and unlit, so
  the shading is baked into the frames. Brightness is `Unlit Brightness` (0.25).
- `NS_ImpactPaper`: a copy of `NS_ImpactLeaves`. By script: `LeafChunks1`'s
  renderer gets the material and Sub Image Size 8 x 8. Python and the bridge
  can't change module values, so those are set in the Niagara editor. First guesses,
  for the user to tune live:

  | Module | Input | Leaves | Paper |
  |---|---|---|---|
  | Spawn Burst Instantaneous | Spawn Count | 10–20 | 5–9 |
  | Initialize Particle | Lifetime | 4–6 | 5–8 |
  | Initialize Particle | Sprite Size | 1–20 | 20–40 |
  | Add Velocity | Velocity min | 10, -50, -50 | 30, -60, 0 |
  | Add Velocity | Velocity max | 100, 50, -50 | 140, 60, 80 |
  | Drag | Drag | 0.75–1.5 | 1.5–2.5 |
  | Drag | Drag, Evaluation Type | Every Frame | Spawn Only |
  | Curl Noise Force | Noise Strength, multiply A | 1000 | 250 |
  | Set Variables | Particles.SpriteRotationRate | -0.5–0.5 | -0.15–0.15 |
  | Sub UV Animation | Mode | Random | Infinite |
  | Sub UV Animation | Start / End Frame | 2 / 5 | 0 / 63 |
  | Sub UV Animation | Sub UV Play Rate | not used | 0.28 |
  | Sub UV Animation | SubUV Start Time Offset | 0 | Random Range Float, 0–3.6 |

  The effect keeps the pack's version 2.0 of the module, whose frame is
  `Lerp(Start, End, FMod(PlayRate * (Age + Offset), 1))`. So the play rate is loops
  per second (0.28 is 18 frames a second), and the offset is in seconds (one loop
  is 3.6 s, so that range gives each sheet a random start). Frames Per Second and
  Random Start Frame only exist from version 2.1.
  Plus: `LeafBase` and `LeafSmoke` switched off. Gravity stays at -75, which with
  that drag falls at about 30–50 cm/s.
- **Limits:** the sheet fills about 65 % of its frame, so a 46 cm sprite is a full A4
  page. Sprites face the camera, so a landed sheet stands upright and keeps
  flipping until it fades. The emitter is in local space, with X along the hit
  normal and Z up on a wall, so its directions should only be right on walls.

### Weapon sounds (2026-10-23)

One path for every sound a gun makes. **The animation marks when, the weapon
says which sound, the weapon plays it.**

- **`EWeaponSound`:** Fire, DryFire, MagOut, MagIn, Chamber (slide/bolt),
  RoundIn (one shell / speedloader), Pump, Equip. Each weapon BP has a slot
  per event under **Weapon|Sounds** (`FireSound`, `DryFireSound`,
  `MagOutSound` …); an empty slot is silent.
- **`AWeaponBase::PlayWeaponSound(Sound, bOffhand)`** spawns the slot's cue
  attached to the gun's mesh (the off-hand mesh for duals): shots and clicks
  from the `Muzzle` socket, handling from the mesh root. Attached to the gun
  = owned by the gun, so a cue's *limit to owner* concurrency counts per gun.
  **Since 2026-10-26** (the feedback standard, *Adding a weapon*): `Fire()`
  calls it only for guns **without** a `FireAnimation`; a gun with one sounds
  its shot from a `Fire` Weapon Sound notify on that animation. The pack fire
  animations' own gunshot notifies were deleted earlier, so `Fire_Pistol_W`,
  `Fire_SniperRifle_W` and `Fire_Shotgun_NoDelay` each need a `Fire` notify.
- **`UAnimNotify_WeaponSound`** ("Weapon Sound" in the notify menu): `Sound`
  + `bOffhand`. On a character montage it plays on the character's equipped
  weapon; on a gun's own animation, on that gun (and the hand whose mesh is
  playing it). So one montage serves every gun of that anim type: the
  revolver maps Mag Out / Mag In / Chamber to open / speedloader / close, the
  launcher to open / insert / close. Silent in the animation editor preview
  (no gun in hand).
  - Placed: `AM_Pistol_Reload` (+`_Offhand`, Offhand ticked), `AM_Rifle_Reload`:
    Mag Out, Mag In, Chamber. `AM_Shotgun_Reload`: Round In in the Loop
    section. `AM_Pistol_Equip` (+`_Offhand`), `AM_Rifle_Equip`: Equip.
    `Fire_Shotgun_NoDelay` (weapon anim): Pump, replacing the pack's
    `Shotgun_Reload_Cue` notify.
  - Quick reloads (dive 3×, roll) reuse the montages, so the notifies come
    along bunched; whether to skip them at speed is undecided (user wants
    to hear it first).
- **Shared assets, `/Game/Audio/Weapons/`:** `ATT_Gunshot` — logarithmic,
  full to 10 m, silent at 80 m, LPF to 3 kHz by 60 m, non-spatialized
  inside 1–3 m (own gun doesn't flip ears), reverb send on; `ATT_WeaponFoley`
  — full to 2 m, silent at 15 m. Both copied from the pack's
  `WeaponShot_att` (the bridge can't create sound assets from scratch).
  Gunshot cues (6 MWS + 2 Real_Recorded + the `PistolA_Fire02` wave) and the
  explosion use `ATT_Gunshot`; gunshots override concurrency to **8 per
  owner, stop oldest, 0.25 s steal fade** (was the pack's 16 global /
  prevent new — the cause of dropped shots; a first pass at 4 voices with a
  0.05 s fade chopped the 2.7 s tails audibly on fast guns). Handling cues
  (28), shell drops, bounce, pickups use `ATT_WeaponFoley` — inner radius
  **500** (the camera sits 3–4 m behind the gun, so the player's own
  handling stays at full volume; at 200 it changed with camera distance),
  silent at 18 m; the pump rack 2 per owner.
- **Picks:** pistols share `PistolA_Fire_Cue` + MWS eject/insert/raise + RRG
  `Pistol_01` cock; revolver and MAC-11 all RRG; rifles MWS reload/insert/raise
  + RRG cock; launcher RRG flare-gun open/insert/close; shotguns MWS in/rack/
  raise. Dry fire everywhere = RRG `Revolver_Hammer_Hit_Cue` (no pack has a
  per-gun click). Variants (`_2`, `_3`) unused; pack loudness unmatched; no
  Weapons sound class yet (nothing in the project to duplicate one from).
- **Gotchas:** sound waves have no `bOverrideAttenuation` (cues do);
  the bridge can't read `Notifies` on montages — verify by parsing the
  export table (scratchpad `notifycount.js`) or in the editor; the first
  PIE after filling the slots and placing the notifies played no handling
  sounds although everything was saved — an editor restart fixed it, cause
  unknown. "Replace with" on an existing Play Sound notify logs a harmless
  `Type mismatch in Sound` (its sound asset vs our event enum).
- **User's tuning (not Claude's):** notify timing on the montages, the 3×
  quick-reload bunching, pack loudness. The weapon models are to be
  replaced later, so no further asset polish now.

### Footsteps (2026-10-23)

Surface-aware steps for everyone on `ABP_Player`, driven by the notifies the
Lyra clips already carry.

- **Detection:** every Lyra locomotion clip (walk, jog, strafes, crouch
  walks, the Kamz pack) has `FootPlant_Left` / `FootPlant_Right` name
  notifies (no class); the engine calls `AnimNotify_<Name>` on the
  AnimInstance for those, so `UProjectBopisAnimInstance::AnimNotify_FootPlant_Left/Right`
  → `OnFootPlant` → `ABopisCharacterBase::PlayFootstep(bLeft)`. Gated to on
  the ground, moving (`Speed > StationarySpeed`), not `bShootdodging`: idles,
  turns in place, the dive's legs and the prone poses carry plants too.
  `MDT_Mannequin` maps the two names, so the blade's mirrored legs step
  correctly. The shotgun pack's start clips have none (fine — they're the
  dive's run-up).
- **Surface:** `PlayFootstep` traces 40 cm down (`FootstepTraceDistance`)
  from `foot_l` / `foot_r` (from 10 cm above the sole — on a step up the foot
  is already inside the ground), `bReturnPhysicalMaterial`, Visibility. No
  hit = no step (a foot over an edge). Skipped while `bIsRagdoll`.
- **`UFootstepEffectsData`** (`Gameplay/`, modelled on `UImpactEffectsData`):
  `Surfaces` map `EPhysicalSurface` → `FFootstepEffect` {`Sounds` (random,
  never the same twice running — the character keeps `LastFootstepSound`),
  optional `Dust` Niagara, `Volume`}, `Default`, gait volumes (`WalkVolume`
  0.6 at ≤ `WalkSpeed` 250, `JogVolume` 1 at ≥ `JogSpeed` 500, blended;
  `CrouchVolume` 0.4), `VolumeScale`. Played with `PlaySoundAtLocation` at
  the hit point **with the character as owning actor**, so the cues'
  per-owner limit counts per character.
- **Assets:** `DA_FootstepEffects` (`ThirdPerson/Blueprints/`, set on
  `BP_PlayerCharacter` and `BP_EnemyBase`; CC children inherit) from the
  **Footstep_Casual** pack (12 sets, 10–14 variations each). Mapping:
  (user's tuning 2026-10-23 — the pack's Concrete set is too high-pitched
  for most floors, so Stone is the workhorse and Concrete is kept for the
  genuinely bright surfaces): **Default, Concrete, Asphalt, Brick, Plaster,
  Sheetrock, Rock → Stone**; **Tile, Glass → Concrete**; Dirt/Clay → Earth;
  Grass/Leaves → Grass; **Wood, Cardboard, Carpet, Cloth, Rubber, Plastic →
  Low Wood**; Metal/Electronics → Metal; Sand; Snow; Water/Blood → Water.
  The pack's Mud, Normal Wood and Low Metal sets are unused. `/Game/Audio/Footsteps/ATT_Footstep`:
  full to 3 m, silent at 25 m, no LPF; all 145 cues on it, **2 per owner,
  stop oldest**.
- **Physical materials:** the blockout materials carry none, so every floor
  is the Default until level materials get one. **The set to assign is the
  ImpactsVFXVol1 pack's `Materials/Physical_Materials/<Name>`** — one per
  surface, all 24 verified against the project's surface table (the table
  was derived from them). No project copies needed.
  - **A footstep patch without replacing the floor:** a Blocking Volume over
    the area, top ~1 cm above the floor, collision Custom = WorldStatic,
    everything Ignore except **Visibility Block**, Phys Material Override =
    the surface's physical material. The foot trace (Visibility) hits it
    first; pawns pass through; bullets hitting that floor get the same
    surface, which is right. Cleaner later: a dedicated `Footstep` trace
    channel + a `BP_FootstepArea` volume that blocks only that channel.
- **Thuds (2026-10-23):** heavier ground contacts go through the same data.
  `UFootstepEffectsData::PlayThud` = the surface's step at a given volume,
  with `BodyThud` (CC's `Landing_Cue`, on `ATT_Footstep`) layered under it
  for body contacts. `ABopisCharacterBase::PlayGroundThud(Bone, trace,
  volume, bBody)` traces from the bone like a step. Three callers:
  - **Dive landing:** `UShootdodgeComponent::NotifyLanded` →
    `PlayDiveLandingThud` (from `ThudBone` = `pelvis`, 100 cm,
    `DiveLandingVolume` — C++ default 1.5, **3 on the asset**, body).
  - **Roll:** `URollComponent::TickComponent` once the montage passes
    `RollThudAt` (0.2) → `PlayRollThud` (`RollVolume` — default 1.0, **2 on
    the asset**, body); reset per roll like the roll's Focus.
  - **Fall onto the feet:** `ABopisCharacterBase::Landed` →
    `PlayFallThud(-Velocity.Z)` (the velocity is still the fall's at that
    point) → `FallVolume`: silent below `FallLandingMinSpeed` 300, half of
    `FallLandingVolume` (default 1.2, **3 on the asset**) there, full at
    `FallLandingFullSpeed` 1000 (a normal jump lands at ~600–900). Enemies
    too. Skipped when `LandsOnTheBody()` — the player's override returns
    true mid-dive, so the dive's own thud isn't doubled.
- **Landing puff — DROPPED (2026-11-23; user: "drop the puff altogether, looks
  bad, we just sell it with a grunt and impact sound").** `NS_LandingPuff`
  deleted, `DA_FootstepEffects` cleared, and the puff C++ (`LandingPuff`,
  `SpawnLandingPuff`, `LandingPuffScale`, `PlayGroundThud`'s `bLandingPuff`)
  taken out again. Kept below as the record of what was tried; don't
  reintroduce a dive-landing particle.
- **Dive landing grunt (2026-11-23, replaces the puff):**
  `ABopisCharacterBase::DiveLandingGrunt` (+ `DiveLandingGruntVolume` 1.0),
  per Blueprint (EditDefaultsOnly, `Footsteps`). `PlayDiveLandingThud` plays
  it after the thud with `SpawnSoundAttached` on the mesh, so it follows the
  landing slide; not while ragdolled. Empty: silent (enemies, unless given
  one). For variety, a Sound Cue with a Random node. **Set on
  `BP_PlayerCharacter`: `/Game/Dialog/Tagalog/Hurt/Ranz_Hurt_01`** (2026-12-01,
  user: "Use Ranz Hurt 1"). It was `/Game/Audio/Pained_Grunt`, whose source
  .wav holds two grunts (0.05–0.65 s and 0.80–1.45 s), so it sounded twice
  ("The landing grunt from the player plays twice"); the code plays it once.
  `Pained_Grunt` was then deleted (user: "remove the double grunt clip, only
  use the hurt folder clips"); `ThugTest_BarkSet`'s Hurt lines are
  `Ranz_Hurt_01`–`05`. Grunts come from `/Game/Dialog/Tagalog/Hurt/` only.
  History of the puff:
- **Landing puff (2026-11-23; user: "can we add a puff on shootdodge landing?"):**
  `FFootstepEffect::LandingPuff` (Niagara, per surface; empty falls back to
  `Default`'s). `PlayDiveLandingThud` passes `bLandingPuff` to
  `PlayGroundThud`, which calls `UFootstepEffectsData::SpawnLandingPuff` at
  the same ground hit as the thud, oriented to the hit normal (X up), scaled
  by `LandingPuffScale` (1.0). Dive landing only, enemies too; rolls and
  falls don't puff.
  - **`NS_LandingPuff`** (`/Game/ThirdPerson/FX`, a bridge copy of
    `NS_ImpactDirt`; the pack isn't touched) is `Default`'s `LandingPuff` on
    `DA_FootstepEffects` (it replaced the user's test `NS_ImpactConcrete`).
  - As copied it's a bullet hit: 7 emitters. `DirtBase` (`M_DustCloud`, a
    0.2 s flash) and `DirtSmoke` (`M_Smoke1`, **1** sprite of 100 cm, 2–4 s,
    shot 650–750 cm/s along X = the ground normal, drag 8, +200 Z
    acceleration) make dust; `DirtBurst`, `DirtDebris`, `DirtSplash`,
    `DustChunks`, `DustChunks001` are the spray. On the ground that's an
    ~80 cm column, not a puff. User: "scale is off, should be tighter".
  - Module values can't be set by script (only renderer settings), so the
    reshaping is the user's, in the Niagara editor: spray emitters off;
    `DirtSmoke` Spawn Count 1 → 6, velocity Min (0, -250, -250) / Max
    (40, 250, 250) so it spreads flat (Y/Z lie along the ground), Sprite
    Size 100 → 50, Acceleration Z 200 → 40.
  - Works (user), "needs to be even smaller": "revert all the settings, just
    change the scale to 0.25". The emitter values stay as above;
    `LandingPuffScale` is **0.05** on `DA_FootstepEffects` (0.25, then "0.05"; bridge, saved). Below the property's `ClampMin` 0.1, which only the Details panel enforces: an edit there clamps it back to 0.1.
  - Values read headless: T3D export, then
    `RapidIterationParameters` decoded (offset + little-endian floats).
  - User-tested 2026-10-23 ("thuds work"); the volumes above are the user's
    tuning (steps stay at walk 0.6 / jog 1 / crouch 0.4, scale 1).
- Later: the player's jog as AI noise.

### Weapon wheel (2026-10-23)

**Slots since 2026-10-26** (user: "Rifles are on selection 5 on the weapon
wheel and keys"; "move snipers to 6"): 1 free (melee; **since 2026-10-31 the
G-key Grenade/Melee switcher**, see *Melee and the G key*), 2 pistols, 3
shotguns, 4 SMGs (the MAC pair), 5 rifles (`BP_CloseRangeRifle`, was 4), 6
snipers (`BP_BattleRifle`, was 5). Six segments, six keys, unchanged. **The
grenade launcher is out of the game for now** (user: "I just did not want
them in the game. I might put them back later") — nothing hands it out (no
loadout, no placed pickup in `Lvl_Sandbox`/`Lvl_Linear`, no AI pool; only the
vendor's `MilitaryWeapSilver/Showcase.umap` has one). Its Blueprints, pickups,
round, `LauncherGrenade` ammo and code are kept; it still says slot 6, so
choose its slot if it comes back. Hand grenades are unaffected. **Tested
(user, 2026-10-26): "slots work".**

A GTA V-style radial picker (user's spec, 2026-10-23): a fixed ring of
segments, **one per weapon type (`WeaponSlot` 1–6), counter-clockwise from
the top**; each shows the type's current weapon. While it's open **combat
input and the camera are blocked, the crosshair hides, and time runs slow; movement
stays free** (camera lock + hidden crosshair: user, 2026-10-24 — "they can cheese the
game because of the dilation"). *(Tested by the user 2026-10-24; only the `IA_WeaponWheelCycle` mapping is left.)* *(The first version had one
segment per carried weapon; replaced the same day.)*

- **Keyboard (key mode):** a number key brings the wheel up with that type
  highlighted and it **stays up until the fire click**; more keys move the
  highlight; the same type again — or the first press on the type of the gun
  in hand — steps to the type's next weapon (pistol → duals → revolver). The
  click equips the highlighted weapon and closes (no shot). The camera holds
  still (2026-10-24). `Holder->SelectSlot` is no longer called from the keys.
- **Pad / held key (pointer mode):** held open, look input steers a pointer,
  the cycle action steps the hovered type, release equips.

- **`UWeaponWheelWidget`** (`UI/`, on `UPlayerHUDElementWidget`) is logic
  only; **the look is `/Game/UI/WBP_WeaponWheel`**, built in the designer
  (2026-10-24, the user wanted to design it — the first versions were drawn
  in code with `NativePaint`). On initialise the class finds its widgets
  **by name** (`GetWidgetFromName`, every one optional) and pushes state into
  them while open: `Segment_0..5` (Image) tinted by state (`HoverColor`,
  `EquippedColor`, `SegmentColor`, `EmptyColor` for a type with nothing
  carried); `Icon_0..5` (Image) set to the type's current weapon's **`Icon`**
  (`AWeaponBase`, Weapon|UI) at **the texture's own proportions**, hidden
  when empty. **Every icon one height, set by the handguns** (2026-10-26,
  user: "allow the weapons to go out of the section BUT, keep the handgun to
  fit nicely in the frame, then use that scale with everything else like
  before"). `RefreshWidgets` takes the carried weapons of `HandgunSlot` (2)
  and, for each icon, **`FitIconHeight(Index, Aspect)`**: the tallest icon
  centred on the wedge's spot (`Radius` on its centre line,
  `GetSegmentAngleDegrees`) whose corners stay inside `RingOuterRadius` and
  between the wedge's edges (cross products), with its nearest point outside
  `RingInnerRadius`, all by `IconMargin` (6). A halving search to half a
  pixel. The smallest result × **`HandgunFill`** (0.8) is
  `SharedIconHeight` for every icon at its own proportions. Long guns may
  run past their wedge. Every carried handgun counts, so cycling them doesn't
  resize; with none carried, the last height holds (40 to start).
  Expected: handguns about 55 px tall, rifles about 190 px wide.
  *History:* 10-24, a shared height from `IconMaxWidth` 110 /
  `IconMaxHeight` 50 (about 31 px with a rifle); then earlier on 10-26, each
  icon as big as its own wedge allowed ("The pistols are rendering too big
  … the duals are mushed together too much"), replaced the same day. Ring
  numbers as designed: `RingInnerRadius` 165, `RingOuterRadius` 295,
  `SegmentArcDegrees` 56; keep them in step with the wedge art. Size goes
  through the brush's `ImageSize`. **Dual-wield**
  (`IsDualWield()`): the icon shows twice, `IconDual_0..5` drawing the
  second, the second copy **behind the first, like a shadow** (user,
  2026-10-24: "one on top of each other to indicate dual"), the pair offset by
  **`DualIconSpread`** (0.5, 0.5) *of the icon's own width and height*: the
  copy's top-left corner on the first's centre (user, 2026-10-27: "more
  separation for the duals, where the top left corner of one is the center
  of the other"). Earlier: (0.3, 0.25) of the height (10-26), and before
  that `DualIconOffset` in pixels (30, 14, then 10, 8). The pair is centred
  on the single icon's spot by render translation and covers 1.5× an icon
  each way. **Tested (user, 2026-10-27): "duals look good, wheel works".**
  The rest of this item:
  `Count_0..5` (TextBlock) `k/n` when the type holds several, else hidden;
  `NameText` / `AmmoText` — the hovered type's weapon, else the one in hand,
  and `mag / reserve`. Anything else in the tree (the `Key_0..5` slot
  numbers, backdrops) is the user's and isn't touched. For Blueprint use:
  `GetHoveredIndex`, `GetSegmentState(i)` (`EWheelSegmentState`
  Empty/Carried/Equipped/Hovered), `GetSegmentWeapon(i)`,
  `GetSegmentAngleDegrees(i)` (screen degrees, −90 = top), and the
  **`OnHoverChanged(Index)`** event for animation. Layout numbers that the
  hit-test needs stay on the class (`NumSegments` 6,
  `FirstSegmentAngleDegrees` −90, `bCounterClockwise`, `Radius` 230 = the
  designed ring's middle, `DeadZone`, `PointerScale`, `CycleRepeatDelay`) —
  keep `Radius` in step with the layout.
- **`WBP_WeaponWheel` as generated:** root `WheelCanvas`, everything
  anchored at the centre (anchor/alignment 0.5). Six `Segment_i` = one
  `/Game/UI/T_WheelSegment` (1024², a white 56° ring wedge pointing up,
  UI compression, no mips) at 592² rotated `−60·i`° (render transform) →
  ring 165–295 px, 4° gaps; `Icon_i` at 230 px along the segment's angle (a pistol icon as
  designer preview) with `IconDual_i` on the same spot, hidden,
  `Key_i` (static "1"–"6") at 149, `Count_i` at 314, the two centre texts at
  y −12 / +14. Generated as UMG clipboard text by `Tools/MakeWeaponWheelTree.ps1`
  (writes `Tools/WBP_WeaponWheel_Tree.txt`; `-Clipboard` copies it) and
  pasted into the empty tree — the
  bridge can't build widget trees.
  **Don't give the class a property named like one of these widgets**: the
  Blueprint's generated widget variable clashes with it (hence
  `NameTextBlock`/`AmmoTextBlock` for the members).
- **Model:** `Segments[type]` = carried weapons of that slot in `SlotOrder`
  (since 2026-10-31; was pickup order — see *Selection order and pickup
  auto-switch*) (rebuilt every frame while open); `Selected[type]` = the type's
  current weapon, kept between openings; `Open()` points each type at the
  equipped weapon where it has it. `CycleHovered(±1)` wraps, with
  `CycleRepeatDelay` 0.15 s so a held D-pad steps rather than spins.
- **Pointing with the stick (2026-10-27, user: "the weapon wheel selection
  on the right stick is not correct, its not going to where I am moving it
  to").** The stick and mouse shared `LookInput` → `AddPointerDelta`,
  which *adds* each frame's input: right for a mouse, wrong for a stick,
  whose value is a direction — the pointer drifted on the sum. Now
  `IA_Look` (the right stick) binds to **`StickLookInput`**, which on the
  open pointer-mode wheel calls **`SetPointerFromStick`**: the pointer goes
  to the rim in the stick's direction (`bFlipStickY`: on in C++, **off on
  `WBP_WeaponWheel`** — the stick mapping already flips Y; user: "its
  inverted up and down"), and a
  stick pushed less than **`StickDeadZone`** (0.5) leaves it where it was,
  so the choice holds as the stick springs back. `IA_MouseLook` keeps
  `LookInput`. The rebinding after death is unchanged.- **Pointing (mouse):** while open, `LookInput` feeds the wheel instead of the
  camera — `AddPointerDelta` accumulates look input (mouse delta or stick
  value × `PointerScale` 10, Y flipped by `bFlipPointerY`) and clamps to the
  rim; inside `DeadZone` (0.3 × Radius) nothing is hovered.
  `GetHoveredIndex` = angle from the first segment, the way the segments
  run.
- **Character:** `OpenWeaponWheel(bKeyMode)` / `CloseWeaponWheel(bEquip)`.
  Number keys → `DoSelectWeaponSlot` → open in key mode +
  `SelectType(slot − 1)`; `DoFire` with the key-mode wheel up →
  `CloseWeaponWheel(true)`. `WeaponWheelAction` (hold; Started →
  `DoWeaponWheelStart` = pointer mode, Completed/Canceled →
  `DoWeaponWheelEnd`, which only closes a pointer-mode wheel);
  `WeaponWheelCycleAction` (Axis1D, Triggered → `CycleHovered(sign)`, works
  in both modes); `WeaponWheelClass` (`WBP_WeaponWheel_C` on `BP_PlayerCharacter`, inherited by `BP_Player_CC`; the C++ default has no tree and would show nothing); the widget
  made on first use at Z 50. **Open:** slow motion via
  `Focus->BeginFreeFocus()` (`bWeaponWheelSlowMotion`; no meter cost;
  nothing if the player's own Focus is already on), ended on close when the
  wheel started it.
  - **Near standstill (2026-11-13; user: "increase time dilation even more, close to a standstill, I dont want the
    weapon selection to be a point of stress during gameplay"):** on open, after `BeginFreeFocus`, the wheel holds the
    world at `WeaponWheelTimeDilation` (UI, **0.03**) with `Focus->SetTimeDilationOverride`, the kill cam's hold.
    - The hold wins over Focus, so it applies with the player's own Focus on too, and the meter waits while it's held.
    - The free Focus still brings the look and the enter and exit sounds.
    - `CloseWeaponWheel` calls `ClearTimeDilationOverride` after `EndFreeFocus`, which returns to 0.3 if the player's
      own Focus is on, else 1. `Die` clears it in its wheel block too.
    - It doesn't clash with the kill cam: the cam won't start with the wheel open, and the wheel won't open in the cam.
    - Movement is still allowed but runs at 3% with everything else. The wheel widget ticks in real time.
  - Compiled clean 2026-11-13 14:59. Not yet tested in play.

  **Blocked while open:** jump, fire-held, aim start,
  reload, crouch start, Focus, dive, roll, grenade — each handler returns
  on `IsWeaponWheelOpen()`; **movement stays free** (user, 2026-10-23) and
  aim/crouch *releases* still go through. **Look** is swallowed in key mode
  and steers the pointer in pointer mode (`LookInput`, 2026-10-24), and in
  pointer mode the number keys are blocked too. **Crosshair:**
  `UReticleWidget::NativeTick` sets its render opacity to 0 while
  `IsWeaponWheelOpen()` (now public on the character) — opacity, not
  visibility, so it can't fight `WBP_Reticle`. **Since 2026-11-25 it sets its
  root widget's opacity, not its own:** `UPlayerHUDWidget`'s fade groups set
  the reticle widget's own opacity (cutscenes, walk-arounds), and the reticle
  resetting it to 1 each tick kept the crosshair up in both (user: "the
  crosshair is in the cutscenes and walk around areas"). Opacity multiplies
  down the tree, so either one at 0 hides it. A HUD element that hides itself
  must do it below its own widget.
  **On death** (2026-10-24, audit #1) `Die` shuts the wheel before
  `StopFocus` and clears `bWheelOwnsFocus` without `EndFreeFocus` — the
  death slow-mo is a free Focus too, and a later click would have ended it.
  *(Camera lock, hidden crosshair and the death fix: User-tested 2026-10-25.)*
  Equip → `DoSelectWeapon(pick)` → `Holder->EquipWeapon`, with the number
  keys' old gating (no swap mid-roll or in a dive wind-up).
  `UWeaponHolderComponent::GetCarriedWeapons()` exposes the list.
- **Assets:** `IA_WeaponWheel` (digital) and `IA_WeaponWheelCycle`
  (Axis1D) set on `BP_PlayerCharacter` and `BP_Player_CC`; the 11 weapons
  have `DisplayName` + an icon from the Handcrafted Weapon Icons **White**
  set (first-pass picks — the revolver, MAC-11 and launcher are guesses).
  **IMC mappings are the user's** (the bridge reads `IMC_Default.Mappings`
  as empty): `IA_WeaponWheel` ← Tab, Gamepad Left Shoulder;
  `IA_WeaponWheelCycle` ← Mouse Wheel Axis, Gamepad D-pad Up (+1) / Down
  (Negate).
- **Later:** the user's own wheel art (swap `T_WheelSegment` or the
  Segment images' brushes), the Black icon set if the HUD goes light.

---

### Weapon Blueprint names (2026-10-30)
User: "rename all the Weapon Blueprint appropriately … Use By Role, Remove
the Mac Already." Named for the gun's role in the game, not its model, so a
model swap doesn't strand the name. Renamed by the bridge (`AssetTools.move`),
in `/Game/ThirdPerson/Blueprints/`:

| Was | Now | Model |
|---|---|---|
| `BP_Pistol` | `BP_Pistol45` | 1911 |
| `BP_DualPistols` | `BP_DualPistol45` | 1911 pair |
| `BP_Pistol_EnemyOnly` | `BP_Pistol45_EnemyOnly` | 1911 |
| `BP_Uzi` | `BP_MachinePistol` | Uzi |
| `BP_DualUzi` | `BP_DualMachinePistol` | Uzi pair |
| `BP_Shotgun` | `BP_AutoShotgun` | Benelli M4 |
| `BP_CloseRangeRifle` | `BP_AssaultRifle` | M4 (AR4) |
| `BP_BattleRifle` | `BP_SniperRifle` | Dragunov SVD |

- **Kept:** `BP_Pistol9mm`, `BP_DualPistol9mm`, `BP_Revolver`,
  `BP_PumpShotgun`, `BP_GrenadeLauncher`, and the weapon pickups
  (`BP_PumpShotgun_Pickup`, `BP_Revolver_Pickup`,
  `BP_GrenadeLauncher_Pickup`).
- **Added 2026-10-30:** the AK-74u as **`BP_AssaultCarbine`**, beside the
  M4 (see *AK-74u*).
- **References:** the rename fixed and saved `BP_Player_CC`, `BP_Kamz`,
  `BP_EnemyBase` and `BP_PlayerCharacter`.
  - `Lvl_Linear` and one `Lvl_Sandbox` external actor (the bridge can't save
    those) still point at the old names through **redirectors**, left for
    `BP_Pistol`, `BP_DualPistols`, `BP_Pistol_EnemyOnly`, `BP_Uzi` and
    `BP_CloseRangeRifle`. They worked as they were. *Fix Up
    Redirectors* on the Blueprints folder (which resaves those levels) was run
    by the user on 2026-10-30.
- **In-game names (`DisplayName`, 2026-10-30).** The user gave a table of
  "Real-world inspiration → In-game name" (canon in the lore notes, *Weapons
  and carrying*). Set on the CDOs by the bridge, compiled and saved. The
  bytes show only the new name in each file. The pickup message ("Picked up
  {DisplayName}") and the weapon wheel read these.

  | Blueprint | `DisplayName` |
  |---|---|
  | `BP_Pistol45`, `BP_Pistol45_EnemyOnly` | .45 Pistol |
  | `BP_DualPistol45` | Dual .45 Pistols |
  | `BP_Pistol9mm` | 9mm Pistol |
  | `BP_DualPistol9mm` | Dual 9mm Pistols |
  | `BP_PumpShotgun` | Pump-Action Shotgun |
  | `BP_AutoShotgun` | Semi-Auto Shotgun |
  | `BP_AssaultCarbine` | AKS-74U |
  | `BP_AssaultRifle` | M4 Carbine |
  | `BP_SniperRifle` | Sniper Rifle (was "Battle Rifle") |
  | `BP_MachinePistol` | Machine Pistol |
  | `BP_DualMachinePistol` | Dual Machine Pistols |
  | `BP_Revolver` | .357 Revolver |
  | `BP_GrenadeLauncher` | Grenade Launcher (unchanged) |

  - **Duals:** the user's table names singles only. The pairs follow the
    existing "Dual … Pistols" pattern (Claude's default).
  - **Gotcha:** a bridge script that reads `DisplayName` across the whole
    Blueprints folder logs errors on the non-weapon CDOs, and that hides the
    script's return value. The sets had run anyway. Read the result from the
    `.uasset` bytes, or list the weapon Blueprints by name.
- **Code comments** still say `BP_BattleRifle`, `BP_Pistol` and
  `BP_DualPistols` (`WeaponBase.h`, `WeaponHolderComponent.cpp`). They're
  comments only; update them with the next C++ change to those files.
- **MAC-11 removed:** `BP_MAC11`, `BP_DualMAC11` (they only referred to each
  other) and the bundle's `SMG11` meshes, materials and textures (only its
  demo map `Weapons_Showcase` used them).
  - Three were left loaded in the editor, the bridge's delete couldn't take
    them, and the user removes them in the Content Browser: `SM_SMG11_Y`,
    `M_SMG11_Color` and `M_SMG11`. *Deleted in the pack cleanup
    (2026-10-30, see Pack cleanup).*
- **Doc history** below keeps the old names as they were at the time; this
  table maps them.

### Pack cleanup (2026-10-30)
User: "remove the unused assets in FPS pack except the knife. Remove the
other unused assets in Sniper Pack."
- **Method (bridge-free).** A script read the package paths out of every
  `.uasset`/`.umap` outside the two packs, plus `Config/`, `Source/` and
  the `.uproject`. It then followed references inside the packs from what
  was used, and kept the knife's three folders and what they need.
  - The script was a session scratch file, not kept in the repo.
  - Matching allows for FName number splitting (`X_2` is stored as `X` plus
    a number) and reports any folder-path hits. There were none.
- **Result:** 273 packages; 41 kept (54 MB); 232 deleted (573 MB).
  - **`SniperRiflePack`: all of it.** The Dragunov is self-contained in
    `/Game/Dragunov/`: its instances parent to
    `Tactical_SemiAuto_Pistol/Materials/M_TacticalPistol`, not the pack.
  - **`FPS_Weapon_Bundle` keeps:**
    - **AR4:** `SK_AR4` + skeleton + physics, `A_AR4_Fire`,
      `SM_AR4_Mag_Empty`, `M_AR4` + its textures.
    - **KA74U:** `SK_KA74U_Y` + skeleton + physics (the stockless mesh's
      skeleton; the mesh is the skeleton's preview), `SM_KA74U_Mag_Empty_X`,
      `M_KA74U`, `M_762x39_Empty` + their textures.
    - **G67 grenade:** `SM_G67` (ammo box), `SM_G67_Thrown`, `M_G67` +
      textures.
    - **M9 knife:** everything in its folders, plus `M_Weapon_Master_USE`,
      which pulls in `T_KA74U_*` and `T_Stripes__Pattern`.
  - **Gone from the bundle:** the showcase map, KA-47, KA-Val, the
    accessories, RDS, the SMG11 leftovers, every other ammunition mesh, the
    X variants, the gold and camo skins, and the other patterns.
- **How it went:**
  - **Bridge `AssetTools.delete`:** 16 whole folders plus single assets,
    retried in passes. It took 199.
  - **33 left on disk:**
    - 19 were still loaded (dirty, no referencers).
    - 14 the registry had dropped, but their files stayed.
    - All 33 were the git-tracked ones.
  - **Fix:** removed on disk with the editor closed (user closed it), then
    the empty folders.
  - **Checked:** exactly the 41 kept files remain, and none of their
    `/Game/FPS_Weapon_Bundle/…` references is broken.
- **Recovery:**
  - The 199 deleted by the bridge were **never committed** (the sniper
    pack had no files in git; the bundle had 74), so git can't bring them
    back. Re-add the pack from Fab if one is ever needed.
  - The 33 deleted on disk show as `D` in git until committed.
- **Gotchas:**
  - A list written by Python on Windows has CRLF endings: strip `\r` before
    using it as paths in bash. The first delete loop matched nothing.
  - A bridge script that deletes many assets can leave the loaded ones;
    plan on an editor-closed pass.
- **Orphaned Demo folders, deleted 2026-10-31:**
  `Content/__ExternalActors__/Demo/` and `__ExternalObjects__/Demo/` (17
  git-tracked files) belonged to `/Game/Demo/ThirdPerson/Maps/ShowcaseMap`,
  which no longer exists. They were removed on disk.
  - The pack demo maps that do exist (`ShotgunLocomotionPack/Demo`,
    `Kamz_Pack/Demo`) keep their own external-actor folders, which are
    untouched.

### Adding a weapon — intake checklist (2026-10-25)
For the final weapon assets (plan item 33) and any gun after. Every system is
data-driven per weapon, so a new gun reuses an existing **anim type** (no new
montages) and needs:
- **Mesh:** a **skeletal** mesh (the weapon components are skeletal), cm
  scale, barrel along **+Y**, up +Z.
  - **Corrected 2026-10-28** (this said +X). The hand sockets expect +Y:
    every existing gun is +Y with a grip rotation near (0, −3, 8).
  - A mesh on another axis still works, but the turn goes into
    `GripRotationOffset` and `OffhandGripRotationOffset`: the revolver uses
    yaw −93, and the Uzi (+X) uses (−8, 87, 0) and offhand yaw 105.
  - Sockets need X down the barrel either way. Moving parts as their own bones (slide/pump, bolt,
  magazine) — the pump code (`PumpBoneName`; it assumes the pump bone's
  parent has X along the barrel) and any gun-side reload animation need them.
- **Budget** (provisional, 2026-10-25, until the deferred Steam Deck perf
  test; third-person camera; targets since 2026-10-27 in *Rendering target*): LOD0 **3–6k triangles** for
  pistols/SMGs, **6–12k** for long guns; LOD1 ~50%, LOD2 ~25%; 1 material
  (2 at most); one texture set, 2K long guns / 1K pistols and SMGs; ~5–15
  bones, rigid skinning. A dressed CC character is ~30k verts and 12 draw
  calls, so guns at these numbers add ~15–30% per body. Bought packs are
  often 20–60k (first-person): bring LOD0 down with the skeletal-mesh LOD
  reduction rather than remodelling. Tick **Lock Mesh Edges** on the reduced
  LODs when the gun is built from loose shells, as most bought guns are;
  otherwise they open holes (the Uzi, 2026-10-28).
- **Sockets** (user, placed visually): `MuzzleFlash` (X out of the barrel),
  `AmmoEject`, and `LeftHandGrip` on long guns and two-handed pistols.
- **Blueprint** (bridge, from the matching existing one): mesh, `AnimType`,
  `AmmoType`, wheel `WeaponSlot`, `DisplayName` + icon, sound slots
  (`EWeaponSound`), `FireAnimation` if the gun animates itself, muzzle FX,
  shell casing, `PumpBoneName`/`PumpTravel` only for a pump gun with no fire animation of
  its own (None otherwise — its animation moves the pump); duals also the
  off-hand mesh and `OffhandGrip*` offsets.
- **Tuning** (user, in PIE): `GripLocationOffset`/`GripRotationOffset`
  (socket space of `HandGrip_R`), stats (damage, fire rate, magazine,
  reload, spread).
- **Around it:** a pickup Blueprint (ammo + weapon), enemy weapon pools /
  spawn entries if enemies carry it, and — for a pump gun with no fire animation — a post-process
  AnimBP on the mesh (parent `WeaponAnimInstance`, one Transform (Modify)
  Bone on the pump bone ← `PumpSlideOffset`, Parent Bone Space; the user
  creates the asset with the skeleton, Claude wires it).
- **After:** the replaced placeholder's assets go on the unused-content list.
- **Feedback standard — in code 2026-10-26** (user, 2026-10-25: "The
  animation drives only the movement and notifies. The notifies drive the
  sounds"; 2026-10-26: "It will now always play the Fire animation when
  firing. If it is none, it will not do it. We replace the notifies with our
  own ones so it does not double up"). `bUseAnimationDrivenFeedback` and
  `UsesAnimationDrivenFeedback()` are **removed**. `AWeaponBase::Fire()`:
  - `FireAnimation` set → it plays on the firing mesh every shot; it moves
    the gun's parts and its **Weapon Sound notifies make the sounds** (the
    shot is a `Fire` notify, so it still goes through `PlayWeaponSound` —
    same attenuation and per-shooter voice limit).
  - `FireAnimation` None → no animation; the `Fire` sound plays from code.
  - `MuzzleFlash` always spawns from code at `MuzzleSocketName`, every gun.
  - Dry fire stays in code.
  So a gun's fire animation carries **no flash or pack sound notifies** — the
  flash would double, and pack sounds would bypass the weapon's sound slots.
  New guns: author the fire anim with a `Fire` Weapon Sound notify (plus
  `Pump`/`Chamber` where the part moves). Bridge on the day: the .45 pair and
  `BP_Pistol_EnemyOnly` got `P_Pistol_MuzzleFlash_01` (their flash used to
  come from `Fire_Pistol_W`); `BP_PumpShotgun`'s `FireAnimation` is the
  user's `Mossberg-500_Pump`. Guns with a fire animation (and so silent until
  it has a `Fire` notify): the .45 pair + enemy pistol (`Fire_Pistol_W`; since 2026-10-26 the 1911's `Anim_P1911_M_Shot`, which sounds the kit's own cue until its notify is swapped),
  `BP_Shotgun` (`Fire_Shotgun_NoDelay`), `BP_BattleRifle`
  (`Fire_SniperRifle_W`), `BP_PumpShotgun` (`Mossberg-500_Pump`). Without
  one: the 9mm pair, MACs, revolver, 5.56 rifle, launcher.
  **User's fire animations (2026-10-26),** each with a Weapon Sound `Fire`
  notify and no flash, wired by the user: `SK_Beretta_92FS_Fire` (9mm pair),
  `SK_SMG11_Nostock_Y_Skeleton_Fire` (MAC pair; its Fire notify must sit
  before the next shot restarts the clip, ~0.05 s), `/Game/_357Revolver_Fire`
  (revolver; the cylinder doesn't turn — left for later), and
  `Mossberg-500_Pump`. Still without a fire animation: the 5.56 rifle and
  the launcher. **M4 hatch:** `SK_AR4`'s `b_gun_shelleject_hatch` is closed
  in the reference pose. Moving bones in the mesh editor's viewport is
  preview-only and isn't saved, and the **skeleton editing tool doesn't
  help either**: it moves joints *under* the mesh (re-rigging — the mesh
  stays put), so the hatch never swings (user: "the edit skeleton is not
  rotating the preview even when the value is changed"). Routes that work:
  a **one-frame "hatch open" pose** on the M4's skeleton set as the weapon
  mesh's own animation (`WeaponMesh` → Animation Mode *Use Animation Asset*,
  that pose, not looping — open from the start, no code), and/or an M4 fire
  animation that ends with it open (a gun's fire animation holds its last
  frame; it then needs a `Fire` Weapon Sound notify, or the M4 goes silent).
  **Done (user, 2026-10-26):** `AR4_HatchOpen` (one frame) as the
  `WeaponMesh`'s animation, plus an M4 fire animation — "set and working".
- **Ready pose and lock-back on empty (compiled 2026-10-28, "apply and run").**
  User: "The default pose of the pistol should be hammer back"; the slide locks
  back when out of ammo. Two optional fields on `AWeaponBase` (Feedback):
  - **`ReadyPose`:** a one-frame pose held while the gun is loaded and not
    firing (the pistols: hammer back, slide forward).
  - **`LastShotAnimation`:** played instead of `FireAnimation` on a gun's last
    round. It ends locked back, and its last frame is held until the gun is
    loaded. It needs `FireAnimation`'s Weapon Sound notifies too: `Fire`, and
    `Eject` if `FireAnimation` has one, because `bFireAnimationEjects` is read
    from `FireAnimation` only.
  - **The rule** (the user's, for duals): in `Fire()`, after the round is
    spent, it plays when the rounds left are fewer than the guns (1 single,
    2 dual). The guns take turns, so each one locks on its own last shot.
  - **`UpdateRestPoses()`:** sets each mesh from the count, without playing
    anything (`HoldFrame`: `SetAnimation` + `SetPosition(Time, false)`, so no
    notifies). A gun is locked if the rounds left are ≤ its place in the turn
    order: 0 for the gun firing next, 1 for the other gun of a pair.
    - Called from `BeginPlay`, `SetAmmoInMagazine` (pickups, the single that
      comes with a dual pickup, enemy top-ups), `FinishReload`, the end of
      `LoadRound`, `CancelReload` (also on a weapon swap) and
      `CompleteReloadNow`.
    - So the slide goes forward **at reload end**; a notify can time it later.
  - **Behaviour without the fields:** a gun with neither set is unchanged, and
    keeps any animation set on its mesh in the Blueprint (the M4's
    `AR4_HatchOpen`).
  - The dry-fire click is unchanged (open call). Dropped guns (`AWeaponDrop`)
    aren't covered.
  - **Guns that get it:** the 1911 (+ the enemy pistol), the Beretta, the
    M4 / AR-15 if the mesh has a bolt bone, the Benelli M4, the SVD.
  - **1911 (bridge, 2026-10-28):** `ReadyPose` = `SK_P1911_ReadyPose` (the
    user's, in the kit's `Animations/P1911M/WeaponAnimations/`) and
    `LastShotAnimation` = the kit's `Anim_P1911_M_Shot_Empty`, on `BP_Pistol`,
    `BP_DualPistols` and `BP_Pistol_EnemyOnly`. Both are on
    `SK_P1911_M_Skeleton`, which `SK_P1911` shares. `Anim_P1911_M_Shot_Empty`
    came with no notifies; the user added Weapon Sound `Fire` + `Eject`.
    **Tested 2026-10-28** (user: "1911 tested, works").
  - **9mm (bridge, 2026-10-28):** `ReadyPose` = `SK_Beretta_92FS_ReadyPose`,
    `LastShotAnimation` = `SK_Beretta_92FS_FireEmpty` (the user's, a copy of
    `SK_Beretta_92FS_Fire` with its Fire + Eject notifies), both in
    `/Game/Tactical_SemiAuto_Pistol/SkeletalMesh/`, on `BP_Pistol9mm` and
    `BP_DualPistol9mm`. Tested 2026-10-28 (user: "9mm tested, works").
  - **Not:** the Micro Uzi (closed bolt, no hold-open), AK-74u, Mossberg,
    revolver, launcher.

## Ammo

Four phases: **A** state + gating + dry fire (done), **B** reload (done),
**C** HUD readout (done — `WBP_Ammo` on `UAmmoWidget` inside `WBP_PlayerHUD`;
the on-screen `Bloom:`/`Ammo:` debug lines were deleted 2026-10-06), **D**
pickups (**done 2026-10-08**, see *Pickups and the backpack*).

Design decisions: **auto-reload off** by default, **reload cancels on weapon
swap**. **Superseded 2026-10-08:** "separate reserves per weapon" — the reserve
is now **one shared pool per ammo type**, held by the weapon holder (below).

### Shared ammo pool (2026-10-08)
Max Payne style: every carried weapon that takes a type reloads from the same
pool, so the single and dual pistols share their rounds.

- **`UWeaponHolderComponent`:**
  - `ReserveAmmo` (`TMap<EAmmoType,int32>`);
  - `AddAmmo(Type, Amount)` caps at the type's max and returns what was taken;
  - `TakeAmmo(Type, Wanted)` and `GetReserveAmmo(Type)`;
  - caps in `MaxAmmoByType` on `BP_PlayerCharacter` (Pistol **180**, SMG **300**,
    Rifle **300**, HighPowerPistol 60, Sniper 40, AutoShotgun 40,
    PumpShotgun 40), fallback `DefaultMaxAmmo` 240. *(Renamed and split
    2026-10-29: see* Ammo split *below. `BP_Player_CC` holds its own copy of
    the map, so a cap change goes on both.)*
- **`AWeaponBase`:**
  - keeps its own **magazine**;
  - its reserve calls go through `ReserveSource` (set by the holder in
    `AddWeapon`);
  - `TakeReserve` returns everything asked for when `bInfiniteReserve` is on;
  - `MaxReserveAmmo` and the per-weapon `CurrentReserveAmmo` were removed;
  - `StartingReserveAmmo` is what a loadout weapon adds to the pool;
  - a weapon not carried has a reserve of 0.
- The HUD is unchanged: `GetReserveAmmo()` on the weapon now reports the pool.

**Ammo types (2026-10-06).** `EAmmoType { Pistol, HighPowerPistol, SMG, Rifle,
Sniper, AutoShotgun, PumpShotgun }`; each weapon sets `AmmoType` (default
Pistol, `GetAmmoType()`). Mapping: `BP_Pistol`/`BP_DualPistols` → Pistol,
`BP_CloseRangeRifle` → Rifle, `BP_BattleRifle` → Sniper (it becomes a sniper),
`BP_Shotgun` → AutoShotgun, `BP_PumpShotgun` → PumpShotgun. HighPowerPistol and
SMG are for weapons not built yet. Set on the Blueprints 2026-10-08. Anim type
and ammo type are independent (`BP_Pistol` is `PistolOneHanded`, duals `Dual`,
both Pistol ammo).

**Ammo split (2026-10-29).** User: "the 9mm pistol and .45 pistol have split
ammo"; the Uzi becomes the "Machine Pistol" and a later MP5 the "Submachine
Gun", with "Machine Pistol Ammo and Submachine Gun ammo" split too; "add ammo
for SVD sniper".
- **`EAmmoType` now:** `Pistol45`, `Pistol9mm`, `HighPowerPistol` (.357),
  `MachinePistol`, `SubmachineGun`, `Rifle`, `Sniper`, `AutoShotgun`,
  `PumpShotgun`, `Grenade`, `LauncherGrenade`, `FirstAid`. The pools are per
  gun family, not per calibre: the Uzi and the MP5 are both 9mm in reality
  but don't share with each other or the Beretta.
- **Renames, with a redirect:** `Pistol` → `Pistol45` and `SMG` →
  `MachinePistol`. `DefaultEngine.ini` `[CoreRedirects]` has
  `+EnumRedirects=(OldName="/Script/ProjectBopis.EAmmoType",ValueChanges=(("Pistol","Pistol45"),("SMG","MachinePistol")))`.
  Assets store enum values by name, and the redirect loaded them cleanly
  (the Uzis, the SMG box and both players' cap maps came back under the new
  names with their values). Every asset that stored the old names was then
  set explicitly and resaved, and none contains them now. Keep the redirect
  for anything not yet resaved.
- **Defaults:** `AWeaponBase::AmmoType` and `AAmmoPickup::AmmoType` default
  to `Pistol45`, so the 1911s (`BP_Pistol`, `BP_DualPistols`,
  `BP_Pistol_EnemyOnly`) and `BP_AmmoPickup_Pistol` (24) are .45 with nothing
  stored.
- **Set on the Blueprints:**
  - `BP_Pistol9mm` and `BP_DualPistol9mm` → `Pistol9mm`;
  - `BP_Uzi`, `BP_DualUzi`, `BP_MAC11`, `BP_DualMAC11` and
    `BP_AmmoPickup_SMG` (32) → `MachinePistol`.
- **New boxes:**
  - `BP_AmmoPickup_9mm`, a copy of the pistol box, 24 rounds;
  - `BP_AmmoPickup_Sniper`, a copy of the pistol box (same mesh for now), 12
    rounds, which is one `BP_BattleRifle` magazine. The placeholder's
    magazine is 12; the SVD's real one holds 10.
- **Caps (both players):** `Pistol9mm` 180 (the .45's). `SubmachineGun` has
  no entry yet, so it falls back to 240 until the MP5 sets one.
- **Boxes renamed and completed (2026-10-29, user: "do the renames, make
  the boxes too"):**
  - **Renamed** with the bridge's `AssetTools.move`:
    `BP_AmmoPickup_Pistol` → `BP_AmmoPickup_45`, `BP_AmmoPickup_SMG` →
    `BP_AmmoPickup_MachinePistol`.
    - Redirectors stay at the old paths. The only users are six placed boxes
      in `Lvl_Sandbox` (external actors), which load through them.
    - Content Browser → *Update Redirector References* on `Pickups/` would
      resave those actors and delete the redirectors.
  - **New boxes:** copies of the .45 box, each holding one magazine of its
    gun, with meshes from `/Game/AmmoSet/Models/`:

    | Box | Type | Rounds | Mesh |
    |---|---|---|---|
    | `BP_AmmoPickup_45` | Pistol45 | 24 | `cal45_PaperBoxOpen` |
    | `BP_AmmoPickup_9mm` | Pistol9mm | 24 | `cal9mm_PaperBoxClosed` |
    | `BP_AmmoPickup_MachinePistol` | MachinePistol | 32 | `cal9mm_PaperBoxOpen` |
    | `BP_AmmoPickup_Rifle` | Rifle | 30 (`BP_CloseRangeRifle`) | `cal5_45_PaperBoxOpen` |
    | `BP_AmmoPickup_AutoShotgun` | AutoShotgun | 12 (`BP_Shotgun`, a placeholder) | `cal12Gauge_PaperBoxClosed` |
    | `BP_AmmoPickup_PumpShotgun` | PumpShotgun | 8 (`BP_PumpShotgun`) | `cal12Gauge_PaperBoxOpen` |
    | `BP_AmmoPickup_Sniper` | Sniper | 12 (`BP_BattleRifle`, a placeholder) | `cal__62_PaperBox_Open` |

  - **Look-alikes:** the 9mm and machine pistol boxes are the same 9mm box
    (closed vs open), and the two shotgun boxes are the same 12-gauge box. The
    pickup message names which one you got.
  - **Transforms:** the new boxes keep the .45 box's mesh transform. A bigger
    mesh (12-gauge) may need its height retuned.
  - **Bridge note:** `is_dirty` on an unloaded level's external actor throws
    "Asset does not exist". Also, `find_assets` lists redirectors, which have
    no CDO.

**Carbine ammo and the five-magazine caps (2026-10-30).**
- **`EAmmoType::Carbine`** (5.45, the AK-74u). User: AK-74u ammo is "Its
  own". It sits after `Rifle`; assets store enum values by name, so the
  insert shifts nothing saved. Built with "apply and run".
  - **Messages:** `Rifle` now reads "Picked up {Amount} 5.56 rounds" (it was
    "rifle rounds"); `Carbine` reads "… 5.45 rounds".
  - **`BP_AmmoPickup_Carbine`:** a copy of the rifle box (same
    `cal5_45_PaperBoxOpen` mesh), `Carbine`, 30 rounds (one AK magazine).
- **Caps = five magazines** (user: "adjust the max ammo for all the weapons
  to be 5 magazines worth, in the case of pistols, use the Dual max as the
  mag"; "for uzis, use the dual as well"). Set on both players'
  `WeaponHolder.MaxAmmoByType` (`BP_PlayerCharacter`, `BP_Player_CC`):

  | Type | Magazine counted | Was | Now |
  |---|---|---|---|
  | `Pistol45` | dual .45, 16 | 180 | 80 |
  | `Pistol9mm` | dual 9mm, 32 | 180 | 160 |
  | `HighPowerPistol` | revolver, 6 | 60 | 30 |
  | `MachinePistol` | dual Uzi, 64 | 300 | 320 |
  | `Rifle` | M4, 30 | 300 | 150 |
  | `Carbine` | AK-74u, 30 | – | 150 |
  | `Sniper` | SVD, 10 | 40 | 50 |
  | `AutoShotgun` | Benelli, 8 | 40 | 40 |
  | `PumpShotgun` | Mossberg, 6 | 40 | 30 |
  | `LauncherGrenade` | launcher, 6 | 12 | 30 |

  - **Unchanged:** `Grenade` 5 and `FirstAid` 3 (not magazines).
    `SubmachineGun` still has no entry (240 fallback) until the MP5 has a
    magazine.
  - **Starting reserves above a cap** (dual .45 120, SVD 60) just fill to
    the cap: `AddAmmo` clamps.
  - **Rule for new guns:** cap = 5 × magazine, using the dual magazine for
    guns with a dual version.
  - **What it means in play** (user: "actually its mag + 5x mag"): the cap
    is on the reserve pool only. The loaded magazine lives in the weapon, so
    a full load is one magazine in the gun plus five in reserve (dual .45:
    16 + 80).

**.45 and 9mm pistols (2026-10-25).** User: "I have added the Beretta. Create
a weapon and dual for it. Name it 9mm Pistol. Rename the current pistol to .45
Pistol." `BP_Pistol9mm` / `BP_DualPistol9mm` are copies of `BP_Pistol` /
`BP_DualPistols` (`PistolOneHanded` / `Dual`, Pistol ammo, slot 2) on
`/Game/Tactical_SemiAuto_Pistol/SkeletalMesh/SK_Beretta_92FS` (main and
off-hand meshes), cross-linked (`DualWieldClass`, `SingleWieldClass`,
`DropAsClass` → the 9mm pair). The .45s' `Fire_Pistol_W` is on the old
skeleton, so the 9mm pair has no gun-side fire animation (`FireAnimation`
None — the shot sounds from code), with `P_Pistol_MuzzleFlash_01` at the `MuzzleFlash` socket
(the pack's `SK_Beretta_92FS_Anim`, 3.3 s, isn't a fire cycle). Display
names: ".45 Pistol" / "Dual .45 Pistols", "9mm Pistol" / "Dual 9mm Pistols".
**Scale 1.2** (user): the root `WeaponMesh`'s relative scale on both; the
dual's off-hand stays 1 and inherits it (the holder's attach rules keep world
scale), so it isn't doubled.
**The .45s stay on the silver model** (2026-10-25). An M1911
(`/Game/M1911/Meshes/SkeletalMesh/Rigged_M1911`) was swapped onto the .45
pair and the enemy-only pistol, then reverted at the user's call ("put them
back to the silver model"): `Pistols_A`, scale 1.0, `Fire_Pistol_W`, as
before (since 2026-10-26 with `P_Pistol_MuzzleFlash_01` from code; the flash
used to come from the animation). The silver pistol's problem is that it
has no magazine; the 1911 pack's `NonRigged_M1911_Magazine` is to supply one
for reloads — **the user's design, later** (a "Magazine In Hand" notify-state
proposal was set aside: "I have my own ideas for that"). Notes on the 1911
mesh for whenever it's used: barrel along X (the other pistols' along +Y; a
yaw −90 reimport didn't take), no slide bone, no sockets, 6 material slots,
11,474 verts, 1 LOD. *(That pack, `/Game/M1911/`, was deleted 2026-10-26 —
below.)*

**The .45s on the 1911 (2026-10-26).** User: "replace the .45s with the
1911". The 1911 kit (`/Game/Pistol1911_Animation_Kit/`, extracted the same
day from a UE 4.27 project the user has since deleted), variant
**`SK_P1911`**, the plain black one (user: "Use the black 1911 model"; the
first pass used the detailed, blued `SK_P1911_M`, which shares its skeleton
and animations). Bridge, on `BP_Pistol`,
`BP_DualPistols` (both meshes) and `BP_Pistol_EnemyOnly`; compiled, saved:
- `WeaponMesh` (+ `OffhandMesh`) → `SK_P1911`; `FireAnimation` →
  `Anim_P1911_M_Shot` (0.75 s; shared skeleton); `MagazineMesh` →
  `pistol1911_mag` (the black one's; `SM_P1911_M_mag` goes with the blued).
- **Sockets: the kit's own, on the skeleton** (so both variants have them):
  `MuzzleSocketName` → `muzzle_socket` (bone `muzzle`, yaw −90),
  `MagazineSocketName` → `clipSocket` (bone `mag`, roll 70 — where the kit
  lines up its loose magazine). Their orientations are unverified: the bridge
  reads socket transforms only relative to their bones. **No ejection
  socket** — `CasingSocketName` stays `AmmoEject`, the user's to add.
- **Layout** as `Pistols_A` and the Beretta: barrel along +Y, up +Z. About
  `Pistols_A`'s size (black 25 × 3.5 × 15.7 cm, blued 26 × 3.7 × 15.8, vs
  27 × 3.9 × 17); root at the frame
  top by the trigger (z −8.4…7.4, vs −4.8…12.2). Grip rotation kept
  (0, −3, 8); **grip z −2 → +2.5** on all three (off hand too) — a starting
  point scaled from the user's Beretta tuning (+2.5 over the .45 for a gun
  whose top sits 3.7 cm lower); tune in PIE.
- **Bones:** `gun_root` → `grip` → `slider`, `hammer`, `trigger`, `mag`,
  `mag_c`, `muzzle`, `slider_lock`, `safety`, `mag_release`. `mag_c` (with
  `clip_dopSocket`) is the kit's second, reload magazine; if a magazine stays
  in the grip after Mag Out hides `mag`, it's that one.
- **The black `SK_P1911` has no magazine in its mesh** (the kit's own weapon
  Blueprint fitted `pistol1911_mag` at `clipSocket` — hence its roll 70), so
  the three .45s tick `bShowMagazineMesh` (see *Magazine drops*). The fitted
  and the dropped magazine both sit on `clipSocket`: rotate that socket to
  line up both.
- **Unchanged:** `FireSound` (`PistolA_Fire_Cue`), `CasingMesh`
  (`cal9mm_Cartridge`; the kit's `45_shell` is a real .45 casing),
  `MuzzleFlash`, icons, anim types (single .45s are `PistolOneHanded` — no
  `LeftHandGrip` socket needed).
- **`Anim_P1911_M_Shot` still carries the kit's PlaySound notify**
  (`pistol_1911_shot_Cue`), and notifies can't be read or edited over the
  bridge. Until the user swaps it for a Weapon Sound `Fire` (+ `Eject`)
  notify, the .45s sound the kit's cue, outside the weapon's sound slots;
  after, `FireSound`. **Done and tested by the user (2026-10-27, "all
  fine"):** the `AmmoEject` socket, the shot animation's Fire + Eject
  notifies, the grips.
- **`/Game/M1911/` deleted** (31 assets, `AssetTools.delete`) once the three
  Blueprints' `MagazineMesh` had moved off `NonRigged_M1911_Magazine` — the
  asset registry and the binaries both showed no other referencers.
  `Pistols_A` is now unused; it goes with the rest of `MilitaryWeapSilver`
  once the other silver guns are replaced.

**5.56 Assault Rifle (2026-10-25).** `BP_CloseRangeRifle`, renamed, on the FPS
pack's M4 (`/Game/FPS_Weapon_Bundle/Weapons/Meshes/AR4/SK_AR4`; barrel +Y
like the silver rifle, 91 cm, 9,735 verts, 2 materials). **Scale 1.2** (user, after
trying 1.1 — about 109 cm in game; the root mesh). Its length is the
**extended stock** (user): the stock has no bone, and `SK_AR4_X` is the same
model turned to +X, not a collapsed variant — collapsing it means moving the
buttstock's vertices ~8 cm forward (Blender, or the skeletal-mesh modeling
tools) and reimporting. Sockets added on its
own bones: `MuzzleFlash` on `b_gun_muzzleflash`, `AmmoEject` on
`b_gun_shelleject` (zero offset — check the flash direction). Still needs a
`LeftHandGrip` and grip offsets.
- **Compact stock (2026-11-06; user: "its super extended at the moment and its cutting into
  the shoulder on aiming").** `BP_AssaultRifle` now uses `SK_AR4_CompactStock`, on the same
  skeleton: 91 → 82 cm in the mesh, about 100 → 90 in game at the Blueprint's current scale 1.1.
  - **`ArtSource/Weapons/AR4/CompactStockAR4.py`:** slides the stock 9 cm along its buffer tube.
    The stock is separate parts from the tube though it has no bone: every part ending behind
    y -13.5, 63 parts and 842 vertices. The tube's rear end disappears inside the stock's shell.
    It stops just short of the castle nut (y -3.23), so 9 is about all a real one has.
  - **Round trip** as for the stockless AK (Source: `SK_AR4.FBX`, our export). Import headless with
    `FbxImportUI` (legacy importer), new asset only. Bones match; 9,727 vertices against 9,735.
    Python can't set a socket's name, so `MuzzleFlash` and `AmmoEject` were copied through the
    bridge (`SkeletalMeshTools.add_socket`, `set_socket_transform`). `LeftHandGrip` and `Magazine`
    are on the skeleton and come along.
  - **Undo:** set `BP_AssaultRifle`'s mesh back to `SK_AR4`, which is untouched.
- **Still a projectile weapon**
(`BP_RifleRound_Projectile`, the old setting's fragmenting round) — hitscan is
the user's call.

**Mossberg 500 material (2026-10-25).** Mesh `/Game/Mossberg/Mossberg-5001`
(the importer's `Mossberg-500` is a Phong material instance with no
roughness/metallic inputs — now unused). New `MI_Mossberg500` from
`M_TacticalPistol` (BaseColor / Normal / ORM, Tint white, Mask the engine's
black texture so nothing tints); the ORM texture switched to linear
(`SRGB` off, `TC_Masks`). Mesh: barrel +Y, 112 cm, 3,109 verts, bones
`grip`, `trigger`, `safety`, `pump` (child of `grip`), `ejectionport`, `shell`,
`muzzle`. **On `BP_PumpShotgun`** at root scale **1.2** (user, 2026-10-26; set up by the user with `GripLocationOffset` (0, 30, −3) and
`MuzzleFlash`, `AmmoEject`, `LeftHandGrip` sockets); `PumpBoneName` fixed from
the silver gun's `Slide_Bone` to `pump` — with a missing bone the pump offset
fell back to the component's axes, sideways on this model. Unverified: that
`grip`'s X runs along the barrel (the pump code's assumption). The model has a
straight stock, no pistol grip, so the shotgun hold poses (pistol-grip
wrist) don't fit its right hand.
**Fire animation (2026-10-26):** the user's `/Game/Mossberg/Mossberg-500_Pump`,
on the Mossberg's own skeleton, with Weapon Sound notifies. The old
`Fire_Shotgun_NoDelay` was on `Shotgun_A`'s skeleton (it wouldn't play on this
mesh), and the pump shotgun's old feedback switch was off anyway, so its fire
animation had never played. **Left hand:** the rotating/odd left hand is
reach, not rotation — its `LeftHandGrip` (y 40 on the root) sits farther
forward than the M4's, overextending the arm. Options: move the socket back,
put it on the `pump` bone (it then rides the pump), or a lower scale.
**Pump (2026-10-26, user).** With the gun's own fire animation playing, the
hand pumped **sideways**: the procedural pump (the `Pump` curve on
`MM_PumpShotgun_Fire` → an offset along the `pump` bone's parent X) assumed
`grip`'s X runs along the barrel, and on this model it doesn't. So
`PumpBoneName` is **None** on `BP_PumpShotgun`, and the pump moves only by
`Mossberg-500_Pump`, which the user retimed to match the body's
`MM_PumpShotgun_Fire` ("Its fixed now"). `LeftHandGrip` is still on the root
bone, so the hand holds the gun steady; to have it ride the pump, put the
socket on `pump`.
**Open:** the Beretta mesh has **no sockets yet** (`MuzzleFlash`, `AmmoEject`
— user); grip offsets are the .45's copy (tune in PIE); icon is the .45's;
no pickup or loadout entry yet; both pistols share Pistol ammo (design call:
`HighPowerPistol` exists for the .45 if they should differ); 7,552 verts and
1 LOD — over the pistol budget, reduce. The `Slide` bone could kick on fire
through the pump mechanism (a `Pump` curve on the fire montage) later.

**MAC-11 placeholder (2026-10-19).** `BP_MAC11` (`PistolOneHanded`) and
`BP_DualMAC11` (`Dual`), the first SMG-ammo weapons; an Uzi replaces them in
production. Mesh `/Game/FPS_Weapon_Bundle/.../SMG11/SK_SMG11_Nostock_Y` with
user-placed `MuzzleFlash`/`AmmoEject` sockets (X forward). Single 0.06 s,
12 damage, 32 rounds, reload 2.0, spread 1.2 → 1.5; dual 0.05 s, 64, 2.4,
1.6 → 1.8; reserve 128; AI bursts 4–8 / 6–12, pauses 0.6–1.2.
`BP_AmmoPickup_SMG` gives 32.

**Uzi (2026-10-28, replacing the MAC pair).** A CGTrader Micro Uzi, sold as
"rigged", is really 11 loose parts with pivots: no bones, no skin and no bind
pose in the FBX, so Unreal could only import static meshes.
- **First import (user, `/Game/MicroUzi/`):** 12 static meshes (`switch` is
  a duplicate at 10× scale), the textures and `UZI`. All of it gets
  replaced.
  - `UZI` is an `FBXLegacyPhongSurfaceMaterial` instance with no textures:
    the FBX points at the modeller's D: drive.
  - `low_UZI_OcclusionRoughnessMetallic` came in as **BC5 / `TC_Normalmap`**.
    It needs `TC_Masks` with sRGB off, or metallic is lost.
  - Nanite is on for every part (it's off project-wide, so they'd use the
    fallback; their `Triangles` tag shows the fallback count, 5.7k).
- **Rig: `ArtSource/Weapons/Uzi/RigUzi.py`** (Blender 4.0, headless:
  `blender --background --factory-startup --python RigUzi.py -- <fbx> <out dir>`).
  - **Geometry:** each part's world transform is baked into its vertices.
    It's turned 180° (barrel −X → **+X**), metres → **cm** (unit scale
    0.01, so the FBX is 1 unit = 1 cm with no scale on any node), and
    joined into one mesh.
  - **Bones:** 7, each part skinned 100% to one: `root` (body, rear sight),
    `bolt` (seen through the ejection port), `charging_handle` (top knob;
    the file's `slide`), `mag`, `trigger`, `grip_safety` (`button`),
    `selector` (`switch1`, left side). Each bone sits on its part's pivot,
    is a child of `root`, and has no rotation (exported primary bone axis
    X, secondary −Y).
  - **Dropped:** the loose display round (`bullet`), and the folding stock
    (`stock` + hinge `stock2`; user, 2026-10-28: "can we get rid of the
    stock"). The receiver's stock-mount tabs stay, as on the real gun.
  - **Output:** 10,334 triangles (11,550 with the stock), 1 material slot,
    1 UV set; normals unchanged. `SK_Uzi.fbx`, `SK_Uzi.blend`, and
    **`SM_Uzi_Mag.fbx`** (the drop mesh, pivot on the `mag` bone, so a
    `Magazine` socket on `mag` with no offset fits it exactly).
  - **Checked** by re-import (bones, rigid weights, bounds −13.9…14.1 cm)
    and posed renders.
- **Socket positions the script prints** (Unreal space, cm, relative to the
  bone; the user still places them):
  - `MuzzleFlash` on `root` (14.12, −0.13, 1.86)
  - `AmmoEject` on `root` (−1.42, 1.50, 3.29), the ejection port, right side
  - `Magazine` on `mag` (0, 0, 0)
  - **Placed (user, 2026-10-28; read back, saved):** `MuzzleFlash` (15, 0,
    2) with no rotation, so X runs down the barrel, 0.9 cm past the tip.
    `AmmoEject` (−3, 0, 3) with no rotation. `Magazine` on `mag` at 0, so
    `SM_Uzi_Mag` fits exactly. Only the eject socket's *location* matters:
    `EjectCasing` takes the throw direction from the muzzle's X and world
    up.
- **Budget:** 10.3k triangles is about 2× the SMG budget, so LOD0 is
  reduced in Unreal. Textures are 4K: Maximum Texture Size 1024.
- **In Unreal (bridge, 2026-10-28, saved):**
  - `SK_Uzi` + `SK_Uzi_Skeleton`: the bones came through under `root`
    with no extra Armature bone, 1 slot (`UZI`).
  - **No physics asset:** `AWeaponDrop` uses a box fitted to the mesh's
    imported bounds.
  - `SM_Uzi_Mag`: Nanite off, 1,731 triangles. Unreal warns about nearly
    zero tangents in the model's UVs; harmless.
  - Textures: ORM → `TC_Masks`, sRGB off, group World; all three
    `MaxTextureSize` 1024.
  - **`MI_Uzi`** (child of `M_TacticalPistol`: `BaseColor`, `Normal`, `ORM`;
    `Tint` white like `MI_Pistol`, `Mask` left at the master's default) on
    both meshes.
  - The user's first-import static parts and the `UZI` material were deleted
    over the bridge on 2026-10-28 (13 assets). A disk byte search and the
    asset registry both showed nothing outside that set used them.
    `/Game/MicroUzi/` now holds only `SK_Uzi`, `SK_Uzi_Skeleton`,
    `SK_Uzi_Fire`, `SM_Uzi_Mag`, `MI_Uzi` and the three textures.
    `AssetTools.delete` takes `{"path": ...}`, one asset per call.
- **LODs (user, mesh editor):** the bridge has no skeletal LOD generation.
  - **Settings:** 3 LODs at **50% / 33% / 25%**, not 50/25/12.5 (lower
    settings opened holes in the thin separate parts).
  - **Lock Mesh Edges** (`bLockEdges`, advanced Reduction Settings) on
    LOD1 and LOD2. Without it they had holes: the body is 37 separate
    shells with 603 open edges, and the magazine 10 shells with 107 open
    edges and 16 non-manifold. The reducer moved each shell's border on its
    own, opening gaps. Locking pins the borders. **Use it on any bought
    hard-surface gun built from loose shells.**
  - **Result:** 5,279 / 2,217 / 1,813 vertices (2,155 / 1,713 before the
    lock), one section each. LOD0 is ~5.2k triangles, within the SMG
    budget. The bridge can't read `LODInfo`, so the settings are the user's
    report; the counts were read back.
  - LOD1 and LOD2 run above the guideline (~66% and ~50% of LOD0, against
    ~50% and ~25%). That's accepted: they only show small on screen, and the
    gun is one draw call either way.
- **Blueprints (bridge, 2026-10-28, compiled clean, saved):** `BP_Uzi` and
  `BP_DualUzi`, duplicated from `BP_MAC11` / `BP_DualMAC11` in
  `/Game/ThirdPerson/Blueprints/`. Kept from the MAC: stats, ammo, slot 4,
  `AnimType`, sounds, `MuzzleFlash`, casing (9mm), socket names, and
  `GripLocationOffset` (1, 0, −2).
  - **Changed:**
    - `DisplayName` "Uzi" / "Dual Uzis".
    - Cross-links: `DualWieldClass` → `BP_DualUzi`; the dual's
      `SingleWieldClass` and both `DropAsClass` → `BP_Uzi`.
    - `WeaponMesh` (and the dual's `OffhandMesh`) → `SK_Uzi` at scale 1.0
      (the MAC was 1.2).
    - `MagazineMesh` → `SM_Uzi_Mag`.
    - `FireAnimation` → None: the MAC's is on another skeleton, so the shot
      sounds from code until the Uzi has its own.
    - **Grip rotation:** the mesh barrel is +X, not the sockets' +Y.
      `GripRotationOffset` is the MAC's (0, −3, 8) after a 90° yaw, which
      works out to **(pitch −8, yaw 87, roll 0)**. The dual's
      `OffhandGripRotationOffset` is (0, 15, 0) → **(0, 105, 0)**. These
      are starting values; the user tunes them in play.
  - **Still the MAC's:** the wheel `Icon` (a generic SMG icon).
  - **Enemies (bridge, 2026-10-28):** the placed actor was `Lvl_Sandbox`'s
    `EncounterDirector`. In its `WeaponPool`, `BP_MAC11` became `BP_Uzi`,
    in the same slot; the rest of the pool is the enemy-only pistol, the pump
    shotgun, the dual pistols and the 5.56 rifle. A byte search of all
    Content (uassets, maps, external actors), `Config/` and `Source/` found
    no other MAC reference. `BP_Player_CC` no longer references
    `BP_DualMAC11`, and `BP_MAC11` / `BP_DualMAC11` now reference only each
    other. **The save didn't take:** the actor's file stayed at its 10-23
    version, still with `BP_MAC11`. A property set over the bridge doesn't
    dirty an external actor's package, so the editor's Save skips it (the
    same trap as the navmesh, *Gotchas*). Re-picking the value in Details
    dirtied it, and the second save (17:52) took: the file now holds
    `BP_Uzi` and no MAC. The grips were tuned in play by the user
    the same day, and `SK_Uzi_Fire` (Fire + Eject) is the user's fire
    animation on both Blueprints.
- **Reimporting:** `SK_Uzi`'s source is `ArtSource/Weapons/Uzi/SK_Uzi.fbx`.
  Re-run the script, then right-click → Reimport. The material and LOD
  settings carry over and the LODs regenerate. The mesh still lists a
  `stock` bone, with nothing skinned to it, because a reimport doesn't
  remove bones. It's harmless; bounds X −13.9…14.1.

**Benelli M4 (2026-10-30, for `BP_Shotgun`).** User: "I added the BenelliM4
but its all separate parts as well with no skeleton. See if you can build a
skeletal mesh yourself please."
- **Source:** `C:/Users/kevin/Downloads/BenelliM4/Shotgun+2.fbx`, the
  "Shotgun 2" model. It holds 28 loose parts under one empty, `Shotgun_2`.
  - **Pivots:** every part has the same pivot, so the pivots say nothing
    about how parts move.
  - **Orientation:** barrel along −Y, in metres.
  - **Materials:** three texture sets (Body, Stock, Bullets), each with
    Base_Color, Metallic, Mixed_AO, Normal_OpenGL, Roughness and Specular
    PNGs at 4K, plus two stray untextured Blinns.
  - **First import (user, `/Game/BenelliM4/`):** 28 static meshes, five
    empty Phong material instances and the textures.
- **Rig: `ArtSource/Weapons/BenelliM4/RigBenelli.py`** (Blender 4.0,
  headless, same pattern as `RigUzi.py`).
  - **Geometry:** turned +90° about Z (barrel −Y → **+X**), metres → cm,
    world transforms baked, joined. Normals unchanged (agreement 0.965
    before and after).
  - **Root in the pistol grip** (user, 2026-10-30: "set the root on the rear
    stock pistol grip").
    - **The point:** the middle of `Rear_Stock`'s vertices in front of
      x −22 with z 1–6 (the grip at hand height; the butt is further back),
      on the centre line. That was (−15.03, 0, 3.51) in the file's frame.
    - **The shift:** the whole gun moves so that point is the origin.
      Bounds are now X −23.1…53.0, Z −4.2…11.1.
  - **Bones:** 5, each part skinned 100% to one. All are children of `root`
    and none is rotated. Positions below are in Unreal space, from the grip.
    - `root`: everything not listed below.
    - `bolt` at (14.75, 1.04, 8.10): bolt and charging handle; it cycles,
      and locks back on empty.
    - `trigger` on its pin at the top of the blade (4.96, 0, 5.09).
    - `carrier` (the file's `Bullet_Pusher`, the shell lifter) on its rear
      hinge (12.69, 0, 4.98).
    - `shell` (`Bullet9`, the round lying on the carrier) at its centre
      (14.70, 0, 5.55).
  - **No forend bone, no pump.** The user asked for one ("the frontstock is
    not rigged … the M4 does [pump]"), then decided: "No Pump, IF the M4
    Super 90 can function without pumping". It does: it's gas-operated
    (ARGO), its forend is fixed, and the charging handle on `bolt` is the
    only manual control.
    - **The model has no room for a stroke anyway:** the forend meets the
      receiver, the barrel ring is 2.5 cm ahead of it, and there's no
      magazine tube under it. A 9 cm test stroke slid it over the receiver
      and left a gap under the barrel.
    - The bone was removed again before any reimport, because a reimport
      can add bones but never removes them.
    - Because the pivots are meaningless, positions come from each part's
      shape: the bbox centre for the bolt and shell, the top for the
      trigger, the rear end for the carrier. All in Unreal space.
  - **Materials:** three slots, `Body`, `Stock`, `Shell`. `blinn1` (the
    carrier) folds into Body and `blinn8` (`Bullet9`) into Shell. Only the
    first UV set is kept; the second is a lightmap set.
  - **Output:** `SK_Benelli.fbx` and `SK_Benelli.blend`.
    - 31,528 triangles, 16,229 vertices, 1 UV set.
    - 76.1 cm long: bounds X −38.1…38.0, Z −0.7…14.6.
  - **Kept:** every part, including the left-side side-saddle shell carrier
    with 7 shells (952 triangles each, 6.7k in all).
- **Checked:** Workbench renders at rest and posed. Bolt back 6 cm: the
  handle slides back and the port opens. Carrier up 25°, shell raised into
  the port, trigger rotated.
  - A trigger rotated 15° tucks behind the housing's side wall, which is
    more travel than a real trigger has.
  - The render script isn't in `ArtSource` (it was a check only).
- **`ArtSource/Weapons/BenelliM4/PackORM.py`** packs each set's AO, roughness
  and metallic maps into one ORM PNG (R AO, G roughness, B metallic) at 2048,
  for `M_TacticalPistol`. It writes `T_Benelli_{Body,Stock,Shell}_ORM.png`.
  The Specular maps are unused.
- **In Unreal (bridge, 2026-10-30, saved):**
  - `SK_Benelli` + `SK_Benelli_Skeleton` imported without materials or a
    physics asset.
    - Bones `root, bolt, trigger, carrier, shell`; slots `Body, Stock,
      Shell`.
    - Bounds extent (38.0, 2.9, 7.6); 21,697 render vertices.
  - **ORM textures:** `T_Benelli_*_ORM` are `TC_Masks`, sRGB off, group
    World, max 1024.
  - **The user's imported textures, reused:** the Base_Color maps get max
    1024. The Normal_OpenGL maps get **`bFlipGreenChannel`** (OpenGL → the
    DirectX convention Unreal uses) and max 1024.
  - **Materials:** `MI_Benelli_Body`, `MI_Benelli_Stock` and
    `MI_Benelli_Shell` are children of `M_TacticalPistol` (`BaseColor`,
    `Normal`, `ORM`; `Tint` white), assigned to the three slots.
  - **Size:** the Mossberg mesh is 112 cm long (extent Y 55.9) and a real
    M4 is about 89–101 cm, so the Benelli wants a Blueprint scale of about
    1.3 (to be tuned in play).
- **Still open:**
  - **LODs (user, mesh editor):** 31.5k triangles is about 3× the long-gun
    budget. Use the Uzi recipe, *Lock Mesh Edges* on, reducing LOD0 as
    well, or drop the side-saddle shells. **2026-10-30, user: "8k triangles
    on LOD0, still looks ok".** LOD0 was reduced to about 8k, inside the
    6–12k budget, and the side-saddle shells stay. LOD1 and LOD2 are not
    reported yet.
  - **Sockets (user):** the script suggests `MuzzleFlash` on `root` at
    (52.91, 0, 8.26) and `AmmoEject` on `root` at (14.75, 1.29, 8.10), the
    ejection port, right side. These are the positions with the root in the
    grip.
  - **Reimport needed (user, 2026-10-30):** `SK_Benelli` in Unreal is still
    the first import, with its root mid-gun. Right-click → Reimport takes
    the 10:29 `SK_Benelli.fbx` and keeps the LOD settings and materials.
    *Done (user): reimported and saved; 3 LODs.*
  - **Sockets placed (user, 2026-10-30; read back):** all on `root`, none
    rotated.
    - `MuzzleFlash` (55, 0, 8), 2 cm past the muzzle.
    - `AmmoEject` (15, 0, 8), mid-receiver. Only its location matters.
    - `LeftHandGrip` (27, 0, 5), under the forend. Its rotation still needs
      the calibration: `Bopis.LeftHandGripCalibrate 1`, then
      `bLockLeftHandRotation`.
- **`BP_Shotgun` wired (bridge, 2026-10-30, compiled, saved; user: "wire up
  BP_Shotgun"):**
  - **`WeaponMesh`:**
    - `SK_Benelli`, the placeholder `Shotgun_A` before;
    - **scale 1.2 uniform** (91 cm long; the same 1.2 as the Mossberg's
      thickness and the Beretta);
    - `AnimationSingleNode`, no `AnimClass` (there wasn't one).
  - **`FireAnimation` → None.** `Fire_Shotgun_NoDelay` is on another
    skeleton, had no Fire notify, and brought a second flash from an old
    particle notify. The shot now sounds and flashes from code.
    `ReadyPose` and `LastShotAnimation` stay None until the Benelli has
    animations.
  - **`PumpBoneName` None, `PumpTravel` 0:** "Slide_Bone" was a leftover
    from the placeholder, and the M4 has no pump.
  - **Grip:** `GripLocationOffset` (0, 0, 0), since the root is in the
    grip. `GripRotationOffset` (−8, 87, 0) is the Uzi's tuned value (both
    barrels are +X). Both are starting values for the user to tune in play.
  - **Kept:**
    - `AnimType` Shotgun, `GripStyle` PistolGrip;
    - `AutoShotgun` ammo, `MagazineSize` 12 (a real M4 holds 5–7 + 1; a
      gameplay call);
    - the sounds, the shotgun muzzle flash, the `cal12Gauge_Used` casing;
    - the wheel `Icon` (`modern_shotgun__1_`), `DisplayName` "Shotgun";
    - `ReloadStyle` PerRound.
  - **Pickups and drops** take the mesh from the class defaults, so they
    show the Benelli with no further change.
- **Left hand like the Mossberg and the M4 (bridge, 2026-10-30, saved).**
  User: "do the left hand behaviour the same as the pump action and m4".
  - **What applies already:** the left-hand IK covers every two-handed long
    gun, so the hand was already going to the socket's position. What those
    two add is **`bLockLeftHandRotation`**, with a socket rotation tuned
    in play, so the hand wraps the forend.
  - **Derived from the Mossberg**, not calibrated in play. Its source FBX
    (`Downloads/Mossberg/Mossberg-500.fbx`, read in Blender) shows:
    - its `pump` bone sits at the pump's bbox centre with no rotation of its
      own;
    - its mesh space is barrel +Y, up +Z, left +X (the FBX's Y is negated
      on import).
  - **The conversion:**
    - **Rotation:** its `LeftHandGrip` (on `pump`, rotation (−29, 151, 103))
      is the hand's angle relative to the gun. On the Benelli's frame (barrel
      +X, right +Y) that is the same rotator with **yaw −90: (−29, 61, 103)**,
      since a yaw in front of a rotator just adds to its yaw.
    - **Location:** the wrist offset from the pump centre is (5.5, −9, 1.5)
      on a mesh scaled (1.2, 1, 1.2). That's 6.6 cm left, 9 back and 1.8 up
      in the world. On the Benelli at 1.2 it's (−7.5, −5.5, +1.5) from the
      forend centre (26.1, 0, 6.0), so **(18.6, −5.5, 7.5)** on `root`.
  - **Set:** the socket transform on `SK_Benelli` (it replaced the user's
    in-progress (26, −1, 7), which had no rotation), and
    `bLockLeftHandRotation` on `BP_Shotgun`.
  - **The M4's socket** sits on `b_gun_Root`, whose axes are turned (the
    FPS bundle's bones run Z down the barrel). It couldn't be converted
    without that bone's frame, so the Mossberg was used.
  - **If the hand looks off in play:** fall back to the usual calibration.
    With the lock off, `Bopis.LeftHandGripCalibrate 1` in the lowered idle,
    then copy the rotation it shows onto the socket.
  - **Tested (user, 2026-10-30):** "left hand tested, works".
- **Animations (2026-10-30; user: "do the animations").**
  - **Script:** `ArtSource/Weapons/BenelliM4/AnimBenelli.py` (Blender,
    headless) keys the rig in `SK_Benelli.blend` at 60 fps and exports one
    FBX per animation. Keys are linear.
    - **Axes:** a pose bone's local Y runs down the barrel and its local X is
      the gun's left. So the bolt moves back on −Y, and a negative X
      rotation swings the trigger blade back about its pin.
  - **`A_Benelli_Fire` (0.133 s):**
    - bolt 0 → 6 cm back at frame 2, held to frame 3, home at 6, still at 8;
    - trigger pulled 6° at frame 0, released by frame 6.
  - **`A_Benelli_LastShot` (0.133 s):** bolt 6 cm back at frame 2, settling
    onto the catch at 5.5 cm by frame 4 and held there. Its last frame is
    the empty gun's rest pose.
  - **`A_Benelli_Ready` (2 frames):** the bind pose, bolt closed.
  - **Not animated:** the carrier and the shell, which sit inside the
    receiver.
  - **Import (bridge, saved):** into `/Game/BenelliM4/Animations/`, onto
    `SK_Benelli_Skeleton`. Checked: each has that skeleton, and the lengths
    are right.
    - **The importer needs a mesh in the file.** An armature-only FBX
      "produced no assets". So each FBX carries the mesh; the import makes
      `<name>` (a spare skeletal mesh) and `<name>_Anim`.
    - **Cleanup:** the spare mesh is deleted and the animation moved to
      `<name>`. No redirectors were left and no extra skeleton was made.
  - **`BP_Shotgun.ReadyPose` = `A_Benelli_Ready`** (it's held, so it needs
    no notifies).
  - **Fire and last shot wait for notifies.** With either animation set,
    that shot's sound comes only from its `Weapon Sound` `Fire` notify (and
    the casing from `Eject`), so wiring them first would silence the shot.
    - **Fire:** `Fire` at frame 0 and `Eject` at frame 2 (0.033 s, the bolt
      fully back), on both animations.
    - **Then:** `FireAnimation` = `A_Benelli_Fire` and `LastShotAnimation`
      = `A_Benelli_LastShot`.
    - **Done (2026-10-30):**
      - **User:** "notifies added". A byte check found one
        `AnimNotify_WeaponSound` with `Fire` and `Eject` in each animation.
      - **Bridge:** both are set on `BP_Shotgun`, compiled and saved
        (11:41); the file references all three animations.
      - **Reading notifies:** the bridge can't read an `AnimSequence`'s
        `Notifies` ("could not be read"), so check notify times in the
        editor or by bytes.
    - **The shotgun's per-round reload** calls `UpdateRestPoses` after each
      shell, so the first shell in closes the bolt from the lock-back.
    - **Tested (user, 2026-10-30):** "tested, works".
- **Cleanup (bridge, 2026-10-30; user: "do the cleanup").**
  - **Deleted:** 45 assets.
    - the 28 first-import static parts (`*XY1510`);
    - the five empty Phong instances (`Body_Base_Color`,
      `Bullet_Base_Color`, `Stock_Base_Color`, `blinn1`, `blinn8`);
    - the 12 Metallic / Mixed_AO / Roughness / Specular textures, which the
      ORM maps replaced.
  - **Check first:** the asset registry showed no referencer outside the
    delete set. Static parts went first, then materials, then textures.
    Nothing was blocked and nothing failed.
  - **Left in `/Game/BenelliM4/`:** 17 assets, 71 MB (was 102 MB).
    - `SK_Benelli` and its skeleton;
    - `MI_Benelli_Body/Stock/Shell`;
    - `T_Benelli_*_ORM`;
    - the three Base_Color and three Normal_OpenGL textures (4K sources,
      1024 in game);
    - `Animations/` (3).
  - **Optional:** reimport the six 4K sources at 2K to slim the repo. The
    game caps them at 1024 anyway.
  - **Re-running:** `RigBenelli.py`, then `AnimBenelli.py`, then reimport.
  - **Wiring (Claude, bridge):** onto `BP_Shotgun`, with a `ReadyPose` +
    `LastShotAnimation` for the lock-back.
  - **Cleanup:** delete the user's first-import static parts, the five
    Phong instances and the unused Metallic/AO/Roughness/Specular textures,
    after a referencer check.
- **Reimporting:** re-run the two scripts, then Reimport `SK_Benelli` and
  the three ORM textures.

**Gun animation pass (2026-10-30).** User: "go through the animations I
made for the pump, beretta 9mm, 1911 and M4 animations and tweak them? Your
anim changes on the Benelli looks more convincing".
- **The user's exports** (Asset Actions → Export, with the preview mesh)
  are in `ArtSource/Weapons/AnimPass/`. There are six; the Mossberg's was
  `Mossberg-500_Pump`.
  - **Editor-keyed animations export static.** The Beretta, AR4 and
    Mossberg animations had every curve flat: keys made in the animation
    editor live in a layer the FBX export leaves out. So those three could
    only be rebuilt from their rest pose, not edited.
  - **The 1911's** are the kit's real FBX animation (47 frames at 60 fps,
    mostly a still tail). Its values were kept.
  - **No local sources:** only the Mossberg's source rig is on this PC; the
    Beretta, 1911 and AR4 pack sources sit on their authors' machines. The
    exports supplied the skeletons and meshes instead.
- **Round trip:** set the Blender scene unit scale to 0.01 before importing
  an Unreal FBX. The armature then comes in at scale 1, units are cm, and
  re-exporting reproduces every bone to 4e-6. Export settings are Y/X bone
  axes, the armature as a null (it carries the root bone's name), no leaf
  bones.
- **`ArtSource/Weapons/AnimPass/AnimPass.py`** (Blender, headless) builds
  every animation at 60 fps with linear keys.
  - **Method:** each part is posed in world space: back along +Y (all four
    guns point down −Y), and turned about world X (or Y) through its bone
    head. It's converted with `convert_space` to the bone's local
    transform.
  - **Style:** the shot is on frame 0, a 2-frame slam back, a 1-frame
    hold, home by frame 6, and no dead tail.

  | Animation | Length | Motion |
  |---|---|---|
  | `A_Beretta_Fire` | 0.133 s | hammer falls, slide 4.5 cm back by f2, barrel 6 mm with it, hammer re-cocks past −55° to −62°, all home by f6; trigger 10° |
  | `A_Beretta_FireEmpty` | 0.133 s | slide caught at 4.2 cm, slide stop −5° (front up), hammer cocked |
  | `A_Beretta_Ready` | 2 frames | hammer cocked at −55° |
  | `A_P1911_Fire` | 0.133 s | the kit's 5.63 cm slide and −68.2° cock (over-cock −72° at the slam); trigger 3.5 mm (the kit's 6.7 mm hid it inside the frame) |
  | `A_P1911_FireEmpty` | 0.133 s | slide held at 5.63 cm, the kit's slide lock +4.64° |
  | `A_AR4_Fire` | 0.100 s (600 rpm) | bolt 4 cm back and home; dust cover at −150° about Y on every frame, so a burst never flickers it shut; trigger 8° |
  | `A_Mossberg_Fire` | 0.400 s | trigger, then rack f5–f11 (pump and bolt 9 cm), hold to f13, home by f19; the spent shell comes back 3 cm, then scales to 0.001 at f11 (ejection) and reappears at f17 |

- **Checked** by re-importing each output and rendering its key frames.
  The kit's 1911 also shows pale gaps between slide and frame when the
  slide is back; that's in the kit's model.
- **In Unreal (bridge, saved):** each imported onto its gun's skeleton.
  - **Where they went:**
    - `/Game/Tactical_SemiAuto_Pistol/Animations/A_Beretta_*` (a new
      folder);
    - `/Game/Pistol1911_Animation_Kit/Animations/P1911M/WeaponAnimations/A_P1911_*`;
    - `/Game/FPS_Weapon_Bundle/Weapons/Meshes/AR4/A_AR4_Fire`;
    - `/Game/Mossberg/A_Mossberg_Fire`.
  - **Spare meshes** deleted and the `_Anim` assets renamed (the Benelli
    routine). The user's old animations are untouched.
- **Waiting on the user's notifies.** The current set (by bytes) is `Fire`
  + `Eject` on every gun, plus `Pump` on the Mossberg's.
  - **Beretta, 1911, AR4:** `Fire` f0, `Eject` f2.
  - **Mossberg:** `Fire` f0, `Pump` f5, `Eject` f11.
  - **Then the bridge wires:**
    - the 9mm pair: Fire / LastShot / Ready = `A_Beretta_*`;
    - the three 1911 Blueprints: Fire / LastShot = `A_P1911_*` (keeping
      `SK_P1911_ReadyPose`);
    - `BP_CloseRangeRifle` Fire = `A_AR4_Fire`;
    - `BP_PumpShotgun` Fire = `A_Mossberg_Fire`.
  - **Wired (bridge, 2026-10-30, compiled, saved):** the 9mm pair, the
    three 1911 Blueprints and `BP_CloseRangeRifle`, as above. A byte check
    found `Fire` + `Eject` on all five animations.
  - **`BP_PumpShotgun` not yet:** `A_Mossberg_Fire` had no notifies on
    disk and none unsaved (`is_dirty` false). The pump shotgun keeps
    `Mossberg-500_Pump` until they're added.
    - **Later the same day:** the user saved `Fire` + `Eject` on it, and
      `BP_PumpShotgun.FireAnimation` = `A_Mossberg_Fire` (bridge, saved).
    - **No `Pump` by bytes:** either there's no third notify, or its Sound
      is still the default `MagOut`, which isn't saved when unchanged. The
      gun's `MagOutSound` is None and it has no magazine mesh, so a stray
      `MagOut` does nothing. The rack sound (`ShotGun_Pump_Cue`) needs
      `Pump` at f5. *Added by the user and saved; bytes show `Fire`,
      `Pump`, `Eject`.*
  - **Tested (user, 2026-10-30):** "tested all, works".
  - **Replaced, still on disk:**
    - `Mossberg-500_Pump`;
    - `SK_Beretta_92FS_Fire` / `_FireEmpty` / `_ReadyPose`;
    - `SK_AR4_Fire`;
    - the kit's `Anim_P1911_M_Shot` / `_Shot_Empty`.
    `SK_P1911_ReadyPose` is still in use.
  - **Deleted** (bridge, 2026-10-30; user: "delete the old animations"),
    each with no referencers: `Mossberg-500_Pump`,
    `SK_Beretta_92FS_Fire` / `_FireEmpty` / `_ReadyPose`, `SK_AR4_Fire`,
    `Anim_P1911_M_Shot_Empty`.
    - **`Anim_P1911_M_Shot` stays:** the kit's unused
      `Anim_P1911_M_Shot_Montage` references it. `AssetTools.delete` on the
      montage returned true, but the file stayed and the registry still
      listed it (likely held open in the editor). The user can delete both
      in the Content Browser.
      - **Resolved (2026-10-30; user: "can you delete those 2"):** the
        retried bridge delete took `Anim_P1911_M_Shot`. The montage was
        force-deleted again (log: "Force Deleting 1 Package(s)"), but its
        file stayed. It wasn't read-only, so the editor was likely holding
        it, maybe open in a tab. The object was already gone from memory,
        so the orphaned `.uasset` was removed from disk directly.
      - **Gotcha:** if a bridge delete returns true but the file stays,
        check the log for the force delete, then remove the file. Close any
        editor tab for it without saving, or the editor writes it back.
    - **`AR4HatchOpen`** (the user's earlier dust-cover animation) is
      referenced by `BP_CloseRangeRifle`. The bytes show its `WeaponMesh`
      in `AnimationSingleNode` with it as `AnimationData.AnimToPlay`, so
      the rifle spawns with the hatch open. Left in place, pending the
      user's call.
      - **Cleared and deleted** (user, 2026-10-30: "clear the hatch and
        delete it"; bridge, saved). `AnimationData.AnimToPlay` is now None
        (it was set to loop and play on spawn), and the asset is deleted
        (no referencers).
      - **Now:** the rifle spawns with the cover shut, and the first shot's
        `A_AR4_Fire` opens it. With no `ReadyPose`, the last frame holds,
        so the cover stays open through reloads, as on a real AR.
- **Uzi (2026-10-30; user: "Check the Uzi anims too").**
  - **The old animation:** `SK_Uzi_Fire` (the user's, editor-keyed, `Fire`
    + `Eject`) ran 0.233 s, but the Uzi fires every 0.06 s (duals 0.05 s,
    alternating). So a burst only ever played its first quarter, and an
    `Eject` placed later would fire only on the burst's last shot.
  - **`ArtSource/Weapons/Uzi/AnimUzi.py`** keys `SK_Uzi.blend` (the
    Benelli pattern, world space; barrel +X there) into `A_Uzi_Fire`,
    3 frames at 60 fps (0.05 s).
    - **Bolt:** 4.5 cm back at f1, home at f3 (no hold, for the high rate
      of fire).
    - **Trigger:** 12° about Y, released at f3.
    - **Cocking knob:** it doesn't move (the Uzi's doesn't reciprocate).
  - **Checked:** the render shows the bolt opening the port to the chamber.
  - **Imported** (bridge, saved) as `/Game/MicroUzi/A_Uzi_Fire` on
    `SK_Uzi_Skeleton`.
  - **Next:** the user adds `Fire` f0 + `Eject` f1. Then it goes onto
    `BP_Uzi` and `BP_DualUzi`, and `SK_Uzi_Fire` gets deleted.
    *Done 2026-10-30:* the notifies are confirmed by bytes, both Blueprints
    are wired (bridge, saved), and `SK_Uzi_Fire` is deleted (no
    referencers).
  - **The Beretta's barrel recoil** (6 mm with the slide, as in the 92FS's
    short-recoil action) was kept at the user's call.

**Dragunov SVD (2026-10-30, for `BP_BattleRifle`).** User: "I added the
sniper pack, theres a Dragunov in there but the Rifle, mag and scope are
separate meshes. Can you help normalize this to our specs?"
- **The pack:** `/Game/SniperRiflePack/` (526 MB). It holds four rifles
  (AWM, Dragunov, R700, SV98M), each as a skeletal rifle, a separate skeletal
  and static magazine, and a static scope. There's also a generic
  `BP_Sniper` and a showcase level.
  - **Dragunov:** `SKM_Dragunov` with bones `Body`, `Trigger` and
    `Charging_Handle`, rigid-skinned. It's already **barrel +Y, cm**: the
    muzzle is at y 110.7, the butt at −27.9, and the handle on the right
    (−X). It's 138.6 cm long, against a real SVD's 122.5.
  - **Counts:** rifle 15.5k triangles, magazine 4.1k, scope (PSO-1) 7.2k
    plus a collision hull. One LOD each. 4K textures on the pack's own master
    (Diffuse, Normal, ORM). Texture set `_1`; `_2` is unused.
  - **Placement:** `BP_Sniper`'s defaults hold the magazine at
    (−0.11, 24.30, 0) and the scope at (−0.38, 16.91, 15.74). These are the
    Dragunov's: render-checked, the magazine sits in the well against its
    latch and the scope bracket on the left rail.
- **Sources:** the user exported the three pieces from Unreal into
  `ArtSource/Weapons/Dragunov/Source/` (the bridge can't export). Unreal
  FBXs come in at cm once the scene unit scale is 0.01 before the import.
  - The armature objects arrive scaled (9.4 and 1.25), but world-space
    vertices and bone heads are right.
- **Rig: `ArtSource/Weapons/Dragunov/RigDragunov.py`** (Blender 4.0,
  headless, the Benelli's pattern).
  - Merges rifle, magazine and scope at the pack offsets. The barrel stays
    +Y, so nothing turns.
  - **Root in the pistol grip:** the bounds centre of the rifle's vertices at
    y −4.5…5, z −3.5…1, on the bore's centre line. Cross-sections show the
    grip spans y −3…+3 there. In the pack's frame that's
    (−0.25, −0.58, −1.20), 1.3 cm from the pack's own origin.
  - **Bones:** 4, children of `root`, unrotated (bone X across the gun, so a
    socket wanting X down the barrel takes yaw 90).
    - `bolt` (the pack's `Charging_Handle`: the handle and carrier) at
      (−3.51, 32.01, 10.06);
    - `trigger` (the pack's pin) at (−0.06, 9.47, 5.58);
    - `magazine` at the magazine's own origin, (0.14, 24.88, 1.20).
  - **Slots:** `Body` (rifle and magazine share a texture set), `Scope` and
    `Lens` (the glass, 224 triangles on its own small set). First UV set
    only; the scope's lightmap UVs and collision hull are dropped. Normals
    unchanged (agreement 0.976 before and after).
  - **Output:** `SK_Dragunov.fbx` + `.blend`. 26,778 triangles, 20,668
    vertices, 138.6 cm.
  - **Checked:** Workbench renders at rest and posed (bolt back 8 cm,
    magazine dropped 15 cm, trigger 15°). All move cleanly.
  - **Quirk, left as authored:** the scope mount's clamp reaches about 1.4 cm
    inside the receiver's left wall. It shows through the port only while
    the bolt is back.
- **In Unreal (bridge, 2026-10-30, saved), `/Game/Dragunov/`:**
  - `SK_Dragunov` + `SK_Dragunov_Skeleton`, no materials or physics asset
    imported. Bones `root, bolt, trigger, magazine`; 21,587 render vertices;
    1 LOD.
  - **Moved in from the pack** (redirectors left behind), so the gun is
    self-contained:
    - the textures, renamed into `Dragunov/Textures/`: `T_Dragunov_*`,
      `T_Dragunov_Scope_*` and `T_Dragunov_Lens_*`, all max 2048;
    - `SM_Dragunov_Mag`, the dropped magazine. Its bounds match the skinned
      magazine exactly, so a `Magazine` socket on `magazine` at zero offset
      lines it up.
  - **Materials:** `MI_Dragunov_Body`, `_Scope` and `_Lens` are children of
    `M_TacticalPistol` (`BaseColor`, `Normal`, `ORM`; `Tint` white), on the
    three slots. `SM_Dragunov_Mag` gets `MI_Dragunov_Body`.
- **Next (user):**
  - **LODs:** 26.8k triangles against the 6–12k long-gun budget. Use the
    Benelli recipe (reduce LOD0, *Lock Mesh Edges*, 3 LODs).
  - **Sockets**, as suggested by the script, on `root` unless noted:
    - `MuzzleFlash` (0, 111.28, 9.92), **yaw 90**;
    - `AmmoEject` (−4.92, 30.90, 10.46), the right wall by the bolt;
    - `LeftHandGrip` (0, 45, 8.30), under the handguard, to tune;
    - `Magazine` on `magazine` at (0, 0, 0).
- **User, done 2026-10-30:** LODs 8,956 / 5,113 / 5,113 vertices. Sockets,
  all on `root` with yaw 90: `MuzzleFlash` (0, 114, 10), `AmmoEject`
  (0, 26, 11), `LeftHandGrip` (0, 41, 9).
- **`BP_BattleRifle` wired (bridge, 2026-10-30, compiled, saved; user: "wire
  up BP_BattleRifle"):**
  - **`Magazine` socket added** on `magazine` at zero (it was missing).
  - **`LeftHandGrip` set for the lock:** rotation **(pitch −29, yaw 151,
    roll 103)**, the Mossberg's unchanged (both meshes are barrel +Y, up +Z,
    left +X). Location **(6.5, 41, 9.5)**: the user's spot along the
    handguard, moved 6.5 left and 0.5 up.
    - The socket is where the wrist (`hand_l`'s origin) goes, so it sits
      beside the handguard, not in it. The Benelli's tested socket is
      likewise 5.5 left of its forend centre.
  - **`WeaponMesh`:** `SK_Dragunov`, **scale 0.93** uniform (129 cm,
    about 5% over a real SVD, as the Benelli at 1.4 is over a real M4),
    `AnimationSingleNode`. The old `Sniper_Rifle_A` was 111.5 cm at 1.0.
  - **Weapon:**
    - `FireAnimation`, `ReadyPose` and `LastShotAnimation` → None until the
      Dragunov has its own. `Fire_SniperRifle_W` was another skeleton's, with
      no Fire notify (the second silent placeholder), so the shot now sounds
      and flashes from code.
    - `MagazineSize` 12 → **10**; `MagazineMesh` `SM_Dragunov_Mag` on
      `Magazine`.
    - `bLockLeftHandRotation` on.
    - `GripLocationOffset` (1, 0, −2) → **(0, 0, 0)** (the root is in the
      grip). `GripRotationOffset` (0, −3, 8) kept, the usual +Y value.
  - **Kept:** `Sniper` ammo, `AnimType` Rifle, `GripStyle` PistolGrip, slot
    6, sounds, flash, the 7.62 casing, zoom, `ReloadDuration` 2.2,
    `DisplayName` "Battle Rifle" (renamed "Sniper Rifle" 2026-10-30, see
    *Weapon Blueprint names*).
  - **`BP_AmmoPickup_Sniper`:** `Amount` 12 → **10**, still one magazine.
  - **Tested (user, 2026-10-30):** "tested, works".
- **Animations (2026-10-30; user: "do the animations").**
  - **Script:** `ArtSource/Weapons/Dragunov/AnimDragunov.py` keys the rig in
    `SK_Dragunov.blend` at 60 fps, linear, one FBX per animation (mesh
    included for the importer).
    - **Posed in armature space** (the world here) rather than in pose-bone
      axes: the barrel runs to Blender −Y, so the bolt moves back along
      +Y, and the trigger turns about X through its pin (positive swings the
      blade back). Round-trip check: bolt exactly 8.00 / 7.50 cm back; the
      blade 3 cm below the pin moves 0.42 cm back when pulled.
  - **`A_Dragunov_Fire` (0.167 s):** carrier 0 → 8 cm back at frame 3, held
    to 4, home at 8, still at 10; trigger 8° from frame 0, released by 8. A
    little slower than the Benelli (a heavier action); the rifle fires every
    0.6 s.
  - **`A_Dragunov_LastShot` (0.167 s):** carrier 8 cm back at frame 3,
    settling to 7.5 (the bolt stop) by 5 and held; trigger released by 8.
  - **`A_Dragunov_Ready`:** the bind pose, 2 frames.
  - **Checked:** renders of the carrier and charging handle back, with the
    port open and no clipping.
  - **Imported (bridge, saved)** into `/Game/Dragunov/Animations/` on
    `SK_Dragunov_Skeleton`. Spare meshes deleted, `_Anim` renamed.
    - **Gotcha:** renaming `_Anim` onto the spare's name fails in the same
      script that deleted the spare. It worked on a second call.
  - **Notifies (user):** Weapon Sound `Fire` at frame 0 and `Eject` at frame
    3 (carrier fully back) on Fire and LastShot; none on Ready. Bytes
    confirm one `Fire` and one `Eject` in each.
  - **Wired (bridge, 2026-10-30, compiled, saved; user: "wire them up"):**
    `BP_BattleRifle`'s `FireAnimation` `A_Dragunov_Fire`,
    `LastShotAnimation` `A_Dragunov_LastShot`, `ReadyPose`
    `A_Dragunov_Ready`. The shot sound now comes from the `Fire` notify, and
    the casing from `Eject` (`bFireAnimationEjects`).
- **Cleanup:** the rest of the pack (AWM, R700, SV98M, the showcase level,
  `BP_Sniper`). *Done 2026-10-30: the whole `SniperRiflePack` is deleted
  (see Pack cleanup).*

**Gun scale vs the .45 (2026-11-11, user: "can you scale the m4 weapon relative to the pistol45").**
Measured headless (mesh bounds × component scale) against the real guns: the .45 (`SK_P1911`, 25.1 × 15.7 cm
as modelled) was 1.2 → ~1.37× life size; the M4 (`SK_AR4_CompactStock`, 82.0 × 26.1 cm) 1.1 → ~1.13×.
- **M4 → 1.33** ("go ahead with 1.33"; bridge on `BP_AssaultRifle`'s `WeaponMesh`, compiled, saved): ~109 cm
  in game. `GripLocationOffset` (1, 0, −2) → **(1.64, 1.47, −2.42)**, so the wrist stays on the same point of
  the grip: the gun grows about its origin (in front of the grip). Formula, in the `HandGrip_R` socket's
  frame (the wrist there is w = (−2.049, −7.012, 0)): o' = w − (s'/s)(w − o). Sockets (left-hand grip,
  muzzle, eject) scale with the mesh. `BP_Kamz` only carries the M4 (not a subclass).
- **The .45 → 1.1** (user, in the editor, saved 01:27): ~1.25× life; its offset left at (−0.5, 0, 2.5) (the
  compensated one would be (−0.63, −0.58, 2.29)). The M4 matched to that would be ~1.22 with (1.33, 0.77,
  −2.22). **User: "it looks ok without any adjustments"**: both stay as they are.
- **Consequence for the trigger finger:** at 1.33 the M4's trigger is ~3 cm further from the wrist than the
  poses were solved for; an L finger can't reach it (the best solve is a nearly straight finger). The
  installed poses are the L ones; left as they are for now.
- **Machine pistols (`SK_Uzi`, a Micro Uzi with a barrel grip, modelled ~life size):** the single was 1.3
  (~1.3× life, about the .45's ~1.25×), the dual 1.5; the user set the dual to match ("fixed that").
- **Pickups and drops at the hand's size (2026-11-11, user: "normalize scale with the pickups"; applied by
  Claude, "apply and build", compiled clean 01:41):** both took only the weapon's mesh asset, so every gun
  on the ground showed at scale 1 (the M4 at 1.0 against 1.33 in hand). Now `AWeaponPickup::OnConstruction`
  and `AWeaponDrop::Launch` also copy the weapon mesh component's `RelativeScale3D`; the drop's box extent
  and centring use the scaled bounds, so it still starts exactly where the hand held it; `BecomePickup`
  spawns the pickup with unit scale (the drop mesh's world scale would otherwise come on top of the
  pickup's own). The pickup Blueprints keep mesh scale 1 (they only offset the gun), so nothing of theirs
  is overridden; placed pickups update on load. Not seen in Play yet.

**AK-74u (2026-10-30, `BP_AssaultCarbine`).** User: "The M4 Stays, that is
the accurate rifle with less ROF, AK74u is fast fire rate, high damage but
also inaccurate spread"; "The AK74 asset is in the FPS Pack already"; "go,
make the AK-74u".
- **Mesh:** the FPS bundle's `SK_KA74U_Y` (the +Y variant; `_X` is the
  bundle's X-barrel copy). Already skeletal: `b_gun_Root` with `mag`
  (+`mag_bullets`), `trigger`, `magrel`, `shelleject`, `stock`
  (+`stock_ring`), `muzzleflash`, `firemode`. 73.8 cm (stock out), 9,134
  vertices, 1 LOD. Slots `M_KA74U` and `M_762x39_Empty` (the bundle's own
  materials, as on the M4).
  - **Correction (2026-10-30, from the FBX):** `b_gun_shelleject` is the
    **bolt carrier with its charging handle** (165 vertices, x −4.9…1.1,
    y 12.5…21.3, z 8.6…11.8; the handle sits on the right). So the AK
    *can* have a fire animation (made 2026-10-30, *Fire animation*
    below).
- **Stockless (user: "can we make the AK Stockless?").** It's a new mesh,
  not a hidden bone: pickups and drops show the class's mesh, so hiding the
  bone in code would leave the stock on them.
  - **Source:** the user's FBX export of `SK_KA74U_Y`, in
    `ArtSource/Weapons/AK74U/Source/`. The dialog named it `SM_KA74U_Y.FBX`,
    but it's the skeletal mesh.
  - **`ArtSource/Weapons/AK74U/StripStockAK.py`:** deletes every vertex on
    `b_gun_stock` (997) and `b_gun_stock_ring` (178) and nothing else. Now
    8,927 triangles, 50.3 cm (Unreal y −3.6…46.7). Render-checked: the
    receiver ends at its rear trunnion, with no holes.
  - **Round trip** with AnimPass's settings (unit scale 0.01 before the
    import; export primary Y / secondary X, `armature_nodetype` NULL, no
    leaf bones, all bones).
    - **Gotcha:** Blender turns the root bone into the armature object, so
      the body's root-skinned vertices come in with no group and export
      unweighted. Unreal binds unweighted vertices to the root on import:
      no warnings, asset validated.
  - **In Unreal (bridge, saved):** `/Game/AK74U/SK_KA74U_Stockless` on the
    existing `SK_KA74U_Y_Skeleton` (the bones match, the stock bones stay
    unweighted), bounds y −3.62…46.68. Both materials set. Our three sockets
    copied from `SK_KA74U_Y` (they're on the mesh; the bundle's two are on
    the skeleton and came along). Now `BP_AssaultCarbine`'s mesh.
    - Same root and axes, so the grip offsets, sockets and magazine drop
      are unchanged.
- **Bundle frames (learned from the M4, `SK_AR4`, same bundle):**
  - The bones are turned relative to the mesh: the muzzle bone's Z runs
    out of the barrel, hence the M4's tested `MuzzleFlash` (0, 0, 1)
    pitch 90.
  - The static magazines are built in the magazine bone's frame, and that
    frame matches the bundle's **X** variant. The M4 drops
    `SM_AR4_Mag_Empty` on `b_gun_mag` at zero, so the AK uses
    **`SM_KA74U_Mag_Empty_X`**, not `_Y`.
  - The bundle's own AK sockets (`Muzzle`, roll −90; `ShellEjectionSocket`
    on the root) don't put X down the barrel, so they're unused.
- **Sockets added (bridge, saved)**, copied from the M4's, bone-relative:
  `MuzzleFlash` on `b_gun_muzzleflash` (0, 0, 1) pitch 90; `AmmoEject` on
  `b_gun_shelleject` (0, 0, −3) pitch 90; `Magazine` on `b_gun_mag` at zero.
  **`LeftHandGrip` not added:** it lives on `b_gun_Root`, which sits at a
  different place per gun. The user places it; until then the hand follows
  the clip.
  - **2026-11-11 (user: "the AK74u is not aligning like the M4, it rolls when looking around"):** the
    user's socket is (29, −9, −4) with no rotation, and `bLockLeftHandRotation` is off, so the hand
    follows the clips' wrist and rolls with the aim offset. The two roots are turned differently
    (Blender, FBX space): the M4's `b_gun_Root` has Z down the barrel and Y up; the AK's (re-exported
    stockless) X down the barrel and Y up; both meshes share the component axes. The M4's hand angle
    (13, 151, −167) converted into the AK's root frame (`Tools/AnimAuthoring/TriggerFinger/bl_convert_grip.py`,
    round trip exact): **(pitch 58.45, yaw 64.54, roll 80.91)**. Proposed: set it on the AK's socket and
    turn the lock on (bridge). **Not applied by Claude; the user, 2026-11-11: "ak left hand is ok now".**
    The conversion stays here if the lock is wanted later.
- **`BP_AssaultCarbine`** (a copy of `BP_AssaultRifle`, compiled, saved):
  - `SK_KA74U_Y` (since swapped for `SK_KA74U_Stockless`, above) at the
    M4's scale 1.1; grip offsets the M4's (1, 0, −2), (0, 0, 0) as a start.
  - **Stats vs the M4:** `TimeBetweenShots` 0.075 (800 a minute; M4 0.1),
    `BaseDamage` 38 (30), `Spread` 1.5 (0.6), `SustainedSpread` 4 (2),
    `MovingSpreadMultiplier` 1.8 (1.5). Magazine 30, `Carbine` ammo,
    `StartingReserveAmmo` 60, slot 5, `DisplayName` "AK-74u" (renamed
    "AKS-74U" 2026-10-30).
  - `DropAsClass` → itself (the copy pointed at the M4's). `FireAnimation`
    → None (the M4's `A_AR4_Fire` is on the AR4 skeleton), so the shot sounds
    and flashes from code. `bLockLeftHandRotation` off until the socket is
    calibrated.
  - **Sounds:** the Real_Recorded AKM set: `AKM_Single_Shot_Cue`,
    `AKM_Mag_Out_Cue`, `AKM_Mag_IN_Cue`, `AKM_Cocking_Cue` (Chamber),
    `AKM_Draw_Cue` (Equip). The shot cue got the revolver's `ATT_Gunshot` and
    concurrency override (8 per owner, StopOldest, 0.25 s steal); the four
    handling cues got `ATT_WeaponFoley`. Volumes untouched.
  - Casing `cal5_45_Cartrige` and the M4's flash; icon still the M4's
    (`modern_rifle__12_`).
- **Test loadout:** added to `BP_Player_CC`'s `StartingLoadout`.
- **Found on the way, not fixed:** the M4's `M4_Single_Shot_Cue` has **no
  attenuation or concurrency override** (full volume at any distance, 16
  voices), unlike the revolver/SMG/MilitaryWeapSilver cues. Other fire cues
  added since 10-23 may share this; audit them all.
- **Tested (user, 2026-10-30):** "tested, works" (stockless, flash,
  casings, magazine drop, sounds).
- **Fire animation (2026-10-30; user: "do the fire animation").**
  - **Script:** `ArtSource/Weapons/AK74U/AnimAK.py` keys the stockless
    FBX's rig in AnimPass's way (the same bundle as the M4): unit scale
    0.01 before the import, posed in world space (barrel −Y, so back is
    +Y; the trigger turns about X through its pin), exported primary Y /
    secondary X, all bones. 60 fps, linear.
    - **Gotcha:** the armature object is rotated (the root bone became
      it), so a pose bone's own space isn't the world's. A test move along
      armature +Y went *up*. Pose from `arm.matrix_world @
      bone.matrix_local`, as the script does.
  - **`A_AK74U_Fire` (0.117 s, 7 frames):**
    - **Carrier** (`b_gun_shelleject`): 8 cm back at frame 1, held to 2,
      home at 4. The AK fires every 4.5 frames, so the cycle ends before
      the next shot.
    - **Why 8 cm:** at 8 the charging handle reaches the rear of the port
      and the port is open; at 9.5 it runs past the port. 8 is also the
      SVD's.
    - **Trigger:** 8° (as the M4's; the blade moves 0.42 cm back), held to
      frame 5 and released by 7. It stays pulled past the next shot, so a
      burst never flickers it, and it lets go after the last one. The
      gun rests on the last frame (no `ReadyPose`), which is the bind pose.
    - **No `LastShotAnimation`:** the AK has no bolt hold-open.
  - **Checked:** re-imported: carrier 8.00 / 8.00 / 4.00 / 0 cm on frames
    1–4, blade 0.42 cm, no other bone moves. Renders of the carrier back:
    handle at the rear of the port, port open, no clipping.
  - **Imported (bridge, saved):** `/Game/AK74U/Animations/A_AK74U_Fire` on
    `SK_KA74U_Y_Skeleton` (10 bones digested, validated). Imported under a
    temporary name, so the `_Anim` rename worked in a second call without
    colliding with the spare mesh (deleted).
  - **Notifies (user):** Weapon Sound `Fire` at frame 0 and `Eject` at
    frame 1 (carrier back). Bytes confirm one `Fire` and one `Eject`. The
    `AmmoEject` socket rides on the carrier, so the casing leaves from the
    rear of the port.
    - **Gotcha:** `ObjectTools.get_properties` can't read an
      AnimSequence's `Notifies`, so the bridge can't check notify frames.
  - **Wired (bridge, 2026-10-30, compiled, saved; user: "wire them up"):**
    `BP_AssaultCarbine`'s `FireAnimation` is `A_AK74U_Fire`.
    `LastShotAnimation` and `ReadyPose` stay None. The shot sound now
    comes from the `Fire` notify and the casing from `Eject`
    (`bFireAnimationEjects`).
  - **Tested (user, 2026-10-30):** "tested, works".
- **Next (user):** `LeftHandGrip` on `b_gun_Root`, then calibrate and lock;
  LODs if wanted; an AK icon.

**MP5 (planned, 2026-10-30).** User: "Add MP5 SMG. A fast laser accuracy low
damage SMG." It's the Submachine Gun of the 2026-10-29 ammo split (see *Ammo
split*).
- **Role vs the rest:** a high rate of fire, near-zero spread and low damage
  per round. It's the opposite trade from the AKS-74U, which is fast, hits
  hard and sprays.
- **Not built.** No MP5 is in the project: the FPS bundle has none. A model
  is needed from the user.
- **When built:**
  - `EAmmoType::SubmachineGun` already exists. It gets its five-magazine
    cap on both players; until then it falls back to 240.
  - Its own ammo box.
  - The usual intake: the spec's *Adding a weapon*.
  - Numbers to agree with the user then (rate, damage, spread, magazine).
  - In-game name: the lore notes call it the Submachine Gun.
  - Whether it also comes as a dual pair is open.

**Gunfire concurrency (2026-10-19).** Fire sounds have long tails (SMG 5.9 s,
sniper 5.3, shotgun 4.3), so rapid fire from several enemies ran out of voices.
Each fire sound overrides concurrency on the asset: `MaxCount` 3,
`bLimitToOwner` (the weapon actor, so a dual pair shares 3), `StopOldest`,
`VoiceStealReleaseTime` 0.05. A new weapon's fire sound needs the same.
Open: the player's own shots play 3D from the muzzle and shift as the camera
moves; likely 2D for the locally controlled player. **Gotcha:** the pack's sockets need the X axis
down the barrel; the bladed hand turn and the casings steer by the muzzle's X.

**Starting loadout (2026-10-10):** on `UWeaponHolderComponent`.
- `StartingWeaponClass` is spawned and equipped first.
- `StartingLoadout` (array) is added after it, hidden. Classes already carried
  are skipped, e.g. the single that the duals imply.
- `bStartWithFullAmmo` fills each carried type's pool to `GetMaxAmmo`.
- `BP_PlayerCharacter`: duals in hand, all six weapons, full ammo — a
  testing loadout, not a design decision. Enemies keep a single starting
  weapon.

### Pickups and the backpack (2026-10-08)
**No carry limit ("magic backpack").** `MaxCarriedWeapons` was removed;
`AddWeapon` refuses only null or already-carried weapons. Its
`bAddStartingReserve` parameter is false for pickups, which bring their own
rounds.

**Weapon selection — number keys by category (Max Payne 1):**
- Each weapon has a `WeaponSlot`: 2 pistols (single and duals), 3 shotguns,
  4 SMGs/rifles (close-range rifle), 5 sniper (battle rifle); 1 is kept free
  for melee.
- `SelectSlot(Slot)` equips the first carried weapon in that slot, or the next
  one if that slot is already equipped, wrapping in `SlotOrder` (pickup order
  before 2026-10-31).
  (`InSlot.Find(Equipped)` returns −1 when not found, so +1 lands on index 0.)
- Input: `IA_WeaponSlot1`–`5` (copies of `IA_Reload`) on keys 1–5 in
  `IMC_Default`, listed in the character's `WeaponSlotActions`. Bound in a loop
  with the slot number as a delegate payload.
- Not set yet: *Player Mappable Key Settings* on the actions (an instanced
  object the bridge can't write). Add them in the editor when a rebinding
  screen exists.

**Selection order and pickup auto-switch (2026-10-31).** User: "Only change
the weapon when picking them up if they are better than the current weapon
… determined by their number in the weapon selection and order in that
particular section." The order, from the user:

| Slot | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 2 | `BP_Pistol45` | `BP_DualPistol45` | `BP_Pistol9mm` (Beretta) | `BP_DualPistol9mm` | `BP_Revolver` |
| 3 | `BP_PumpShotgun` | `BP_AutoShotgun` (Benelli) | | | |
| 4 | `BP_MachinePistol` (Uzi) | `BP_DualMachinePistol` | MP5 (3, when its model arrives) | | |
| 5 | `BP_AssaultCarbine` (AK74u) | `BP_AssaultRifle` (M4) | | | |
| 6 | `BP_SniperRifle` (Dragunov) | | | | |

`BP_Pistol45_EnemyOnly` is 1 too (it drops as the .45). `BP_GrenadeLauncher`
is left at 0 (out of the game).
- **`AWeaponBase::SlotOrder`** (int, EditDefaultsOnly, default 0) is the place
  within the slot. **`RanksAbove(Other)`**: a higher `WeaponSlot`, or the same
  slot and a higher `SlotOrder`.
- **`GiveWeapon`** switches only if `NewWeapon->RanksAbove(*EquippedWeapon)`
  (and `bAutoEquipOnPickup`). Holding the .45, a Beretta or an Uzi switches;
  the reverse doesn't. A second .45 unlocks the .45 duals (order 2) and
  switches; the same while holding the Beretta (3) doesn't.
- **`CarriedWeapons` stays sorted** (`InsertCarried`: ahead of the first
  weapon that ranks above it, so ties keep pickup order). The wheel's
  segments and `SelectSlot` both read this list, so they follow `SlotOrder`
  instead of pickup order. It also replaces the old "insert the implied
  single ahead of the duals" step, since the single ranks below its duals.
- **Known quirk:** the wheel's `Selected[type]` is an index. A pickup that
  sorts ahead of it shifts what that type shows next time the wheel opens.
  The gun in hand is unaffected.
- Built with "apply and run": rebuilt clean in 20 s; the DLL (21:04:22) is
  newer than the source (21:03:50); bridge up. `SlotOrder` set on the 13
  Blueprints by the bridge, read back and saved (the first save was refused
  while the editor was in Play). **Tested (user, 2026-11-01): "46 and 47 are
  good".**

**`AAmmoPickup`** (`Source/ProjectBopis/Pickups/`):
- Trigger sphere (60) + a static mesh with no collision; `AmmoType`, `Amount`
  (per placed instance), optional `PickupSound`.
- Walk-over → `Holder->AddAmmo`; what doesn't fit stays; destroyed when
  empty; never respawns.
- Works even with no weapon of that type carried (Max Payne style).
- Triggers once on entry: standing on a box with a full pool needs a step off
  and back on.
- `BP_AmmoPickup_Pistol` (`ThirdPerson/Blueprints/Pickups/`): the
  `cal45_PaperBoxOpen` mesh, offset −60 so it sits on the floor.

### First aid (2026-10-28)
Design (notes, Part 4 *Healing*): the only healing item. Tap to use; it heals
half of max health; carry up to 3; no animation, only a sound and a white
flash. Built with "apply and run": rebuilt clean in 28 s; the DLL (19:04:51)
is newer than the source (19:04:08); bridge up.
- **The pool:** kits live in the ammo pool like grenades, as
  `EAmmoType::FirstAid` (appended last, so saved enum values are
  unchanged). The holder's `MaxAmmoByType` caps them: **FirstAid = 3** on
  `BP_PlayerCharacter` and `BP_Player_CC`. Without that entry the cap falls
  back to `DefaultMaxAmmo` (240). `bStartWithFullAmmo` only fills the
  carried weapons' types, so it doesn't hand out kits.
- **`UHealthComponent::Heal(Amount)`:** adds up to `MaxHealth`; does nothing
  once depleted (no revive).
- **`AProjectBopisCharacter::DoHeal`** on `HealAction` (Started, i.e. a tap):
  - **Refused:** dead, the weapon wheel open, or at full health (so a kit is
    never wasted).
  - **Otherwise:** `TakeAmmo(FirstAid, 1)` →
    `Heal(MaxHealth × FirstAidHealFraction 0.5)` → `FirstAidSound`
    (`PlaySound2D`) → `StartCameraFade(FirstAidFlashAlpha 0.6 → 0,
    FirstAidFlashDuration 0.3 s, white)`.
  - Works mid-roll and mid-dive, since there's no animation.
  - The flash runs in game time, so it lasts longer in slow motion.
  - A camera fade replaces any running fade. The level exit's fade to black
    runs with input off, and at level start the player is at full health,
    so in practice the two don't meet.
- **`StartingFirstAidKits`** (0) on the character, added to the pool in
  `BeginPlay`. How many the player starts with is a design question.
- **HUD: its own element** (user: "Do not shove it into WBP Health").
  - **`UFirstAidWidget`** (`UI/FirstAidWidget.h/.cpp`, a
    `UPlayerHUDElementWidget`) with `GetFirstAidCount()` (BlueprintPure).
    The layout goes in a Blueprint child, `WBP_FirstAid`, placed in
    `WBP_PlayerHUD`.
  - It was first put on `UHealthWidget`, then moved here, and
    `UHealthWidget` reverted. Rebuilt in 18 s; the DLL (19:23:26) is newer
    than the source (19:22:55); bridge up.
  - The cap (3) isn't exposed: the holder's `GetMaxAmmo` is protected. Add
    a getter if the HUD needs it.
- **Assets (bridge, 2026-10-28):**
  - `IA_Heal` is a copy of `IA_Grenade`, so it's digital. It's set as
    `HealAction` on both player Blueprints.
  - `BP_FirstAidPickup` (`ThirdPerson/Blueprints/Pickups/`) is a copy of
    `BP_AmmoPickup_Grenade`: `AmmoType` FirstAid, `Amount` 1, mesh
    `/Game/UltimateHealthPack/Meshes/SM_FirstAidKit` at scale 1 and z −4.
    It keeps the grenade pickup's `PickupSound`
    (`Pistol_ReloadMagInsert02`).
  - The pack (`/Game/UltimateHealthPack/`, 150 MB, 90 assets) has no sounds.
    It also has `SM_FirstAidKit02`, `SM_MedicalPouch`, and
    `MI_FirstAidKit01–03` colour variants.
- **Bridge note:** `get_properties` returns a `TMap<EAmmoType,int32>` as a
  dict with lower-camel enum keys (`sMG`, `firstAid`). `set_properties`
  accepted `FirstAid`.

**`AWeaponPickup`:**
- Its own `WeaponClass`; the mesh is taken from the class's default object in
  `OnConstruction`, so no per-pickup mesh setup.
- `AmmoMode`: **Fixed** (`FixedRounds`) or **Random**, rolled in `BeginPlay`:
  `BaseMagazines` 1 plus 0 to `RandomExtraMagazines` 0.5 of the weapon's magazine (2026-11-06,
  user: "1 mag + random(0, half mag)"; was half to full). Tune them on `BP_WeaponPickup`; the
  per-gun pickup Blueprints are its children.
- **New gun:** a magazine goes in it and the rest to the shared pool, since
  `SetAmmoInMagazine` clamps to the magazine size. **A gun already owned:** fills the pool as far
  as it can and goes, and what doesn't fit is lost (user: "fill the max and consume the pickup").
  With the pool already full nothing is taken and it stays. `AAmmoPickup` still keeps leftovers.
- On walk-over, in order:
  1. **Not carried:** `Holder->GiveWeapon(Class, Rounds)` spawns it hidden, loads
     the magazine with the rounds, adds it and equips it if `bAutoEquipOnPickup`
     (a player option, on by default) **and it ranks above the weapon in hand**
     (see *Selection order* below). Empty hands always equip it. Consumed.
  2. **Carried, and its `DualWieldClass` isn't:** the dual version is unlocked
     the same way, and the single stays (separate selections, Max Payne 1).
     Consumed.
  3. **Otherwise:** rounds go to the pool; the remainder stays.
- `BP_WeaponPickup`: its mesh sits 50 units below the trigger centre.

**Single ↔ dual links on the weapon:**
- `DualWieldClass` (`BP_Pistol` → `BP_DualPistols`).
- `SingleWieldClass` (`BP_DualPistols` → `BP_Pistol`): adding a dual weapon also
  adds its single if missing. It's loaded from the pool, inserted ahead of the
  duals so slot 2 cycles single → duals, and doesn't take the equip. So starting
  with duals gives both.
- `FindCarriedWeapon` matches the **exact** class.

**Later:** enemy drops can spawn `AWeaponPickup`s, filling the rounds from the
enemy's magazine instead of Random.

### Gameplay message feed (2026-10-29)
User: "a general message UI like 'Picked up x ammo', 'Quick Saved' etc. … It
has to stack so that it can show multiple messages lets go with 5 messages at
once".
- **`UGameMessageSubsystem`** (`UI/`), a `ULocalPlayerSubsystem`:
  - **Lifetime:** one per player, created by the engine. It isn't on the
    character, so the feed outlives a death restart or a level load.
  - **Posting:** `ShowGameMessage(WorldContext, Text, Seconds = 3)` is static
    and also a Blueprint node. It goes to the first local player's feed.
    `AddMessage` ignores empty text.
  - **Storage:** `TArray<FGameMessage>` (text and `EndTime`), oldest first,
    capped at `MaxMessages` = 5 (`static constexpr`). A new line drops
    expired ones, then the oldest if full.
  - **Clock:** `FPlatformTime::Seconds()`, so Focus and shootdodge slow motion
    and pauses don't stretch a line.
  - **Merging (2026-10-29).** User: "if the same message appears, i want it
    to update the number of the existing message instead of pushing another
    new message and push it to the start of the stack … I dont want stacking
    45 ammo pickups with different nummber".
    - Each line has a `Key`: its wording before the count is filled in.
    - `ShowCountedGameMessage(WorldContext, Pattern, Amount, Seconds)` adds
      `Amount` to a live line with the same pattern (the running total is in
      `FGameMessage::Amount`), re-formats `{Amount}`, and moves the line to
      the newest place with its time reset.
    - Plain `ShowGameMessage` keys on its text, so a repeat refreshes and
      moves the line instead of stacking.
    - Shared by both: `AddLine` removes expired lines and the line with the
      same key, then adds.
    - Same wording, same line: both shotgun boxes ("shotgun shells") merge
      with each other.
- **`UGameMessageWidget`** (a HUD element):
  - **Lines:** found by name in `NativeOnInitialized`, Text Blocks
    `Message_0`..`Message_4` (the wheel's `Count_%d` pattern).
  - **Each tick:** fills them oldest first, so the newest is at the bottom.
    The rest collapse, so a bottom-anchored Vertical Box grows upward.
  - **Fade:** `FadeOutTime` 0.5 s of render opacity at the end of a line's
    life.
  - **Allocation:** the live list is a `TInlineAllocator<5>` array, so there
    is no allocation per frame.
- **Ammo wording is one table in code** (since 2026-10-29, the weapon-pickup
  change). `AmmoMessagePattern(EAmmoType)` in `GameMessageSubsystem.cpp`
  holds it, and `ShowAmmoMessage(WorldContext, Type, Amount)` posts it,
  counted.
  - **Why code:** ammo boxes and guns taken for their rounds call the same
    function, so they word a type identically and merge into one line. A
    per-box field couldn't be found from a gun.
  - **Callers:** `AAmmoPickup` and `AWeaponPickup`.
  - **The old field:** the per-box `AAmmoPickup::PickupMessage` was removed.
    The values the bridge had set on the 11 boxes are orphaned data, which
    loading ignores and the next save drops.
  - **The table** (shotgun types share a line):
- *Superseded.* `AAmmoPickup::PickupMessage` (FText, default "Picked up {Amount}
  rounds") was posted with `ShowCountedGameMessage(this, PickupMessage, Taken)`.
  A partial take reports what was actually taken, and boxes picked up while
  the line is up add to it. It was set per box as follows; the code table
  keeps the same wording:

  | Box | Message |
  |---|---|
  | .45 / 9mm / machine pistol / rifle / sniper / .357 boxes | "Picked up {Amount} … rounds" |
  | both shotgun boxes | "Picked up {Amount} shotgun shells" |
  | grenade and launcher-grenade boxes | `{Amount}\|plural(one=grenade,other=grenades)` |
  | first aid | `{Amount}\|plural(one=kit,other=kits)` |

  Empty means no message.
- **Weapon pickups and drops (2026-10-29).** User: "weapon pickup do not give
  me a message, if I already have the weapon it should give me the picked up
  ammo message as well". `AWeaponPickup::TryGive` (enemy drops become one when
  they land) posts:
  - **New gun:** "Picked up {DisplayName}" (`ShowWeaponMessage`, plain).
  - **Second copy:** the same, with the dual class's name ("Dual 9mm
    Pistols").
  - **Already carried:** `ShowAmmoMessage` for what it gave, merging with
    box lines of that type.
  - **Names:** they come from each gun's `DisplayName` (the wheel name).
- **Layout:** `WBP_GameMessages` (user, made and tested 2026-10-29) in
  `WBP_PlayerHUD`.
- **Not yet:** save messages (no save system yet).

### Equip animation (2026-10-08)
- **Trigger:** `UWeaponHolderComponent::EquipWeapon` ends by calling
  `AProjectBopisCharacter::PlayEquipAnimation(Weapon)`. That covers every
  equip: number keys, pickup auto-equip, the starting weapon. The holder still
  swaps the gun **instantly**; the animation plays over it (user decision for
  now — a mid-animation swap on a notify is the later upgrade).
- **Montages:**
  - `EquipMontages` / `OffhandEquipMontages`, keyed by anim type like fire and
    reload.
  - `AM_Pistol_Equip` (pistol, pistolOneHanded, dual) and `AM_Rifle_Equip`
    (rifle, shotgun, pumpShotgun) in `DefaultSlot`.
  - `AM_Pistol_Equip_Offhand` (dual) in `OffhandSlot`.
  - All in `Characters/Heroes/.../Actions/`, from Lyra's full-pose
    `MM_Pistol_Equip` / `MM_Rifle_Equip` (the `_Additive` variants are
    unused).
- **Fire is blocked during equip** (user decision): `DoFire` returns while
  `IsEquipAnimating()` (`ActiveEquipMontage` still playing). That covers
  full-auto, since `DoFireHeld` goes through `DoFire`. Aim, move and further
  switching aren't blocked.
- **Slot effects:** the equip montage, in `DefaultSlot`, cuts off the previous
  weapon's fire/reload montage. `ActiveReloadMontage` then clears itself in
  `UpdateReloadMontage`. While it plays it raises the upper body, then the drop
  eases back to lowered.
- **Known look issue (left for later):** Lyra's equip ends with the gun pointed
  straight ahead, then eases down to lowered, which reads oddly. Options:
  - blend the montage out early (`BlendOut` / `BlendOutTriggerTime`);
  - trim or re-author the clip to end near the lowered pose;
  - keep the weapon raised for a moment after equipping.

### Fire result

```
EFireResult { Fired, RateLimited, Empty, Reloading, NoWeapon }
```

Ammo is deliberately **not** folded into `CanFire()`. Rate-limited and empty
need different responses — rate-limited must be silent, empty must click and
optionally auto-reload — so the enum widens the channel that already existed
rather than adding a parallel one.

The dry-fire path resets `TimeSinceLastShot`. Without it `CanFire()` stays
true every frame and a held trigger machine-guns the click.

### Reload

Timer-driven via `ReloadDuration`, **not** notify-driven. A notify would put
authoritative timing inside an animation asset the weapon can't see, and would
break for any holder whose montage differs. The montage plays alongside as
feedback; `ReloadDuration` should be tuned to match it.

Partial magazines are **kept, not discarded** — the remainder stays in
reserve.

The ammo gate lives in `Fire()`, so future AI inherits it. `bInfiniteReserve`
is the opt-out.

**Reload styles (2026-10-03).** `EReloadStyle` on the weapon: `Magazine`
(default — the timer above) or `PerRound` for tube-fed shotguns.
`PerRound` waits `ReloadStartDelay`, then loads **`RoundsPerLoad`** rounds
(default 1; 2 on both shotguns, 2026-10-06) every `TimePerRound` via a
self-re-arming `LoadRound()` timer until full or the reserve is dry — a batch
stops short if the magazine fills or the reserve runs out mid-batch. Each
round is committed as it goes in. **Firing interrupts a `PerRound` reload**
when at least one round is loaded — `Fire()` cancels the reload and shoots;
with nothing loaded it still returns `Reloading`. Not modelled: chambering
after a reload from empty.

**Per-round reload animation (2026-10-06).** `AM_Shotgun_Reload` has sections
`Start` → `Loop` (one load cycle; linked `Loop → Loop` in the asset) and `End`
(the rack, unlinked). Timings match the sections: `ReloadStartDelay` = Start
length, `TimePerRound` = Loop length (user-set). The character drives it in
`UpdateReloadMontage()` (Tick), polling weapon state — no delegates needed:
- **Loop wrap:** section jumps inside a montage never blend, and the clip has no
  matching pose at the wrap, so it snapped. A blend-time (`ReloadLoopBlendTime`,
  0.15) before Loop's end, it re-plays the same montage from Loop's start via
  `Montage_PlayWithBlendIn(..., bStopAllMontages = true)` — the old copy fades
  out as the new one fades in. (`false` left the old copy looping underneath
  forever.)
- **End:** once the weapon stops reloading (full, dry, or swapped), Loop's next
  section is re-pointed to `End` (`Montage_SetNextSection`, this playthrough
  only) — the current insert finishes, then the rack plays. **Since
  2026-11-02 only when the gun needs it:** `AWeaponBase::NeedsRackAfterReload()`
  (a pump, `bRackAfterEmptyReload`, whose reload began empty) and the
  montage has an End. Otherwise Loop's next section is `NAME_None`, so the
  montage ends with the last insert and blends out. (2026-10-25 to 11-02 a
  character flag, `bPlayReloadEnd`, off — user: "Just dont rack it at all for
  now"; removed.) See *Shotgun rack after a reload from empty*.
- `ActiveReloadMontage` tracks the montage from `DoReload` until it stops;
  `IsReloadAnimating()` exposes that so the AnimBP keeps the left-hand IK off
  through the whole montage, rack included (the weapon's `IsReloading()` goes
  false before the rack).
- Montages without a `Loop` section (magazine reloads) are untouched.

**Shotgun rack after a reload from empty (2026-11-02).** User: "make a pump only
animation. Currently, after the shotgun reloads, we do not have a after load
'pump' because the pump is part of the shot"; "I need it for the reload"; rack
**only from empty** (picked over "after every reload"). **Tested in PIE
(user: "it works").**
- **Why only the Mossberg:** `BP_PumpShotgun` is now the Mossberg 500
  (`/Game/Mossberg/`, anim type `PumpShotgun`). Its pump moves only through its
  own gun animation (`A_Mossberg_Fire`: the `pump` bone 9 cm toward the stock,
  back by 0.20 s, home by 0.33 s; `PumpBoneName` None, so the `Pump` curve
  does nothing for it). `LeftHandGrip` sits on that `pump` bone, so the
  IK'd left hand follows whatever the gun's pump does. The Benelli
  (`BP_AutoShotgun`) keeps `AM_Shotgun_Reload`, whose End (the old slap) never
  plays.
- **Code** (applied by Claude, "apply and run"; rebuilt clean 14:49):
  - `EWeaponSound::Rack`: no sound of its own. `PlayWeaponEvent` plays
    `RackAnimation` on the weapon mesh (woken, at `ReloadSpeed`).
  - `AWeaponBase::bRackAfterEmptyReload` (*Weapon|Ammo*, per-round only) and
    `bReloadStartedEmpty` (set in `Reload`: the magazine was empty).
    `NeedsRackAfterReload()` = both.
  - `ABopisCharacterBase::UpdateReloadMontage`: Loop's next section is `End`
    only if `NeedsRackAfterReload()` and the montage has an End. The
    character flag `bPlayReloadEnd` is gone.
- **Assets:**
  - `MM_Shotgun_Reload_Pump`: `MM_Shotgun_Reload` with the End (from 1.33 s)
    re-made in Blender. Start and Loop match the original (worst 0.0004).
    - The gun comes back up to ready, and the upper body eases from the
      slap's twist into the ready pose.
    - The left hand goes from the loading port to the pump grip by 1.52 s.
    - It rides the pump 9 cm back and home in step with the gun's stroke,
      and the gun kicks 1.5 cm back and 2° down as the pump comes back.
    - Then it stays on the grip.
    - `HandGrip` curve: 0 until 1.42, 1 from 1.52 to the end, so in game the
      IK holds the hand on the socket, which rides the pump.
  - `AM_Shotgun_Reload_Pump`: a copy of `AM_Shotgun_Reload` (Start/Loop/End)
    on the new sequence. Notifies: RoundIn 1.3266, **Rack 1.55**.
    `BlendOutTriggerTime` 0.83, so it blends out from ~2.0 s instead of
    holding the ready pose to 2.83.
  - `A_Mossberg_Rack` (`/Game/Mossberg/`): `A_Mossberg_Fire` with every bone
    but `pump` held at frame 0 (set through the sequence's
    `AnimSequencerController`; the shell bone no longer moves). Its only
    notify is **Pump at 0.1712**, so there's no Fire sound and no ejected
    casing.
- **Data** (bridge, saved 14:52):
  - `BP_PumpShotgun`: `bRackAfterEmptyReload` on, `RackAnimation`
    `A_Mossberg_Rack`.
  - `BP_PlayerCharacter` / `BP_EnemyBase`: `ReloadMontages[PumpShotgun]` →
    `AM_Shotgun_Reload_Pump`. Set on the four CC children too and all seven
    compiled; the children still inherit on disk.
- **Pipeline:** `Tools/AnimAuthoring/ShotgunRack/` (the revolver's approach).
  The folder was deleted once done (2026-11-02). It was never committed;
  its shared parts are in `Tools/AnimAuthoring/lib/`.
  - `import_ue.py` makes all three assets.
  - Python gotcha: a montage's `slot_anim_tracks` can be set, but its nested
    struct arrays come back as copies. Rebuild each level (segments, track,
    tracks) and set it back, or the edit is lost silently.
  - `composite_sections` (montage sections) isn't reachable from Python, so
    new sectioned montages start as copies of one that has the sections.

**Reload upgrades (2026-10-17/18, user-confirmed):**
- **Through a roll:** at a roll's start, `HoldReloadForRoll` decides what
  happens to a reload in progress.
  - **Magazine reloads** at least `RollReloadKeepFraction` (1/3) done
    (`AWeaponBase::GetReloadProgress`) are cancelled and held. When the roll
    ends, `Reload()` + `CompleteReloadNow()` fill the magazine through the
    normal `FinishReload`, with no animation. Less than 1/3 done: cancelled.
  - **Per-round weapons** (shotgun): the cycle under way goes in after the
    roll (`CompleteReloadNow` loads `RoundsPerLoad` rounds), then loading
    stops.
  - The held reload belongs to the gun in hand (`RollHeldReloadWeapon`). A gun
    picked up mid-roll drops it.
- **Quick reload in the air:**
  - During a dive's flight (`IsAirborne()`), reload runs at `AirReloadSpeed`
    3×. `Reload(Speed)` divides the timers, and
    `PlayReloadAnimation(Weapon, PlayRate)` plays the montage(s) at the same
    rate (`ActiveReloadPlayRate`, kept for the Loop restarts).
  - It doesn't end the dive's slow motion. (Since 2026-10-30 no reload ends
    Focus; the speed now follows the moment, see *Focus reload speed*.)
  - Auto-reload works in the air too (`bAirAutoReload`).
  - The user found 3× readable. At 5× the montage blends, which don't scale
    with play rate, washed it out. Scaling the blends is noted for anything
    faster.
- **Quick draw in the air:** the virtual `GetEquipPlayRate()` returns
  `AirEquipSpeed` (3×) mid-flight. `PlayEquipAnimation` plays the equip
  montage(s) at that rate, and firing waits only on `IsEquipAnimating()`, so
  the gun is live as soon as it ends.
- **Seen in the dive branch:**
  - `ProneReloadAlpha` (the dive branch's upper-body montage layer) now
    rises for an equip as well as a reload.
  - The dive's aim correction lets go during either.
  - With duals, the left arm takes the **mirrored off-hand montage** there
    too. See *Dual pistols in the dive: off-hand montages and recoil*.
- **The left arm follows the gun mid-dive:** each frame of the flight and the
  landing, `SetLeftArmSimulating(FreesLeftArm(), …)` takes the loose left
  arm off physics when you switch to a two-handed gun, and puts it on for the
  one-handed pistol.
- Settings: `BP_PlayerCharacter`, *Combat|Reload*.

### Charging styles: the M4 reload (2026-11-02)

User: "the reload animation for rifles is using the AK Reload in terms of
charging handle pull. Are you able to make an animation I can use for the M4
and MP5 (later on)"; "do the rear pull". **Tested in PIE (user: "your charge
handle is in now").**

- **Code:**
  - `EChargingStyle` (`WeaponBase.h`): `Standard` (the anim type's own
    reload; the rifle reload works an AK's side handle), `RearHandle` (M4),
    `HKSlap` (MP5).
  - The weapon states which (`ChargingStyle`, *Weapon*). The character maps
    it in `ChargingReloadMontages`; `PlayReloadAnimation` looks there first,
    then in `ReloadMontages[AnimType]`. Leave `Standard` out of the map.
  - **First pass rejected:** a `ReloadMontage` property on the weapon broke
    *Animation feedback data belongs to the animator*. The user chose the
    enum ("go with B").
- **The gun's part:** `AWeaponBase::ReloadAnimation` (gun skeleton, so it
  lives on the weapon like `FireAnimation`).
  - `Reload` calls `WakeMeshes()`, then plays it on `WeaponMesh` at the
    reload speed, so the mesh isn't at the rest tick rate while it plays.
  - `SetReloadSpeed` changes its play rate too.
  - `FinishReload` and `CancelReload` hold its last frame, so a reload cut
    short (quick reload in the air, a cancel) leaves the handle home.
- **Data:**
  - `BP_AssaultRifle`: `ChargingStyle` `RearHandle`, `ReloadAnimation`
    `A_AR4_Reload`.
  - `BP_PlayerCharacter` and `BP_EnemyBase`: `ChargingReloadMontages`
    { `RearHandle` → `AM_Rifle_Reload_M4` }. The four CC Blueprints inherit it
    (none of them overrides the reload maps any more).
- **Assets:**
  - `MM_Rifle_Reload_M4` + `AM_Rifle_Reload_M4` (Heroes/Mannequin/Animations/
    Actions; `SK_Mannequin` skeleton): `MM_Rifle_Reload` with 1.07–1.87 s
    re-made. Everything outside that matches the original exactly (checked bone
    by bone in a headless editor).
  - Montage: `DefaultSlot`, blends 0.25/0.25, notifies MagOut 0.366,
    MagIn 0.984, **Chamber 1.40** (the pull starts; `AR_Cock_Pull_Cue`).
  - `A_AR4_Reload` (`SK_AR4_Skeleton`): `b_gun_chargehandle` 7.5 cm back
    1.37–1.47 s, held to 1.51 s, home by 1.56 s. Length 2.2 s, like the
    montage and `ReloadDuration`.
- **The motion (authored in gun space, so it follows the gun):**
  - From 1.07 s the right arm eases the gun 12 cm forward and 4 cm down off
    the cheek, canted 25° (top toward the left hand) with the muzzle dipped
    8°, back on the cheek by 1.87 s. Without it the pull ran into the face.
  - The left hand goes up the left side and over the receiver. The fingers
    point across the top and hook the T-handle from the front (wrist 7 cm
    left, 5 cm above, 2.5 cm in front), pull 7.5 cm straight back, let go
    up and back, then return under the handguard.
  - Its elbow flares out to the left. Both arms are two-bone IK, with half the
    hand's roll put on the forearm. Fingers keep the original's keys.
- **Pipeline** (`Tools/AnimAuthoring/M4Reload/`, Blender 4.0 + headless editor;
  working files gitignored). The folder was deleted once done (2026-11-02)
  and is in git history. The shared parts live on in
  `Tools/AnimAuthoring/lib/`; see *Animation authoring scripts*.
  - `export_ue.py` exports the reload, Manny and the AR4 as FBX, plus a JSON
    of the reload, its montage, the AR4's sockets and the grip.
  - `bl_inspect.py` prints the hand path in gun space and renders the
    original. `bl_author.py` authors and renders contact sheets.
    `bl_export.py` writes the FBX.
  - `import_ue.py` imports with the legacy FBX path, compares with the
    original, and builds the montage.
  - For the MP5: copy the folder, then set the gun and its grip in
    `project.py` and the handle position and path keys in `bl_author.py`.
- **Gotchas found:**
  - Guns ride **`HandGrip_R`** (`BP_PlayerCharacter` / `BP_EnemyBase`
    `WeaponAttachSocketName`), not the C++ default `hand_r`: (-7.0, 2.0, 0),
    yaw 90 on `hand_r`, then `GripLocationOffset`.
  - Blender's FBX import turns each file's root bone into the armature object
    (`root`, `b_gun_Root`) and keys the root's track onto the object, 1/100
    scale included. Export drops those object keys and names the objects
    after the root bones, or Unreal gets a 0.01-scaled root.
  - Headless export: an anim with *export preview mesh*, and any skeletal
    mesh, needs rendering (`-AllowCommandletRendering`, not `-nullrhi`).
  - Legacy FBX import from Python needs `Interchange.FeatureFlags.Import.FBX 0`.
  - **A default set through the bridge doesn't reach spawned actors until the
    Blueprint is compiled** (user: "The weapon is pulling the charging handle,
    but the player is using the AK reload").
    - Why: a Blueprint class copies onto new instances only the properties on
      its post-construction list (those that differ from the C++ defaults),
      and the list is built when the Blueprint compiles or loads.
      `ChargingStyle`, set after the 10:38 editor start, wasn't on it, so
      spawned M4s got `Standard`. `ReloadAnimation`, saved before the start,
      was, so the handle moved.
    - Fix: compile each Blueprint after setting its defaults (done for
      `BP_AssaultRifle` and the four CC Blueprints), or restart the editor.
    - A parent's new map default also doesn't reach child CDOs already in
      memory, even after compiling the parent. On disk the children inherit
      (they hold no override). Set them too, then compile them.

### Revolver reload: speedloader, full flick (2026-11-02)

User: "Can you help me make a revolver reload?"; picked the speedloader with
a hand close, then "hold on, do the flick" → **full flick** (flick open, flick
shut).
- **Round 1, tested.** User: "it works but the player cant see the gun
  during the animation at all, hidden behind the body. Also he should pop the
  bullets out and it should fall".
- **Rounds 2–4, tested 2026-11-02 (user: "thats working"):** restaged to the right
  side, and the empties became physics casings.

- **Code:**
  - A fourth charging style, `EChargingStyle::SwingOutCylinder`, in the
    same machinery as the M4; the enum's comment now says "charged or
    loaded". Rebuilt clean 13:37. `ChargingReloadMontages` and
    `ReloadAnimation` already carry it.
  - **Physics empties** (round 2, rebuilt clean 13:53):
    - `AWeaponBase::ReloadCasingMesh` + `ReloadCasingBones` (*Weapon|Casings*).
    - `PlayWeaponEvent(Eject)` during a reload with a `ReloadCasingMesh`
      calls `DropReloadCasings`. It spawns an `AShellCasing` at each bone,
      lying along the barrel (the mesh's X; the round is modelled along Z,
      so pitch −90). Each gets 60–120 cm/s out of the cylinder's back (+X)
      in a 25° cone, plus the shooter's velocity, and a gentler tumble than
      shot casings.
    - Otherwise `Eject` throws the shot's one casing as before.
    - A separate mesh property, since `CasingMesh` on the revolver would
      throw a casing on every shot.
  - **The speedloader shows** (round 3, user: "now make the speedloader show
    during the reload"; rebuilt clean 14:06):
    - `AWeaponBase::ReloadMaterials` (*Weapon|Feedback*) maps a slot name to
      the material that slot wears while reloading.
    - `ShowReloadMaterials(true)` in `Reload`; `(false)` in `FinishReload`
      and `CancelReload`.
    - Putting back sets the override to null, which falls back to the
      mesh's own material. That's fine while the Blueprint overrides none of
      those slots.
    - Outside its window the animation keeps the bone at scale 0.001, so a
      material left swapped would still show nothing.
  - All applied by Claude ("apply and run").
- **Data** (bridge, saved 13:38–13:39):
  - `BP_Revolver`: `ChargingStyle` `SwingOutCylinder`, `ReloadAnimation`
    `A_Revolver_Reload`, `ReloadDuration` **2.6 → 2.0** (the user picked the
    faster flick with that change).
  - `BP_PlayerCharacter` / `BP_EnemyBase`: `ChargingReloadMontages` gained
    `SwingOutCylinder` → `AM_Pistol_Reload_Revolver`.
  - Set on the four CC children's CDOs too, then all seven compiled
    (*Bridge-set Blueprint defaults*, above). On disk the children still
    inherit; they hold no override.
  - Round 2, `BP_Revolver` (saved 13:54): `ReloadCasingMesh`
    `_357MagnumRound` (the pack's round: 4 cm along Z, with collision, so
    `CasingScale` stays 1), `ReloadCasingBones` `Bullet1`–`Bullet6`. Its
    existing `CasingImpactSound` (pistol shell on cement) plays on the
    bounces.
  - Round 3, `BP_Revolver` (saved 14:07): `ReloadMaterials`
    { `Speedloader` → `/Game/_357Revolver/Textures/Speedloader` }, the pack's
    own material for it. The bridge shows the key as `speedloader`; FNames
    ignore case.
- **Assets:**
  - `MM_Pistol_Reload_Revolver` + `AM_Pistol_Reload_Revolver`
    (Heroes/Mannequin/Animations/Actions; `SK_Mannequin`): 2.0 s, 60
    frames. `MM_Pistol_Reload`'s body with both arms re-made and, since
    round 2, the spine turned. The legs match the original throughout; the
    whole body matches at both ends.
  - Montage: `DefaultSlot`, blends 0.25/0.25, notifies **MagOut 0.575**
    (the strike; `Revolver_Ejection_Bullets_Cue`), **MagIn 1.27** (rounds
    in; `Revolver_Speed_Loader_Cue`), **Chamber 1.545** (flicked shut;
    `Revolver_close_Cue`). No open click: there's no slot for
    `Revolver_Open_Cue`.
  - `A_Revolver_Reload` (`/Game/_357Revolver/Animations/`, on
    `_357Revolver_Rig_Skeleton`): 2.0 s; every bone at frame 0 matches the
    reference pose except the hidden speedloader. **Eject notify at 0.60 s**
    (round 2, added by `import_ue.py`).
- **The motion (the gun never leaves the right hand; it's attached there):**
  - **Staged for the camera (round 2):**
    - The game camera sits 70 cm above the capsule's centre (≈162 cm off
      the floor). At the hip it's 300 cm back and 50 right; aimed, 140 back,
      65 right and 15 up.
    - In round 1 everything happened in front of the chest at belly height,
      so the body hid it.
    - Now the work is up on the right side at shoulder height, the gun
      wrist 17–24 cm right of centre. The strike happens beside the head,
      and the cylinder side is rolled 35–52° back toward the camera.
    - `spine_03`–`05` turn the upper body 18° right (6° each, in 0.08–0.30
      s, back by 1.90 s). The head follows, and so do the chest-keyed gun
      and hand.
    - Checked by rendering from the game's own camera positions.
  - 0.10–0.18 s: thumb on the latch (`CylinderRelease` 0.3 cm forward).
    0.24–0.38 s: the wrist snaps 72° left and the cylinder swings out (98°
    overshoot, settles at 86°).
  - 0.50 s: muzzle up beside the head. The Python's barrel stands
    ~10 cm past the ejector rod's tip, so a palm can't come straight down
    on it. The left hand stands against the barrel's left side (fingers
    up) and its heel drives the rod 2 cm (0.555–0.58 s).
  - At 0.60 s the gun's Eject notify drops the six rounds as physics
    casings, and the rounds' bones hide (scale 0.001) until the
    speedloader brings fresh ones. In round 1 they fell in the animation
    and shrank away in mid-air.
  - 0.86 s: muzzle down, chambers up. The left hand takes the loader where
    the pistol reload takes its magazine (the original's lowest left-hand
    frame, 18), brings it over the cylinder, seats it at 1.30 s, twists
    20° and pulls it away at 1.47 s.
  - **The empty loader goes back in the belt pouch** (round 4, user: "no
    drops to the floor please"). The left hand carries it down while the
    wrist flicks the cylinder shut. It's in the pouch at 1.67 s and hidden
    from the next frame, and the hand is back on the grip by 2.0 s.
    - Round 1 had it fall and shrink away by 1.80 s.
    - A physics drop like the magazines was started, then called off
      (user: "forget the speedloader actually").
  - 1.49–1.545 s: the wrist snaps right and the cylinder slams shut; back on
    aim by 2.0 s.
- **The rig** (`_357Revolver_Rig`, a Colt Python; component space: barrel
  along −X, top +Z, cylinder side −Y):
  - The root bone `_357-Revolver-Rig` carries the 100× scale (bone data in
    metres under it).
  - `Cylinder` is the crane hinge: it swings about X through
    (−3.3, −0.11, 1.1) cm. `CylinderEjector` is its child.
  - `Bullet1`–`6` hang off `Root`, not the cylinder, so the animation
    carries them along.
  - `Speedloader` sits under the barrel. Its material slot (`Speedloader`)
    wears `/Game/TransparentMat`, so it's invisible except while
    `ReloadMaterials` swaps the real one in. The animation carries it in the
    left hand from the belt grab (0.92 s) to the drop.
  - The pack's `_357Revolver_Fire` keys nothing (every bone at rest); the
    hammer doesn't move on a shot.
- **Pipeline:** `Tools/AnimAuthoring/RevolverReload/` (deleted once done,
  2026-11-02, never committed; its shared parts are in
  `Tools/AnimAuthoring/lib/`), the M4's scripts
  adapted.
  - Keys are authored in the chest's space (`spine_05`) or the gun's, and
    every key is re-evaluated in the current frame's space before
    interpolating. A hand keyed on the gun stays on it while the gun moves.
  - The gun's export keeps the root at 100× scale and names it
    `_357 Revolver Rig`; Unreal turns the spaces into hyphens.
  - Headless gotcha: `-AllowCommandletRendering` crashes on startup with
    `-NoShaderCompile` (`AllowShaderCompiling()` assert). Leave that flag
    out when rendering is on.
  - **Re-importing over assets the open editor has loaded:**
    1. Close the editor first (`RebuildEditor.ps1 -NoLaunch` when there's
       code to build anyway).
    2. Run `import_ue.py`.
    3. Reopen the editor.

    With the editor open, it keeps its in-memory copies and could save over
    the new ones.
  - `bl_author.py` renders `game` and `aim` views from the boom's actual
    positions (`REV_VIEWS=aim,game,front`).

### Directional hit indicator (2026-10-16)

The user: "red on hit, maybe near miss too as grey, but we dont want the
screen flooded".
- **Events:** `AProjectBopisCharacter::AddHitIndicator(Source, bHit)`.
  **Red** from `TakeDamage` (damage > 0) toward the instigator's pawn, else
  the damage causer. **Grey** from the round itself: `AProjectileBase::CheckNearMiss`
  (Tick) reports once when someone else's round has **gone past** the player
  within `NearMissRadius` 150 cm (the closest point of this frame's path lies
  behind it). A round that hits is gone first (red only); one stopped by cover
  never comes near. *(First version marked every enemy miss at fire time —
  it showed behind walls; user: "only show when a bullet actually whizzed
  past".)*
- **Flood control** (character, `Combat|Hit Indicators`): directions
  bucketed into `HitIndicatorSectors` 12; one marker per sector and kind,
  refreshed rather than stacked; a hit removes the grey one there; grey is
  skipped where red shows, within `NearMissIndicatorCooldown` 0.5 s of the
  last, past `MaxNearMissIndicators` 3, and (`bNearMissOnlyOffScreen`) for
  shooters inside the camera's FOV. Fade: `HitIndicatorDuration` 1 s,
  `NearMissIndicatorDuration` 0.6 s, **real time**; expired in Tick. Switches:
  `bShowHitIndicators`, `bShowNearMissIndicators`.
- **`UHitIndicatorWidget`** (`UI/HitIndicatorWidget.h/.cpp`): `NativePaint`
  draws each marker as a 9-point arc (`FSlateDrawElement::MakeLines`) on a
  ring of `Radius` 160 px, `ArcDegrees` 30, `Thickness` 6, at the source's yaw
  relative to the camera's (recomputed each frame, so markers swing as you
  turn), alpha × the fade. `HitColor` red 0.9, `NearMissColor` grey 0.5.
  Needs `Slate`/`SlateCore` in `ProjectBopis.Build.cs` (private) — without
  them it links-fails on `MakeLines`.
- **Editor:** `WBP_HitIndicator` (parent `HitIndicatorWidget`), full-screen in
  `WBP_PlayerHUD`, *Not Hit-Testable*.

### Shell casings (2026-10-16)

The user's choices: **physics casings** (Max Payne 2), the **pump shotgun
throws its shell on the rack**, **player and enemies** eject, with variety in
the throw.

- **`AWeaponBase::Fire`**, on every shot that fires (enemies included), calls
  `EjectCasing(IsOffhandNext())` — duals eject from the gun that fired — at
  once, or after `CasingEjectDelay` on a timer (pump: 0.4 s).
- **`EjectCasing`:** from the mesh's **`AmmoEject`** socket (every
  MilitaryWeapSilver weapon has one). The throw is the gun's right
  (`Up × barrel`, the barrel from the muzzle socket's X) + up ×
  `CasingEjectUp` 0.6 − barrel × `CasingEjectBack` 0.2, then randomised:
  `VRandCone` within `CasingEjectSpread` 15°, speed `CasingEjectSpeed` 250
  ± `CasingSpeedVariation` 25%, plus the shooter's velocity; spin a random
  axis × `CasingSpin` 1080°/s × 0.5–1. Spawned along the barrel.
- **`AShellCasing`** (`Weapons/ShellCasing.h/.cpp`): a `UBoxComponent` body
  sized to the mesh's bounds (min 0.3 cm; the AmmoSet meshes have no simple
  collision), `PhysicsActor` profile ignoring Pawn / Camera / Visibility /
  Projectile / PhysicsBody (like `AWeaponDrop`), **CCD on**, hit events on.
  `CasingLifeSpan` 10 s. `CasingImpactSound` on up to 3 bounces (> 60 cm/s,
  0.15 s apart) — none set: the project has no casing sounds.
- **`UShellCasingSubsystem`** (world subsystem): at most **64** casings
  (`MaxCasings`), oldest destroyed first.
- **Meshes (AmmoSet, set via the bridge):** pistols and duals
  `cal9mm_Cartridge`; both shotguns `cal12Gauge_Used`; assault rifle
  `cal5_45_Cartrige`; battle rifle `cal__62_Cartrige`. (`_Cartridge` is the
  case, `_Bullet` the head, `_Full` the round.)
- **`CasingScale`** (per weapon, default 1, user-confirmed the casings look
  right): scales the mesh and its physics body together (2026-10-16).
- **Timed by the fire animation (2026-10-26, user: "do the eject notify").**
  `EWeaponSound::Eject` — no sound (`GetSound` returns none) — is a Weapon
  Sound notify choice; `PlayWeaponEvent(Eject)` calls `EjectCasing(bOffhand)`.
  At `BeginPlay` the weapon scans `FireAnimation->Notifies` for one
  (`bFireAnimationEjects`); if found, `Fire()` no longer ejects and
  `CasingEjectDelay` is ignored — the casing leaves when the animation says.
  Otherwise the delay timer as before. Put Eject on the **gun's** fire
  animation only (on a character montage it would add to the code ejection),
  and on full-auto guns before the next shot restarts the clip. The revolver
  has no `CasingMesh` (no per-shot casings).

### Magazine drops (2026-10-26)
User: "next is mag drops on reloads". The reload montages' existing **Weapon
Sound** notifies mark the moments, so every reload (player, enemies, duals'
off hand) drops with no animation work.
- **`UAnimNotify_WeaponSound`** now calls **`AWeaponBase::PlayWeaponEvent(Event,
  bOffhand)`**: the sound (`PlayWeaponSound`), plus **Mag Out →
  `DropMagazine`** and **Mag In → the gun's own magazine shown again**.
  `Fire()` still calls `PlayWeaponSound` directly.
- **`DropMagazine`:** spawns an `AShellCasing` at the gun's **`Magazine`
  socket** (`MagazineSocketName`) with **`MagazineMesh`**, at the socket's
  scale (the gun's), the shooter's velocity, a slow random tumble
  (120°/s); `MagazineImpactSound` (none set — no mag-drop sound in the
  packs), `MagazineLifeSpan` 30 s. Then hides the **bone the socket sits
  on** (`HideBoneByName`, children too — `b_gun_mag_bullets`,
  `Magazine_Follower`); never the root. No `MagazineMesh` → nothing drops
  (shotguns, revolver, launcher).
- **Shown again** on Mag In, and in `FinishReload` / `CancelReload` (so
  `CompleteReloadNow` too) on both meshes — a cut-short reload never leaves a
  gun without its magazine.
- **Guns whose mesh has no magazine: `bShowMagazineMesh`** (2026-10-26, user:
  "the 1911 does not have a mag in by default"; "apply and run"). A
  per-weapon checkbox (Weapon|Magazine, off by default). At `BeginPlay`,
  **`FitMagazine`** seats a `UStaticMeshComponent` of `MagazineMesh` on the
  magazine socket: created at runtime (`NewObject` → `SetupAttachment(Mesh,
  MagazineSocketName)` → `RegisterComponent`), no collision, owned by the
  weapon (so `SetActorHiddenInGame` hides it with the gun), one per mesh
  (`FittedMagazine`, `OffhandFittedMagazine` for duals). `SetMagazineHidden`
  hides and shows it with the bone, so Mag Out swaps it for the loose copy
  and Mag In / reload end bring it back. A checkbox, not detection: a mesh
  can have a magazine bone with nothing skinned to it (the black 1911's
  `mag`). On: `BP_Pistol`, `BP_DualPistols`, `BP_Pistol_EnemyOnly`.
  **Tested (user, 2026-10-26): "mag fitted works".**
- **`AShellCasing::Launch(..., bMagazine)`**: the body now moves to the mesh's
  bounds centre so the mesh's **pivot stays on the spawn point** (as a socket
  preview shows it; casings shift by under a centimetre).
  **`UShellCasingSubsystem`** keeps magazines in their own list,
  **`MaxMagazines` 16**, so casings don't sweep them away.
- **Set (bridge):** 5.56 rifle `SM_AR4_Mag_Empty` (bone `b_gun_mag`); MAC
  pair `SM_SMG11_Mag_Empty_Y` (`b_gun_mag`); 9mm pair `SM_Magazine`
  (`Magazine`); .45 pair + enemy pistol `NonRigged_M1911_Magazine`
  (`Clip_Bone`) — since 2026-10-26 the 1911's `pistol1911_mag` at its
  `clipSocket` (bone `mag`; see *The .45s on the 1911*). **Sockets (user):** a `Magazine` socket on each gun's
  magazine bone, aligned by previewing the drop mesh on it and dragging the
  preview (which moves the socket — wanted here; on the gun's skeleton only).
  No socket → nothing drops.
- Not in scope: a fresh magazine in the hand during the reload (user's
  design, later).
**Tested (user, 2026-10-26): "mags drop, works".** All four guns tested
(user: "already added and tested working"). Sockets saved on `SK_AR4`,
`SK_Beretta_92FS` and `SK_SMG11_Nostock_Y_Skeleton`; the .45's (`Pistols_A`)
was in memory only at 19:03 — moot since the .45s moved to the 1911.

### Pellets and damage falloff (2026-10-03)

`PelletsPerShot` (default 1) and `PelletSpreadAngle` (default 0). The shot's
spread (bloom until 2026-10-15) displaces the **pattern centre**; the pellet
cone spreads around it at a fixed width, a property of the gun. One pellet at
zero spread skips the second random draw, so single-shot weapons are
unchanged. Ammo, spread, sound and animation are per shot, not per pellet.
`BaseDamage` is per pellet.

Range falloff: `FalloffStartRange` → `FalloffEndRange` lerps damage from
100% to `MinDamageMultiplier`, measured from the muzzle (`TraceStart`).
Off unless End > Start. **Hitscan only** — projectile damage lives in
`AProjectileBase`. Open: each pellet is a separate `ApplyPointDamage`, so a
shot can produce up to N damage events on one target; aggregate per actor once
`Health` and hit reactions exist. The pattern is random (`VRandCone`); a
fixed authored pattern is a design question.

**Two shotguns (2026-10-06, design in the lore notes):** `BP_Shotgun`
(SPAS-style, semi-auto, no pump — standard `AM_Shotgun_Fire`) and
`BP_PumpShotgun` (`AnimType = PumpShotgun`, `AM_Shotgun_Fire_Pump` with the pump
at the end). Same mesh (`Shotgun_A`), same reload montage. Intent: DOOM-style
**range** (tighter `PelletSpreadAngle`, far falloff distances) with a **very
slow reload** as the main drawback — tuning is the user's, later. At the
current 0.3 s `TimeBetweenShots`, a quick follow-up cuts the pump animation
short; raise it to the pump length if the pump should always finish.
`PumpShotgun` exists only so the fire montage can differ — the AnimGraph's
per-weapon Blend Poses by Enum nodes got matching pins (user, by hand), and the
character's montage maps need an entry for it like any anim type.

**Procedural pump and grip curves (2026-10-25, in progress).** User: a more
prominent pump; the reload's End should pump, not slap the top; the equip
should end with the left hand on the grip. Findings: `Shotgun_A`'s
`Slide_Bone` (child of `Grip_Bone`; the barrel is `Grip_Bone` +X) never
moved — `Fire_Shotgun_NoDelay` has no slide track — and while raised the
left-hand IK pinned the hand to `LeftHandGrip`, which sits on `Clip_Bone`
(static), so the clip's own pump was overridden. Both shotguns shared
`AM_Shotgun_Reload` (End = a top slap, right for the semi-auto).
- **Curves on the clips** (read by `UProjectBopisAnimInstance`):
  **`Pump`** 0–1 (slide fully back at 1) and **`HandGrip`** 0–1 (left-hand
  IK on although a montage is playing: `LeftHandIKAlpha` = max(its usual
  value, the curve) for two-handed holds).
- **Slide:** `AWeaponBase::PumpBoneName` / `PumpTravel` (cm);
  `SetPumpAmount` each frame from the `Pump` curve (`UpdatePump`, which also
  zeroes a gun put away mid-pump); `GetPumpOffset()` = (−travel × amount,
  0, 0) in the slide's parent-bone space. `UWeaponAnimInstance` (base for a
  weapon mesh's **post-process AnimBP**, so it runs on top of whatever the
  gun plays) exposes it as `PumpSlideOffset` for a Transform (Modify) Bone
  on the slide (translation Add, Parent Bone Space). **Both shotguns**:
  `Slide_Bone`, 8 cm — the semi-auto doesn't pump when it fires (its fire
  clip has no `Pump` curve) but does at the end of a reload (user).
- **Hand:** `UpdateLeftHandGrip` adds the same offset (parent-bone space →
  world → `hand_r` space) to `LeftHandGripLocation`, so the IK'd hand rides
  the slide.
- **Reload:** both shotguns keep the shared `AM_Shotgun_Reload` (user: "both
  shotguns I plan are using the same anim sequence"). *(Superseded
  2026-11-02: the pump shotgun, now the Mossberg, has its own
  `AM_Shotgun_Reload_Pump` with a rack End — see* Shotgun rack after a
  reload from empty*.)* **No rack for now:**
  `bPlayReloadEnd` is off, so End (the slap) doesn't play. If a rack comes
  back, the plan was curves over `MM_Shotgun_Reload`'s End (`HandGrip` 1 for
  the hand on the grip, `Pump` for the slide), or End only after reloading
  from empty. The rack clip can't go into the montage anyway: `MM_PumpShotgun_Fire` is
  additive and the reload is a full pose — a montage track can't mix
  additive types ("AAT" error). A pump-only copy
  (`AM_PumpShotgun_ShellReload`) was made and removed the same day. Note:
  the four CC Blueprints held their own copy of `ReloadMontages` then. As of
  2026-11-02 none of them overrides the reload maps: they inherit from
  `BP_PlayerCharacter` / `BP_EnemyBase`.
- **Deferred until the final shotgun model** (user: `Shotgun_A` "is a place
  holder"): the post-process AnimBP that moves the slide (one Transform
  (Modify) Bone on the pump bone, `PumpSlideOffset`, Parent Bone Space; the
  user creates the asset with the skeleton — the bridge makes AnimBPs without
  one — and Claude wires it and sets the mesh's Post Process Anim Blueprint).
  The code assumes the pump bone's parent has X along the barrel; check that
  on the new rig. Until then the hand rides 8 cm along a still slide
  (`PumpTravel` 0 keeps it on the grip instead).
- **To do:** the curves
  (user): `Pump` on `MM_PumpShotgun_Fire` (its rack); `HandGrip` at the end
  of `MM_Rifle_Equip`.

---

## Explosives (2026-10-19)
Player only for now; enemy grenades are for scripted sets (e.g. shooting one
out of the air), which `AGrenade` already supports.
- **`AExplosion`** (`BP_Explosion`): spawned where something goes off, with
  its Instigator. Overlaps all dynamic objects in `Radius` (600); full
  `Damage` (250) inside `FullDamageRadius` (200), down to
  `EdgeDamageFraction` (0.2) at the edge; walls block (Visibility trace from
  20 cm up, everything caught ignored). Each victim gets point damage aimed out
  and up from the blast, so `TakeDamage`'s overkill/`LaunchBody` flings bodies.
  Loose physics gets a radial impulse. Full self-damage. Bodies it kills (or
  already dead in it) are thrown at once: `ABopisCharacterBase::BlastLaunch`
  goes limp and adds a velocity change of `ThrowSpeed` out + `LiftSpeed` up,
  scaled like the damage (bullet launches are capped per hit, so blasts need
  their own; tuned on `BP_Explosion` by the user). Effects
  `P_Grenade_Explosion_01`, `GrenadeLauncher_Explosion_Cue`, optional camera
  shake. A kill by the player's blast: `PlayKillSlowMotion(1.5)`.
- **Kill slow motion:** `UFocusComponent::PlayKillSlowMotion(RealDuration)` is
  a free Focus on a real-time timer; ignored if slow motion is already on. A
  later `BeginFreeFocus` (dive, roll) takes it over; pressing Focus claims it
  (outside a dive — mid-dive either key cancels it instead, see *Free Focus*).
- **`AGrenade`** (on `AProjectileBase`; `OnHit` is virtual): `FuseTime`
  (0 = none), `bExplodeOnImpact`, bounce sound above `MinBounceSoundSpeed`.
  Shot: goes off now and the shooter becomes the Instigator. Caught in a blast:
  goes off after `ChainDelay` (0.15 s). `Launch(Velocity)` for throws.
  `BP_Grenade_Thrown` (2.5 s fuse, bounces) and `BP_Grenade_Launched`
  (impact, 2500 cm/s, gravity 0.5).
- **Thrown grenades:** quick throw (not a weapon slot). `DoThrowGrenade` (G,
  `IA_Grenade`) works standing, prone and in the air, not mid-roll, reload or
  draw; `GrenadeThrowCooldown` 0.9 s. From the lowered stance it raises the gun
  and waits for the turn to the camera (`GrenadeFacingTolerance` 20°, at most
  `GrenadeMaxTurnWait` 0.35 s), then plays `AM_GrenadeToss` (additive, slot
  `Additive`, just before the Output Pose) and releases at
  `GrenadeReleaseTime` 0.35 s from `hand_l`. Max Payne 2 arc: control
  rotation lofted `GrenadeLoftAngle` (12°) × `GrenadeThrowSpeed` (1400) +
  `GrenadeInheritVelocity` (0.5) × the thrower's velocity.
  `IsThrowingGrenade()` (turning or mid-toss) keeps the free arm off physics,
  eases the blade's upper-body turns out (`ThrowAlpha`, legs stay) and brings
  the one-handed left arm back to the hand-forward hold (the toss is authored
  from it).
- **Count:** grenades are ammo, `EAmmoType::Grenade` (cap 5 in
  `MaxAmmoByType`, `StartingGrenades` 3), so ammo pickups refill them
  (`BP_AmmoPickup_Grenade`, 1). HUD: `UAmmoWidget::GetGrenadeCount`.
- **`BP_GrenadeLauncher`:** rifle hold, slot 6 (`IA_WeaponSlot6`, key 6;
  explosives), `LauncherGrenade` ammo (cap 12), 6 rounds + 6, 0.8 s, 3.0 s
  reload, fires `BP_Grenade_Launched`, no spread or casings, its own
  `LeftHandGrip`. Pickups `BP_GrenadeLauncher_Pickup`,
  `BP_AmmoPickup_LauncherGrenade` (3). *(Out of the game since 2026-10-26,
  kept for later — see* Weapon wheel*.)*

**Revolver (2026-10-19).** `BP_Revolver`: `Pistol` (two-handed) hold, slot 2,
no duals, `HighPowerPistol` (cap 60), 6 + 24, 60 damage, 0.45 s, 2.6 s
speedloader reload, no casings. Mesh `_357Revolver_Rig`: its bones carry a 100×
scale, so its sockets (`MuzzleFlash`, `LeftHandGrip`) are scaled 0.01. Grip
pitch 8 / yaw −93 (the mesh runs along X, the pistol family along Y).

**Hands (2026-10-19):**
- Left-hand IK (`TwoBoneIK_0`, on `ik_hand_l` moved to the `LeftHandGrip`
  socket) runs for every two-handed hold whenever the gun is up (aimed or
  raised for hip-fire) — **and for long guns lowered too, since 2026-10-26**
  (user: "on jog and idle lowered, I edited the anim so the left hand is close
  to the weapon grip, but it does not follow it"): the gun rides `hand_r` with
  each weapon's own grip offsets, so a lowered pose can only bring the hand
  near the grip. The two-handed pistol keeps the gun-up rule
  (`bIsPistolHold`). Not for the one-handed pistol or duals; lets go for
  reloads, draws and throws. It keeps the pose's hand rotation
  (`bTakeRotationFromEffectorSpace` off, `bMaintainEffectorRelRot` on): the
  rifle turn clips otherwise rolled the hand palm-up.
- Hip aim: for two-handed holds at the hip, the blade's hand turn (`hand_r`)
  points the barrel at the crosshair (`HipAimHandAlpha`; capped at
  `BladeHandMaxAngle`).
- `UpdateBlade` takes `RootYawOffset` back out of what it measures
  (`RotateRootBone` comes after its turns in the graph).

**Guns against walls (2026-10-20):** a raised gun whose space ahead is taken
(`ABopisCharacterBase::UpdateWeaponBlocked`: a WorldStatic/WorldDynamic trace
from `spine_05` along the control rotation, `LongGunWallDistance` 90 /
`PistolWallDistance` 55, +`WallClearMargin` 15 to unblock) is **blocked**: the
anim instance treats it as lowered and not aimed, the player's `DoFire` and the
enemy's `FireAt` don't fire. The raise timer keeps running, so it comes straight
back up. The trace ignores the gun's pose, so lowering can't un-block it.
Only hits that **block Visibility** and face sideways (`ImpactNormal.Z < 0.7`)
count: trigger boxes (WorldDynamic, overlap-only) and the floor when aiming
down made it lower constantly at first.
Dives are untouched.

**Prone reloads (2026-10-21):** lying on a side, the lower shoulder pinned an
arm in the dual reload, and face-down the arms went into the floor. **Duals and
long guns** reloading prone on a side (|direction| between `ProneFrontMaxAngle`
45 and `ProneSideMaxAngle` 150; face-down was tried and looked jarring) send the prone pose to the back-prone one (`PoseDirection` 180, at `ProneDualReloadSwapSpeed` 8) for the
reload; it returns at the normal swap speed after. The single pistols reload
where they lie. Under it the aim is ignored (`ProneNeutralAlpha`, eased at the same
speed): no spine counter-turn and no pitch, so it reloads looking along the
legs, then goes back to the aim. The dive branch's mirrored off-hand layer
(`LayeredBoneBlend_9`) now blends in **local** space (`bMeshSpaceRotationBlend`
off): in mesh space the left arm kept the standing reload's absolute angle and
twisted when lying down. **Face-down** (|direction| ≤ `ProneFrontMaxAngle`, eased into
`ProneFrontAlpha`) only the forearms and hands take the reload, the upper arms
staying forward: `LayeredBoneBlend_11` (`UpperBodySlot` from `lowerarm_l`/`_r`,
`ProneForearmReloadAlpha`) and `_12` (`OffhandMirror` from `lowerarm_l`,
`ProneForearmDualAlpha`) sit between `_7` and `_8`; `_8`/`_9` take
`ProneArmReloadAlpha`/`ProneDualOffhandAlpha` = the rest. Use Cached Pose nodes
`_3`/`_4` were placed by the user. Long guns face-down still reached the floor, so both upper arms
raise about the shoulders' line (`ProneLongGunArmRaise`,
`ProneLongGunArmRaiseAngle` 30, sign picked so the elbows rise) on
`upperarm_l`/`upperarm_r` (`ModifyBone_34/35`, between `_11` and `_22`). An
upper-back arch was tried first and rolled back.

**Silent swaps face-down (2026-10-21):** within `SilentEquipFaceDownAngle` (45)
of face-down while prone, `PlayEquipAnimation` plays no montage
(`ShouldSilentEquip`); `SilentEquipTimeLeft` runs for the montage's length (at the
equip play rate) instead. Firing, throws and auto-reload wait for it
(`IsSilentEquipping`), and the dive branch's long-gun and dual holds
(`ShootdodgeLongGunAlpha`, `ShootdodgeDualAlpha`) ease over in that same time. (A procedural chest roll was tried first and
dropped.) Long guns'
dive/prone left-hand hold (`ShootdodgeLeftHandAlpha`) now lets go for reloads,
draws and tosses.

**Gotchas (2026-10-19):** the player pawn is `BP_Kamz`, a child of
`BP_PlayerCharacter`; set player defaults on it (parent values set through the
bridge didn't carry over). The bridge's `set_socket_transform` resets the
fields you leave out.

## Melee and the G key (2026-10-31)
User: "the 1 in the weapon wheel … will just be a switcher from melee and
grenade. The G key currently throws grenade, make it so there is a mechanism to
make that into melee if that is what is selected"; "Propose a melee system";
then "go with your picks, try to do it to completion, put a placeholder icon
for now". Out of grenades: **"stay on grenade and do nothing, we might put a
red 0 on the nade section"** (no fallback to melee). Plan item 47.

**Design (Claude's proposal, user-approved):** guns stay the star. Melee is a
one-press gun-butt strike, a panic answer to someone in your face that sets up
a point-blank shot, not a fistfighting system (Max Payne 3's close-range
strikes, not combos). It takes about three blows to kill a healthy gunman and
always staggers.

**The G key — `EQuickAction` (Grenade, Melee):**
- `AProjectBopisCharacter::QuickAction` (Combat; default Grenade, so G behaves
  as before until changed), `GetQuickAction()` BlueprintPure for the HUD.
- `GrenadeAction` (`IA_Grenade`, G) now binds **`DoQuickAction`** →
  `DoMelee` or `DoThrowGrenade`. The input asset and property keep their names.
- Grenade with none left: nothing happens (as before).

**Wheel slot 1 (`UWeaponWheelWidget`):**
- `QuickActionSlot` (1): that segment holds the quick actions instead of
  weapons. `Selected[0]` is the `EQuickAction` value; `GetEntryCount(i)`
  (2 there, else the carried weapons) replaces `Segments[i].Num()` in
  select/cycle/clamp/count, so the existing key and pad flows work unchanged.
  Key 1 highlights it; key 1 again (or the cycle action) flips Grenade ↔ Melee;
  the click/release sets `QuickAction` (`GetHoveredQuickAction` in
  `CloseWeaponWheel`). The gun in hand stays.
- Shows `GrenadeIcon` / `MeleeIcon` (widget properties; on `WBP_WeaponWheel`:
  `White_Icon_Set/Modern/Explosives/modern_grenade__1_` and the user's
  **`/Game/UI/HUD/Fist`**, which replaced the combat-knife placeholder the same
  day), `Count_0` "1/2", the centre text "Grenade" + count or "Melee". The
  segment is never Empty or Equipped: Carried, or Hovered. `Fist` still has
  world texture settings (TC_Default, World group, mips).
- **The picking click never fires (fix, 2026-10-31).** User: "I press 1 a
  couple of times then when I click, it shoots".
  - **Cause:** `FireAction` is bound on `Started` (`DoFire`) and `Triggered`
    (`DoFireHeld`), and on the press frame both run. `DoFire` closed the
    key-mode wheel, then `DoFireHeld` found it shut and fired.
  - **Why it showed now:** a gun pick hid it, because its draw blocks the
    shot. Quick-action picks (and re-picking the gun in hand) have no draw.
  - **Fix:** `bWheelPickHeld` is set when the fire click picks, `DoFireHeld`
    returns while it's set, and **`DoFireReleased`** (`FireAction`
    `Completed`) clears it.

**The strike (`DoMelee`):**
- **Allowed:** on your feet: not dead, wheel shut, not in the kill cam, not
  rolling, not anywhere in a dive, not falling. Also not drawing or reloading,
  not mid-toss, and `MeleeCooldown` 0.8 s since the last.
- **Animation:** Lyra's additive clips, by the gun's `EWeaponAnimType`, played
  with `PlaySlotAnimationAsDynamicMontage` on **`MeleeSlotName` `Additive`**
  (the toss's slot) at **`MeleePlayRate` 1.5**. No montage assets needed.
  - `MeleeStrikes` (map of `FMeleeStrike {Animation, SwingSound, HitSound}`):
    Rifle → `MM_Rifle_Melee_Additive`; Shotgun and PumpShotgun →
    `MM_Shotgun_Melee_Additive`.
  - `DefaultMeleeStrike` (every pistol grip, so the SMGs too) →
    `MM_Pistol_Melee_Additive`.
  - **Sounds (since 2026-10-31, second pass):** every strike uses
    `KnifeA_Swing_Cue` (MilitaryWeapSilver knife set, handling attenuation)
    for the swing and
    `Real_Recorded_Guns/.../Body_Flesh_Impact/Body_Flesh_1_Cue` for the hit.
    Both play **2D** (`PlaySound2D`, like the first-aid sound).
  - **Sounds, first pass (wrong):** `Pistol_Whip_Cue` / `Rifle_Whip_Cue` /
    `*_ImpactBody_Cue` turned out to be the pack's **bullet** sounds (flyby
    whips and bullet-into-body hits, `ProjectileImpact_att`). User: "Needs
    sounds".
  - The project has no blunt-hit or punch library; these are stand-ins.
  - Clip lengths: pistol 1.53 s, rifle and shotgun 1.17 s (local-space
    additive), so about 1.0 / 0.8 s at 1.5×.
  - Counts as combat (`NoteCombat`). Raises the gun for the strike's length,
    so the body squares to the camera.
- **Target:** `FindMeleeTarget`: a Pawn overlap of `MeleeRange` (150) round the
  character, alive `ABopisCharacterBase`s within `MeleeConeAngle` (45°) of the
  camera's flat aim, the nearest to the aim wins. `CanStrike`: within
  `MeleeRange` + the target's capsule radius, and a Visibility trace between the
  two clear (both characters' attached guns ignored).
- **Upper body only when moving** (user: "the melee attack, can you make it
  just do the upper body attack when moving?").
  - **C++:** `UProjectBopisAnimInstance::MeleeUpperBodyAlpha` is 1 once the
    player has moved (`Speed > StationarySpeed`) at any point during a strike,
    and stays 1 until `IsMeleeing()` ends. It is its own latch. Standing still,
    and for a toss, it is 0.
  - **`ABP_Player` (bridge):** at the end of the graph, the pose into the
    `Additive` slot (`ComponentToLocalSpace_4`) is cached as `PreAdditive`
    (`SaveCachedPose_4`); the slot's output is cached as `WithAdditive`
    (`SaveCachedPose_5`). `LayeredBoneBlend_17` (`spine_01`, depth 0, local
    space, weight 1) has base `PreAdditive` and blend `WithAdditive`.
    `TwoWayBlend_1` (A = `WithAdditive`, B = that layered blend, Alpha =
    `MeleeUpperBodyAlpha`) → Output.
  - **Effect:** at alpha 0 only A is evaluated, so nothing changes for the
    toss or a standing strike.
  - **Bridge note:** a new Save Cached Pose's "Use cached pose" type only
    showed in `find_node_types` when given **context pins** (a pose input).
    Without context the list stayed stale after a compile.
- **Turn:** with a target, `UpdateMeleeTurn` turns the body toward it at
  `MeleeTurnRate` 900°/s through the strike (controller yaw off), then hands
  back to `UpdateAimTurn` to come round to the camera.
- **The blow** (`LandMelee`, `MeleeHitTime` 0.2 s): the target turned to if
  `CanStrike` still holds, else a fresh `FindMeleeTarget`; a whiff does
  nothing.
  - `ApplyPointDamage(MeleeDamage 35, toward the target, a hit on
    MeleeHitBone spine_03, UMeleeDamageType)`.
  - The hit sound (2D); `MeleeHitShake` if set (none yet: no camera
    shake asset exists in the project).
  - **Hit-stop:** both actors' `CustomTimeDilation` →
    `MeleeHitStopDilation` 0.05 for `MeleeHitStopTime` 0.06 s. Per actor, so
    it doesn't fight Focus's global dilation.
  - A melee kill counts like any other: the Focus refill, and the kill cam if
    it ends the fight.
- **`UMeleeDamageType`** (`Gameplay/MeleeDamageType.h`, header-only):
  `ABopisCharacterBase::TakeDamage` skips `BoneDamageMultipliers` for it, and
  a surviving victim is **always staggered** (`StartStagger`, the bone kicked
  away from the player).
- **While striking** (`IsMeleeing`: the hit timer, or the strike's montage
  playing):
  - no grenade, no reload, no auto-reload;
  - the free arm is off physics;
  - the anim instance treats it as a toss (`bThrowingGrenade` is now "toss or
    strike": the blade's turns ease out, hands as for the toss).
  - **Firing:** locked until the blow lands. After that, a trigger pull
    **stops the strike's montage (0.1 s) and fires**: the strike-then-shot
    combo.
- **Not done / later:**
  - a camera shake asset;
  - the user's own melee icon;
  - the red 0 on the grenade choice;
  - a finisher on a staggered enemy (proposed as optional);
  - enemies don't melee (Ferals will, separately).
- **Bridge:** the strikes were set on `BP_PlayerCharacter` **and** on
  `BP_Player_CC`: values set on the parent's CDO didn't reach the child (the
  same gotcha as above). Both saved.
- Built with the user's "try to do it to completion": rebuilt clean in 28 s;
  the DLL (21:57:56) is newer than the source (21:57:16); bridge up. Before
  the rebuild both peer sessions (HUD, pistol sounds) were asked and said
  safe (the new rule in `Claude-Rules.md` §1). **Tested (user, 2026-11-01),
  with the sound, wheel-click and moving-strike fixes: "46 and 47 are
  good".** Tuning values stay at the defaults above.

## Encounter triggers, ambushes and spawning (2026-10-19)
User's use cases: enemies charging round a corner, or pouring out of the room
at the end of a hallway when the player is halfway down it; and enemies
spawned as the player goes rather than all placed up front.
- **Waiting:** `AEncounterTrigger::bEnemiesWaitForTrigger` (default on)
  makes its `Enemies` blind and deaf to the player and to allies' alerts
  (`AEnemyBase::bWaitingForTrigger`, checked in `Alert`) until it fires.
  Being shot still wakes one. Off: the old "make sure" trigger.
- **Ambush move** (`AEnemyBase`, Ambush category): `AmbushPoint` (run there
  first; a holder then holds there, `HomeLocation` moves) or
  `bRushOnTrigger` (first move is a push at the player). Made by the first
  `ChooseNextSpot` after `TriggerAmbush`. They move at once; the reaction
  beat only delays the first shot.
- **Spawns** (`FEncounterSpawn` list on the trigger, first firing only):
  class (or the trigger's `DefaultEnemyClass`), `SpawnPoint`, `Weapon`,
  `AmbushPoint`, `bRushOnTrigger`, `bHoldsPosition`, `Delay`. Spawned
  deferred (gun chosen before BeginPlay), stood on the point, skipped if the
  point is blocked. With `WaitForTrigger` set, the enemy spawns asleep and
  joins that trigger (`AddEnemy`; if it already fired, set off at once):
  the **spawn-ahead line**. Without it, it comes in set off.
- **Markers:** `AEncounterPoint` (a Target Point with `PointRole` Spawn/Ambush), as
  `BP_EnemySpawnPoint` (red) and `BP_AmbushPoint` (yellow) in
  `ThirdPerson/Blueprints/Encounter/`. Points and triggers carry an editor-only
  `UTextRenderComponent` label (role or TRIGGER, Outliner name, trigger counts),
  refreshed in `OnConstruction`; hidden in game, stripped from builds. (`Role`
  is taken by `AActor`, hence `PointRole`.)
- **Spawn entries also set** `HoldRadius` and `bCrouchWhileHolding` (holders), and
  `PatrolPoints`. An entry with no ambush point, no rush and no hold is a
  **patroller**: it spawns unalerted, senses on, walking its route (or standing).
  With `WaitForTrigger` it joins that trigger awake (`AddEnemy(Enemy, false)`), so
  the trigger still sets it off. Patrol stops are `BP_PatrolPoint` (green,
  `PointRole` Patrol).
- Triggers have an editor-only `S_Trigger` icon at their centre to click.
- **Ambush arrival:** `AmbushAcceptanceRadius` (enemy and spawn entry, 20 cm),
  measured to the centre (stop-on-overlap off) for the trip to the AmbushPoint
  only; `ChooseNextSpot` leaves it for the move task (`ConsumeAmbushAcceptance`).
  Other moves keep the StateTree task's 50 cm with stop-on-overlap.
- **Editor tools (2026-10-20):** a `ProjectBopisEditor` module (Editor type,
  PostEngineInit) registers an **Encounter** tab in Place Actors (trigger + the
  three point Blueprints). Triggers draw link lines in the editor viewport
  (`bDrawLinks`; enemies orange, spawn red, ambush yellow, patrol green, the
  awaited trigger a cyan arrow) by ticking in the editor only
  (`ShouldTickIfViewportsOnly`; tick off in play). Failed moves log a warning
  (`AEnemyBase::ReportUnreachable`, every 3 s at most).
- **Patrol speed:** `PatrolSpeed` 180 while unalerted with patrol points. The
  lowered Move poses are single jog clips (no walk), so a walk needs the
  ABP's lowered sequence players swapped for a walk/jog blend space by Speed
  (`BS_MM_Unarmed_Jog_Walk` exists: walk 200, jog 400).
- Not built: removing enemies behind the player (with level streaming, later).

**Room cleared and waves (2026-10-24, user: "do the room cleared one, even
better if you can set a wave spawning event system"):** on `AEncounterTrigger`.
- **Its room:** `Enemies` (placed, plus spawn-ahead enemies other triggers
  hand it via `AddEnemy`) and its own spawns, which `SpawnOne` now adds to
  `Enemies`. Entries with `WaitForTrigger` belong to that trigger's room
  instead. `PendingSpawns` counts delayed entries not yet in (decremented as
  each one's moment comes, spawned or not). `GetAliveCount()` = living
  `Enemies` + `PendingSpawns`.
- **Polled** by `UpdateRoom` on a 0.25 s looping world timer from
  `BeginPlay` (no death event to bind; the director polls the same way).
  From the start, so a room shot clear from the doorway before the player
  walks in counts.
- **Waves** (`Waves`, `FEncounterWave`): `Spawns` (the same entries; `Delay`
  is from the wave's start), `StartWhenAliveAtMost` (0 = everyone before it
  down), `Delay` 2 s, `EventsToStart`. Only after the trigger has fired, in
  order: the next one is due once the one before is all in
  (`PendingSpawns` 0) and the room is at or under its count, then comes
  `Delay` later (world time). `BringIn(WaveIndex)` spawns a list
  (`INDEX_NONE` = the first `Spawns`); `OnWaveStarted(Trigger, WaveIndex)`.
- **Cleared:** nothing left to bring in (fired, or no spawns and no waves),
  it has had someone (fired, or enemies listed), all waves started, and
  `GetAliveCount()` 0. Once: `EventsOnCleared` start, `TriggersOnCleared`
  `Fire()`, `OnCleared(Trigger)` broadcasts (Blueprint-assignable, for the
  Level Blueprint), timer stops; `IsCleared()`.
- **Editor:** wave spawn lines pink, a wave's events purple arrows, the
  cleared links white arrows; the label adds "Waves N (M spawns)".
- **Limits:** a delayed spawn-ahead from another trigger isn't counted until
  it arrives, so the room can clear early without it. The director
  (`AEncounterDirector`) is separate and doesn't count toward a room.
- *User-tested 2026-10-25* (a wave after thinning out, the cleared link, a room shot clear from
  outside its trigger).

**Scripted events, stage 1 (2026-10-21):** `AEncounterEvent` (Encounter tab;
editor label + note icon; purple lines to its speakers, and from triggers that
start it). Ordered `Steps` (`FEncounterEventStep`): **SayLine** (speaker enemy,
optional speaker name, sound, subtitle; length = `Duration` or the sound's, else a
reading time 1 s + 0.06 s/char; `PauseAfter` 0.3) and **Wait**. Started by a
trigger's `EventsToStart` (first firing) or `bStartOnBeginPlay`; runs once.
Voices play from the speaker's `head` with an attenuation override
(`VoiceFullRange` 400, `VoiceFalloff` 2500), so no attenuation asset is needed.
Subtitles via `AProjectBopisCharacter::ShowSubtitle` / `GetSubtitle` and the
`USubtitleWidget` HUD base (user-built widget), only within `SubtitleRange`
(3000; 0 = always). Any speaker alerted or killed stops it: the voice fades,
the subtitle clears, and an alerted (living) one says `InterruptSound` /
`InterruptSubtitle`. Speakers should keep their senses on (not on a waiting
trigger). **Spawned speakers:** a spawn entry's `Tag` goes on the enemy as an
actor tag; a Say Line with no `Speaker` uses `SpeakerTag` (the living enemy with
that tag, looked up when its line comes). A trigger spawns its immediate spawns
before starting its events. **Animations (2026-10-21):** a step's `Animation`
(montage on `DefaultSlot`, same as reloads) plays on the speaker — with a Say
Line it loops (its last section set to run into itself via
`Montage_SetNextSection`) until the line ends; a **PlayAnim** step plays one
without a line (`bWaitForAnim`: the next step waits for it, else runs
alongside; a set `Duration` loops it that long, 0 = plays once). An interrupt stops every
step's montage on every speaker.

**Scripted events, stage 2 (2026-10-21):** new step types —
**MoveTo** (`Target` actor, `bRun`, `AcceptanceRadius` 50, `bWaitForArrival`;
`AEnemyBase::ScriptedMoveTo` sets `bScriptedMove`, which pauses `UpdatePatrol`
and picks walk = `PatrolSpeed` / run = `LoweredSpeed`; the wait ends when the
AI's move goes Idle, then `PauseAfter`), **FaceTo** (`Target` or `TargetTag`;
`SetFaceTarget` snapshots a fixed `FacePoint` — the target's eyes if a pawn,
else its spot at own eye height — so a speaker who walks off isn't tracked;
calm and standing, the actor turns at `TurnRate`×0.5 and `GetHeadLookTarget`
aims the head at that point; empty = stop; instant step), **SetOffEncounter** (`Encounter`; calls the
new `AEncounterTrigger::Fire()`, which the overlap now goes through; sets
`bSetOff`, so speakers alerted afterwards *finish* the event instead of
interrupting it), **StartEvent** (`Event`; instant). Chains:
`EventsOnFinished` / `EventsOnInterrupted`. Ending either way (`EndRun`) stops
the event's montages and calls `EndScripted()` on living speakers (patrol
resumes, facing cleared); `Alert` also calls it. An interrupt with no
`InterruptSound`/subtitle falls back to the noticer's Spotted bark. Event voices
now play through `UBarkSubsystem::PlayVoice`. Link lines: speakers purple,
move/face targets green, set-off trigger orange, started/chained events white
(interrupted chain red). Not built: a Play Sound step. *(Stage 2: User-tested 2026-10-25.)*

**Overheard conversations (proposed 2026-12-05; user: "add "overheard" mook conversation setups, where it triggers from an "unspotted" position and a conversation happens between enemies. Try for a at least 3 of these per level. This should add some length to the level but dont count it because it is interrrupateble. No need to worry about the conversation content. Thats a future task"; then "note it can be overheard on adjacent rooms if you need").**
In the paper layouts, not yet in any map. Every layout (`Linear_*_Layout.json`, key `overheard`) has 3-4, 53 in all, placed by
`Tools/LevelGen/overheard.mjs` from each generator's pick of fights:
- **Where:** on a room fight he comes to unseen (not one a cutscene, an inspect or a chase starts, not a room met again). The talkers
  (`who`) are the fight's two closest gunmen (three if a third is within 4.5 m), drawn 1.6 m apart round their midpoint (`at`); on
  the fight they go to their own spots. The listening spot (`listen`) is on the route 2 m before the first point within 8 m of them,
  so outside the fight's trigger: 6-12 m away (`heard_m`). The next room is fine, through a wall or a doorway.
- **Building one, with what exists** (*Scripted events*): an `AEncounterEvent` of SayLine steps between the talkers, started by a
  small trigger at the listening spot (its `EventsToStart`), the talkers with their senses on (not waiting on the fight's trigger,
  as SayLine speakers need). Seen, shot at or hit, a talker is alerted and the event is interrupted; its `EventsOnInterrupted` runs
  a one-step event, **SetOffEncounter** (the fight's trigger), so the whole room comes in. Heard out, `EventsOnFinished` can do the
  same, or nothing (he steps in himself). The voice range (`VoiceFullRange` 400, `VoiceFalloff` 2500) and `SubtitleRange` 3000
  reach the listening spot; through a wall the sound isn't occluded today.
- **To check when the first one is built:** that an event whose speaker is already alerted doesn't start (or ends at once), and that
  the fight's other gunmen, waiting on their trigger, don't hear the player before it fires.
- **Not in the minutes:** a conversation heard out is about 20-45 s, but it's interruptible, so the layouts' minute ranges leave it out.
- The lines are a later task.

**Enemy barks (2026-10-21):** seven types (`EBarkType`: Spotted, LostSight,
Reloading, Hurt, AllyDown, Grenade, Death). Data: `UBarkSet` (one voice, one
language: per type `FBarkLines` = sounds, `Chance`, `Cooldown`) grouped by
language code in a `UBarkVoice` (`Languages` map, falls back to `en`). An enemy's
`BarkVoice` (class default; a trigger spawn's `Voice` overrides). `UBarkSubsystem`
(world subsystem) gates every `AEnemyBase::Bark(Type)`: player within
`HearingRange` 3000 (out of earshot doesn't spend the cooldown), level-wide
per-type cooldown, chance, one bark per speaker (Death cuts it off), at most
`MaxConcurrent` 2 at once (Death always plays), no line twice running.
`SetLanguage(FName)` swaps language. No subtitles. Voice plays via the shared
static `UBarkSubsystem::PlayVoice` (head, 3D, 400/2500 falloff; takes a pitch
and a volume multiplier since 2026-10-23). **Variation (2026-10-23):** each
enemy gets a `VoicePitch` from its voice's `PitchMin`–`PitchMax` (0.92–1.08)
when it gets the voice (`BeginPlay`, `SetBarkVoice`) and keeps it for every
line — barks and scripted `AEncounterEvent::Say` lines — so one clip set
reads as several men and each stays himself; `TryBark` adds ±`PitchJitter`
(0.03) and down to −`VolumeJitter` (0.15) per bark so a repeated clip never
lands identically. Scripted lines take the pitch only. A pitch shift also
stretches the clip (0.92 ≈ 8 % longer), part of the effect. Clips: mono
WAV, 48 kHz 16-bit, silence trimmed. **Volume (2026-10-24):** every bark
line — the 7 English waves in `/Game/Audio` and the 36 Tagalog ones under
`/Game/Dialog/Tagalog` — uses Sound Class `/Game/Audio/SC_Barks` (a
standalone duplicate of the engine's `Voice`, no parent), so its *Volume* is
the one knob for all barks, multiplying each wave's own Volume. New bark
lines need the class set too (Property Matrix → Sound Class). Hooks built: Spotted (first sight after an
alert, re-armed after `WarningBurstResetTime` unseen; flag set even when the
coordinator drops it), Hurt (non-lethal damage), Death (`Die`), Reloading
(enemy reload start), LostSight (the moment the Spotted flag re-arms, only if
it had seen the player and the player isn't dead), AllyDown (`Die` → nearest
alerted ally within `AllyDownRadius` 1500 with eye-to-eye line of sight),
Grenade (a fused grenade's first bounce → nearest alerted enemy within
`AGrenade::WarnRadius` 800; impact rounds never warn). Barks are voice only;
no behaviour reacts to them. Test set: `/Game/Audio/ThugTest_BarkSet` +
`ThugTest_BarkVoice` on `BP_EnemyBase` (clips currently stereo; mix to mono
for proper 3D).

**Pitch spread (2026-10-24, user: random rolls could land two enemies on almost
the same pitch):** `UBarkSubsystem::AssignPitch(Speaker, Voice)` hands the
pitches out. It tracks each living speaker's pitch per voice asset
(`AssignedPitches`, weak pointers) and gives a new speaker the emptiest spot in
the range: the first is random, then the two ends, then the middle of the
widest gap, ± `PitchSpreadJitter` (0.3 of the clearance, on `UBarkVoice`) so the
spacing isn't mechanical. `AEnemyBase::RollVoicePitch` asks for it; `Die` calls
`ReleasePitch` after the death bark so respawns reuse the gaps; destroyed
speakers are pruned on the next release. Per voice, because only speakers
sharing a clip set can sound alike. Caveat: the per-bark `PitchJitter` (±0.03)
can blur neighbours once a voice has more than ~5 living speakers in the
0.16-wide range — widen the range or lower the jitter for crowds. *(Tested by the
user 2026-10-24.)*


## Background music (2026-10-24)

User: "make a bgm system. one that plays background music, and can crossfade
in a trigger" — "also does not get affected by time dilation". Code:
`Gameplay/MusicSubsystem.h/.cpp`, `Gameplay/MusicTrigger.h/.cpp`.

- **`UMusicSubsystem`** (world subsystem, one per level):
  `PlayMusic(Track, FadeTime = 2, Volume = 1)`, `StopMusic(FadeTime)`,
  `GetCurrentTrack()`, all Blueprint-callable. One track at a time: the
  playing one fades out (`FadeOut`, held in `FadingOut` until silent; each
  destroys itself) while the new one fades in from a fresh `CreateSound2D`,
  both on `EAudioFaderCurve::Sin` (equal power, no dip in the middle). The
  same track again carries on rather than restarting; None fades to
  silence; `FadeTime` 0 is a hard cut. A level reload (death) starts the
  music over.
- **Never loses its voice (2026-11-06).** The game has 32 voices, ranked by priority times
  volume, and the rest are cut. A track with default priority could be cut under heavy fire,
  and a non-looping sound that's cut counts as finished (`FWaveInstance::StopWithoutNotification`),
  so it never came back. `bAlwaysPlay` on the music's component ranks it above every normal sound.
- **Out of slow motion.** The Focus's slow-mo sound is
  `SetGlobalPitchModulation`, which every sound gets **except UI sounds**
  (`FSoundSource::UpdateCommon`, `Audio.cpp`). The music's components are
  `bIsUISound` — `CreateSound2D` already sets it; the code sets it again
  because it's the reason. Fades run on the audio device's
  `GetGameDeltaTime()` = `FApp::GetDeltaTime()`, which time dilation doesn't
  touch, so a crossfade takes the same real seconds in slow motion. Side
  effect: UI sounds play through pause, which suits music.
- **`AMusicTrigger`** — a blue box on the encounter-trigger pattern
  (`Trigger` profile, player pawn only, editor label "MUSIC" + track,
  audio-component sprite). `Track` (None: fade out), `FadeTime` 2,
  `TrackVolume` 1, `bTriggerOnce` (on), `bPlayAtStart` (fires in
  `BeginPlay`: a level's opening music). `Fire()` is Blueprint-callable for
  level scripts.
- **Assets:** tracks in `/Game/Audio/BGM` (`DarkCrimes` so far); tick
  Looping on a wave for music that carries on. Planned: an `SC_Music` sound
  class as the overall music level, like `SC_Barks`.
- **Placed in:** `Lvl_Linear`, `Lvl_BackAlleys_Arena` (`Music_Start`), both Play At Start with `DarkCrimes`.
- **Later, if wanted:** a Play Music step for scripted events; combat /
  explore intensity layers; music that carries across level loads.
- *User-tested 2026-10-25* (start track, fade-out trigger, unaffected by slow motion).


## Level exit (2026-10-24)

The slice brief's one required new code (build order step 5). User: "Go with
exit trigger. Dont drop it on the map, thats a test for later." Code:
`Gameplay/LevelExitTrigger.h/.cpp`. Not placed in any level yet.

- **`ALevelExitTrigger`** — a green box on the encounter-trigger pattern
  (`Trigger` profile, player pawn only, editor label "EXIT" + where it goes).
  Once only; ignored if the player is already dead. `Fire()` is
  Blueprint-callable for level scripts.
- **On the way out:** `SetCanBeDamaged(false)` (the engine flag
  `ABopisCharacterBase::TakeDamage` already honours through `Super`), so a
  last bullet can't start the death restart; `DisableInput` on the pawn;
  the player's `UFocusComponent::StopFocus()`;
  `UWidgetLayoutLibrary::RemoveAllWidgets` (HUD, subtitles, an open weapon
  wheel); a camera fade to black over `FadeTime` 1.5 s, held; the music out
  over the same (`bFadeOutMusic`, through `UMusicSubsystem::StopMusic`);
  then `CompleteWidgetClass` (any UMG widget — a "level complete" card —
  drawn over the black, since the camera fade darkens only the 3D picture).
- **The load:** after `LoadDelay` 3 s (never before the fade ends), counted
  in real seconds on `FApp::GetDeltaTime()` like the death restart, then
  `OpenLevelBySoftObjectPtr(NextLevel)` — a `TSoftObjectPtr<UWorld>`, so
  the next level isn't loaded with this one — or, with none, this level
  again from the top.
- **Later, if wanted:** an exit that waits for the room to be cleared (not
  in arenas, below); a results card (time, kills); checkpoints (the brief:
  only if a restart from the top proves too punishing).
- *User-tested 2026-10-25.*

**No exit in arenas (user, 2026-11-07):** "I dont want an exit trigger at all, the
resets will be handled by the menu screen when it comes." Restarting an arena will be the
menu screen's job (see *Main menu*). A cleared-fight exit (`AEncounterDirector::ExitOnCleared`,
`ALevelExitTrigger::bWalkIn`) was built and placed in `Lvl_BackAlleys_Arena` the same day,
then taken out again: that code is gone and `Exit_ArenaCleared` is deleted.
`ALevelExitTrigger` itself stays, for story levels (`Lvl_Linear` has one).

**The cleared-arena restart, until the menu (user, 2026-11-07: "Restart, no exit actor").**
Built clean 21:50 (applied by Claude, "apply and build"). The director restarts the level
itself; nothing is placed for it.
- **`AEncounterDirector::bRestartOnCleared`** (default off, so `Lvl_Sandbox`'s director is
  unchanged), **`RestartDelay`** 1 s, **`RestartFadeTime`** 1.5 s. When the set fight is
  done (`IsFightDone`), it waits for the player's kill cam to end (`UKillCamComponent::IsPlaying`),
  then `RestartDelay` real seconds (`UWorld::GetRealTimeSeconds`), then calls
  `ULevelTravelSubsystem::FadeAndOpenLevel` with no level (this one again) and stops ticking.
  That's the death restart's path, so a death in the same moment asks for the same reload
  and the subsystem ignores the repeat.
- **On in `Lvl_BackAlleys_Arena`'s director** (bridge, saved, read back from the file). From
  the last kill: the kill cam (2–5 s), 1 s, a 1.5 s fade, then the reload.
- **Not tested in Play by Claude:** the bridge can't run console commands, and won't remove
  actors during Play, so it can't clear a fight. The user clears the 20 to check it.
- **When the menu takes over:** turn `bRestartOnCleared` off on the director (or remove the
  code).


## Inspects (proposed 2026-11-08; step 1 built)

**Step 1, built 2026-11-08** (applied by Claude, "apply and build"; compiled clean 16:52, DLL
newer than the source; not yet tested in Play):
- **`IInteractable`** (`Gameplay/Interactable.h`): a C++-only `UINTERFACE`
  (`CannotImplementInterfaceInBlueprint`, pure virtuals): `GetInteractLocation`,
  `GetInteractRange`, `CanInteract`, `GetInteractPrompt`, `Interact(Player)`.
- **`UInteractSubsystem`** (world subsystem): interactables `Register` in BeginPlay and
  `Unregister` in EndPlay; a list of weak pointers.
- **`UInteractComponent`** on the player (`Interaction`, `GetInteraction()`): ticks at 10 Hz
  and picks the registered one in range (3D distance from the pawn), within `MaxViewAngle`
  35° of the camera's view, nearest the middle, with a Visibility trace from the eyes that
  may hit the target's own actor or land within 30 cm of it. Only while alive, on the ground,
  with no kill cam playing, and out of combat (`AProjectBopisCharacter::IsOutOfCombat`, new:
  `LastCombatTime` older than `OutOfCombatDelay`). `Interact()` picks again on the press
  rather than trusting the last tick.
- **Input:** `InteractAction` on the character, bound on Started to `DoInteract`. The asset
  `/Game/Input/Actions/IA_Interact` is a copy of `IA_Heal` (Boolean), set on
  `BP_PlayerCharacter`; `BP_Player_CC` is its child and inherits it. **The keys are the
  user's to map** in `IMC_Default` (the bridge reads its mappings as empty): E and the
  gamepad's bottom face button, if free.
- **`UInteractPromptWidget`** (`UI/`, a `UPlayerHUDElementWidget`): `GetPromptText`,
  `HasPrompt`, and `GetPromptVisibility` (HitTestInvisible with a prompt, else Collapsed:
  UMG binds Visibility to an `ESlateVisibility`, not a bool; added 2026-11-08, built 17:11).
  The layout goes in a Blueprint child placed in `WBP_PlayerHUD` (the user's).
- **`AInspectPoint`** (bare): a `USphereComponent` root as the marker (no collision, no
  overlaps, no navigation, hidden in game); its radius is the range (200). `Prompt`
  "Inspect". Once only; `Interact` logs "… inspected" and calls the Blueprint event
  `OnInspected`. *User-tested 2026-11-08 ("Inspect logged").*

**Step 2a (2026-11-08): the cutscene plays a double, not the player.** First built with the
player bound into the sequence (compiled 18:28; `SetBindingByTag`, a snap onto the Mark). The
user's concern: "the sequence fighting with ticking game code" (the player's Tick turns him
toward the control rotation, the movement component walks and floor-snaps him, free-arm and
leg physics, reload montages and auto-reload touch his mesh). Their fix: "Can you just replace
the model with a BP_Player_Cutscene?" So:
- **`BP_Player_Cutscene`** (`/Game/ThirdPerson/Blueprints/CC/`): a copy of `BP_Player_CC`
  reparented to `Character` (bridge `BlueprintTools.set_parent`). His look comes from its
  construction script (`BuildCCCharacter`), so it shows in Sequencer; no gameplay code.
  Defaults: `AutoPossessAI` Disabled, `CharMoveComp.bAutoActivate` false, capsule and mesh
  `NoCollision`, capsule 96 × 34 and mesh at (−20, 0, −96), yaw −90, copied from the player
  (the reparent had dropped the native constructor's values: 88, and the mesh at 0 facing
  sideways). **It's a copy:** a change to `BP_Player_CC`'s look doesn't reach it.
- **`AInspectPoint`** (applied by Claude, "apply and build", 2026-11-08): on the press, the
  real player is taken out of play (input off, `SetCanBeDamaged(false)`, Focus stopped, his
  `InteractComponent` tick off) and hidden with his equipped gun; the inspect takes input and
  binds `InteractAction` to skip. It ticks during the cutscene and records the transform of
  the binding tagged `PlayerTag` ("Player"), via `GetBoundObjects`. Skip jumps to the last
  frame first (`SetPlaybackPosition`, end − 1, Jump), records, then `Stop`. At the end (once,
  for `OnFinished` and `OnStop`; only if the player was taken, `bTookPlayer`): the player goes
  where the double last stood, facing its yaw (no double: on the Mark), is shown, gets damage,
  the prompt and input back, with the control rotation set to that yaw; then `OnInspected`.
  No binding override and nothing on the characters changes. `NavarroTag` and `bHideWeapon`
  are gone; the gun always hides with him.
- **The double is built ahead (2026-11-08, user: "he appears after the cut, half a second too
  late", at the start).** A double the sequence spawns at the cut appears late: building the CC
  character then takes a moment (blocking loads, added components, material instances), and
  under the engine's default `r.PSOPrecache.ProxyCreationStrategy` 1 (`DelayUntilPSOPrecached`;
  the ini only restates it) a new mesh isn't drawn until its shader pipelines are ready. So
  `AInspectPoint::DoubleClass` (a `TSoftClassPtr`, default path `BP_Player_Cutscene`, loaded with
  `LoadSynchronous` in `PrepareDouble`) is spawned in `BeginPlay`, on the floor under the Mark (a Visibility trace + capsule half-height), hidden
  with its actor and skeletal-mesh ticks off (`SetDoubleActive(false)`). At the cut it's shown,
  ticking, and given to the sequence in place of its own (`SetBindingByTag(PlayerTag, …)`); at the
  end it's hidden and goes 0.5 s later. One hidden double per Inspect Point for the level's
  length.
  - **The real cause of the late pop (found 2026-11-08):** the Character Customizer component
    async-loads its clothes and hair (`Async Load Apparel`) and keeps the pawn hidden until
    nothing is left to load, then shows it (`UnhideCharacter`, `SetActorHiddenInGame` on the
    owning pawn). That also undid the waiting double's hide (user: "the double is in there spawned
    and A-posed": shown by the Customizer, mesh ticks off). **Fix:** after spawning it, the Inspect
    Point ticks and watches it (`WatchDouble`); when the Customizer shows it, it's hidden again and
    the watch stops (30 s at most). Any CC character spawned for a cutscene has this, so build
    it ahead. Built clean 20:56 (applied by Claude, "apply and build"); a local `Double` in
  `RecordDouble` was renamed `BoundActor` first (it would have shadowed the member, C4458).
- **The glance (2026-11-08, user: "implement the neck turn (look at inspectable)").** The head
  look already in `ABP_Player` (`UProjectBopisAnimInstance::UpdateHeadLook`, half on `neck_01`
  and `head`, 70° / 30° limits, gives up past 130°, eased at 5) now has a target for the player:
  `AProjectBopisCharacter::GetHeadLookTarget` returns `UInteractComponent::GetLookTarget` unless
  the gun is raised. The component picks it at 10 Hz beside the prompt: the nearest usable
  interactable within `LookRange` 400 cm and `LookAngle` 90° of the body's flat facing, in sight,
  with the same calm rule (alive, grounded, no kill cam, out of combat). A done inspect isn't
  looked at. `IsCalm` and `CanSee` are shared with the prompt's pick. No AnimBP change.
- **Character:** `GetInteractAction()`. **Build.cs:** `LevelSequence`, `MovieScene`.
- **Fix, first build:** `SetWeaponHidden(bool bHidden)` shadowed `AActor::bHidden` (C4458, an
  error here); the parameter is `bHide`.
- **Authoring a cutscene:** the double is a spawnable `BP_Player_Cutscene`, its binding tagged
  and named `Player` (no character names in the build: `Claude-Rules.md` §7). It starts on the
  inspect's Mark. A Transform track moves it; where it ends, the player comes back, so set that
  section's When Finished to Keep State. Its animation goes on the **actor binding** (Sequencer
  plays it on the actor's first skeletal mesh,
  `UMovieSceneSkeletalAnimationSystem::ResolveSkeletalMeshComponentBinding`) with **Force
  Custom Mode**. The first camera cut is hard. Blending back to gameplay is the camera cut
  track's **Can Blend** plus an ease-out on its last section, both set in the editor:
  Sequencer scripting can't (`bCanBlend` and `FMovieSceneEasingSettings` are plain
  `UPROPERTY()`s).
- **Guns in cutscenes (proposed, not built):** a gun is a prop the sequence owns, attached to
  the double's `hand_r` (`hand_l` for the second of a pair) with an Attach track and the gameplay
  gun's grip offset. To shoot: `ACutsceneGun`, pointed at a gun Blueprint (its mesh, grip,
  `FireSound`, `MuzzleFlash`, `FireAnimation`, casing, `UImpactEffectsData`), with `Fire()` keyed
  on an Event track: slide, flash, sound, casing, and a trace from the muzzle that spawns the real
  impact; no damage or ammo. His recoil is in his clip; a shot enemy is an enemy double with a hit
  clip or a ragdoll event; Sequencer's Time Dilation track gives slow motion. "His current gun"
  is the same prop re-pointed at the equipped gun by the inspect. Hands are the clip's alone (no
  off-hand grip code), so clips must suit the gun type. Built when a cutscene first needs to shoot.
- **`LS_InspectTest`** (`/Game/ThirdPerson/Cinematics/`, built headless by
  `Tools/Cinematics/make_inspect_test.py` from `inspect_test.json`; it recreates the asset, so
  the open editor's copy is deleted through the bridge first): 4 s at 30 fps; the double on the
  Mark, `MM_Unarmed_Crouch_Idle` (SK_Mannequin, compatible with `CCMH_Skeleton`); Shot A over
  his right shoulder (35 mm, f/2.8, 0-2 s), Shot B low and close on the point (50 mm, 2-4 s).
  Set as `Cutscene` on `Lvl_01_Slum`'s `InspectPoint_1` (bridge). The point sits on
  `Sidewalk_2` (top z 15), 1.1 m up; scaled 0.47, so the Mark is 57 cm from it.
- **Gotchas found doing it:** the bridge's `SceneTools.trace_world` reported a hit 15 cm below
  every start height, here and in the editor world: don't trust it for floors. A headless
  world has no collision, so traces there hit nothing; use actor bounds. On a spawnable's
  template, `get_cine_camera_component()` and `get_components_by_class()` come back empty; read
  the `camera_component` property.


Story beats in story levels (lore *Inspects*). `Lvl_01_Slum` has 9 (layout I1-I9). Three are
needed: the patrol car (I3), the documents (I8, which arms the way back) and the yard gate
(I9, the end; added 2026-11-12).

**The user's decisions (2026-11-08):**
- **Voice and subtitles.** Voice always plays; subtitles follow a player setting. That
  setting is assumed to cover every subtitle (enemy `SayLine`s too). The settings screen is
  the menu work's; this side only reads the setting.
- **A silent count for achievements.** Each inspect has a stable ID. Finding one is saved to
  the player's profile at once (not to the checkpoint), so it counts even after a death or a
  quit. Nothing shows the count: no HUD, menu or end screen. Achievements read it. There's
  no Steam/achievement layer yet, so the first build keeps the count and a hook.
- **Navarro moves.** He walks to the inspect's mark, turns to its facing and plays its
  animation (crouch and look, reach, pick up) while the camera frames it. The project has
  none of these animations; Lyra has crouch idles only. Authoring them (Tools/AnimAuthoring)
  or a pack is open.

**Proposed, not yet confirmed by the user:**
- **Finding one:** no outlines or markers. A prompt ("Inspect" plus the button glyph) shows
  within about 2 m, facing it within about ±35°, with a clear line, and only out of
  combat (`LastCombatTime` / `OutOfCombatDelay`, as the health recovery uses).
- **Button:** a new `IA_Interact`. The gamepad's bottom face button looks unused in
  `IMC_Default`; keyboard E, to be confirmed in the editor.
- **The look: a mini cutscene (user, 2026-11-08: "The inspect will be mini cutscenes
  essentially").** Each inspect plays its own Level Sequence: camera cuts, Navarro's
  animation (the player pawn bound into it), the voice, and subtitle cues on an event
  track (shown only if the subtitle setting is on). **No walk-up (user, 2026-11-08: "cant
  we just cut into the clip instead of moving"):** input locks, Focus ends, the gun hides,
  and Navarro is put on the inspect's `Mark` under the first shot, so that shot must be a
  hard cut (blending back out at the end is fine). Any walking is authored in the sequence
  (a transform track on the Navarro binding). Pressing again skips. A close-up (the documents) is a shot in its sequence. This replaces the
  camera-blend look first proposed. Needs the `LevelSequence` and `MovieScene` modules.
- **Events, as the camera returns:** `AEncounterTrigger::Fire()` (I3 sets off F1),
  `AEncounterEvent::StartEvent()`, `ALevelExitTrigger::Fire()` (I9; I8 until 2026-11-12), and a Blueprint
  `OnInspected`. A checkpoint hook (I3 saves CP2) waits for checkpoints, which must record
  the inspects done so a death doesn't replay one.
- **Code shape:** `IInteractable` (UINTERFACE); `UInteractComponent` on the player,
  picking from the inspects the level registers (no world traces); `AInspectPoint`. The
  walk-around civilians can share the button and prompt later.
- **Order:** the button, interface, component and prompt, with a bare `AInspectPoint` to
  test them; then the walk-up and the cutscene; then its events and the count; then the
  checkpoint hook. Inspects go into `Lvl_01_Slum` (one map, tagged by section) only on the
  user's say, as the map is handcrafted.


## Cutscene utility (2026-11-14)

User (2026-11-14): "Play cutscene on Level start", "Play cutscene on entering trigger", "Open
locked doors after cutscene", "Enable Encounter Trigger only after cutscene plays", "a way to have
cutscene end with enemies already in the scene and straight into gameplay. IE the cutscene shows
enemies spot you and cut you off". Their calls: "real enemy, option per door, keep the pause".
Applied by Claude ("apply and build, do it all the way"): each of the six steps compile-checked on
the game target (`ProjectBopis Win64 Development`, which leaves the editor's DLLs alone), then one
editor rebuild, clean 16:49 (DLL newer than every edited source). **Not yet tested in play.** Plan 53.

- **`UCutscenePlayerComponent`** (`Gameplay/CutscenePlayerComponent.h`): the inspect's cutscene
  code moved out of `AInspectPoint`, unchanged in behaviour: the player out of play and hidden
  with his gun, the double built ahead and watched (`PrepareDouble`, `WatchDouble`), Interact
  skips, back where the double finished. `Play(Sequence, Player, PlayerTag, NoDoubleReturn, Fights)`
  returns false with nothing changed if there's nothing to play; `OnFinished` (a native multicast
  delegate) fires at the end. Owners keep the settings (`Cutscene`, `PlayerTag`, `DoubleClass`), so
  `InspectPoint_1` kept its data. Three small fixes on the way: the double's pointer is cleared once
  it goes, a sequence player that fails to start is dropped, and Skip is bound once.
- **Everyone holds during a cutscene.** `ULevelStartSubsystem` grew a counted cutscene hold
  (`SetCutsceneHolding`, `IsCutsceneHolding`, `OnCutsceneHoldChanged`); `IsHolding` is true for
  either hold, and `OnReleased` fires when both are off. The component sets it in `Play` and lifts
  it at the end, so inspects hold the level too. `AEnemyBase::Tick` already returns early while
  holding. `ABopisAIController::OnCutsceneHold`: on, `StopMovement` and `StateTree->PauseLogic`;
  off, `ResumeLogic`, then anyone whose sight has the player now (`GetCurrentlyPerceivedActors`)
  is alerted, since `OnTargetPerceived` ignores sightings while the hold is on (the player is
  hidden then and his double plays him).
- **`ACutsceneTrigger`** (`Gameplay/CutsceneTrigger.h`, purple box, the Level Sequence icon):
  plays its `Cutscene` once, when the player walks into the box, or with **Play At Start** as the
  level starts. `Fire()` (BlueprintCallable) plays it from a script; `OnCutsceneFinished` is a
  Blueprint event. Its `Mark` is where the double waits. With no double binding, the player stays
  where he was.
  - **Play At Start:** the trigger waits on `ULevelStartSubsystem::OnFadeIn`. The player
    controller calls `NotifyFadeIn` as the curtain starts to fade, right after giving the player's
    input back, so the cutscene's first shot is what fades up and it takes the input again.
    `SetHolding(false)` notifies too, for a level with no curtain. Already faded: it plays next
    frame. The curtain doesn't wait for the double: the Customizer usually has it dressed inside
    the black (4 s at most).
- **`FCutsceneAftermath`** (`After`, on the cutscene trigger and the inspect, shown flat under
  *Cutscene|After* / *Inspect|After*): `DoorsToUnlock`, `TriggersToEnable`, `TriggersToSetOff`,
  `EventsToStart`, applied in that order once the player is back and the hold is lifted, then the
  Blueprint event. An inspect without a cutscene applies it at the press.
- **Locked doors** (`ASwingDoor`, *Door|Lock*): `bLocked`, `bSwingOpenOnUnlock` (off by default:
  unlocking only frees it), `bUnlockOpensTowardPlusY`; `Unlock()`, `IsLocked()` (Blueprint).
  Locked: the leaf blocks `ECC_Pawn`, the push zone doesn't wake it, and the nav link's `Links` are
  put aside (`LockedAwayLinks`) with `FNavigationSystem::UpdateComponentData`, so the navmesh
  (runtime generation Dynamic) is rebuilt with no way through. Unlocking puts them back. Swung open
  by an unlock, it holds open (`bHeldOpen`) until a pawn comes into the push zone, then works as
  before; it stops ticking once settled.
- **Encounter triggers that start off** (`AEncounterTrigger`): `bStartEnabled` (default on).
  Off, walking in does nothing until `Enable()` (Blueprint too), which sets it off at once if the
  player is already in the box (`IsOverlappingActor`). `Fire()` works either way. The editor label
  says "(starts off)".
- **Enemies straight into the fight (the cast).** The triggers in `TriggersToSetOff` lend the
  cutscene their tagged enemies:
  - `AEncounterTrigger::GetTaggedEnemies`: its first `Spawns` with a `Tag`, still asleep in reserve,
    then its `Enemies` by their actor tags. A tag with a binding of the same tag in the sequence
    (`FindBindingsByTag`) casts that enemy, one enemy to a tag, never `PlayerTag`.
  - `AEnemyBase::BeginCutscenePuppet`: `DisableMovement`, collision off, AI focus cleared. A sleeping
    reserve is also shown, with its skeletal meshes ticking and its gun shown (`SetActorHiddenInGame`
    lets a puppet sleeper show). Then `SetBindingByTag` puts the enemy itself in the binding, as the
    double is.
  - Its transform is recorded every tick and at the skip. At the end, `EndCutscenePuppet(Where)`
    (yaw only; teleport; default movement mode; one in play gets its `HomeLocation` and collision
    back) and `HandOver(Enemy, Where)`: a reserve's spawn comes in there at once, with no `Delay`.
  - Then the hold lifts and `After` sets the trigger off: reserves wake where they stand,
    `TriggerAmbush`, `Alert`, with their usual reaction pause (user: "keep the pause").
- **Authoring:**
  - **The player's double:** as for inspects (*Inspects* → *Authoring a cutscene*): a spawnable
    `BP_Player_Cutscene` binding tagged and named `Player`, its transform section on Keep State, its
    animation on the actor binding with Force Custom Mode, a hard first cut, Can Blend and an
    ease-out to blend back.
  - **At the level start:** a Cutscene Trigger anywhere, Play At Start ticked.
  - **On walking in:** the box where the player should set it off.
  - **Doors:** tick Locked on the door (and Swing Open On Unlock with its way, if wanted), and add
    it to the cutscene's Doors To Unlock.
  - **A fight that waits for it:** untick Start Enabled on the encounter trigger, and add it to
    Triggers To Enable.
  - **The cut-off:**
    - In the encounter trigger, give each spawn that takes part a Tag (say `Cutoff_A`); a placed
      enemy gets an actor tag instead. A spawn still needs its Spawn Point, as a reserve is only built
      for one; the cutscene decides where it comes in.
    - In the sequence, bind each one with a spawnable of the same enemy Blueprint, for its capsule and
      mesh offsets, and tag the binding the same.
    - Animate it, leaving its animation section's When Finished on Restore State so its AnimBP comes
      back. Its transform can be either way: it's put where it was last seen.
    - Add the trigger to Triggers To Set Off. Hold Position and an Ambush Point still apply, from
      where it stands.
  - **Faces: lip sync on a line (2026-12-01; written from the engine code, not yet tried in a
    sequence).** A talking character gets a Face row beside its body animation:
    1. **The voice:** an Audio track with the line's wave (on the binding, so it comes from the
       character).
    2. **The clip:** the line's `<Wave>_Face` (Make Face Clip, *Facial animation*), as a second
       section on the character's Animation track, on its own row, starting on the same frame as
       the audio. Same length, so no trimming.
    3. **Its settings follow the body's section:**
       - **The double** (`Player`, Force Custom Mode on): tick Force Custom Mode on the face section
         too. In custom mode Sequencer plays every section through its own anim instance, which
         blends an additive clip in a separate additive pass (`FAnimSequencerInstanceProxy`,
         `IsValidAdditive`), so the face's curves add to the body's.
       - **A cast enemy** (through its AnimBP): leave Force Custom Mode off and set the face
         section's **Slot Name to `Face`** (the body stays on `DefaultSlot`). It plays through
         `ABP_Player`'s Face slot, the same as a bark.
       - Weight 1, When Finished on Restore State, no blend-in needed (the clip starts and ends on
         `sil`).
    4. **Nothing else to set:** the head copies the body's curves, so the mouth follows. Blinks and
       eye darts keep running from the head's own AnimBP.
    5. **The expression (optional), per line:** a third row on the same Animation track with an
       `AS_Expr_*` clip. It can start a little before the line and run on after it. On the double, Force
       Custom Mode; on an enemy, Slot Name `FaceBase`. **Ease In / Ease Out on every expression section,
       curve Cubic In/Out** (user: "make sure expression changes are eased out and in"). Overlap two
       sections to crossfade from one mood to the next. The clips loop, so a section can be as long as
       the moment needs.
    - **A line without a clip** has a still mouth in a cutscene: the jaw flap only follows voices
      `PlayVoice` plays (barks, scripted lines), not Audio tracks.
    - **Close-ups:** the face runs at LOD 0–1 only (`MaxFaceLOD`), so it's on in any shot where a
      mouth can be read.
    - **To check the first time it's used:** that the face clip and a Force Custom Mode body clip
      really do stack on the double (the engine code says yes), and that a face section with Slot
      Name `Face` on an enemy doesn't cut off its body section.
- **Not covered yet:**
  - The HUD stays up during cutscenes, as in inspects.
  - A scripted event's Move To that a cutscene stops isn't picked up again.
  - A played cutscene isn't marked against a death, which waits on checkpoints.
  - The section tags (`S1`-`S7`) are actor tags too, so don't tag a binding with one.

### Fades in and out (2026-12-05)

User: "Add a fade in and fade out on the cutscenes". In `UCutscenePlayerComponent`, so trigger cutscenes
and inspects both get it. It uses the player camera manager's fade (`StartCameraFade`), which carries on across
the sequence's camera cuts and the hand-back.

1. **Play fades to black** over `FadeOutTime`. The player is locked, can't be hurt and the enemies are held
   from the moment it's set off. He's hidden and the double shown only once it's black (`StartSequence`).
2. **The sequence starts and fades up** over `FadeInTime`.
3. **Its last `FadeOutTime` seconds fade to black** (checked in `TickComponent` from the time left).
4. **Back in play, it fades up** over `FadeInTime` (in `EndCutscene`).

- **Settings:** `FadeInTime` and `FadeOutTime`, both 0.5 s, on the owner's CutscenePlayer component
  (category *Cutscene|Fade*). 0 makes that fade a cut.
- **Holding:** fades to black hold at the end; fades up don't.
- **A skip** (Interact) cuts to black and fades up into play.
- **Behind the level start's black screen** (an intro or a checkpoint replay): no fade before it, and no
  fade up of its own, because the curtain already does that. It counts as behind the curtain when the level start is
  holding with no cutscene hold on (`bBehindCurtain`). Its end fades as usual.
- **Skip during the fade down:** ignored (the sequence isn't playing yet).
- Built 2026-12-05 (applied by Claude, "apply and rebuild"). Not tested in play.


## Walk-around sections: no combat (2026-11-16)

The user's calls (plan 54): in a walk-around section the gun is "Hidden, empty hands"; "All combat"
is off; sections are marked by "A volume ... but add setting it on start". Lore: *Walk-around sections*.

- **The block (`AProjectBopisCharacter`):** `BlockCombat` / `UnblockCombat` / `IsCombatBlocked`, all
  Blueprint callable. Counted: each block needs its own unblock, so overlapping volumes, or a volume and
  an event, can't bring combat back early; an unblock with no block does nothing.
  - **Off while blocked:** `PullTrigger` (both fire inputs), `DoReload` (and so auto-reload), the weapon
    slot keys, `DoSelectWeapon`, the wheel, Focus, shootdodge, the G key (grenade or melee), aim. The roll
    key only crouches.
  - **Still on:** walk, jump, crouch, shoulder swap, interact, first aid.
  - **The first block** ends aim, closes the wheel without picking, stops Focus, stops the reload
    montages (`ABopisCharacterBase::StopReloadAnimation`, main and offhand, never a null `Montage_Stop`)
    and holsters the gun. **The last unblock** draws it, with the normal equip montage.
- **Holstered (`UWeaponHolderComponent::SetHolstered` / `IsHolstered`):** the equipped gun stays
  equipped and loaded but hidden (actor hidden, so a dual's offhand mesh goes with it); its reload is
  cancelled. A swap or pickup while holstered stays hidden with no draw. The cutscene player's
  `SetPlayerHidden` keeps a holstered gun hidden when a cutscene ends.
- **Empty hands (`UProjectBopisAnimInstance`):** `bIsUnarmed` (= holstered). While set, the anim
  instance reports `PistolOneHanded`, pistol hold, not dual, whatever is equipped: the lowered one-handed
  pistol already plays Lyra's unarmed idle and jog (open hands, left arm at the side). The right-hand grip
  pose layer stays off, so the hand stays open. No AnimBP change. Crouched, it's the pistol crouch clip,
  whose hand is closed.
- **HUD (2026-11-23; user: "when on a walking around section, fade out the UI. Fade it in when in
  combat area"):** `EHUDHideReason::WalkAround`, set by `BlockCombat` (first block) and cleared by
  `UnblockCombat` (last). `UPlayerHUDWidget` fades two groups:
  - **Combat** (the bars, the item strip, the reticle, the hit markers) out for every reason.
  - **Prompts** (any root child holding a `UInteractPromptWidget` or `UGameMessageWidget`) out for
    the cutscene and kill cam only, so they stay up in a walk-around.
  - Subtitles never fade. Timings are the HUD's own (`FadeOutSeconds` 0.3, `FadeInSeconds` 0.6, real
    time).
  - When the HUD is made after a walk-around already holds the player (the level starts inside one),
    it goes out at once (`SetHiddenFor(..., bInstant)`).
  - The reticle, ammo and G widgets no longer snap to 0 on `IsCombatBlocked` themselves (replaces the
    2026-11-16 behaviour).
- **`AWalkAroundVolume`** (`Gameplay/WalkAroundVolume`, a green box, 10 × 10 × 4 m to start, label
  "WALK-AROUND"): holds one block while the player is inside. At its BeginPlay it also checks by hand
  whether he's already in the box (the overlap list can be empty that early), so a player who starts
  inside is blocked from the first frame. **Block At Start** blocks from the level start wherever he is,
  until he leaves the box. `EndWalkAround()` (Blueprint) ends the section from an event, wherever he is.
  Only a box destroyed mid-level lets go in `EndPlay`.
- **Ended by a cutscene (2026-11-16; user: "I could go into a combat area initially no combat. But after
  a cutscene, a combat scenario starts"):** the cutscene trigger's and the inspect's After list has
  **Walk-Arounds To End** (`FCutsceneAftermath::WalkAroundsToEnd`), applied first, before the doors and
  fights. Each calls `EndWalkAround(true)`: the box blocks no more, wherever the player is, and the gun is
  in his hand at once with no draw, since the cut hides it (`UnblockCombat(bGunInHand)` →
  `UWeaponHolderComponent::SetHolstered(false, bDraw = false)`). Walking out of a box still draws. The
  After list runs once the player is shown again (the cutscene player's `OnFinished`).
- **Known gaps:** an unblock during a cutscene would show the gun on the hidden player (the volume can't
  be left during one). The equip montage of the level-start draw may still play under a block that
  starts at once, as an empty-handed draw. Pickups in a walk-around section aren't blocked; they're just
  holstered.


## Checkpoints (2026-11-25)

User: "lets put in a checkpoint system then", "checkpoint on trigger, then checkpoint after
cutscences", "others, you can suggest". Plan 55.

**The user's calls (2026-11-25):**
- **Health:** as saved, but at least 50% of max (`CheckpointMinHealth` 0.5 on the player), so a
  checkpoint taken nearly dead isn't a trap. Focus, guns, magazines and the reserve (grenades and
  first aid too) come back as saved.
- **Where they save:**
  - a checkpoint box;
  - after a cutscene and after an inspect (a tick box on the shared After list);
  - a fight cleared (a tick box per encounter trigger, off by default).
- **A box entered mid-fight waits** until no fight is running, then saves. A half-run fight (waves,
  timers, live gunmen) can't be put back reliably, so a checkpoint never holds one.
- **In memory while playing.** A save file and a Continue button come later, with the menu work,
  from the same data.

**How it works:**
- **`UCheckpointSubsystem`** (game instance subsystem, so it outlives the reload) holds the last
  checkpoint: the player (`FPlayerCheckpoint`) and the level's package name.
- **Only a death restores.** `AProjectBopisCharacter::RestartLevel` calls `RequestRestore()`. In the
  next world, the first `GetRestore(World)` decides: restore if a death asked and the level matches,
  else clear. So the next level, a restart from the top (an exit with no next level, an arena's
  restart), `StartAt` and the menu all start clean. Before any checkpoint, a death reloads from
  the top as before.
- **The respawn:** `AProjectBopisGameMode::RestartPlayer` spawns the player at the checkpoint's
  transform (`RestartPlayerAtTransform`; yaw only, so a scaled box can't scale him). This wins over
  "Play From Here" and `StartAt`.
- **The player's state:** at the end of `AProjectBopisCharacter::BeginPlay` (after the starting
  loadout, grenades and kits are given), `ApplyCheckpoint` overwrites them:
  - `UHealthComponent::SetHealth`;
  - `UFocusComponent::AddMeter` by the difference;
  - `UWeaponHolderComponent::RestoreLoadout`. It destroys what's carried, spawns each saved gun with
    its magazine (a dual's single, added by `AddWeapon`, only gets its magazine set), replaces the
    whole reserve, and equips the saved class.
- **`ACheckpointTrigger`:** a blue box (4 x 4 x 3 m to start) with a `RespawnPoint` arrow (the
  spot and facing to come back at), an editor label "CHECKPOINT".
  - The player entering saves it once; `TakeCheckpoint()` (Blueprint) does the same from a script.
  - It waits, retrying every `RetryInterval` 0.25 s, while any `AEncounterTrigger::IsFighting()`
    (set off, not cleared) or while the player is hidden (a cutscene). A dead player never saves.
  - It shows "Checkpoint" through `UGameMessageSubsystem`.
  - Once taken it's never taken again in that run of the level, the reload included (its own
    `ICheckpointState`, 1 once taken).
- **Level state (step 2, built 2026-11-25; user after step 1: "The checkpoint worked but the intro
  cinematic played upon loading"):** `ICheckpointState` (`Gameplay/CheckpointState.h`, C++ only):
  `SaveCheckpointState()` gives the actor's progress as one `int32`, `RestoreCheckpointState(State)`
  becomes it quietly (no sounds, events, spawns or cutscenes).
  - Each one calls `UCheckpointSubsystem::RegisterPlaced(this)` at the start of BeginPlay. Only
    actors placed in the level count (`IsNetStartupActor()`); ones spawned in play (trigger reserves,
    wave gunmen, dropped guns) are left alone.
  - A save records every registered actor still alive in `LevelState` (name → state). On the
    reload, a registered actor in the map restores; one missing from it was gone by the checkpoint and
    destroys itself (`RegisterPlaced` returns false, the caller stops).
  - Each restores its own state, so a cutscene's After list comes back through its targets (door
    unlocked, fight enabled, walk-around ended) and nothing replays.
  - The states:
    - `ACutsceneTrigger` 1 played (BeginPlay stops: no double, no play-at-start).
    - `AInspectPoint` 1 inspected (no double).
    - `AEncounterTrigger` 1 cleared (sets `bTriggered` too; BeginPlay stops: no reserves, no room
      timer), 2 enabled.
    - `AEncounterEvent` 1 finished.
    - `ASwingDoor` 1 unlocked (only a door locked at the start; restored open if it swings open on
      unlock, through `ApplySwing`, silent).
    - `AWalkAroundVolume` 1 ended.
    - `AMusicTrigger` 1 triggered, 2 its track was the current one (played again, faded in; a
      play-at-start trigger doesn't fire again).
    - `AAmmoPickup` the amount left (first aid too); `AWeaponPickup` the rounds left (after its
      random roll).
    - `AEnemyBase` 1 dead → destroyed (placed gunmen only).
    - `ACheckpointTrigger` 1 taken.
  - **Starting inside a box (2026-11-25):** a respawned player is in an encounter or cutscene box
    before its BeginPlay binds the overlap, so no begin-overlap comes. Both look next frame
    (`FireIfPlayerInside`; the cutscene through `FireWhenFadedIn`, as play-at-start does), so a
    checkpoint over a fight's trigger starts the fight again. Also true at a normal level start.
  - Not kept: guns dropped by the dead, bodies (a placed gunman dead at the checkpoint is
    removed), a wounded gunman's health.
  - Level Blueprint reactions (`OnCleared`, `OnCutsceneFinished` and the like) aren't seen. Anything
    that must survive a reload belongs in the C++ lists (After, `TriggersOnCleared`, ...).
- **After a cutscene or inspect (step 3, built 2026-11-25):** `FCutsceneAftermath::bCheckpoint`
  ("Checkpoint", first in the After list).
  - As it ends, `HandleCutsceneFinished` sets `bAfterDue`, calls `UCheckpointSubsystem::SaveAtPlayer`
    (the player's spot and yaw; not if he's dead or `IsFightOn`), clears it, then `RunAfter` (the list,
    then the Blueprint's `OnCutsceneFinished` / `OnInspected`).
  - So the snapshot holds the cutscene or inspect as 2, "played, After list still to run"; a later
    checkpoint saves it as 1.
  - Restored as 2, it plays nothing and runs `RunAfter` next tick: walk-arounds end with the gun in
    hand, doors unlock, the fight it sets off starts fresh.
  - Different on the reload: a cutscene's puppets (tagged gunmen it handed over) start from their
    trigger's spawn points, with no cutscene to leave them anywhere.
  - `IsFightOn` is shared with the checkpoint box.
- **Before a cutscene (2026-11-25; user: "add a before cutscene, so on load, you pick up from the
  cutscene"):** `ACutsceneTrigger::bCheckpointBefore` ("Checkpoint Before", by Play At Start).
  - `Fire` saves through `SaveAtPlayer` before `bPlayed` is set, with `bBeforeDue`, so the snapshot
    holds the cutscene as 3, "about to play", at the spot where it started.
  - Restored as 3, it isn't played (`bPlayed` = state 1 or 2 only) and plays again from the top
    through `FireWhenFadedIn`, the play-at-start path.
  - **Saved once (user: "No way around not continueouly saving after each reload?"):** the replay sets
    `bReplaying`, so `Fire` skips the save and no "Checkpoint" shows. The checkpoint held is
    unchanged, so dying again replays it again. After's Checkpoint, if ticked too, still saves as
    the replay ends, moving the checkpoint past it.
  - Inspects have no "before": one not yet done waits where it is after a reload.
- **Fight cleared (step 4, 2026-11-25):** `AEncounterTrigger::bCheckpointOnCleared` ("Checkpoint On
  Cleared", under *Cleared*; off by default, so a spawn-ahead line or a room that runs straight on
  doesn't save).
  - `UpdateRoom` calls `TryCheckpointOnCleared` last, after its events, its Triggers On Cleared and
    `OnCleared`, so the snapshot holds the room as cleared (state 1) with what it set going already going.
  - It saves through `SaveAtPlayer`, at the player, only when `AProjectBopisCharacter::IsSteady()`:
    alive, not hidden, not in the kill cam, no shootdodge phase (wind-up to getting up, prone
    included), not rolling, on the ground. And `IsFightOn` is false: a next fight its Triggers On
    Cleared set off holds the save until that one's over too. Till then it looks again every 0.25 s
    (`CheckpointTimer`); a dead player stops it.
  - Restored cleared, the trigger returns early from `BeginPlay`, so it never saves again.

## Kill cam (2026-10-30)
User: "something similar to the kill cam in Max Payne 2. Where it goes into
slomo into the enemy, if they are riddled state, you can keep shooting";
"slomo and flourish cam". Built on the user's say-so ("I give you permission
to do the kill cam all the way to completion"), so Claude wrote and built it.

**When it plays:** the player's kill (`AEnemyBase::Die`, killer is the
player) that leaves the victim's room done, with no one else still fighting.
- **Room done:** `AEncounterTrigger::IsRoomDone()`. This is the cleared
  test, now one function that `UpdateRoom` uses too: no one standing,
  nothing left to spawn, no wave still to come. It's checked at the moment of
  the kill, not at the 0.25 s poll.
  - The last kill of a wave that's followed by another wave doesn't play it.
- **No one fighting:** no other living enemy `IsAlerted()`.
- **Per room:** `bKillCamOnClear` (default on, under *Encounter|Cleared*).
  Turn it off for a room that runs straight into the next fight.
  - **Its shot:** `KillCamStyle`, with the inline tick
    `bOverrideKillCamStyle`. Unticked, the player's `Style` plays.
  - `GetKillCamStyle(Default)` gives `NotifyKill` the shot for the room.
- **Director fights** (2026-10-31, user: "add it, with its own style
  pick"): an `AEncounterDirector` with `TotalEnemies` > 0 plays it on the
  last kill. `IsFightDone()` means everyone has come in (`SpawnedCount >=
  TotalEnemies`; failed spawns don't count) and no one on `Alive` is
  standing.
  - **Membership:** `HasEnemy` checks `Alive`. The victim is still on it at
    `NotifyKill`, because the dead are only pruned at the director's next
    tick.
  - **Settings:** the same *Encounter|Cleared* set as a trigger.
    `bKillCamOnClear` is greyed out unless `TotalEnemies > 0`; the ticked
    `KillCamStyle` comes through `GetKillCamStyle(Default)`.
  - **Endless directors** never have a last kill, so never play it.
  - **The check:** `NotifyKill` checks `IsAnyoneFighting` first, then the
    victim's trigger, then its director. The first one the victim belongs
    to decides.
- **Not:** loose enemies (in no room and no set director fight), the player
  dead, the weapon wheel open, a cam already playing.

**What it does (`UKillCamComponent` on the player, `KillCam`):**
- **Slow motion:** `TimeDilation` 0.15, held through
  `UFocusComponent::SetTimeDilationOverride`.
  - While it's held, nothing Focus does (a dive ending, a kill's slow motion
    running out) changes the world's speed.
  - The meter neither drains nor refills, and the Focus look and pitch are
    on.
  - On the way out it eases back to whatever Focus itself wants
    (`GetBaseTimeDilation`: 0.3 if the player's Focus is on, else 1).
- **Times (real seconds):**
  - `MinDuration` 2.0. Each shot holds it `ExtendPerShot` 0.6 longer, up
    to `MaxDuration` 5.0.
  - `BlendInTime` 0.25, `BlendOutTime` 0.4. The world's speed comes back
    over the blend out.
- **The camera** (`AProjectBopisCameraManager::UpdateViewTarget` blends
  `BlendView` over the player's view by the cam's weight):
  - It looks at `TargetBone` (`spine_03`; else the mesh bounds' centre),
    smoothed by `FollowSpeed` 8 so a ragdoll doesn't shake it.
  - It starts on the player's side, from where their camera was. Its
    distance is clamped to `EndDistance`…`StartDistance` (170…280 cm) and
    pushes in to 170 over `MinDuration`.
  - Its height sinks from `StartHeight` 40 to `EndHeight` 0, ending at a low
    angle.
  - It swings round at `OrbitSpeed` 45°/s, eased in over `OrbitEaseTime`
    0.5.
  - `FieldOfView` 70. Optional `StartSound` (2D).
- **Shot styles** (2026-10-31): `EKillCamStyle`.
  - **Where it's chosen:** the component's `Style` is the default; a room
    can pick its own. Orbit's settings are in *Kill Cam|Orbit Cam*, the
    shared ones (`TargetBone`, `FollowSpeed`, `FieldOfView`, `ProbeRadius`,
    `BodyClearance`) in *Kill Cam|Camera*.
  - **How a style is placed:** `Start(Victim, Shot)` settles Random (one of
    the three, `FMath::RandRange`), then calls that style's `Place…`. Each
    sets `CameraLocation` from the guardrail test.
    - If the chosen style has no clear spot, it plays as Orbit (`Playing`).
    - If Orbit has none either, there's no cam.
  - **Orbit Cam:** the swing described above (`PlaceOrbit`).
  - **Reverse Shot Cam** (`PlaceReverseShot`): a still camera.
    - **Where:** `ReverseDistance` 160 behind the body on the line from the
      player through it, `ReverseSide` 70 to one side, `ReverseHeight` 20
      above `TargetBone`.
    - **Fallbacks, in order:** the other side, half as far to the side, then
      all of those at 60% of the distance.
    - **Needs:** the guardrail test, plus `CanSee` to the player's
      `TargetBone`.
    - **Aim:** `Lerp(player point, body point, ReverseFraming 0.3)`, both
      smoothed by `FollowSpeed`.
  - **Steady Cam** (`PlaceSteady`): a still camera.
    - **Where:** `SteadyHeight` 220 above `TargetBone`, `SteadyDistance`
      300 out, `SteadyAngle` 35° round from the player's side, either way.
    - **Fallbacks, in order:** further round in 20° steps, then 60% of the
      distance, then half the height (a low ceiling).
    - **Aim:** at the body, nothing else.
  - **Still shots:** they share the stopped-swing rule (*Guardrails →
    Standing still*). If the body is out of sight for longer than
    `HiddenTolerance`, they blend out early.
- **Arm aim during the cam** (bug fixed 2026-10-31, user: "when
  shootdodging on the kill, the aim get steered to where the crosshair
  would have been … making the player look behind him"):
  - **Cause:** the anim's aim corrections traced from
    `GetPlayerViewPoint`, which is the camera manager's view and so the kill
    cam's. The corrections are the dive's aim correction, the duals'
    dive-arm spread, and the one-handed pistol blade. A reverse shot looks
    back at the player, so the arms turned to aim behind.
  - **Fix:** `UProjectBopisAnimInstance::GetCrosshairView`.
    - Normally it's the camera's view, as before.
    - While the kill cam plays, it's from the player's `FollowCamera`
      toward `KillCam->GetAimPoint()` (the body's `TargetBone`,
      unscattered).
    - So the arms lock onto the body whatever the cam shows.
  - **Unchanged:** the base aim follows the control rotation, which
    `UpdatePlayerAim` already turns onto the body. The shots go to
    `TakeShotPoint`.
- **Guardrails** (2026-10-31, user: "he penetrates through walls and
  sometimes goes into the enemy model … might aswell stop the spin and
  linger on the angle"):
  - **The test:** `IsClearView(Location)` passes when all three hold:
    - **Room:** a `ProbeRadius` (12 cm) sphere at the spot overlaps nothing
      blocking `ECC_Camera`, with the player and the body ignored.
    - **Not the player:** the sphere doesn't overlap the player's capsule
      either (`OverlapComponent`).
    - **Sight:** a line trace from the spot reaches the body, stopping
      `BodyClearance` (25 cm) short of `TargetBone`. So a body slumped
      against a wall still counts as seen, and a spot nearer than that
      fails as inside the body.
  - **The swing** (`UpdateSwing`): each frame the next spot
    (`GetSwingLocation(Elapsed, OrbitSign)`) must pass `HasRoom` and
    `SeesBody`. The first that doesn't sets `bSpinHeld`.
    - The camera stays at its last clear spot and keeps turning to watch
      the body. Shots still lengthen it.
  - **Standing still** (`UpdateStill`; a stopped swing, or a still shot):
    `HiddenTime` counts real seconds with the body out of sight. Up to
    `HiddenTolerance` (0.3 s, *Kill Cam|Camera*) nothing happens. Past it
    (2026-10-31, user: "instead of ending abruptly, try swinging the cam
    back the other way"):
    - **A stopped orbit that hasn't turned yet:** `SwingBack()`. It reads
      the camera's yaw, flat distance and height round the current
      `LookPoint` into `StartYaw`, `BackRadius` and `BackHeight`, sets
      `SwingStartedAt = Elapsed`, flips `OrbitSign`, and sets `bSwungBack`.
      `GetSwingLocation` then keeps that distance and height (no more
      push-in) and eases the yaw from 0 with `GetOrbitAngle(Time -
      SwingStartedAt)`. It starts exactly where the camera is, so there's
      no jump.
    - **Swinging back:** a spot still needs `HasRoom`. It may fail
      `SeesBody` for up to `SwingBackGrace` (1.0 s, *Kill Cam|Orbit Cam*)
      while it comes round. Past that, it stops, and since it's already
      turned, it blends out.
    - **Anything else** (a still shot, or an orbit that's already turned):
      it blends out.
  - **Kept as it was** (user: "keep 1"): any enemy becoming alerted during
    the cam still ends it early. That includes listeners within a gun's
    `NoiseRange` (30 m) alerted by the kill shot or the shots fired during
    the cam. This is what usually cuts it short in `Lvl_Linear`: the
    patroller, and the talkers whose trigger doesn't make them wait.
  - **The start:** the player's side at their camera's distance, if that
    passes. If not, it steps 20° round each way, at that distance and then
    at `EndDistance`, and the first spot that passes is used. Nothing passes
    all the way round: no kill cam.
  - **Direction:** toward the side with more clear steps (8 samples along
    each side's swing to `MinDuration`). Ties go +.
  - **Replaced (the bugs):** the old sphere sweep went outward from the
    body, and it ignored hits that started inside geometry
    (`bStartPenetrating`). A body against a wall therefore sent the camera
    through it. A blocked sweep put the camera at the hit point, which could
    be inside the body.
- **The player during it** (`AProjectBopisCharacter::IsInKillCam`):
  - **Blocked:** move, look (mouse and stick), jump, dive, roll, crouch,
    Focus, the wheel and slot keys, grenade, first aid. The gamepad soft
    lock is off, and the crosshair is hidden.
  - **Fire and reload still work.** The aim (control rotation) turns onto
    the body from the follow camera (`AimFollowSpeed` 10), so the character
    points at it and the crosshair is on it when the view comes back.
  - **Shots:** `UWeaponHolderComponent::FireEquippedWeapon` replaces the
    crosshair's aim point with `TakeShotPoint()`: `TargetBone` scattered by
    `ShotScatter` 12 cm, so the bullets land on different bones. They fly
    from the muzzle as usual.
  - A dying body hit enough goes riddled (the hit-dance), and a ragdoll
    gets launched, as anywhere else (*Taking bullets and dying*).
- **Ends early:** any living enemy becomes alerted (straight to the blend
  out). If the player dies, `Die` stops it at once, before the death's own
  slow motion is set.
- **Gotcha:** `UActorComponent` already has `IsActive()` (the component's
  on/off), and UHT refuses a `UFUNCTION` of that name. The cam's is
  `IsPlaying()`.
- **Setup gotcha (found 2026-10-31):** a trigger that hasn't gone off
  counts any Spawns entry as someone still to come. That includes a blank
  one with no class and no point. So its room is never done: no kill cam
  and no clear.
  - This is what stopped it in `Lvl_Linear`'s final talk room
    (`DoorTrigger2`).
  - It matters most for a room an event sets off. If the player breaks up
    the talk, the trigger doesn't go off until they walk into its box.
- **Open design question:** should a broken-up event set off the encounter
  its remaining Set Off Encounter steps name? Then the fight it was leading
  to starts at once, reinforcements and all. Not decided; nothing built.
- **Tested** by the user 2026-10-31 ("tested, works"): the guardrails, all three styles plus Random, the per-room and per-director picks, the reverse-shot aim fix and the swing-back.
- **Pull-in (2026-11-23; user: "I dont like the kill cam cutting off early", "i think the killcam ending is because
  of camera contact"):** before, anything between the camera and the body stopped the orbit; hidden for
  `HiddenTolerance` it swung back once, and the second time (or a still shot the first time) it ended early. Now
  (`bPullIn`, on) the camera comes in along its line to the body like the player's camera boom: `FindPulledIn` sweeps
  a `ProbeRadius` sphere (`ECC_Camera`) from `BodyClearance` off the body out to the wanted spot and stops 2 cm short
  of the first hit, if that's at least `PullInMinDistance` (80 cm) from the body and has room. `UpdateSwing` keeps
  orbiting from there (eased by `PullInSpeed` 10, in and back out once the view clears); `UpdateStill` pulls in
  before counting hidden time. The old swing-back and early end only apply when even that fails (a body against a
  wall). Tested with the next change.
- **Plays all the way (2026-11-23; user: "kill cam still cuts off, I want the killcam to play all the way"):**
  - **Waits for the body (`bWaitForBody`, on):** its time (`EndAt`: `MinDuration` plus `ExtendPerShot` per shot) only
    ends it once the body is down: `TargetBone` (or the body's middle) slower than `SettleSpeed` 40 cm/s in world time
    (distance moved ÷ the slowed `DeltaTime`, so death animations count as well as ragdolls) for `SettleTime` 0.3 real s.
  - **`MaxDuration` 5 → 12 s:** a safety cap only (a full fall at 0.15 speed runs past 5 real seconds).
  - **The body out of sight never ends it:** `UpdateStill` only swings a stopped orbit back (once); otherwise the
    camera holds, still watching.
  - Still ends it: someone else alerted (`IsAnyoneFighting`), the player dead. Not yet tested.

## Damage flash (2026-10-30)
User: "red screen flash on death and on damage that does more than 25%
health in a short period"; "let me tweak the damage window and the Red color
(black to full red)". On `AProjectBopisCharacter`, *Health|Damage Flash*:
- **Heavy damage:** each hit taken (not the killing one) goes into
  `RecentDamage` (world time, damage). Once the hits within
  `HeavyDamageWindow` (1.0 s, world time) add up to `HeavyDamageFraction`
  (0.25) of max health, it flashes (`HeavyDamageFlashAlpha` 0.4, clearing
  over `HeavyDamageFlashDuration` 0.4 s) and the count starts again.
- **Death:** `Die` flashes `DeathFlashAlpha` 0.7 over `DeathFlashDuration`
  0.8 s, after the death's slow motion is set.
- **Colour:** `DamageFlashRed` 0..1, black to full red (0.6).
- **How:** `PlayerCameraManager->StartCameraFade`, as the first-aid flash.
  The fade counts world time (the camera updates with the world's dilated
  delta), so `FlashDamage` multiplies the duration by the current global
  dilation to clear in real seconds. The first-aid flash doesn't do that,
  so it lingers in slow motion.
- **Tested** by the user 2026-10-31.

**Hit pulse (2026-10-31):** user: "I need better feedback on when you are
taking damage". Claude proposed three layers: a pulse on every hit, the
heavy flash sooner, and a low-health state. User: "do the hit pulse first".
- **What it does:** every hit taken reddens the screen's edges for a moment.
- **Material:** `/Game/UI/Effects/M_HitPulse`, built through the bridge.
  - Material Domain Post Process, Blendable Location
    `BL_SceneColorAfterTonemapping`.
  - A Custom node (`HitPulse`, float3 out → Emissive) takes ViewportUV,
    `PostProcessInput0` Color, `PulseColor` (vector, 0.6/0/0), `Inner`
    0.45, `Outer` 1.15 and `Intensity` (0):

    ```
    float d = length((UV - 0.5) * 2.0);
    float edge = smoothstep(Inner, Outer, d);
    return lerp(Scene.rgb, Color.rgb, saturate(edge * Intensity));
    ```

  - `d` is 0 at the centre, 1 at the edge midpoints and 1.41 in the
    corners, so the red follows the screen's shape.
- **Driver** (`AProjectBopisCharacter`, *Health|Hit Pulse*):
  - **Setup:** `BeginPlay` makes a dynamic instance of `HitPulseMaterial`
    and sets `PulseColor` from `DamageFlashRed`.
    - It's added with `FollowCamera->PostProcessSettings.AddBlendable(…)`,
      on the camera rather than a second `UPostProcessComponent`:
      `UFocusComponent` finds the character's post-process component with
      `FindComponentByClass`, and a second one would confuse it.
    - **Off when idle (2026-11-01, Deck perf).** User: "the sandbox drops to
      42 fps" → "do the hit pulse fix".
      - **Before:** the blendable sat at weight 1 from `BeginPlay`, so its
        full-screen pass ran every frame even at intensity 0.
      - **Now:** it's added at weight 0. Each `Tick`, after
        `UpdateLowHealth`, it's set to 1 only while `HitPulse > 0` or
        `LowHealthLevel > 0`. `bHitPulseBlended` tracks the state, and
        `AddBlendable` on an existing entry only updates its weight.
      - **Why weight 0 helps:** `FSceneView::OverridePostProcessSettings`
        skips blendables at weight 0, so no pass runs.
      - **Snap:** `LowHealthLevel` snaps to 0 below 0.001, since the
        `FInterpTo` ease would otherwise never reach 0 and the pass would
        stay on.
      - **Result:** nothing visible changes. Compiled clean (DLL 01:14:46);
        not yet measured on the Deck.
  - **Each hit:** `TakeDamage` calls `PulseHit` for every hit with damage,
    the killing one included.
    - It sets `HitPulse` to the larger of its current value and
      `HitPulseMin` (0.35) + share of max health × `HitPulsePerHealth` (4),
      clamped to 1.
    - A 10% hit therefore gives 0.75; a new hit never weakens a stronger
      pulse that's still fading.
  - **Fade:** `Tick` fades it linearly over `HitPulseFadeTime` (0.3 s) of
    real time (`FApp::GetDeltaTime`), so slow motion doesn't hold it, and
    sets `Intensity`.
  - **Assignment:** `HitPulseMaterial` is set on `BP_Player_CC` (bridge,
    saved).
- **Cost:** the pass runs every frame, even at `Intensity` 0. If it shows up
  in a profile, the blendable's weight can drop to 0 between pulses.
- **Status:** built and compiled clean, DLL 15:49. User test pending.

**Heavy flash sooner (2026-10-31, layer 2):** user: "do all the way up to
3". On `BP_Player_CC`, `HeavyDamageFraction` 0.25 → **0.15** and
`HeavyDamageWindow` 1.0 → **0.5**, set through the bridge and saved. No code
changed.

**Low health (2026-10-31, layer 3):** the same request.
- **Material:** `M_HitPulse` gained four scalars: `LowHealth` (0),
  `LowHealthBeat` (1), `LowHealthEdge` (0.6) and `Desaturate` (0.85). The
  Custom node is now:

  ```
  float d = length((UV - 0.5) * 2.0);
  float edge = smoothstep(Inner, Outer, d);
  float3 c = lerp(Scene.rgb, dot(Scene.rgb, float3(0.299, 0.587, 0.114)).xxx, saturate(LowHealth * Desaturate));
  float a = saturate(edge * max(Intensity, LowHealth * LowHealthEdge * LowHealthBeat));
  return lerp(c, Color.rgb, a);
  ```

  - The colour drains to Rec. 601 grey with `LowHealth`.
  - The red edge is the stronger of the hit pulse and the low-health edge.
- **Driver:** `AProjectBopisCharacter::UpdateLowHealth`, from `Tick` with
  real delta (`FApp::GetDeltaTime`). Settings are under *Health|Low Health*.
  - **Level:** `LowHealthLevel` eases (`FInterpTo`, `LowHealthBlendSpeed`
    3) toward `1 − share ÷ LowHealthFraction` (0.3), clamped 0..1. It's 0 at
    the threshold and 1 at no health, so a heal fades it out.
  - **Beat:** the phase advances at a rate lerped `LowHealthBeatRateMin` 1
    → `LowHealthBeatRateMax` 2 Hz by the level. `LowHealthBeat = 1 −
    LowHealthThrob (0.4) × ½(1 − cos 2π·phase)`, held at 1 once dead.
  - **No heartbeat sound** (user: "no heartbeat sound"): the optional
    `LowHealthHeartbeat` and its audio code were removed. The visual throb
    stays.
  - **Threshold:** the C++ default for `LowHealthFraction` is 0.2 (user:
    "make the low health state at 20%").
    - Then the user said "make the cap 30%" and "the low health status goes
      up as well". So `BP_Player_CC` sets it to **0.3**, through the bridge
      and saved.
    - Both the low-health look and recovery's cap (the same line) are at
      30%.
    - Claude's `RecoverUpTo` / separate-cap code was presented but not
      wanted, and never applied.
  - **Death:** health 0 means level 1, so the death frame is fully grey with
    the deep red edge.
- **Status:** applied on the user's say-so ("apply and run"); the material
  was updated through the bridge and saved. Compiled clean, DLL 16:03.
  User test pending.

**Out-of-combat recovery (2026-10-31):** user: "if you go below 20% health
and you go out of combat, recover health slowly up to 20% removing the low
health state"; "need to be X amount of secons out of combat"; "use your
shots, damage taken, and near misses instead" (instead of enemies being
alerted).
- **`NoteCombat()`** (public) stamps `LastCombatTime` (world time). It's
  called from three places:
  - `DoFire` on `EFireResult::Fired`, which covers kill-cam shots too;
  - `TakeDamage` on any damage;
  - `AProjectileBase`'s near-miss report, before the HUD marker's own
    filters, so near misses the marker doesn't show still count.
- **`UpdateRecovery(DeltaSeconds)`**, from `Tick` in world time:
  - **When:** alive, `bRecoverOutOfCombat`, health below
    `LowHealthFraction` × max, and `Now − LastCombatTime ≥
    OutOfCombatDelay` (5 s).
  - **What:** `Heal(RecoverRate` (0.02 of max per second) `× dt)`, capped at
    the line.
  - **Effect:** the low-health look's target reaches 0 at the line, so it
    fades out. First aid is the only way above it.
  - Settings are under *Health|Recovery*. Slow motion slows recovery too.
- **Not counted:** enemies hunting the player without firing don't block
  recovery (the user's choice).
- **Rate:** `BP_Player_CC` sets `RecoverRate` to **0.01** (user: "double the
  recovery time"; through the bridge, saved). From 0 to the 30% line takes
  30 s; the C++ default is still 0.02.
- **Tested and done** (user: "mark the task as done", 2026-10-31).
- **Status:** applied on the user's say-so ("apply and run"), compiled clean
  (DLL 16:17). `BP_Player_CC` inherits 0.2 / 5 s / 0.02 (read back through
  the bridge). User test pending.


## HUD: cinematic minimal (2026-10-31; bars, layout, background and font built, rest of the strip to do)
User: "I want the cinematic minimal UI from this image" (panel 1 of a six-way
GPT mockup); the art itself is GPT's, cut up by Claude. Bottom left, one line:
a white/gold accent (the flag nod), a red health bar over a shorter blue Focus
bar, then weapon icon, ammo, first aid and grenades. This section covers the
accent and the two bars; the rest of the strip is still to do.

**Art** (`ArtSource/UI/HUD/`, made by `CutHUDSheet.py` from
`Src_GPT_HUDSheet.webp`, GPT's sheet: composite | HEALTH | FOCUS | ACCENT | EMPTY):
- `T_HUD_BarTile_Health` / `_Focus` (900×188) and `_Empty` (980×192): a
  **seamless horizontal tile** cut from each bar's straight middle, ends left
  out, the last 24 columns cross-faded over the first. Solid inside, so the
  grunge specks stay black print rather than holes. Aspects 4.79 / 4.79 / 5.10.
- `T_HUD_Accent` (448×504): keyed off the background, specks not attached to
  the shape dropped.
- All **4× Lanczos upscales** of the sheet (premultiplied, wrapped for the
  tiles), so Unreal only shrinks them up to 4K. The sheet came through chat as
  a 2000 px WebP; a full-size original dropped in the folder re-cuts the same.
- Import: UI group, NoMipmaps, sRGB; tiles Wrap X / Clamp Y, accent Clamp.

**`M_HUDBar`** (User Interface, Translucent; a Custom node, code in
`ArtSource/UI/HUD/HUDBar_Custom.hlsl`):
- **Any length without stretching.** The bar's shape is drawn in Slate px:
  `px = UV.x * Length`, `py = UV.y * Height`; left end `xl = py * Slope`
  (leans `\`), right end `xr = Length - py * Slope` (leans `/`), 0.5 px
  anti-aliasing. The tiles are sampled at `px / (Height * Aspect)`, so they
  repeat along a longer bar instead of stretching.
- **Fill front** parallel to the right end: `Fill * Length - py * Slope`
  (Fill 1 reaches the end, 0 shows nothing).
- **Outline** on the slanted ends (`OutlineWidth`, ~1 px); the tiles carry the
  top and bottom ones. The drained part shows the Empty tile at `TrackOpacity`.
- **`Length` and `Height`** are set from the Image's size at runtime by
  `UHUDBarWidget` (see *Hookup*); the instance values only drive the editor
  preview.
- **`Brightness`** (added 2026-10-31, user: "is it possible to let me adjust
  the brightness of the UI element"): a scalar (default 1, slider 0–2)
  multiplying the Custom node's RGB before Final Color, per instance. Past 1
  it lifts mid-tones; colours already near white clip. The background has the
  same control through `M_HUDImage` (see *Layout*); the accent still uses its
  *Color and Opacity* tint. A Border around `BarCluster`'s contents would give
  one control for the whole section.
- `Slope` 1 (45°) for every bar: GPT's pieces measure 0.8–0.95 and the accent
  ~1.16, and its standalone pieces lean `\` at both ends while the composite
  is the trapezoid (`\` left, `/` right), which the material draws.

| Instance | `FillTex` | `FillAspect` | `OutlineColor` | `Length` × `Height` |
|---|---|---|---|---|
| `MI_HUDBar_Health` | Health tile | 4.79 | (0.99, 0.51, 0.57) | 376 × 29 |
| `MI_HUDBar_Focus` | Focus tile | 4.79 | (0.39, 0.75, 1.0) | 328 × 30 |

Both: `TrackTex` Empty tile, `TrackAspect` 5.10, `TrackOutlineColor`
(0.71, 0.72, 0.71), `TrackOpacity` ~0.85, `Slope` 1, `OutlineWidth` 1.

**Layout** (1080p px, from the accent's top-left, measured off GPT's composite):
accent (0, 0) 76×86 on top; health (37, 16); focus (45, 55). GPT's composite
accent is ~15% bigger than its standalone piece.
- **Built 2026-10-31 (user: "Looks right"):** `WBP_PlayerHUD` holds a Canvas
  Panel `BarCluster` (anchored bottom left, alignment (0, 1), ~48 px in)
  with `Accent` (Image), `HealthBar` (`WBP_Health`, 376×29) and `FocusBar`
  (`WBP_Focus`, 328×30), fixed-size slots. Generated as paste-in UMG text by
  `Tools/MakeHUDBarClusterTree.ps1` (`-Clipboard`), the weapon wheel's
  method: the bridge can't edit widget trees. Blueprint widgets paste as
  `Class=/Game/UI/WBP_X.WBP_X_C` with `Content="/Game/UI/WBP_X.WBP_X_C'Name'"`.
- **Background layer (2026-10-31):** GPT's black-ink strip on real
  transparency (`Src_GPT_HUDBackground.webp`), cropped to the ink by
  `CutHUDBackground.py` → `T_HUD_Background` 1940×448, **not** upscaled (the
  source is already wider than it ever shows; 4× would be ~55 MB) and
  **BC7**, UI group, no mips, Clamp. In `BarCluster` as `Background`, lowest
  layer, at (−30, −22) 563×130, running on to the right under where the
  weapon/ammo/items will go. Its brush is **`MI_HUD_Background`**, on
  **`M_HUDImage`** (UI, Translucent: `Texture` RGB × `Brightness` (0–2) →
  Final Color, A × `Opacity` (0–1) → Opacity), reusable for any HUD image
  that wants the same controls (e.g. the accent).

**Font: Antonio** (2026-10-31, user: "I have an antonio font added to the
project, can you try it on all the UI elements?"). The condensed face the strip
called for. Imported by the user into `/Game/antonio/` as one Font per weight,
`Antonio-Light_Font` / `-Regular_Font` / `-Bold_Font`, each with a single
typeface named `Default`, so the weight is picked by **Font Family**, not
Typeface. Every Text Block in the game's UI moved from Roboto to the Antonio
font of the same weight and size (bridge: `Font` set on the `WidgetTree`
templates, then compile and save):
- Bold: `WBP_Ammo` `AmmoCount` / `GrenadeCount` (24), `WBP_FirstAid`
  `FirstAidCount` (24), `WBP_GameMessages` `Message_0`–`_4` (24),
  `WBP_Subtitle` `Subtitles` (24), `WBP_WeaponWheel` `Key_0`–`_5` and
  `Count_0`–`_5` (14), `NameText` (22).
- Regular: `WBP_WeaponWheel` `AmmoText` (16).
- `Tools/MakeWeaponWheelTree.ps1` writes Antonio too (`FontFor <weight>`), so
  a re-paste keeps it.
- Sizes are Roboto's, kept after a PIE check (user: "Looks good"). Antonio
  is narrower at the same size; tune by eye if needed. The subtitles may read
  better in Regular. A composite `Antonio` Font
  (Light / Regular / Bold typefaces) would let the Typeface dropdown switch
  weight if that gets used a lot.

**Item strip (2026-10-31, in progress).** User: "here is the next thing we
do", with GPT's mockup `ArtSource/UI/HUD/Src_GPT_HUDItems.webp`: weapon icon
+ "15 / 90" | first-aid icon + count | grenade icon + count, white on black,
the reserve grey, thin white dividers.
- **Art:** `CutHUDItems.py` finds each piece by its columns of ink, prints its
  box, and writes `T_HUD_Icon_FirstAid` (176×164) and `T_HUD_Icon_Grenade`
  (148×196) as white on alpha (alpha = brightness / peak, so the cross and
  grooves are holes), cropped + 4 px, sides padded to multiples of 4, not
  resampled (bigger than they display). No pistol: the strip shows the
  equipped weapon's Handcrafted icon (`AWeaponBase::Icon`, set on every weapon).
- **Scale:** the mockup × 0.40, which puts the digits next to the built bars
  as panel 1 of the first mockup has them (digit cap ≈ 45 px at 1080p).
  Antonio Bold's cap height is 0.859 em and Slate renders 96 DPI, so cap px ≈
  1.146 × font size. At 1080p: weapon icon 62 tall (`IconHeight`); "15"
  Antonio Bold 39 white; "/ 90" Bold 36, grey (sRGB 0.65 → linear ~0.38; the
  mockup draws it ~7% smaller); item counts Bold 43 (the mockup's "3" / "2"
  are ~10% bigger than "15"); kit 70×66, grenade 59×78; dividers 3×87 white.
  Gaps: icon→"15" 17, "15"→"/" 12, numbers→divider 27, divider→icon 28,
  kit→count 20, grenade→count 18. Everything centred on one line (the
  mockup's pieces all centre within ±4 px). About 600 px long.
- **Background:** `T_HUD_Background` (563 wide) only reaches the bars' end;
  the strip runs ~500 px past it. Needs a longer GPT strip or stretching.
- **`UAmmoWidget`** (built 2026-10-31, compiled clean) drives optional named
  widgets each tick, like `UHUDBarWidget`, so its tree can be pasted with no
  Blueprint bindings: `WeaponIcon` (Image: the weapon's icon in its own
  proportions at `IconHeight` 62, shorter if it would pass `IconMaxWidth`
  150; collapsed with nothing held), `MagazineText` ("15"), `ReserveText`
  ("/ 90"; both blank with nothing held). The old Blueprint getters stay for
  `WBP_Ammo`'s current bindings.
- **`UHUDCountWidget`** (built 2026-10-31, compiled clean; `UI/HUDCountWidget.h/.cpp`,
  abstract, on `UPlayerHUDElementWidget`): each tick writes the virtual
  `GetCount()` into an optional Text Block named `Count`; the icon beside it
  is a plain Image in the Blueprint child. `UFirstAidWidget` now derives from
  it (`GetFirstAidCount`), and the new `UGrenadeWidget` (`UI/GrenadeWidget.h/.cpp`,
  `GetGrenadeCount`: the holder's Grenade pool) does too.
  `UAmmoWidget::GetGrenadeCount` is the same getter, kept only while
  `WBP_Ammo`'s old grenade binding exists.
- **Assets (bridge, 2026-10-31):** `T_HUD_Icon_FirstAid` / `_Grenade` in
  `/Game/UI/HUD` (UI group, no mips, `TC_EditorIcon`, sRGB, Clamp). In
  `/Game/UI`: `WBP_Grenades` (parent `UGrenadeWidget`), `WBP_WeaponIcon`
  (parent `UAmmoWidget`) and `WBP_BarCluster` (plain `UserWidget`).
- **Separate pieces (user, 2026-10-31: "just make separate widgets",
  "Each on its own piece. Also make the BarCluster a separate Widget that can
  be uniformly resized").** A first try put everything in one Horizontal Box
  `ItemStrip` inside the `BarCluster` canvas, with the weapon icon inside
  `WBP_Ammo` sized by C++; the user couldn't size the icon in the Designer and
  asked for separate widgets instead. Now every piece is its own widget whose
  **root is a Scale Box**, so the box it gets in `WBP_PlayerHUD` sets its size:
  - `WBP_WeaponIcon`: Scale Box **`Stretch` None**, content right-aligned
    (towards the numbers) and vertically centred → Overlay `Icons` →
    `WeaponIconDual` (behind, collapsed) + `WeaponIcon`, both with
    `MI_HUD_WeaponIcon` as brush. **One standard scale** (user, 2026-10-31:
    "The long gun icon is tiny", then "let the long guns scale, pick a
    standard scale instead of resizing, just make sure it aligns, we will
    scale the whole UI so it all fits"): every gun is `IconHeight` (62) tall
    at its own proportions whatever the widget's box, so the box only places
    it: its right edge is where the icon ends, its vertical centre the
    icon's. Long guns overflow the box to the left: rifle/carbine ~187 wide,
    shotguns and sniper ~317–335, pistols and SMG ~96, revolver 128, the
    grenade-launcher icon 48. A dual pair is laid out at 1 + `DualIconSpread`
    of one icon (93 tall at 0.5), centred the same way. First try was
    `ScaleToFit` (fit inside the box), which shrank long guns to the box's
    width: ~21 px tall in a 110×62 box.
    See *Weapon icon: dual wield and stroke* below.
  - `WBP_Ammo`: Scale Box `ScaleToFitY`, left-aligned → Row `MagazineText` +
    `ReserveText`. Scaling by height only, so a wider number grows right
    instead of shrinking.
  - `WBP_FirstAid` / `WBP_Grenades`: the same, Row `Icon` + `Count`.
  - `WBP_BarCluster`: Scale Box `ScaleToFit`, content bottom-left → Canvas
    `Cluster` (background (0, 0) 563×130, focus (75, 77), health (67, 38),
    accent (30, 22): the old layout shifted by (30, 22) so no offset is
    negative and the canvas sizes itself to 563×130). Resizing its box scales
    the whole section uniformly. Text under a Scale Box is re-rasterised at
    the scaled size, so it stays crisp; `M_HUDBar` works in the Image's local
    units, so the bars tile the same.
  - Natural sizes (scale 1, 1080p): bar cluster 563×130; icon box 110×62;
    `WBP_Ammo` 75 tall; `WBP_FirstAid` / `WBP_Grenades` 83 tall (Antonio's
    line is 1.442 em and Slate draws 96 DPI: size 39 → 75, size 43 → 83).
- **Paste-in text (the weapon wheel's method; the bridge can't build widget
  trees):** `Tools/MakeHUDItemTrees.ps1` writes `WBP_WeaponIcon_Tree.txt`,
  `WBP_Ammo_Tree.txt`, `WBP_FirstAid_Tree.txt`, `WBP_Grenades_Tree.txt`
  (`-Clipboard <piece>`); `Tools/MakeHUDBarClusterTree.ps1` writes
  `WBP_BarCluster_Tree.txt` (`-Clipboard`). In each WBP: delete the old root,
  click the empty Hierarchy, Ctrl+V, compile, save. The old
  `Tools/WBP_PlayerHUD_BarCluster.txt` is gone.
- **Placement in `WBP_PlayerHUD`: by hand** (user: "Ill drag it by hand"). The
  pieces are dragged in from the Palette's *User Created* section, plus two
  dividers (plain white Images, 3×87). A generated starting layout was
  offered and dropped. For reference, the mockup × 0.40 from the background's
  top-left: weapon-icon box (446, 41.5) 110×62, ammo (573, 35), divider 747,
  first aid (776, 31), divider 924, grenades (955, 31); pieces centred on the
  bars at y 72.5.
- **`WBP_ItemStrip`: the item pieces as one widget** (2026-10-31, user: "I
  need to scale that entire section uniformly", "go do it via bridge"). Read
  through the bridge, the user's `WBP_PlayerHUD` had a full-screen canvas
  `BottomLeft` (1924×1076) with `BarCluster` at (204, 832) 563×130 and the
  item pieces apart from it, further right: `WeaponIcon` (1176, 864) 110×62,
  `Ammo` (1304, 860) 170×75, `Divider_0` (1476, 852) 3×87, `FirstAid`
  (1508, 856) 125×83, `Divider_1` (1656, 852) 3×87, `Grenades` (1684, 856)
  110×83. The bars already scale on their own (`WBP_BarCluster`), so the item
  pieces became `WBP_ItemStrip` (plain `UserWidget`, `/Game/UI`): a Scale Box
  (`ScaleToFit`, left, centred) → Canvas `Strip` with the six at those
  places less (1176, 852), 618×87 in all (generator `MakeHUDItemTrees.ps1
  -Clipboard ItemStrip`). In `WBP_PlayerHUD` it replaces the six pieces at
  (1176, 852) 618×87; resizing its box scales them together. Created while
  PIE was running, so the bridge's save failed (asset tools refuse in play
  mode); the user saved it and pasted the tree.
- **Weapon icon: dual wield and stroke** (built 2026-10-31, compiled clean;
  user: "we need to indicate in the weapon icon that you are using dual
  pistols. Also can you add a stroke to the icon?").
  - **Dual wield**, as on the weapon wheel: the icon twice, the copy behind
    the first like a shadow. `UAmmoWidget` binds an optional `WeaponIconDual`
    next to `WeaponIcon`; both sit in an Overlay, and for a dual weapon
    (`AWeaponBase::IsDualWield`) it pads them apart (first: right/bottom, copy:
    left/top) by `DualIconSpread` × the icon's size (default (0.5, 0.5), the
    wheel's), so the Overlay, and the Scale Box fitting it, take the pair's
    whole size: each pistol of a pair draws at ~2/3 of a single one.
    `ShowIcons` only runs when the icon or its dual-ness changes
    (`ShownIcon` / `bShownDual`); `NativeConstruct` hides both outside the
    Designer. `IconMaxWidth` is gone (the Scale Box fits); `IconHeight` 62
    is just the natural size the pair is laid out at.
  - **Stroke: `M_HUDIcon`** (`/Game/UI/HUD`, UI domain, Translucent; Custom
    node code in `ArtSource/UI/HUD/HUDIcon_Custom.hlsl`). The icon (Texture
    Object parameter `Texture`, group Icon; default the 9mm icon, the
    Designer preview) with an outline round its alpha: the most alpha within
    `StrokeWidth` screen px (2, slider 0–6), from two rings of 12 taps at
    half and full width, in `StrokeColor` (black, A 0.85: the stroke's
    opacity). One screen px in UV comes from `ddx`/`ddy`, so the width holds
    at any Image size, Scale Box or not; the icon is drawn `StrokeWidth` px
    inside its quad so one touching its texture's edge still gets a stroke
    there; samples outside 0..1 count as empty. Then RGB × `Brightness`
    (0–2), A × `Opacity` (0–1), like `M_HUDImage`. `StrokeColor` is wired
    from the Vector Parameter's **RGBA** output (the default output is RGB,
    and `.a` on it fails to compile).
    **Cost** (raised by the "Current Coding Work" session, 2026-11-01): 25
    texture reads per pixel (the icon + 12 directions × 2 rings), but only
    over the icon's own quad: the HUD weapon icon (~62 px tall, a dual pair
    or a shotgun ~10–20k px) every frame, plus the wheel's icons while it's
    open. Roughly 0.5 M reads a frame at most, small next to the scene. To
    confirm on the next Deck run. If it shows up, the fallback is baking the
    stroke into per-icon textures (losing the screen-px width at every
    size) or 8 taps × 2 rings.
  - `MI_HUD_WeaponIcon` is both Images' brush. `UAmmoWidget::ShowIcon` takes
    each Image's dynamic material (`GetDynamicMaterial`) and sets `Texture`
    to the weapon's icon; with a plain texture brush it sets the brush
    instead. The first-aid / grenade icons could take `M_HUDIcon` instances
    too, with no code.
  - **Mipmaps on the weapon icons** (2026-10-31; user, after the first PIE
    look: "the stroke causes black artifacts", "no anti aliasing"). The
    Handcrafted icons came `TMGS_NoMipmaps` (World group, `TC_Default`,
    NeverStream) and are big (560×362 to 1861×352, cropped tight to the gun,
    so not power of two), drawn ~62 px tall: every tap read the full-size
    image, so the icon and its stroke aliased, and faint specks in the empty
    area were dilated into black dots. The 9 icons the weapons use
    (`modern_pistol__1_`/`__2_`, `ww1_pistol__2_`, `modern_smg__2_`,
    `modern_rifle__12_`, `modern_sniper__3_`, `modern_shotgun__2_`,
    `ww1_shotgun__2_`, `modern_grenade__1_`) are now `TMGS_SimpleAverage`
    (bridge, saved; edits to the pack's own assets). UE 5.8 builds mips for
    non-power-of-two textures without padding (the mip filter clamps instead
    of wrapping; `Texture.cpp` no longer forces anything for nonpow2), so
    their size and proportions are unchanged. The weapon wheel uses the same
    textures and gains the same smoothing. The shader also ignores faint
    alpha: stroke = `smoothstep(0.05, 0.55, ring)`.
  - **Clamp, not Wrap** (2026-10-31; user, after the mips: "it looks better
    with mip maps, but the black artifacts are still there"). The same 9
    icons were `TA_Wrap`: with the gun touching the texture's edges, a sample
    near one edge blended in the opposite edge (the grip showed above the
    hammer, the slide's front below the muzzle), and the stroke outlined it.
    Mips widened the band. All 9 are now `TA_Clamp` on X and Y (bridge,
    saved). The Custom node samples with the texture's own sampler, so the
    address mode follows whichever icon `UAmmoWidget` sets.
  - **Every weapon icon needs both settings:** Mip Gen Settings
    `SimpleAverage` and X/Y tiling `Clamp`. The stroke itself comes free
    (`M_HUDIcon` outlines whatever icon is set). The user swapped the pump
    shotgun's icon to `modern_shotgun__3_` (1604×360) on 2026-10-31: it got
    both (bridge, saved), and the old `ww1_shotgun__2_`, no longer used, went
    back to the pack's `NoMipmaps` / `Wrap` (user: "the old value rolled
    back"). Then the AK74u (`BP_AssaultCarbine`) went to `modern_rifle__3_`
    (1537×450): both settings (bridge, saved); `modern_rifle__12_` stays as
    it is, still the assault rifle's. Then the carbine went again, to the
    user's own `T_Icon_AK74u` (source `ArtSource/UI/Weapons/T_Icon_AK74u.png`,
    782×397 RGBA, white on real transparency, cropped to the gun; imported
    into the pack's `Modern/Rifles` folder, `TC_EditorIcon`): both settings
    (bridge, saved), and `modern_rifle__3_`, used nowhere else, went back to
    `NoMipmaps` / `Wrap`. So the set is now `modern_pistol__1_`/`__2_`,
    `ww1_pistol__2_`, `modern_smg__2_`, `T_Icon_AK74u`, `modern_rifle__12_`,
    `modern_sniper__3_`, `modern_shotgun__2_`, `modern_shotgun__3_`,
    `modern_grenade__1_`. A user-made icon wants the same: RGBA PNG, white
    on transparent, cropped to the gun.
  - **The weapon wheel too** (2026-10-31, user: "Try to apply the mipmap and
    stroke to all the current possible icons on the weapon wheel"). The wheel
    shows the weapons' icons plus, in its quick-action segment (slot 1, built
    by the "Current Coding Work" session), its `GrenadeIcon`
    (`modern_grenade__1_`) and `MeleeIcon` (`/Game/UI/HUD/Fist`, from
    `ArtSource/UI/Weapons/bopis-fist-reference-2048.png`, 2048² RGBA). Fist
    was the one without the settings (`FromTextureGroup`, Wrap): now
    `SimpleAverage` / Clamp (bridge, saved). For the stroke,
    `UWeaponWheelWidget::ShowIcon` got the same material path as
    `UAmmoWidget::ShowIcon` (applied on "apply and run", compiled clean),
    setting `Texture` only when it changes because the wheel refreshes every
    frame (`K2_GetTextureParameterValue`). `MI_HUD_WheelIcon` (its own
    `M_HUDIcon` instance, so the wheel's stroke tunes apart from the HUD's)
    is the brush of `WBP_WeaponWheel`'s `Icon_0`–`_5` and `IconDual_0`–`_5`
    (bridge: brush resource only, sizes kept; `GrenadeIcon` / `MeleeIcon`
    defaults checked unchanged; compiled, saved), and
    `Tools/MakeWeaponWheelTree.ps1` writes it too. The fist PNG has wide
    empty margins (the fist is ~16% of the square), so on the wheel it reads
    smaller than the guns; cropping the PNG to the fist would fix that.
- **Quick-action slot** (built 2026-11-01, compiled clean; user: "time to wire
  the selected item in 1 to reflect the item strip"). The weapon wheel's slot
  1 (the other session's quick-action segment) picks what G does,
  `AProjectBopisCharacter::GetQuickAction()` (`EQuickAction` Grenade /
  Melee). The strip's grenade piece follows it: `UGrenadeWidget` (names kept,
  so `WBP_Grenades`' parent link holds) now overrides `NativeTick` (after
  `UHUDCountWidget`'s, which writes the count) to show `GrenadeIcon` or
  `MeleeIcon` on an optional Image `Icon` (the one the paste-in tree already
  has) at the Image's designed height, width by the icon's proportions, and
  to collapse `Count` for melee. `WBP_Grenades` defaults: `GrenadeIcon`
  `T_HUD_Icon_Grenade`, `MeleeIcon` `T_HUD_Icon_Melee` (bridge, saved).
  - **Gotcha (user: "did not change the icon"):** those defaults were set
    on the class default object through the bridge and then compiled. On
    compile, the copy of `WBP_Grenades` already loaded inside
    `WBP_ItemStrip` (its `Grenades` template) still had `None` for both,
    which no longer matched the defaults, so reinstancing kept it as an
    override, and PIE built the HUD from that copy. Fixed by setting both on
    `WBP_ItemStrip:WidgetTree.Grenades` too (bridge, compiled, saved; equal
    to the defaults, so nothing extra is stored). Rule: after changing a
    widget class's defaults through the bridge, set the same values on its
    loaded instances in other widgets, or reload them, before anything saves
    them.
  - `T_HUD_Icon_Melee` (264×256): `ArtSource/UI/HUD/CutHUDIcon.py` crops the
    user's `ArtSource/UI/Weapons/bopis-fist-reference-2048.png` (the wheel's
    `Fist`, ink 1418×1391 of 2048²) to its ink + 8 px, scales it to 256 tall
    (premultiplied, box filter), pads to multiples of 4. Imported like the
    other HUD icons.
  - **HUD icons with mipmaps, no stroke** (user: "mipmap the grenade and
    first aid images too", "but dont stroke"): `T_HUD_Icon_Grenade`,
    `T_HUD_Icon_FirstAid` and `T_HUD_Icon_Melee` are `TMGS_SimpleAverage`,
    Clamp, UI group, `TC_EditorIcon`; plain texture brushes, so no stroke.

**Hookup (built 2026-10-31, user-tested):** `UHUDBarWidget`
(`UI/HUDBarWidget.h/.cpp`, on `UPlayerHUDElementWidget`) binds an optional
Image named `Bar` (`BindWidgetOptional`), turns its brush into a dynamic
material in `NativeConstruct`, and each `NativeTick` sets `Fill` from the
virtual `GetBarFill()` plus `Length` / `Height` from the Image's cached local
size, so **the instances' `Length` / `Height` are only editor-preview
values**: resize the Image and the bar follows. `UHealthWidget` and
`UFocusWidget` derive from it (`GetHealthFraction` / `GetMeterFraction`). In
`WBP_Health` / `WBP_Focus` the ProgressBar is now the `Bar` Image. A
ProgressBar couldn't do this: it clips its fill to a square edge.

**Tried and dropped the same day:** a flag-triangle cap and a procedural grunge
texture (`MakeFlagCap.py`, `MakeGrunge.py` and their PNGs, still in the folder,
superseded by GPT's art); Blender silhouette and line-art weapon icons (deleted;
the Handcrafted pack's icons stay); textured weapon renders through the editor
viewport (deleted; the booth actors were removed each time, the level not saved).


## NPC characters (CC2)

*(2026-10-21, branch `feature/CC2_Integration`.)* NPC looks come from
CharacterCustomizer2's **CCMH** set, migrated under `/Game/CharacterCustomizer/`.
**Option B (user):** the CC body is the gameplay mesh itself — `ABP_Player`,
hit bones, physics and weapon attachment all run on it.

- **Assembly** (`BP_Enemy_CC.BuildCCCharacter`, from the construction script):
  body = the character Mesh (`CCMH_Body_Male`, component tag **`Character`** —
  CC finds meshes by tag); adds CC's `QualityLevel` (CC's apparel/hair lookup
  returns nothing without one) and `CharacterCustomizer`; adds a head
  (`CC_SkelMesh`, tag **`Head`**, attached to the body, `CCMH_Head_AnimBP` =
  CopyPoseFromMesh from the attached parent + face poses); creates MIDs for
  head then body materials into the customizer's `Character Materials`; then
  `ApplyVariablesToCharacter(Preset.DefaultOptions)`. Apparel and hair
  components are created by CC (`Apparel_<slot>` / `Hair_<slot>` tags,
  leader-posed to the body). A property read on a literal object in a BP graph
  reads `self` — the preset must be a variable (`Preset`).
  **Body and head from the preset (2026-10-24):** `BuildCCCharacter` (both
  `BP_Enemy_CC` and `BP_Player_CC`) sets the body mesh to `Preset.Body` and
  the head to `Preset.Head` (`CC_Preset_DataAsset`'s soft references, loaded
  with `LoadAssetBlocking` first so they can't resolve to nothing), so a
  female preset makes a female character; the mesh set on the Blueprint is
  only the editor default. Verified: a placed `BP_Enemy_CC` with the female
  preset built `CCMH_Body_Female` + `CCMH_Head_Female` (viewport check), and
  male enemies and the player still build as before (PIE).
- **Skeleton:** `CCMH_Skeleton` ⊇ UE5 Manny's bones except `ik_*` (to add on
  the body meshes by hand). Compatible both ways with `SK_Mannequin`; CCMH also
  lists the Shotgun, Dodge, Dodge-Prone and Kamz pack skeletons
  (compatibility isn't transitive).
- **Sockets:** enemies attach guns to `HandGrip_R` / `HandGrip_L` (Manny mesh
  sockets, not `hand_r`); copied onto `CCMH_Body_Male` with Manny's transforms
  (+ `foot_l/r_Socket`). Without them the gun sits at the mesh origin (feet).
  `ik_*` bones added to `CCMH_Body_Male` by the user (2026-10-21).
- **Physics:** `PA_CCMH_Bopis` = copy of `PA_Mannequin` (bone names match)
  on the body meshes; the player's `PA_CCMH_Player` (copy of `PA_Kamz`) as a
  mesh override. **Corpse asset swap (2026-10-23, mechanism kept, unused):**
  `ABopisCharacterBase::RagdollPhysicsAsset` (Health|Riddled; **empty on
  every Blueprint**) is swapped in by `StartRagdoll` — `SetPhysicsAsset(…,
  true)` after the motors are cleared, before `SetSimulatePhysics` — so a
  corpse can ragdoll on a different asset than the one serving hits,
  staggers, the riddled upper body and the dive's limbs. Verified working
  with `PA_CCMH_Player` as the corpse asset. **CC's own `CCMH_Body_Physics`
  was tried and rejected:** it's a cloth-collision asset (18 bodies, toes
  but no feet, no clavicles, no projection or constraint profiles) and our
  impulse-driven deaths stretch it into the "stuck in a door" look on flat
  ground. The first "looks better" verdict was a false positive — placed
  enemies keep their own copy of a Blueprint default the bridge changes, so
  they were still dying on `PA_CCMH_Bopis` until the editor restarted.
- **Looks** (`BuildCCCharacter` → one of three): `bUseSavedLook` + `Look`
  (a `CC_Saved_Variables`, for heroes); `bRandomizeLook` → `RandomizeLook`;
  else `Preset.DefaultOptions`. The head ticks after the body
  (`AddTickPrerequisiteComponent`) so its copied pose doesn't lag a frame (the
  neck seam in motion).
  - **And after physics** (2026-10-31): `ABopisCharacterBase::BeginPlay` sets
    every skeletal mesh tagged `Head` (other than the body) to
    `TG_PostPhysics`.
    - **Why:** when any body bone simulates (the free arm, hit reactions,
      staggers, riddled), the body's pose is only finalized in its
      end-physics tick. A head in `TG_PrePhysics` then copied the previous
      frame's pose.
    - **What the user saw:** in the bladed run (the free arm on physics),
      "his neck is extending up and down".
    - **Confirmed:** unticking `bFreeArmPhysics` stopped it.
    - **Tried first and dropped:** `_13` blend depth 0 (now back to 3), a
      neck/head freeze layer, and a spine stride follow. None was the cause.
    - **Tested** by the user: "that looks fine now".
- **Random rules** (`RandomizeLook`): CC's `RandomizeAll` (face sliders
  N(0,0.2), freckles, skin tint, lips), then all `shp_head_*` cleared → one
  `shp_head_asian_0[1-3]` at 1−m plus one `shp_head_mixed_0[1-3]` at m (m ≤
  `MixedShapeMax` 0.35); a skin set from the preset's `color Textures`; eye/hair
  colour from the preset's random picks; hair/brows from `Hairstyles` /
  `Eyebrows`, a beard from `Beards` at `BeardChance` 0.3; an outfit from
  `Outfits` (rows of the preset's outfit table) via CC's `RandomOutfit`.
  A **role = a child Blueprint** with its own defaults: `BP_Enemy_CC_Thug`
  (`PH_Street_Thug`), `BP_Enemy_CC_Goon` (`PH_Goon`).
- **Preset `CCMH_Preset_PH_Male`** (`/Game/Characters/CC/Presets/`): Asian;
  skin tones 03 (light tan) + 02 (medium brown) of the five; the apparel pack's
  `+` tables; hair blacklist (afros, bobs, female long/ponytail, `Short_01`);
  outfits `DT_Outfits_PH_M` = Formal, Police_Officer, Manual_Labor,
  Retail_Worker + placeholder `PH_Street_Thug` / `PH_Goon` (design to tune).
- **Preset `CCMH_Preset_PH_Female`** (2026-10-24; female civilians): copy of
  CC's `CCMH_Preset_Female_01` — female body/head, Asian, skin tones 03 + 02
  (the skin textures are shared between genders), the female `+` apparel
  tables, the stock female hair blacklist (no male styles, beards or afros),
  voice Female1. Outfits `DT_Outfits_PH_F` = `DT_Outfits_F+` minus
  Casual_Fall/Winter, Weatherproof (climate), Pyjamas, Beachwear, Club,
  Police_Officer (not a civilian): Casual_Spring/Summer, Street, Sporty,
  Formal, Corporate, Business_Casual, Retail_Worker, Medical_Staff — a
  placeholder set, design to tune. Its default face is the stock one;
  `RandomizeLook` applies the Asian head shapes. No civilian Blueprint yet:
  a civilian role needs its own female `Hairstyles`/`Eyebrows`/`Outfits`
  lists and `BeardChance` 0 (the role lists live on the Blueprint).
- **Creator level `/Game/Characters/CC/Lvl_CharacterCreator`** (from CC2's
  apparel demo level): GameMode override `CC_GameMode`, a TargetPoint tagged
  **`CC Start`** on the floor (z 50, yaw 0) where CC spawns its customizer pawn;
  `CC_Customizer_Pawn`'s Default Preset = the PH preset (CDO changed). Hero
  workflow: play it, customize, then (still playing) select *CC Customizable
  Character* → *Character Customizer* → right-click *CC Saved Variables* →
  Copy; stop; in the hero Blueprint set `bUseSavedLook`, paste into `Look`.
  (CC's own save slot is keyed by platform user / player id — one per user.)
- **Player `BP_Player_CC`** (child of `BP_PlayerCharacter`; Kamz is being
  retired, so his overrides were copied: Focus `MinMeterToActivate` 20,
  Shootdodge `DiveLift` 375, Roll `CrouchOutAfter` 0.475, Health `MaxHealth`
  150, WeaponHolder pistol start + 5-gun loadout, `bStartWithFullAmmo` off;
  no actor-level differences): mesh `CCMH_Body_Male` tagged `Character`,
  `PhysicsAssetOverride` = `/Game/Characters/CC/PA_CCMH_Player` (copy of
  `PA_Kamz`; its editor preview mesh still names `SKM_Kamz` — set it to
  `CCMH_Body_Male` in the Physics Asset editor); same `BuildCCCharacter` /
  `RandomizeLook` as the enemy; placeholder random look (`PH_Goon`, beard 50%)
  until the protagonist's `Look` is authored. Played in `Lvl_Sandbox`, clean.
  Not the default pawn — set `BP_GameMode` DefaultPawnClass to use it.
- **Skin through clothing:** CC hides the body under clothes by pushing skin
  inward (WPO) via per-slot `ApparelMask_<slot>` textures from each apparel
  row's `Mask` (open footwear has none). Our animations push poses further than
  CC's own, so `MI_Skin_Body_CCMH` push strengths were raised: **the head mesh has its own copy** (`MI_Skin_Face_CCMH` — the head
  carries the neck, upper chest and upper back, and gets the same masks), so
  both must be raised: Upper Body_Mask_Mult 3 → **7** on both; body Lower 3 →
  7, Footwear 1 → 2 (2026-10-21). The value is roughly cm of inward push: at
  15 the shoulders cross through and balloon out (tested live); keep ≤ ~8. `Tank_Top_01` / `Gym_Top_01` had no mask (skin through the
  tank top on ragdolls): now `T_ApparelMask_Top` (male `+` and base tables). Too high dents
  the skin at sleeve/hem edges.
- **Head skin pushed behind clothing by depth (2026-10-22):** most visible
  clipping is the head mesh below the neck (collarbones, upper chest/back).
  `M_Skin_CCMH` now runs its attributes through a Break → Make passthrough and
  adds **`Clothing Depth Bias`** (scalar, group Apparel, default 0) ×
  `Neck_Mask`.R to PixelDepthOffset: those pixels depth-test as if that many
  cm further from the camera, so cloth within that distance wins; nothing is
  hidden, so open collars can't show holes. `MI_Skin_Face_CCMH` = 2,
  `MI_Skin_Body_CCMH` = 0 explicitly (it inherits from the face MI, and the
  neck mask means nothing on the body's UVs). The body has its own term,
  **`Body Clothing Depth Bias`** × max(`Depth Region`, `ApparelMask_0/1/2`):
  `Depth Region` is a texture parameter defaulting to CC's
  `T_ApparelMask_TShirt` (torso + shoulder caps), so the torso is covered
  whatever is worn — tank tops included, whose own mask is near-empty — and
  the worn items' masks add legs/feet/sleeves. Body MI = 2, face MI = 0.
  Hands are deliberately outside it (a held gun would draw over the fingers).
  *(Since 2026-10-25 these are a WPO along the camera ray, not PDO — see
  "Skin push by WPO" below.)*
  Backup:
  `/Game/Characters/CC/Backup/M_Skin_CCMH_Original`.
- **Skin push by WPO, not Pixel Depth Offset (2026-10-24/25; user: "I can
  see seams in all the cc models if they have their skin exposed").** The
  three skin pushes below (head neck, body torso, waist band) were PDO.
  PDO also moves where a pixel is *lit* (deferred lighting rebuilds the
  position from depth), so pushed bare skin shadowed itself and its
  subsurface scattering showed through orange: a line where the head mesh
  meets the body across the upper chest, a line above the navel (the waist
  band's top), orange forearms on the female body (its A-pose forearms sit
  inside the waist band). Zeroing the biases removed all of it
  (user-tested). **Tried and dropped:** gating the pushes by the worn
  items' masks. On the head the body-layout masks read through the head's
  UV0 lit random areas (dark patches on the head's shoulders); a `Neck
  Shrink` gate fixed that. But on the body the masks are coarse (a one-piece
  swimsuit and the dresses use upper-body masks), and in the waist band
  every garment is pushed back 1.5–4.5 cm, so wherever a mask fell short the
  skin sorted in front and punched ragged holes through the garment (user
  screenshot). **Now:** the original always-on terms (`Depth Region`
  T-shirt mask on the torso, the band, `Neck_Mask` on the head; values face
  2, body 2 and 3.5) sum in `Add_1`→`Add_2`→`Add_4` and drive a **WPO along
  the camera ray** — `normalize(WorldPosition − CameraPositionWS)` × sum
  (`WorldPosition_1` set to exclude shader offsets, `Subtract_9`,
  `Normalize_0`, `Multiply_44`), added to CC's own WPO in `Add_5` → the
  Make node's WorldPositionOffset. WPO moves the surface itself in the
  shadow pass too, so lighting stays consistent while the sorting is the
  same as 2026-10-22's. The band comes straight from `MF_ApparelWaistBand`
  (vertex shader; `VertexInterpolator_0` unused). The Make node's
  PixelDepthOffset is CC's own again, through a ×1 `Multiply_45` (the bridge
  misreports every Make input fed by the Break node as "BaseColor"; a
  pass-through reads back reliably). Backups: git (`111a1187`, before any of
  this) and file copies. (The orange in the creator level is its
  body-selection highlight, not shading.) **Known leftover:** female
  forearms in the A-pose still fall inside the band, so an arm very close in
  front of a jacket at the hip could tuck behind it; tighten the band if it
  shows. **User-tested 2026-10-25:** seams and patches gone on bare skin,
  "clothes fixed".
- **CC parts cast shadows on each other (2026-10-24).** CC's component class
  `CharacterCustomizer_Core/Data/CC_SkelMesh` — the class CC creates heads,
  apparel and hair as (`CharacterCustomizer`, `BP_Enemy_CC`, `BP_Player_CC`
  are its only users) — had **Self Shadow Only** on, so each part shadowed
  only itself: the head's shadow stopped dead at the head/body seam on the
  shoulder (user screenshot), hair didn't shadow the face, clothes didn't
  shadow skin. Unticked on the class by the user and saved; the class
  default now reads off. Parts already built keep the old value until their
  character rebuilds (restart PIE, nudge a placed one).
- **Hair shine under baked lighting (2026-11-04, user: "fix the hair shine";
  "when lumen was on, they looked ok").** Applied and saved; **not yet judged
  in game.**
  - **Why it changed:** the materials didn't. Mesh hair (`MSM_Hair`) takes all
    its ambient light through `EvaluateEnvHair`, whose R lobe is untinted and
    scales with Specular (`HairBsdf.ush`).
    - Lumen multiplies that by its traced lighting and occlusion
      (`DiffuseIndirectComposite.usf`).
    - Baked lighting multiplies it by the volumetric lightmap, sampled toward
      the camera, with no close-range occlusion from the hair and head
      (`BasePassPixelShader.usf`).
    - Reflection captures can't help: hair skips them.
    - This cause is read from the shaders, not measured side by side.
  - **The target is dry** (user: "I would rather have a dry look than the
    shiny wet look").
  - **The levers:** `EvaluateEnvHair` uses `Area 0.2`, so Roughness barely
    moves the ambient sheen, and Specular is what cuts it. Roughness flattens
    the direct highlight, which a dry look wants gone too.
  - **Hand calculation,** dark hair (base colour 0.05) viewed side-on: the R
    lobe was about 60% of the ambient response. The dry `MI_Hair_Long` values
    cut it to under a tenth of what it was, leaving less of it than the
    colour-tinted TRT lobe.
  - **Values (Roughness, Specular),** original → first pass → **dry, current**:
    - `MI_Hair_Long` 0.25, 0.5 → 0.4, 0.2 → **0.7, 0.1**;
    - `MI_Hair_Strands` 0.4, 0.5 → 0.4, 0.2 → **0.7, 0.1**;
    - `MI_Side_Part_01_Base` and `_02_Base` 0.3, 0.3 → 0.4, 0.12 → **0.7, 0.06**.
    - `MI_Eyebrows_Masked` 0.38, 0.5 → **0.7, 0.1**.
    - **Unchanged:** the afro MIs (0.6, 0.3), since `CCMH_Preset_PH_Male`
      excludes those styles.
  - **Still shiny at those values, on the Hair model** (user screenshot, taken
    after they went in): a broad warm band on the crown, only slightly
    desaturated, so not just the white R lobe. The Hair model's TRT lobe
    isn't scaled by Specular, and no material setting switches it off.
  - **Material change, current** (user: "I think a material change is
    needed"): `M_Hair_CCMH` and `M_Haircap` moved from `MSM_Hair` to
    `MSM_DefaultLit`.
    - **Pins disconnected:** Metallic (held Scatter) and Normal (held the
      strand direction), which mean something else under Default Lit. The
      nodes stay in the graph.
    - **Follows automatically:** everything built on them (hairstyles, beards,
      caps, eyebrows, the afro MIs). Recompiled clean, saved.
    - **Now plain diffuse:** the look follows the tint. The earlier shader
      reasoning no longer applies to these materials, and reflection captures
      now reach them, though at Specular 0.1 that's slight.
    - **Undo:** close the editor and `git checkout` those two `.uasset` files.
  - **Testing trap:** each gun has a shadowless `MuzzleLight`. At its old 60 cd,
    a close capture of an enemy mid-shot showed it blown out from head to toe.
    That wasn't a lighting fault.
  - Blueprints only set the colour tint at runtime, so these values reach the
    game. They're shared: the player and all CC enemies.
- **Clothing layer order at the waist (2026-10-22):** every garment carries a
  **`Layer Depth`** index on its MI (CC's apparel master
  `M_Base_Material_Apparel`, group Layering, default 0): **0** outer (jackets,
  vests, waistcoat, apron, overalls, tie, open overshirt), **1** untucked top
  (and the inner tees of jackets), **2** pants/shorts/underwear, **3** tucked
  top (`MI_Shirt_01` — also the shirt under the waistcoat and suit jacket —
  and `MI_Police_Shirt_01`, both police shirts). Inside the waist band the
  garment is pushed `Layer Depth × Layer Spacing` (1.5 cm) away from the
  camera, so outer layers win close overlaps and tucked vs untucked is one
  number per item.
  - **Waist band** = `/Game/Characters/CC/Materials/MF_ApparelWaistBand`:
    rest-pose height 78–110 cm (fading to 0 at 70 / 118) × within 24 cm of
    the centre line (fading to 0 at 30), from PreSkinnedPosition, so A-pose
    cuffs and hands stay out and sleeve/ankle/neck hems over bare skin are
    untouched (a push there would let the skin draw over the hem).
  - **Push = WPO along the view ray** (`normalize(WorldPosition −
    CameraPositionWS)` × amount): moves each vertex straight away from the
    camera, so it lands on the same pixel with greater depth. Pixel Depth
    Offset was the plan, but the bridge can't connect `MP_PixelDepthOffset`
    (enum conversion bug); it could be swapped in by hand.
  - **Skin:** `M_Skin_CCMH` adds `Waist Layer Depth` × the band (through a
    VertexInterpolator — PreSkinnedPosition is vertex-only) to its PDO *(since
    2026-10-25: to its camera-ray WPO, straight from the function)*; body MI
    3.5 (+ its 2 = 5.5 > the tucked top's 4.5), face MI 0.
  - **Tucked classification:** rest-pose hem height vs the jeans' top (108.7
    cm): tucked tops end above it (Shirt_01 101, Police A 99, Police B 103),
    untucked ones hang to 79–93. New tops: check the same way.
  - **Female pass (2026-10-24):** same values by garment type, set by full
    asset path (male and female MIs share names: two `MI_Shirt_01`, two
    `MI_Jeans_Blue`…). Female waist = 103 cm (police pants 116). **0**
    jackets/cardigan/vest/blazers/apron/lab coat; **1** tees, sleeveless,
    turtleneck, sweater, pullover, hoodies, sweatshirt, jersey,
    tracksuit/pyjama/nurse tops, **dresses, swimsuits**; **2** everything in
    the lower-body table (pants, shorts, **skirts**, tights, underwear,
    bikini bottoms — it wins a material shared with a top); **3** Shirt_01,
    the bow blouse, police shirts, corset, crop tops, sports bra, strap tops
    (hems at or above the waist). Inner garments keep their own value — the
    female blazer wears the **male** `MI_Shirt_01`, which stays 3. 67 MIs;
    5 skipped because they aren't apparel-master children (lingerie
    pattern/trim, `MI_Dress_Ada`, pantyhose, torn denim).
  Backup:
    `/Game/Characters/CC/Backup/M_Base_Material_Apparel_Original`.
  **Rejected — hiding skin under clothing** (masked opacity from the apparel
  masks on the body / `Neck_Mask` × `Neck Shrink` on the head; tried and
  rolled back 2026-10-22): `neck Shrink` is per item on/off, so open-collar
  tops lost chest skin, and the body masks cut holes at tank-top armholes.
- **Apparel pack everywhere:** all six stock CC presets now use the pack's `+`
  apparel/outfit tables (the `+` apparel tables are supersets of the base ones;
  the base outfit rows Casual1–4/Formal2–4 are not in `+`). The customizer's
  Apparel menu lists the preset's `DT Apparel`. `CC_Customizable_Character`
  Presets list starts with `CCMH_Preset_PH_Male`.
- **PNP police uniform (2026-11-23; user: "I need it to atleast be the same
  color as PNP police").**
  - **CC's police set** (ApparelPack_01, master `M_Base_Material_Apparel`):
    - **Shirt:** `Police_Shirt_01A` (long sleeve) and `01B` (short), male and
      female, both on the male `MI_Police_Shirt_01`. Its colour is all in the
      `Print` texture (`T_Police_Shirt_01_Dark` navy, `_Light` light blue;
      2048, opaque). The master lays Print over the tinted base, so `Tint`
      never reaches it.
    - **Trousers:** `Police_Pants_01`. Slot 0 is the trousers: male
      `MI_Suit_Pants`, female `MI_Slacks_01`, both white × `Tint`. Slot 1 is
      the duty belt, `MI_Police_Pants_01`.
    - **Cap:** `Officer_Hat_01`, one mesh for both. Slot 0 `MI_Officer_Hat_01`
      by ID mask: `Tint` crown, `Tint R` visor, `Tint G` gold. Slot 1 is the
      badge, `MI_Police_Badge_01_Gold` / `_Silver`.
    - **No separate belt, badge or patch items.** The sleeve patches are
      painted into the shirt texture.
  - **How CC colours them:** each apparel row's colour option (`Material
    Definitions` → `Material Collection`, one entry per slot) gives `Material
    Override` (None = the mesh slot's instance), `Main Tint` (→ `Tint`),
    `Tint R/G/B` and `Print`. CC writes them to its own dynamic instance.
    CC's rows: shirt Dark/Light; trousers one option, `Main Tint` 0.0625
    grey (black); cap "Blue". `DT_Outfits_PH_M` → `Police_Officer` was shirt
    `01A` or `01B`, `Police_Pants_01`, `Combat_Boots_01`, head (30%) aviators /
    agent glasses / `Cap_01` / `Officer_Hat_01` (now the PNP rows, below).
  - **Target, 2002:** the PNP general office attire "type A", worn 1997–2014.
    - **Shirt:** blue-grey (greyish periwinkle) short-sleeve polo shirt with
      shoulder straps and two flap pockets.
    - **Trousers:** dark navy. Philstar 2008 adds light-blue side stripes;
      they aren't visible in the photos found.
    - **Cap:** navy peaked cap, black visor, gold badge.
    - **Insignia:** PNP seal patch on the left sleeve, metal badge on the left
      chest, nameplate on the right chest, a lanyard.
    - **Later uniforms, not ours:** patrol golf shirts and baseball caps
      (December 2008), the lighter-blue office uniform (2014).
  - **Sources:**
    - Press photos: Reuters, 2000-03-06 (Bridgeman 7751072); AP / Aaron
      Favila, 2005-01-31, the PNP's 14th anniversary (Alamy 2PEEBWK).
    - Articles: Coconuts Manila 2014-06-18 (dark blue since 1997, khaki
      before); SunStar 2014-06-28 (GOA type A since 1997); GMA News 2013-07-28
      (unchanged for 17 years); Philstar 2008-04-07 and 2008-12-09.
  - **Instances** (`/Game/Characters/CC/Apparel/Police/`, made by
    `Tools/AssetGen/police_uniform_ue.py`; values are linear):
    - **`MI_PNP_Shirt_01`** (parent `MI_Police_Shirt_01`): `Print` →
      `T_Transparent`, `Base Color` → `T_Police_Shirt_01_Light`, `Tint`
      (0.95, 0.66, 0.58). The texture goes in as Base Color, where Tint
      multiplies it, so no texture or material had to be made. Everything
      painted on it (patches, buttons) takes the tint too.
    - **`MI_PNP_Trousers_M` / `_F`** (parents `MI_Suit_Pants` /
      `MI_Slacks_01`): `Tint` navy (0.025, 0.03, 0.07). That's as bright as
      CC's black trousers, but blue. The female one keeps `Tint R` 0.047.
    - **`MI_PNP_Cap_01`** (parent `MI_Officer_Hat_01`): `Tint` navy; visor and
      gold as CC's Blue.
  - **Checked** in headless renders only
    (`Tools/AssetGen/police_uniform_preview_ue.py` →
    `Saved/AssetGen/preview/police/`, `compare_pnp_2002.png` next to the press
    photos). The pieces are posed on the body with leader pose, or the female
    cap floats at the male height.
  - **Hooked up (2026-11-23, user: "Yes, add the rows"):**
    - **New rows** in all six `+` apparel tables (male and female upper,
      lower, headwear): `PNP_Shirt_01B`, `PNP_Pants_01`, `PNP_Cap_01`.
    - **Each is a copy** of CC's `Police_Shirt_01B` / `Police_Pants_01` /
      `Officer_Hat_01` row (mesh, mask, menu category, icon), with one colour
      option, "PNP".
    - **That option sets slot 0 only:** `Material Override` = the instance,
      plus the same `Main Tint` / `Tint R/G/B`, and `Print` = `T_Transparent`.
      A colour option overwrites the instance's own `Tint` and `Print`, so
      the two must agree. The belt and the cap badge keep the mesh's own.
    - **CC's own rows are unchanged.**
    - **`DT_Outfits_PH_M` → `Police_Officer`:** upper `PNP_Shirt_01B` only
      (the 2002 shirt was short-sleeved), lower `PNP_Pants_01`, head
      `PNP_Cap_01` ×2 in place of `Officer_Hat_01` ×2. The aviators, agent
      glasses and `Cap_01` stay.
    - **Script:** `Tools/AssetGen/police_uniform_rows_ue.py`. It's a dry run by
      default; `POLICE_ROWS_SAVE=1` saves, with the editor closed (it has the
      tables loaded). It re-exports every table and checks the other rows
      came back unchanged.
    - **Checked:** a render built only from the saved rows, applied as CC does,
      matches the instance renders pixel for pixel. Not yet seen on a spawned
      NPC or in the creator.
  - **Flagged, not changed:** the shirt's yellow "POLICE DEPARTMENT" star
    patches (both sleeves) and the cap's eagle-topped badge are American.
- **Dead cop (2026-11-25; Mission 1's murdered patrolman, placement `[UNDECIDED]`).**
  - **`BP_DeadCop`** (`/Game/ThirdPerson/Blueprints/CC/`): a copy of `BP_Player_Cutscene` (a `Character`, no
    gameplay code, capsule and mesh `NoCollision`; place it on the floor). `Preset` = `CCMH_Preset_DeadCop`,
    `bUseSavedLook` and `bRandomizeLook` off, so `BuildCCCharacter` applies the preset's Default Options: the same
    look every construction (user: "Make the CC a Preset so it does not reseed"). `Look` holds the same values.
  - **`CCMH_Preset_DeadCop`** (`/Game/Characters/CC/Presets/`): a copy of `CCMH_Preset_PH_Male`. Default Options
    is one run of `RandomizeLook` (Asian head shape, `SidePart_02`, no beard) with the apparel set to
    `PNP_Shirt_01B`, `PNP_Pants_01`, `Combat_Boots_01` (no cap), all colour option 0.
  - **Pose:** the mesh is in single-node mode on **`A_DeadCop_Pose`** (one frame on `CCMH_Skeleton`). Apparel
    follows by leader pose and the head by its copy-pose AnimBP. Made in Blender (`Tools/AssetGen/deadcop_bl.py`):
    - **Base clip:** the Lyra death clips end mid-fall (the game hands over to ragdoll), so the base is the
      shootdodge landing `anim_Dodge_End_Bwd_Right_P`'s last frame. The CC body and the Mannequin share their rest
      skeleton, so rotations copy across exactly.
    - **Made dead (user, 2026-11-25: "the knees are bent", "his hips are up", "neck is twisted, please, just make
      him lie down flat"):**
      - **Spine and neck:** back to their straight rest line, the landing's forward curl and neck turn dropped.
        The spine is tipped about the waist until the shoulder blades are as low as the seat. The neck nods back
        (at most 22°, spread over the neck bones and head) to bring the head down.
      - **Legs:** laid out straight, a little apart, the feet fallen outward 25°.
      - **Arms:** limp on the floor, one out, one along the body.
      - **Result:** the pelvis at 16 cm (was 25).
    - **Not a death clip:** every Mannequin death clip's last frame is still standing (the pelvis stays 80–93 cm
      up; the game hands over to ragdoll), so none can serve as the pose.
    - **Placed:** centred on the actor, the lowest point 4 mm above the floor.
  - **Tarp:** **`SM_DeadCop_Tarp`** (`/Game/Characters/CC/DeadCop/`, `MI_TarpCover_A_001_Blue`, 7.8k triangles,
    `NoCollision`, attached to the mesh with no offset). It covers the legs and hips, from just above the pelvis to
    32 cm past the feet. Draped onto the same posed body:
    - **Cast:** each sheet point is cast down onto the body or floor, 12 mm off, and every support widened by a cell.
    - **Relaxed:** it sags between supports but never below them.
    - **Not cloth:** a cloth simulation slid off the raised knee.
    - **Result:** 0 vertices inside the body.
  - **Pipeline:** `deadcop_export_ue.py` (`-Render`, the FBX), then `deadcop_bl.py build <clip>`, then
    `deadcop_build_ue.py`. The last replaces the pose, tarp, preset and Blueprint. `DEADCOP_NEW_LOOK=1` freezes a new
    look.
- **Not yet:** body proportion sliders (CC drives them with ModifyBone in its
  `CCMH_Body_AnimBP`, unused under Option B); a civilian Blueprint for the female
  preset (female characters are civilians plus one story character — user,
  2026-10-24; lore doc *Female characters*). The female body, head, preset
  and clothing layers are done (2026-10-24).
- **Cost:** dressed character ≈ 30k verts LOD0 (body 7.3k, head 4.9k, items
  2.5–5.3k), 4–5 LODs per part, ~12 draw calls (head has 6 sections), 35 head
  shape targets; skin textures 4K (cap to 1–2K for the Deck).
  **Full review (2026-11-01):** [CC_Character_Performance.md](CC_Character_Performance.md):
  measured costs, 11 prioritized fixes, and what still needs a bridge count.

### Facial animation (2026-11-29 → 12-01; steps 1–7 built)

Full analysis and as-built notes: [FacialAnimation_Analysis.md](FacialAnimation_Analysis.md).

- **Head:** `ABP_CCHead_Bopis` (parent `UBopisHeadAnimInstance`) copies the body's pose and curves, adds the C++ curves
  (Modify Curve, Add), then the ARKit and Oculus viseme pose blends. A Blend by Bool on `bFaceActive` skips the pose blends
  past LOD `MaxFaceLOD` (1) or when not rendered for `OffscreenGraceTime` (0.25 s). The pose-blend node has no LOD threshold of its own in 5.8.
- **Procedural:** blinks every 2–6 s (0.18 s, 15% double), eye darts every 0.6–2.5 s (yaw 0.25, pitch 0.12, 40% back to
  centre), lids at `DeadLidClosure` 0.5 once dead.
- **Lip sync:** OVRLipSync's offline model bakes a LipSyncSequence (15 visemes + laughter, 100 fps) per wave. **Make Face Clip**
  (content browser, `ProjectBopisEditor/FaceClipConverter`) turns it into `<Wave>_Face` beside the wave: curve-only, additive
  (local space, ref pose), on `SK_Mannequin`, gain 1, laughter × 0.5 to `MouthSmileLeft/Right`.
  - **Timing (2026-12-02):** the bake's own delay correction left mouths 0–230 ms late, and over-smoothed (a third of the
    voice's speed). So each clip is lined up with its own wave: `FindLag` cross-correlates the voice's 10 ms loudness with
    the visemes' openness (0–300 ms), then the clip moves that much earlier plus `LeadFrames` 3 (lips form before the
    sound). ±1-frame de-jitter, then an unsharp mask (`SharpenAmount` 1.2 over ±4 frames). The log prints each lag.
  - **Confidence (applied 2026-12-02):** a measured lag is trusted only if its cosine match is ≥ 0.4, under the 300 ms
    limit and 0.1 better than `DefaultLagFrames` 4 (40 ms); otherwise 40 ms. Stops poor bakes and held screams picking a
    lag at the limit. After the remake 30 of 36 lines lead their voice by 0–80 ms with a match of 0.45–0.82.
  - **Open:** Spotted_04, Spotted_06, LostSight_03/04 and Reloading_01 match their voice poorly at any lag (best ≤ 0.3):
    the bake is the problem, not the timing. Re-baking them with the offline model is the fix if they look wrong in PIE.
  - **Check:** `Tools/AnimAuthoring/FaceTest/lip_timing_ue.py` (headless): lag, syllables a second and speed, voice
    against mouth, per line.
- **Face slot:** `ABP_Player`'s last node is slot `Face`, group `FaceGroup`. Face clips add only curves, which reach the head by name.
  Its own group, so a face montage never stops a body montage.
- **Playing it:** `UBarkSubsystem::PlayVoice(..., Face)` plays the clip as a dynamic montage on `Face` at the voice's pitch
  (blend 0.05/0.1 s). Bark sets hold `FaceClips` (sound → clip; **Fill Face Clips** button, also refills on edit; the bridge has to
  write the map itself). SayLine steps have `Face`, the encounter `InterruptFace`, filled by name in `OnConstruction`.
  The lookup by name (`UBarkSet::FindFaceClip`) is editor only; the references are hard, so the clips cook.
- **Follows the voice, not the clock (2026-12-02):** slow motion slows sounds by the audio pitch (Focus `FocusPitch` 0.6) but
  montages by time dilation (0.3; kill cam 0.15, death 0.2, wheel 0.03, melee hit-stop), so a face montage left alone drifts
  off its line. `PlayVoice` binds `OnAudioPlaybackPercentNative` before `Play()` (a voice only reports if bound then); each
  report sets the montage's play rate to the voice's measured speed (eased 0.3) over the speaker's `GetActorTimeDilation()`,
  plus the gap to the voice's position closed over 0.1 s (file-local `FFaceSync`). No jumps, any dilation, mid-line changes
  included. `OnAudioFinishedNative` stops the montage (0.1 s), so a cut-off voice closes its mouth. Expression hold timers
  still count world time, so expressions last longer in slow motion (harmless).
- **No clip:** the jaw flap (7b, built 2026-12-01). `PlayVoice` tags the voice `FlapVoice`; the head drives `JawOpen` from the
  wave's baked envelope (*Enable Amplitude Envelope Analysis*) × `JawGain` 3, or a talking rhythm without one. Capped at `JawMax` 0.5.
- **In cutscenes:** a Face row on the character's Animation track; see *Cutscene utility* → *Authoring* → *Faces*.
- **Expressions (2026-12-01):** a second curve-only slot, `FaceBase` (group `FaceBaseGroup`, by hand), before `Face`.
  - **Clips:** six looping clips in `/Game/Characters/CC/Face/Expressions/` (Tired, Scowl, Worried, Pain, Angry, Smirk), off
    the viseme mouth curves.
  - **Resting face:** `ABopisCharacterBase::DefaultExpression` (player Tired, enemies Scowl).
  - **Barks:** `FBarkLines::Expression` for the line + 0.6 s, through `PlayExpression`.
  - **Blending:** every change is cubic in-out over `ExpressionBlendTime` 0.4, as a crossfade.
  - **Never stops the body (2026-12-02):** a montage play stops every montage in its slot group by default, and the
    face then cut the roll and the reload (the resting-face timer replayed it within 0.5 s). `StartExpression` plays with
    `bStopAllMontages = false` and fades the old face out itself, so no slot-group setup can let a face cancel a body move.
  - **Lids:** the head's blink adds only what the expression's lids leave.
  - **Tuning:** `Tools/AnimAuthoring/Expressions/` (weights JSON, headless render, contact sheet, clip maker). Details:
    *FacialAnimation_Analysis.md* §3c.
- **Packaging, open:** the plugin's runtime module is `Type: Runtime`, so a build ships its 40 MB DLL; nothing at runtime
  needs it once the clips are baked. Make it editor-only before packaging.

### New hair: the Filipino cut (2026-12-09)
User: "create a new hair card, the filipino cut, fade with spiky hair up front, has to be usable with CC, use the
other hair assets as base". Built, imported, rendered in UE; **not yet in CC's hairstyle table** (below).
- **How a CC hairstyle is made** (read from `DT_Hair_Hairstyles`, struct `Hair_Data`): a row is a skeletal **Mesh**
  on `CCMH_Skeleton` (cards, slot material `MI_Hair_Long`, a `compress` morph that flattens it under hats) plus a
  **Baked Groom Map**, a texture in the head's UVs that the head skin's `HairShadow_0` takes (the Buzzcut row is
  that map alone, no mesh). The Side Parts add a cap mesh with its own flow map; this cut doesn't need one.
- **The cut:**
  - **Fade:** `T_FilipinoCut_AO`, made from `T_Buzzcut_AO`: bare skin below 1.652 m at the sides, the buzz's full
    density from 1.738 m (both 1.5 / 1.2 cm lower at the back), darker under the top. Brows are left alone.
  - **Top:** 432 cards rooted on the scalp above the parietal ridge (normal z > 0.42) and the front between the
    temples. Four kinds: front **spikes** (4.2-5.4 cm, 60-76 degrees up, leaning forward, tips gathered into
    gelled points), **mid** (3-4 cm, half-up), **back** (2.2-2.8 cm, brushed back and down) and a flat **base**
    layer under them (standing up with the spikes at the front). Strand strip `mid` of `T_Hair_Long`, roots at v 1.
  - **Mesh:** `SK_FilipinoCut`, all weight on `head`, LOD0-3 = 3,870 / 2,416 / 774 / 240 verts (Side_Part_01:
    3,388 / 2,139 / 321 / 225). Normals bent toward the scalp's so it shades like a head of hair.
- **Files:** source and scripts in `ArtSource/3d Models/ClaudeMade/Hair/FilipinoCut/` (`scripts/fc_build_bl.py`
  makes the FBX and the map, `fc_head.py` the head's UV-to-3D map, `fc_render.py` Blender previews); assets in
  `/Game/Characters/CC/Hair/FilipinoCut/`. Pipeline: `Tools/AssetGen/hair_export_ue.py` (CC hair out) →
  `fc_build_bl.py` → `hair_fcut_import_ue.py` (`FCUT_REPLACE=1` to redo) → `hair_fcut_preview_ue.py`.
- **To use it in CC:** a row in `DT_Hair_Hairstyles`: Name `FilipinoCut`, Mesh `SK_FilipinoCut`, Groom none,
  Baked Groom Map `T_FilipinoCut_AO`, Follicle Mask `T_Default_3or4Channel_Linear_BC7_VT_Black` (as every row),
  Type Hair, Gender Neutral. Then it can go in the presets' and role lists' `Hairstyles`.
- **Learned:**
  - UE 5.8 imports FBX through Interchange: a reimport over an asset needs `replace_existing`, or it's skipped.
  - Export cards with smoothing (`mesh_smooth_type="FACE"`, faces smooth), or UE splits every quad's corners
    (LOD0 came in at 6,012 verts instead of 3,870).
  - Headless preview: dark hair can't be seen against the empty black, and a backdrop mesh didn't render, so
    `FCUT_TINT` lightens the hair for shape checks. Forcing the hair's LOD didn't take either: LOD1-3 are
    imported but not looked at.

## Enemies

Rewritten 2026-09-30 for the Aswang direction. *(The Aswang were dropped 2026-10-09: the five Aswang-specific
sections from "Three families" to "Readability layers by distance" are marked
superseded; the systems built since are for human enemies.)* Lore in
`Design Document/Lore_And_Design_Notes.md` PART 1; the decisions below came
out of a design conversation on 2026-09-28/30 and are implementation-side.

- The template's `ShooterNPC`/`ShooterAIController` were removed with
  `Variant_Shooter` — this gets built fresh, not extended from that code.
- New base enemy actor, with movement, attack behaviour and battlefield role
  as data-driven, combinable pieces, instead of one class accumulating
  `if (Type == Enforcer)`-style branches.
- Per-archetype StateTree assets (the plugin is already enabled) are a better
  fit than one shared tree with branching conditions for every archetype.
- Enemy *count* and aggressive positioning matter more than individual enemy
  sophistication. Halo 2's AI notes in [Research.md](Research.md) still apply
  — they're about readable behaviour, not about what the enemies are.

> ⚠ **2026-10-09: the Aswang are dropped (user).** The families, two-layer
> health rationale, vocalization and readability sections below were built on
> them and are **not current** until the new enemy design lands. The Phase 5
> build order (user, same day) does not depend on any of it:
> 1. a shared character base, so enemies inherit the player's animation and
>    weapons;
> 2. basic movement;
> 3. taking bullets and ragdolling.
>
> Enemy shooting comes later.

### Built so far (2026-10-09) — steps 1–3, user-confirmed in PIE

**Class tree**
```
ACharacter
 └─ ABopisCharacterBase      BopisCharacterBase.h
     ├─ AProjectBopisCharacter   the player
     └─ AEnemyBase               Enemies/EnemyBase.h
```

**`ABopisCharacterBase`** — everything the AnimBP and weapons need, shared by
player and enemies:
- `WeaponHolder` component;
- the 8 montage maps (fire / off-hand / aim-fire / aim-off-hand-fire, reload /
  off-hand reload, equip / off-hand equip);
- `bIsAiming` + `SetAiming(bool)`, `TimeUntilWeaponLowered` / `LowerWeaponDelay`,
  `IsWeaponRaised`, `IsReloadAnimating`;
- `PlayFireAnimation(Weapon)` (montage lookup + `AddRecoil`),
  `PlayReloadAnimation(Weapon)`, `PlayEquipAnimation`, `IsEquipAnimating`, the
  looping-reload driver `UpdateReloadMontage`;
- capsule 34×96 and `bCanCrouch`.

The player keeps camera, input, stances, crouch request, Focus and HUD.
`DoFire` / `DoReload` call the holder, then the base's `Play*Animation`.

**Refactor safety, worth remembering:** moving a `UPROPERTY` up into a parent
class keeps Blueprint values without redirects, because tagged-property
serialization matches by name across the hierarchy. `CreateDefaultSubobject`
moved to the parent constructor with the **same subobject name** keeps the
component. (Contrast the Focus rename, where names changed.)

**Who casts to what:**
- `UProjectBopisAnimInstance` → `ABopisCharacterBase`, so one `ABP_Player`
  drives every humanoid.
- `UWeaponHolderComponent` → `ABopisCharacterBase` (equip anim), `ACharacter`
  (attach to the mesh). `FireEquippedWeapon` stays **player-only**: it aims from
  the camera crosshair. Enemies need their own aim source when they shoot.
- Pickups and widgets stay on the player.

**`AEnemyBase`:**
- `AIControllerClass = AAIController`,
  `AutoPossessAI = PlacedInWorldOrSpawned`. Without this, a placed enemy has
  no controller.
- **Aim:** `bAimAtPlayer` → `SetFocus(PlayerPawn)` + `SetAiming(true)`.
  - The controller's focus drives the control rotation, pitch included when the
    focus is a pawn, so the AnimBP aim offset tracks with no extra code.
  - With no focus, `bSetControlRotationFromPawnOrientation` keeps control =
    facing.
  - `bStartRaised` (debug) raises the gun without focus.
- **Rotation:**
  - Raised → `bUseControllerDesiredRotation` (turn toward the aim at
    `TurnRate`, strafe).
  - Lowered → `bOrientRotationToMovement`.
  - `bUseControllerRotationYaw` stays off, because AI control rotation jumps
    instantly and would snap the body.
- **Speeds:** `LoweredSpeed` 300 / `RaisedSpeed` 250, `TurnRate` 360.
- **Test patrol** (placeholder until a StateTree):
  - `PatrolPoints` (EditInstanceOnly actors), `PatrolWaitTime` 1.
  - It polls `GetMoveStatus() == Idle`, then `MoveToActor(Point, 50)`.
  - `bCanStrafe` (default true) preserves the focus while moving.
  - A failed request logs a "no NavMeshBoundsVolume?" warning.

**Assets:**
- `BP_EnemyBase`: `SKM_Manny_Simple`, `ABP_Player`, mesh offset as the
  player, montage maps copied from `BP_PlayerCharacter`, `BP_Pistol`, the
  `HandGrip_R` / `L` sockets.
- `Enemy_Test` in `Lvl_Sandbox` with a NavMeshBoundsVolume + 3 Target Points
  (set up by the user).

**Known duplication:** the montage maps are per-Blueprint, so player and enemy
each hold a copy. If they drift, move them into a shared data asset.

### Taking bullets and dying — step 4a (2026-10-09/10, user-confirmed in PIE)

All of this lives on `ABopisCharacterBase`, so the player can die the same way
later. Values below are the C++ defaults; **the user tuned some of them on the
Blueprints**, so the BP values are the live ones.

**Hits land on bones, not the capsule.**
- The capsule ignores `ECC_Visibility` (hitscan) and `ECC_Projectile`
  (`#define ECC_Projectile ECC_GameTraceChannel1`, in `ProjectBopis.h`). The
  mesh blocks both.
- `AProjectileBase` uses the project's **`Projectile`** collision profile
  (was `BlockAllDynamic`).
- So every hit reports `BoneName` from the physics-asset body.

**Health:**
- `UHealthComponent` (`Gameplay/`), `MaxHealth` 100. `ApplyDamage` returns true
  only for the emptying blow.
- `BoneDamageMultipliers`: `head` ×4.
- `Super::TakeDamage` is called **only while alive**. On a simulating body,
  the engine would add its own `DamageImpulse` on top of ours.

**Death sequence** (`TakeDamage` routes by state):

| State | Entered when | What a hit does |
|---|---|---|
| Alive | — | Damage × bone multiplier. Health 0 → `Die`. |
| **Dying** | health hits 0 | `Die`: AI detached (`AEnemyBase` override), movement off, capsule `NoCollision`, directional death animation. Hits add to `PostDeathDamage`; ≥ `RagdollDamageThreshold` (30) → riddled. |
| **Riddled** | dying + threshold | The upper body (`RiddledRootBone` `spine_01` and below it in the hierarchy) simulates on `UPhysicalAnimationComponent` motors (world-space, strength `RiddledHoldStrength` 800, damping ×0.1). Legs stay animated; the death montage slows to `RiddledAnimRate` 0.2 and pauses short of its end. Each hit `KickBone`s the struck bone (×`RiddledKickScale` 1.5) and adds to `RiddledDamage`. After `RiddledDuration` (1 s, world time) → ragdoll launched with all of `RiddledDamage`. **Break:** damage within `OverkillWindow` (0.1 s; the triggering bullet opens the first window) ≥ `RiddledBreakDamage` (30) → ragdoll at once (a rifle round, a headshot, a blast; pistol 25 can't). |
| **Ragdoll** | riddled timeout; death anim ends; overkill; post-death soak; the dying body adrift | Motors cleared, full `SetSimulatePhysics`. Every hit `LaunchBody`s it. |

**Post-death soak** (2026-11-13; user: "count the accumulated damage since the dying bullet, if the
body keeps taking hits and reaches 100% damage, then straight into ragdoll regardless of what state
he is currently in"). It sits on top of the overkill, the break and the timeout.
- Every hit on a dead body that isn't a ragdoll yet adds to `PostDeathDamage`, before the state
  routing. The killing bullet doesn't count: `Die` resets it to 0.
- At `PostDeathDamage` ≥ `PostDeathRagdollFraction` (Health|Death, 1.0) × `MaxHealth`, the body goes
  to ragdoll from the death animation or the riddled stage alike. It launches with all of
  `PostDeathDamage`, which `MaxLaunchSpeedPerHit` caps.
- At 100 health, that's four pistol hits after the kill.

**Dying bodies adrift** (2026-10-31; user: "during that [riddled] state,
enemies goes thru walls, and also on a slope or if he gets thrown by the
death anim off a platform, enemy would float in the air"):
- **Cause:**
  - The `MM_Death_*` animations have `bEnableRootMotion` False (checked in
    all six assets' registry tags).
  - `Die` sets the movement to `MOVE_None` and the capsule to
    `NoCollision`. (With `MOVE_None`, CharacterMovement would consume and
    discard root motion anyway.)
  - So the animation carries the hips and legs (kinematic) off the actor's
    spot. They pass through walls, at the height of the floor where the
    enemy died.
  - Riddled slows it to 0.2 and pulls the upper body after it with
    world-space motors, so it shows longer.
- **Fix:** `ABopisCharacterBase::IsDyingBodyAdrift()`, checked each tick
  while `bIsDead && !bIsRagdoll` (death animation or riddled). If it's
  true, `StartRagdoll` with no launch.
  - **Into a wall:** `IsWorldBetween` on the lines hips → `spine_05` →
    `head`, and hips → each foot, the leg lines ending 20 cm above the foot
    so a foot sunk into a stair or slope doesn't count.
  - **Off the ground:** none of the hips and feet has floor within
    `DyingGroundReach` (35 cm, *Health|Death*) below it. Each is looked for
    from 50 cm above.
- **`IsWorldBetween`:** a multi line trace by object type over WorldStatic
  and WorldDynamic, ignoring self and the equipped gun. A hit only counts if
  its component blocks `ECC_Visibility` (the `UpdateWeaponBlocked` rule:
  not trigger boxes or casings). Pawns aren't queried.
- **Not done:** turning root motion on in the death animations and keeping
  the capsule walking. That would make the animation respect walls and
  slopes, but needs asset changes, and a falling upper body could still
  clip.
- **Tested** by the user 2026-10-31 ("tested, works").
- **Caught earlier, and CCD (2026-11-12).** User, with a screenshot of a body folded round
  a post: "that image thing happens to walls too, I think is the pint where hes in riddle
  then goes to ragdoll that does this".
  - **Why:** a line between two joints only crosses a wall once one end is already past
    it, so the ragdoll started with a leg through the post or wall. Also, the riddled
    collapse launches the body at up to 900 cm/s plus lift, about 15 cm a frame, which is
    thicker than a post, and CCD was off.
  - **Into a wall is now `IsWallNear`:** a multi sphere sweep (`SweepMultiByObjectType`,
    radius **`DyingWallMargin`** 12 cm, *Health|Death*) along the same four lines. It
    fires a limb's width before the line reaches the wall. The filter is the same as
    `IsWorldBetween`, plus `ImpactNormal.Z < 0.7`, so a floor never counts: a sweep that
    starts inside the floor under a lying body reports "up" as its normal. The
    off-the-ground check still uses the line traces.
  - **`UseRagdollCollision` now calls `SetAllUseCCD(true)`.** It runs only at the riddled
    start and the ragdoll start, so only dying bodies get CCD. They sleep once settled.
  - Applied by Claude ("apply and build"); built 2026-11-12 15:25. Not tested yet.

- **Death animation:** `DeathAnimations` (`FDirectionalAnimSet`: Front / Back /
  Left / Right arrays, random per side, Front as fallback).
  - The side comes from the shot direction in the body's frame.
  - Played with `PlaySlotAnimationAsDynamicMontage` in **`DeathSlot`**
    (`DeathGroup`), the **last node before Output Pose** in `ABP_Player` (added
    by the user), so it overrides every layer.
  - Clips: Lyra `MM_Death_*` from `Characters/Mannequins/Anims/Death/`.
  - Ending: the Tick catches it 0.1 s before its end and ragdolls, so it never
    blends back to the living pose.
- **Instant ragdoll by overkill:** the killing blow's spare damage plus every
  hit within `OverkillWindow` (0.1 s, world time, so pellets of one blast count
  even in Focus) is `BurstOverkill`. Reaching ≥ `InstantRagdollOverkill` (50)
  ragdolls straight away from any stage.
  - A full close shotgun blast or a heavy magnum kill ragdolls. A partial blast
    plays the death animation and may riddle.
  - The pistol (25) never reaches it.
  - Per-weapon instant ragdoll was considered and rejected in favour of this
    weapon-agnostic rule.
- **`LaunchBody` (Max Payne 2):** speed = `min(damage × LaunchSpeedPerDamage
  24, MaxLaunchSpeedPerHit 900)`.
  - **Whole body** (`AddImpulseToAllBodiesBelow`, velocity change) along the
    shot, plus `LaunchLift` 0.25 upward.
  - Plus the struck bone × `BoneKickScale` 1.
  - Pellets each launch, so shotguns add up.
- **`UseRagdollCollision`:** the `Ragdoll` profile, then re-block Visibility +
  Projectile.
- **`KickBone`:** impulses only reach simulating bodies. A hit on an animated
  pelvis or leg while riddled kicks `RiddledRootBone` instead.

**Assets:**
- `BP_Enemy_Test` (child of `BP_EnemyBase`) is the placed `Enemy_Test`. It
  replaced a plain `BP_EnemyBase` instance that held a stale empty
  `DeathAnimations` (see the gotcha below).
- `BP_EnemyBase` holds the death clips.

### Hit reactions while alive — step 4b (2026-10-10, built while the user was away; user-confirmed in PIE)

**Design (user):**
- **Light hit reaction** on every surviving hit: visual feedback only. The
  enemy keeps moving, aiming and (later) shooting.
- **Stagger:** X damage within X time roots the enemy in a riddled-like state,
  exposed to more fire. Retriggering restarts it, so one enemy can be
  **stun-locked**. Others can still kill you while you do it; that's the
  balance, not a rule in code.

**How:** same machinery as riddled.
- `SimulateUpperBody(HoldStrength)` puts `RiddledRootBone` (`spine_01`) and
  below it on physics with world-space motors. Riddled now uses it too.
- The legs stay animated.
- **Collision:** the living mesh is query-only (`CharacterMesh`), so
  reactions switch it to `QueryAndPhysics` and back. The mesh now ignores
  `ECC_Pawn`, so simulated bones aren't shoved by their own capsule.

| | Trigger | Body | Ends |
|---|---|---|---|
| **Hit reaction** | any surviving hit below the stagger threshold | motors at `HitReactHoldStrength` 2000 (stiff), kick ×`HitReactKickScale` 0.6. Every hit restarts it at full physics. | physics blend weight fades 1→0 over `HitReactDuration` (0.3 s), then bones back to animation |
| **Stagger** | ≥ `StaggerDamage` (60) within `StaggerWindow` (0.5 s, fixed window from the first hit; resets after each stagger) | motors at `StaggerHoldStrength` 600 (reeling), kick ×`StaggerKickScale` 1.2. `DisableMovement`; the enemy's Tick stops the AI move and skips aim / patrol. Directional `StaggerAnimations` in the full-body `DeathSlot`. | after `StaggerDuration` (0.8 s), fading over the last `HitReactDuration`; movement back to `MOVE_Walking` |

- **Interaction with death:** `Die` calls `EndHitReactions` first, so the
  death animation gets its bones back. Riddled and ragdoll then work as before.
- **Off switches:** `HitReactDuration` 0 turns light reactions off.
  `StaggerDuration` 0 turns staggers off.
- **`PlayDirectionalAnimation(Set, Dir)`:** shared by death and stagger.
  `DeathSlotName` is now the general full-body slot.
- **Stagger clips** (bridge, on `BP_EnemyBase`, `BP_Enemy_Test` and both
  placed instances): Lyra `Characters/Heroes/Mannequin/Animations/Actions/`.
  - Front: `MM_HitReact_Front_Hvy_01`, `Front_Med_01`, `_02`
  - Back: `Back_Med_01`
  - Left: `Left_Med_01`
  - Right: `Right_Med_01`
- **Expected tuning:**
  - The pistol (25) staggers on the 3rd quick round (75 ≥ 60 within 0.5 s).
  - A shotgun blast staggers alone.
  - The hold strengths are guesses until seen in PIE.

### Corpse limit — step 4c, part 1 (2026-10-10, user-confirmed in PIE)

**Rule (user):** at most `MaxCorpses` (default **5**) bodies. Past that, the
**oldest body that's out of view** is removed. Age alone never removes a body
the player can see.

- **Game mode:** `AProjectBopisGameMode`, set on `BP_GameMode`.
  - `RegisterCorpse(Actor)` is called from `AEnemyBase::Die`. Only enemies
    register, so a future player corpse won't vanish.
  - `TrimCorpses` walks oldest first and destroys out-of-view bodies until
    within the limit.
  - If every extra body is in view, a looping timer (`CorpseCheckInterval`
    0.5 s) retries, and stops once back within the limit.
  - The list holds `TWeakObjectPtr<AActor>`, so bodies destroyed elsewhere
    drop out.
- **"In view"** (`IsInView`, file-local):
  - the mesh's bounds centre is inside the player camera's cone, half the FOV
    plus the body's angular radius;
  - **and** a Visibility trace from the camera, ignoring the view target,
    reaches the body itself. Walls count as out of view.
  - **Decided against:** `GetLastRenderTimeOnScreen()`. In UE5 it kept updating
    for bodies behind the camera (Lumen and other off-screen passes), so every
    corpse read as on screen. Found with a temporary `[CorpseDbg]` log (since
    removed), read via the bridge Logs toolset because the log file had
    stopped flushing.
- **Weapons:** `UWeaponHolderComponent::EndPlay` destroys every carried weapon,
  so a removed corpse doesn't leave its guns behind. The coming weapon drop will
  take the dropped gun out of `CarriedWeapons` first.
- Removal is instant. Possible later polish: sink or fade.

### Weapon drop — step 4c, part 2 (2026-10-10, user-confirmed in PIE)

**Design (user):** the dead enemy's gun falls with **physics**, the launch is
**clamped**, and it becomes a pickup under the existing drop rule (ammo if
owned, weapon + rounds if not, duals unlocked by a second single).

- **`AEnemyBase::DropWeapon(ShotDirection)`**, from `Die`:
  - spawns an **`AWeaponDrop`** at the equipped gun's mesh transform (no
    scale, `AlwaysSpawn`);
  - throw velocity = shot direction × `WeaponDropSpeed` 250 + up × `WeaponDropLift`
    150, **`GetClampedToMaxSize(MaxWeaponDropSpeed 400)`**, spin `FMath::VRand()` ×
    `WeaponDropSpin` 360°/s;
  - the in-hand weapon is `SetActorHiddenInGame`; its actor stays with the
    corpse until corpse cleanup.
  - Empty `WeaponPickupClass` = enemies keep their guns. Set to
    `Pickups/BP_WeaponPickup` on `BP_EnemyBase`, `BP_Enemy_Test` and the placed
    instances.
- **`AWeaponDrop`** (`Pickups/WeaponDrop.h`):
  - root = `UBoxComponent` `Body`, `PhysicsActor` profile, ignoring
    Pawn / Camera / Visibility / Projectile, simulating;
  - `MeshComponent` takes the weapon's mesh from its class defaults;
  - **`Launch`** fits the box to the mesh's local bounds, centres it, and
    offsets the actor (`TeleportPhysics`) so the gun doesn't jump. **The
    bounds are the mesh asset's own `GetImportedBounds()`** (2026-10-27),
    not the component's `CalcBounds`, which can come from the physics asset:
    the Mossberg's and the 1911's auto-generated capsule bodies made the box
    far bigger than the gun, which then hung above the floor when the box
    landed on certain faces (user: "they both end up like this sometimes").
    Their own bounds are tight (Mossberg 4.6 × 112 × 19.6 cm, 1911
    3.5 × 25 × 15.8; no bounds extensions). **Tested (user, 2026-10-27):
    "all fine".** Drops and pickups show the gun's mesh only, so a 1911
    drop has no fitted magazine; offered, not wanted;
  - **settles** once its speed stays < `SettleSpeed` 20 for `SettleTime` 0.25 s
    in a row (after `MinFlightTime` 0.3 s), or at `MaxFlightTime` 3 s;
  - **ignores `ECC_PhysicsBody`**, so it never comes to rest on a ragdoll;
  - then **`BecomePickup`**: snaps to the floor, then
    `SpawnActorDeferred<AWeaponPickup>` at the mesh's transform, then
    `SetWeaponClass`, then `FinishSpawning` (so `OnConstruction` sees the
    class), then destroys itself.
    - The floor snap is a `LineTraceSingleByObjectType` (WorldStatic +
      WorldDynamic) down `FloorSnapDistance` 150 from the bounds centre. It
      lowers the pickup by `Hit.Z − Bounds.Min.Z`.
  - **Floating-pickup bug (fixed):** a single-frame speed check caught guns at
    the top of a bounce, and drops landed on corpses that later moved or were
    cleaned up. Pickups don't simulate, so either left them hanging.
- **Why a separate class:** physics needs the moving body as the actor's root.
  Re-rooting `AWeaponPickup` would move every placed pickup to the origin. The
  drop flies and hands over to an untouched pickup.
- **Rounds** follow the pickup's `AmmoMode` (BP default: random, 1 to 1.5
  magazines since 2026-11-06). Duals drop as one pickup showing a single pistol mesh.
- **`DropAsClass` (2026-10-14):** what a weapon turns into when an enemy drops
  it (`Weapon|Drop`; empty = itself), read through
  `AWeaponBase::GetDropClass()` by `DropWeapon`. For enemy-only variants:
  `BP_Pistol_EnemyOnly` (the user's copy, differing only in `AnimType`) drops
  as `BP_Pistol`.
- **Per-enemy weapons:** `UWeaponHolderComponent::StartingWeaponClass` is now
  **`EditAnywhere`**. Select a placed enemy → WeaponHolder → Starting Weapon
  Class. The BP value is the default.
- The gun leaves the hand at the moment of death; the death animation plays
  empty-handed (the Max Payne convention).

### Focus refill on kills — step 4c, part 3 (2026-10-10)

- **`AEnemyBase::Die`:** if `Killer->GetPawn()` is an `AProjectBopisCharacter`,
  `GetFocus()->AddMeter(KillRefill)` (20, set on `BP_PlayerCharacter` → Focus).
  - The killer arrives through the damage chain: the holder sets the weapon's
    instigator, and hitscan and projectiles pass `GetInstigatorController()` to
    `ApplyPointDamage`.
  - Kills by other enemies won't refill anything once enemies shoot.
- **`bPassiveRegen` is now off** on `BP_PlayerCharacter` (bridge). Focus is
  earned by kills.
- `bInfinite` was **on** for the player (the user's testing setting). It must
  be off to see the refill.

**Step 4 is complete.** Player death followed on 2026-10-13 (see *Player
death* below).

### Enemy shooting — step 5 (2026-10-13, user-confirmed in PIE)

> ⚠ **The accuracy model below was replaced the same day by the hit-chance
> model** (*Enemy shooting v2*, after *Player death*).
> - **Replaced:** per-enemy accuracy build-up, growth scales, the
>   close-range floor, the dive cap and post-dive reset, and the miss disc.
> - **Still current from this section:** sight, the trigger (and suppressive
>   fire), the no-x-ray aim, leading, bursts, ammo, and the gotchas.

**Design (user's spec, "start with this"; amendments per player action to come):**
- Each enemy has an **accuracy**, 0..1:
  - it starts low;
  - with the player in sight, it grows the longer they stay visible;
  - out of sight ("breaking cover"), it drains gradually.
- **A moving player** slows the growth. It started as a lower cap plus slower
  growth. **Since 2026-10-13 there's no cap:** "the enemy can always get full
  100% accuracy, movement will just slow the accuracy increase (… 33%
  initially)."
- **Misses** are real bullets. "Variablize as much as possible."
- **The user later added:**
  - Misses are limited **vertically**, so the enemy doesn't shoot the ground
    in front of itself.
  - **The penalty for movement must be the same at any distance.** "The aim
    is to force the player either to find cover or be in constant motion."
  - **Running straight at or away from the enemy** makes you easier to hit
    than strafing.
  - **Close range is risky:** moving up close still gets you killed.
    "Shootdodging and rolling (later on) is the way to fight up close."
  - **The dive gets its own cap,** now 25%, for the flight only. "Lying
    prone for long periods will kill you, its the vulnerability window."
  - **Enemies lead their shots,** after "even at 100% I can still dodge
    bullets".
  - **Landing resets the enemy's accuracy to 25%:** "after the shootdodge,
    reset the accuracy to 25%".

**Code (`AEnemyBase::UpdateShooting`, each tick, alive and not staggered):**
- **Aim point:** the player's `GetMesh()` `spine_03`, or the actor location
  if the skeleton has no such bone.
- **Sight (`CanSeePlayer`):** a Visibility trace from the enemy's `head` to
  that point, ignoring itself and its weapon. It counts as seen if it reaches
  the player or hits nothing. **A dead player counts as unseen**, so enemies
  stop firing at the body.
- **Accuracy:**
  - **Effective speed** = sideways speed + `RadialSpeedWeight 0.3` ×
    straight-line speed. It uses the player's horizontal velocity relative to
    the enemy, split along the line between them, and has no distance term.
    The debug readout's cm/s is this number.
  - `GrowthScale = lerp(1, MovingGrowthScale 0.33,
    clamp(effectiveSpeed / MovingSpeedForFullPenalty 500))`;
  - **Seen:** `Accuracy = min(MaxAccuracy 1.0, Accuracy +
    AccuracyGrowthPerSecond 0.05 × GrowthScale × dt)`. There's no movement
    cap: moving only slows the build-up. Full speed takes about 55 s from 10%
    to 100%; standing still takes 18 s.
  - **Down after a dive** (the landing, prone and get-up phases:
    `IsBodyDown() && !IsAirborne()`, or `IsGettingUp()`): `GrowthScale =
    MovingGrowthScale`, even when the body is still. The user asked for it on
    2026-10-13: a low, small target is harder to settle on. The wind-up
    builds at the normal rate.
  - **Unseen:** − `AccuracyLossPerSecond 0.1`, down to `InitialAccuracy 0.1`.
    Accuracy is set to `InitialAccuracy` in `BeginPlay`.
  - **Not alerted:** it counts as unseen, so nothing builds (see *Gunman
    behaviour v1*).
  - **Landing from a dive:** when `IsEvading()` goes from true to false (the
    flight ended), `Accuracy = min(Accuracy, AccuracyAfterShootdodge 0.25)`.
    Every enemy ticking `UpdateShooting` does this, seen or not; a staggered
    one misses the frame. It's tracked with `bPlayerWasDodging`.
- **Shot accuracy** is worked out per tick from the stored accuracy. Neither
  rule below changes the build-up:
  - **Evading** (`AProjectBopisCharacter::IsEvading()`, currently
    `Shootdodge->IsAirborne()`, which means the Start/Loop flight):
    `min(Accuracy, ShootdodgeMaxAccuracy 0.25)`.
    - Wind-up, landing, prone and get-up are not evading: they're the
      vulnerability window.
    - Rolls go into `IsEvading()` when they exist.
  - **Otherwise:** `max(Accuracy, CloseRangeFloor)`. The floor is
    `CloseRangeAccuracy 0.85 × closeness`, where closeness is 1 within
    `CloseRange` (500 cm) and fades linearly to 0 at `CloseRangeFadeEnd`
    (1200 cm). The distance is measured from the enemy's actor to the aim
    point. All three values are per enemy, so a shotgunner can be short and
    brutal and a rifleman long and gentle.
  - The readout adds `CLOSE xx%` or `DIVE xx%` while either applies.
- **Trigger:** only with `bShootAtPlayer`, the enemy alerted, the player seen
  **or being suppressed**, the gun raised, and not equipping or reloading.
  (`bAimAtPlayer` was replaced by awareness on 2026-10-13.)
- **Suppressive fire** (user, 2026-10-13):
  - For `SuppressFireDuration 2` s after losing sight (`TimeSinceSeenPlayer`),
    it keeps firing bursts at `LastKnownPlayerLocation + 40` (chest height).
  - These shots use the stored, draining accuracy, with no lead and no
    close-range floor.
  - **0 turns it off:** "trained" enemies will hold fire instead.
  - Alerted by gunfire without seeing the player (`Alert` seeds the last
    known spot and the timer), it suppresses toward the noise for the same
    window.
  - The readout says `SUPPRESS`.
- **Aim (`UpdateAim`), no x-ray** (user, 2026-10-13: "aiming at me through
  the wall"):
  - `SetFocus(Player)` only while `TimeSinceSeenPlayer ≤
    TrackThroughCoverTime 0.3`.
  - After that, `SetFocalPoint(last known + 40)`, so it covers the corner
    where the player vanished.
  - Within 2 m of that spot (searching), the focus clears and it faces its
    travel, gun still up.
- **Hearing after the alert** (user-confirmed 2026-10-13; "you can shoot
  behind a wall and hes not gonna know that you are there"):
  - `ABopisAIController::OnTargetPerceived` calls
    `AEnemyBase::HearPlayer(Stimulus.StimulusLocation)` when the heard noise's
    actor is the player. Allies' gunfire only alerts the unaware.
  - `HearPlayer` (alerted, alive) sets `LastKnownPlayerLocation` to the
    sound. The aim then covers it, and searches go there.
  - **No return fire at a sound:** the user removed that ("remove the
    suppress bit, just search the area"). Suppression is after losing sight
    only.
  - **Gunman Move [Last Known Position]** with `bFollowNewInfo` (default on):
    - it stores its `Destination` and re-issues the move whenever the last
      known spot moves more than 2 m;
    - it **never finishes**: it stays on the spot listening, so `ST_Gunman`'s
      `Wait` state is no longer reached (harmless);
    - finding the player ends the search through the tree's transition.
- **Allies and the line of fire** (user-confirmed 2026-10-13; "they still
  end up killing each other"):
  - **Hold fire:** in `FireAt`, before every shot, `SweepMultiByObjectType`
    runs a **Pawn-object** sphere tube (`LineOfFireRadius 20` cm) from the
    **muzzle to the shot's target point**: the chosen bone, the chest, or the
    suppression spot, led as usual. It deliberately ignores the round's own
    near-miss offset.
    - Any live `AEnemyBase` in the tube means the shot is held (`FireAt`
      returns false). Hits and near misses alike, the burst isn't spent, and
      it retries next tick.
    - **Misses check their own path too (2026-10-24; user: "they shoot each
      other again" after the CC switch).** A near miss leaves the tube
      (`NearMissMin`–`Max` 60–150 cm beside the player) and carries on, so an
      ally beside or behind the player could take it — friendly fire is on
      in `BP_EnemyBase`. The tube sweep is now the helper
      `IsAllyAlong(From, To)`; a miss also sweeps its own direction out to
      `MissCarryDistance` (1500 cm) past the player. An ally on it mirrors the
      miss to the player's other side; both sides blocked holds the shot
      like the tube does. Collision was checked live and hadn't changed with
      CC: capsule Pawn 34 × 96 (ignores Visibility), body `CCMH_Body_Male`
      Pawn query-only (the only part bullets hit), head/hair/clothes
      (`CC_SkelMesh_C`) no collision, grooms PhysicsActor.
      *(Tested by the user 2026-10-24: "misses work".)*
  - **Reposition when blocked:** held time accumulates in
    `LineOfFireBlockedTime`; a fired shot or a new move
    (`ClearLineOfFireBlocked`) resets it.
    - Gunman Check **`LineOfFireBlocked`** is true at
      `RepositionWhenBlockedAfter 1` s.
    - `ST_Gunman`'s **Hold** has *On Tick → Reposition if Line Of Fire
      Blocked* (added by the user, checked via the bridge).
  - **Allies don't block sight:** `HasClearShot` ignores every enemy and
    their equipped weapons.
    - Without this, a buddy in between broke sight, the enemy dropped into
      suppression, and it fired at the last known spot through him.
    - Walls and cover still block sight.
  - **Friendly fire:** `bFriendlyFire`, per enemy; C++ default off, and the
    user turned it **on** in `BP_EnemyBase`.
    - Off: `AWeaponBase::GetFriendlyActors` lists every enemy, so hitscan
      ignores them and projectiles `AddIgnoredActor` them. Rounds pass
      through.
    - On: crossfire, rounds in flight and stray pellets can still hit
      allies, and hold-fire only stops deliberate shots through one.
  - **What was tried and dropped:**
    - a line trace, then a single sphere sweep on Visibility: the first hit
      was often the ally's *gun*, which isn't an `AEnemyBase`;
    - a tube along the round's own path to 1 m past the target: near misses
      offset past a friend still fired.
  - **A wrong lead, recorded so it isn't repeated:** the `.uasset` contains a
    `CharacterMesh` string, but the bridge read showed `BP_EnemyBase`,
    `BP_Enemy_Test` and `BP_PlayerCharacter` meshes are all **Custom** with
    Visibility and Projectile at Block. A name-table string is not an applied
    preset.
- **TEMP debug removed (2026-10-14):** `bDebugShooting` (the readout and
  shot lines) and the player's `bShowHitsTaken` are gone. If hit chances need
  showing again while tuning, put them behind a CVar.
- **Leading:** for projectile weapons
  (`AWeaponBase::GetProjectileSpeed()`, read from the projectile class's
  `InitialSpeed`; 0 for hitscan), the aim point moves ahead by `player
  velocity × flight time × LeadSkill 1.0 × ShotAccuracy`.
  - The flight time is a single estimate: muzzle-to-chest distance ÷ speed.
  - So a fresh enemy barely leads, a fully tracked one leads almost
    perfectly, and a mid-dive shot leads only 25%.
  - Without this, enemy rounds (30 m/s) landed behind a strafing player even
    at 100%.
  - **Bursts:** `BurstShotsMin/Max` 3–5, at the weapon's own `CanFire` rate,
    then a `BurstPauseMin/Max` 0.5–1.5 s pause.
  - **Empty magazine:** `ReloadEquippedWeapon` + its animation, or, with no
    reserve, `SetAmmoInMagazine(full)`. Enemies never run dry.
- **Shot (`FireAt`):** `Weapon->Fire(muzzle, dir)` + `PlayFireAnimation`.
  - `dir` aims at a point on a **flattened disc around the chest, sized in cm
    at the player**:
    - the radius is `lerp(MaxMissRadius 200, MinMissRadius 5, ShotAccuracy)` side
      to side, × `VerticalSpreadScale 0.3` up and down;
    - the point is sampled uniformly on the squashed disc.
  - The spread is `radius ÷ distance`, as a tangent, so accuracy alone sets
    the hit chance at any range.
  - It's limited to `MaxSpreadAngle 30°` from the barrel. That only matters
    within about 3.5 m at low accuracy, where point blank gets slightly easier.
  - The weapon's own bloom adds a little on top.
- **Getter:** `GetAccuracy()`.

**What was tried and dropped (2026-10-13):**
- **An angular cone** (`MaxSpreadAngle 12°`/`MinSpreadAngle 0.5°`): a fixed
  angle covers less ground up close, so walking up to an enemy made you
  easy to hit.
- **A penalty from the sweep across the enemy's view** (sideways speed ÷
  distance): fixed close range, but the penalty barely applied far away, or
  when running straight in, or when the enemy strafed alongside.
- **A soft cap** (draining at `AccuracyLossPerSecond` down to the cap): with
  the cap moving every frame, accuracy sat well above it.
- **Speed alone, with no direction:** running straight at an enemy protected
  you as much as strafing.
- **A distance-independent miss disc on its own:** you could dodge everything
  at point blank. That's why the close-range floor was added.
- **The dive cap as the build-up's cap, for the whole dive (wind-up to
  get-up):** it clamped the stored accuracy, so every dive reset the enemy,
  and lying prone stayed safe. It now applies to shots only, during the
  flight. The user later asked for a reset on **landing** instead, which is
  `AccuracyAfterShootdodge`.
- **A movement cap on accuracy**, hard or soft: replaced by growth-only
  slowing, at the user's request.

**Player (2026-10-13):**
- **The player never staggers:** `StaggerDuration = 0` in
  `AProjectBopisCharacter`'s constructor. Being rooted would also cut a dive
  short. The light flinch stays, for now.
- `UHealthComponent::bUnkillable` (health floors at 1) is still there for
  testing. **The user unticked it** on `BP_PlayerCharacter` once player death
  worked.
- **TEMP debug, to remove once tuned:**
  - `AProjectBopisCharacter::TakeDamage` prints `HIT -dmg (bone) health x/y`
    (`bShowHitsTaken`);
  - the enemy's `bDebugShooting` draws "unaware/SEES/lost acc% (growth ×n)
    speed cm/s [CLOSE/DIVE xx%]" above the head, plus a line per shot, red if it reaches the player and
    yellow if it misses, for 1 s.

**Gotchas found:**
- **`BP_PlayerCharacter`'s mesh was `NoCollision`** (a template leftover
  overriding the C++ responses), so no bullet or trace could hit the player.
  It's now set to the enemy's mesh collision (query-only Pawn: blocks
  Visibility and Projectile, ignores Pawn/Vehicle/Camera).
- **`BP_Kamz` is a child of `BP_PlayerCharacter`.** Values it overrides stay
  its own (the mesh collision had to be set on both). Values it doesn't
  override come from the parent: it inherited `bUnkillable`, which made
  "the player isn't dying".
- Tune the AnimBP's settings on **Class Defaults**; Preview-window edits
  aren't saved.

**Next (user, as development goes):** accuracy amendments per player action
(Focus, crouch, firing…), judged in real shootouts (*Gunman behaviour v1*).

### Player death — Phase 5 (2026-10-13, user-confirmed in PIE)

The user's choices:
- reload the level;
- the camera follows the body;
- dying mid-dive goes straight to ragdoll.

**Code:**
- **`AProjectBopisCharacter::Die`** (overrides the base's):
  - It reads `bDiedMidDive = Shootdodge->IsBodyDown()` (flying, landing or
    prone), then `DiveDeathVelocity` (the velocity at death).
  - It calls `UShootdodgeComponent::CancelForDeath()`. That stops the
    wind-up/get-up montages (restoring the root-motion mode), ends the dive's
    slow motion, clears the queued reload, sets the phase to `None`, and
    stops the component ticking. Nothing else is restored, because the
    ragdoll takes over.
  - It stops Focus, then starts **death slow motion**: `BeginFreeFocus()` (the
    Focus look and pitch) with the global dilation overridden to
    `DeathTimeDilation 0.2`.
  - It sets `bIsAiming = false`, then calls `Super::Die`.
  - Then it sets `bUseControllerRotationYaw = false` and
    `ClearActionEventBindings()`, and rebinds only Look/MouseLook. Look orbits
    the camera; nothing else responds.
- **No death animation mid-dive:**
  - `PlayDeathAnimation` is now `virtual` on `ABopisCharacterBase`. The
    player's override returns false when `bDiedMidDive`, so the base
    `TakeDamage` ragdolls at once.
  - The player's `TakeDamage` then adds `DiveDeathVelocity` to every body
    (`SetAllPhysicsLinearVelocity(..., true)`), so the dive's momentum
    carries into the ragdoll.
  - The player Blueprints have no `DeathAnimations` set, so every player death
    is a ragdoll for now.
- **`Tick` while dead** skips crouch, stances and camera framing:
  - `FollowBodyWithCamera` eases the boom's world location to the `pelvis` at
    `DeathCameraFollowSpeed 8`. The capsule stays where the player died.
  - `TimeSinceDeath` counts **real seconds** (`FApp::GetDeltaTime()`, from
    before any dilation). At `DeathSlowMoDuration 2` it calls
    `EndFreeFocus()`, and at `DeathRestartDelay 3` it calls `RestartLevel()`
    (`OpenLevel` with the current level's name).
  - A game-time `FTimerHandle` was used first and dropped: slow motion
    stretched it.

### Enemy shooting v2 — the hit-chance model (2026-10-13, user-confirmed in PIE)

**Why it was replaced:** the user said "It seems the mooks cant hit me up
close unless the accuracy thing goes up." What they want: "emphasis on
movement and using your 'dodges' and accuracy to survive gunfights, it should
be freeflowing… aiming and shooting is a valid strategy but we dont want them
camping out with it."
- The old accuracy number only sized a miss disc. 85% still missed about
  half the time, and every tweak was a patch on top.
- The new design is Claude's proposal, accepted: the cinematic-shooter
  approach (Max Payne 3 / Uncharted).
- The user caps fights at **about 6 mooks**.

**Each shot rolls to hit** (`AEnemyBase::UpdateShooting` / `FireAt`):
- `HitChance = Lerp(Normal, max(Normal, CampedHitChance), heat) × StateFactor`,
  where `Normal = min(MaxHitChance, BaseHitChance × DistanceFactor)`
  *(2026-10-16; before: `min(MaxHitChance, Base × Distance × State ×
  (1 + CampingHitBonus × heat))`)*. **Values (2026-10-15):** `BaseHitChance`
  **0.12**, `MaxHitChance` **0.5** — C++ defaults and both `BP_EnemyBase` and
  `BP_Enemy_Test` (the user had 0.12 / 0.75; the cap came down when the
  tokens went). Originally 0.3 / 0.9.
- **Distance:** ×`CloseHitMultiplier 2.3` within `CloseHitRange 300`, ×1 at
  `MidHitRange 1000`, ×`FarHitMultiplier 0.4` from `FarHitRange 2500`;
  linear in between (`GetMappedRangeValueClamped`).
- **State:**
  - mid-evasion (`IsEvading()`, the dive's flight): ×`EvadingHitMultiplier
    0.1`;
  - down after a dive (landing, prone, get-up): ×`DownHitMultiplier 1.0`;
  - otherwise speed: ×1 standing → ×`MovingHitMultiplier 0.6` at
    `MovingSpeedForFullPenalty 500` cm/s.
- **Camping** *(2026-10-16)*: the chance climbs in a straight line with the
  player's camping heat from `Normal` to **`CampedHitChance` 1.0** — a target
  that stays put is hit for certain at full heat (1.5 s grace + 4 s, so
  5.5 s), at any distance. The user: "the mooks seems so stupid right now that
  they cant hit a non moving target". The state factor comes last, so moving
  or diving out of the heat still counts; heat drains at 0.5/s after moving.
  `CampingHitBonus` was removed (its `BP_EnemyBase` value dropped). The cap
  now only limits the un-camped chance.
- **Point blank** *(2026-11-13)*: the user said "The player is not getting punished for letting the
  enemy charge at him". The spec they gave: "whatever the change to hit of the enemy gets an
  instant 50% hit chance … if he leaves the threshold, then instantle remove the 50%. Exceptions
  are dodge and shootdive … if the enemy just gained sight of you, it takes him x amount of
  seconds for the 50% to apply."
  - Within `PointBlankRange` **300** cm of the chest, `HitChance = min(1, HitChance +
    PointBlankHitBonus 0.5)`. This is added last, flat, and may go over `MaxHitChance`. It's
    checked per shot, so it comes and goes the moment the player crosses the line.
  - The enemy needs `TimeInSight` ≥ `PointBlankSightDelay` **0.5** s. `TimeInSight` counts up
    while it sees the player and resets to 0 on any break in sight.
  - There's no bonus against an evading player: the ×0.1 stays. Lying down after a dive gets the
    bonus ("lying down tracks, if you dive into someone, you better kill him").
  - The exemption uses `IsEvading()`, so the 2 s `EvadeLingerTime` after a landed dive or a
    roll protects too. The user chose this ("have linger protect the player") over a proposed
    `IsEvadingNow()` swap. The linger runs from the landing (`LastEvadingTime` stops being
    stamped when the flight ends). Still prone after it, the player takes ×`DownHitMultiplier`
    1.0 plus the bonus.
  - Example: 3 m, standing still, fresh heat: 28% → 78%.
- **A hit also needs:**
  - the enemy can see the player;
  - it isn't in a **warning burst**;
  - the player isn't in **hit grace**.
- **Typical chances** at 0.12 / 0.5, standing still: fresh 3 m 28%, 5 m 23%,
  10 m 12%, 20 m 7%; at 5 m after 3 s 52%, 4.5 s 81%, 5.5 s+ 100% (every
  distance reaches 100% at full heat). Running ×0.6, evading ×0.1.
  *(At the original 0.3 / 0.9, fresh heat, standing / running / mid-dive:
  3 m 69/41/7%, 10 m 30/18/3%, 20 m 16/10/2%.)*

**Enemy aim at the shot point — tried and reverted (2026-10-16).** Planned
shots (decide each shot ahead: hit + bone or miss + side, odds reconciled at
the trigger), first aiming the gun at the planned point, then a steady chest
aim that flicked to each round's point for 0.15 s; plus an
`ABopisAIController::UpdateControlRotation` override, because the engine
zeroes the aim's pitch whenever the AI focuses a point instead of a pawn. The
user reverted all of it; enemies aim and place shots as below.

**Placement (`FireAt(Target, bHit)`):**
- **Hits** aim at a bone drawn from `HitBoneWeights`:
  - torso 60% (`spine_03` 25, `spine_05` 20, `pelvis` 15);
  - arms 15% (upper arms 4 each, lower arms 3.5 each);
  - legs 20% (thighs 6 each, calves 4 each);
  - head 5%.
  - Bones the player's mesh lacks are skipped. Scatter is `HitScatter 5` cm.
- **Near misses** pass 60–150 cm (`NearMissMin/Max`) to a random side, at
  −0.25..1 × `NearMissHeight 60` cm, so past the ear or over the shoulder,
  never into the floor.
- **Suppression** shots are near misses around the last known spot.
- **Leading:** both hits and misses are led by `velocity × flight time ×
  LeadSkill 1.0` for projectile weapons.
- **No spread:** `AWeaponBase::Fire(…, bExact = true)` skips the weapon's
  spread (bloom, before 2026-10-15), so a placed shot stays placed. Pellets
  still fan out; the player's own guns are unchanged.
- **Timing (2026-10-15):** bursts and pauses come from the weapon's
  `AIFiring`, scaled by the enemy's `BurstShotsMultiplier` /
  `BurstPauseMultiplier`. See *Combat → Enemy firing pattern*.
- **Player headshots do normal damage:** the player's constructor removes
  the `head` ×4 from `BoneDamageMultipliers`. Enemies keep ×4.

**Camping heat** (`AProjectBopisCharacter::UpdateCampingHeat`, on the
player, shared by all enemies):
- **Anchor:** staying within `CampRadius 250` cm of the anchor accumulates
  time there. Leaving re-anchors at the current spot and resets the time.
- **Heat:** the target is `clamp((time − CampGraceTime 1.5) /
  CampTimeToFullHeat 4)`. Heat rises to the target at once, and falls toward
  it at `CampHeatDrainPerSecond 0.5`.
- **Consequences:**
  - strafing inside the circle still counts as camping;
  - heat runs on game time, so it builds slower in slow motion;
  - it's read through `GetCampingHeat()`.

**Attack tokens — removed 2026-10-15.** The user: "I dont like the token idea
anymore, Id rather have them able to do damage to you at all times but reduce
the base and max accuracy." Every enemy in sight now rolls to hit; the cap
came down to 0.5 to compensate. What they were: `AProjectBopisGameMode`
handed out `MaxAttackTokens 2` (3 s holds, 1.5 s cooldown); only holders
could hit, the rest fired near misses. Earlier the same day they were limited
to enemies able to use them, nearer-first (`AttackTokenRange`,
`AttackTokenStealMargin`) — but a lone shotgunner point-blank still whiffed
through his hold cooldown, which is what ended them.

**Fairness:**
- **Warning burst:**
  - With `bWarningBurst` on, the first burst at a *seen* player after
    alerting, or after `WarningBurstResetTime 4` s unseen, is all misses.
  - A burst fired while suppressing doesn't use it up.
- **Hit grace:**
  - `AProjectBopisCharacter::IsInHitGrace()` holds for `HitGraceTime 0.5` s
    after damage was taken (stamped in `TakeDamage`).
  - It gates the roll, not damage, so rounds already in flight still land.

**Debug readout (TEMP):** `SEES hit xx% (dist ×, state ×, camp ×) cm/s` plus
the `PUSH` / `TOKEN` / `WARN` tags.

### Gunman behaviour v1 — work order (2026-10-13, done 2026-10-14)

**Why:** the user wants real shootouts, not test setups, to judge feel and
difficulty.

**The user's choices (2026-10-13):**
- **Aggressive mooks** (John Woo): alert, then keep shooting while
  repositioning near the player at a preferred range, sometimes pushing in.
  No cover system yet.
- **Awareness by sight + gunfire:** unaware until they see you or hear
  shots. An alerted enemy alerts others near it, so the player can start a
  fight on their own terms.
- **The user blocks out the test space.** Claude handles the enemy
  settings, navmesh notes and spawn logic.

**Architecture:**
- **`ABopisAIController`** (new) owns an `UAIPerceptionComponent` with sight
  and hearing.
- **The behaviour** is a per-archetype StateTree (`ST_Gunman`), run by the
  controller's StateTree AI component. The tasks are C++; the tree is
  assembled in the editor.
- **The enemy keeps the primitives** the tree drives: aim/focus, raise,
  move, and permission to fire. Accuracy and bursts stay in
  `UpdateShooting`.
- **Gunfire is a hearing noise** reported by `AWeaponBase::Fire`
  (`UAISense_Hearing::ReportNoiseEvent`), with a per-weapon range, so
  suppressed weapons later just get a shorter one.

**Order (one item at a time):**
1. **Awareness:**
   - the controller + perception;
   - an unaware → alerted state on the enemy (`Alert(Target)`): alerted by
     sight, by gunfire heard, or by being hit;
   - spreading the alert to allies within a radius, after a short delay;
   - player gunfire as noise.
   - Until the StateTree exists, an alerted enemy uses the old
     `bAimAtPlayer` behaviour as its engage. *(Done.)*
2. **StateTree scaffolding:**
   - C++ tasks: pick an engage spot (reachable, at the preferred range, with
     line of sight), move there while aiming and firing, hold and shoot for
     a while, then go again; go to the last known position when the player
     is lost.
   - `ST_Gunman` assembled in the editor.
   - It replaces the test patrol/aim (the patrol stays as the unaware
     state).
3. **Pushing in**, and tuning the preferred range.
4. **Encounters:** placing/spawning groups for the user's blockout (waves or
   triggers, as the space needs).

**Step 1, built (user-confirmed 2026-10-13):**
- **`ABopisAIController`** (`Enemies/BopisAIController.h/.cpp`) is the
  enemy's `AIControllerClass`.
  - **Sight:** 3000 cm, lost at 3500, 70° each side.
  - **Hearing:** range 10000 cm; the weapon's `NoiseRange` decides.
  - **Detection:** both senses detect every affiliation, since nothing has a
    team.
  - **`OnTargetPerceived`** (bound in `BeginPlay`) calls `Alert(player)` on
    sight of the player, or on any gunfire heard.
- **`AEnemyBase`:**
  - **Alerting:** `Alert(Target)` sets `bAlerted`, the alert target and the
    last known location, then spreads to every live enemy within
    `AlertAlliesRadius 1500` after `AlertAlliesDelay 0.5`. Each newly alerted
    enemy passes it on, so it ripples.
  - **Being hit** alerts it too (`TakeDamage` override → instigator's pawn).
  - **`bStartAlerted`** (default off) replaces the old `bAimAtPlayer` test
    flag.
  - **Unaware** means gun down, no shooting, no build-up, test patrol only.
- **Gunfire noise:** `AWeaponBase::Fire` calls
  `UAISense_Hearing::ReportNoiseEvent(muzzle, 1, owner, NoiseRange 3000)` on
  each shot; 0 makes the weapon silent.

**Step 2, built (user-confirmed 2026-10-13; `ST_Gunman` built by the user,
checked via the bridge). Follow-ups: no x-ray aim and suppressive fire (see
*Enemy shooting*).**
- **The controller runs the tree:**
  - It owns a `UStateTreeAIComponent` (`BrainComponent`) with
    start-automatically off.
  - `StartBehaviour()` (from `BeginPlay` if already possessed, or
    `OnPossess` mid-game) calls `SetStateTree(Enemy->GetBehaviour())` +
    `StartLogic()`.
  - The controller is destroyed with the body on death, so the tree goes
    with it.
- **`AEnemyBase`:**
  - **`Behaviour`:** the StateTree asset slot. `BP_EnemyBase` →
    `/Game/ThirdPerson/AI/ST_Gunman`.
  - **`FindSpot(range, around, radius)`** (it was `FindEngageSpot` until step
    3): `EngageSpotSamples 12` random reachable nav points within the radius
    of the sample centre, scored against the **last known** player spot:
    - −1 per cm outside the range band;
    - +1000 for a clear shot from eye height to the chest;
    - −500 per live ally within `AllySpacing 300`.
  - **`ChooseNextSpot`** (used by Gunman Move; step 3 below) either:
    - pushes in, or
    - looks for a normal engage spot in `PreferredRangeMin/Max 600–1500`
      within `RepositionRadius 800` of itself.
  - **Memory:** `LastKnownPlayerLocation` and `TimeSinceSeenPlayer` are
    updated in `UpdateShooting` and seeded by `Alert`.
  - **`HasClearShot`** is shared with `CanSeePlayer`.
  - **The test patrol** only runs while unaware.
  - The module gained the `NavigationSystem` dependency.

**Step 3, pushing in (user-confirmed 2026-10-13).** The user chose
**random**: "We don't want the enemy to be too smart. After all the idea is
to get as much stylish kills as possible."
- **Each Gunman Move [Engage Spot]** rolls `PushChance 0.2`.
- **On a hit:** `FindSpot(PushRangeMin/Max 200–450, around the last known
  player spot, radius PushRangeMax)`, and `bPushingIn` is set.
  - While it's set, `UpdateMovementMode` uses `PushSpeed 450` (normally
    `RaisedSpeed 250`). It keeps firing on the way.
  - The task's `ExitState` calls `EndPush()`, so after arriving it holds, and
    the next move rolls again.
  - The readout shows `PUSH`.
- **No coordination:** several enemies can push at once. A one-pusher-at-a-
  time cap would be pacing, not smarts, and can be added if it's too much.
- **A push lands it inside the close-range floor zone (<5 m):** dangerous for
  the player, and a mook in the open to dive at.
- **Preferred range:** the 600–1500 defaults are kept. It's per enemy, to be
  tuned in play.
- **Nodes** (`Enemies/GunmanStateTreeNodes.h/.cpp`; instance data with a
  `Context` AI controller, plus `Parameter`s):
  - **`FGunmanMoveTask` "Gunman Move":** goal is `EngageSpot` or
    `LastKnownPosition`; `MoveToLocation` with strafing (keeps the focus) and
    projection. Succeeds on arrival (move status idle), fails with no
    spot/path, and stops movement on early exit.
  - **`FGunmanCondition` "Gunman Check":** `IsAlerted` or `HasLostPlayer`
    (alerted and unseen for `LostForSeconds`), with `bInvert`.
- **`ST_Gunman`** (`StateTree AI Component` schema; the schema classes are
  left at AIController/Pawn, which works because the nodes cast for
  themselves):

```
Root
├─ Unaware        Delay (forever)           On Tick → Engage   if Is Alerted
├─ Engage                                   On Tick → Search   if Has Lost Player 3 s
│   ├─ Reposition Gunman Move [Engage Spot] On Completed → Hold
│   └─ Hold       Delay 2 ± 1               On Completed → Reposition
└─ Search                                   On Tick → Engage   if NOT Has Lost Player 3 s
    ├─ Go Look    Gunman Move [Last Known]  On Completed → Wait
    └─ Wait       Delay (forever)
```

- **The bridge can't author StateTrees:** there's no create-asset tool and no
  StateTree toolset. It **can read** them:
  - the editor data is `ST_X.ST_X:StateTreeEditorData_0`;
  - the states hang off its `subTrees`/`children`, each with `tasks`,
    `transitions` (`trigger`, `state.iD`, `conditions`) and
    `enterConditions`;
  - each node's `node`/`instance` `_structType` names the type.
  - Note the gotcha found while checking: a Delay's **Random Deviation**
    larger than its Duration can roll ≤ 0 and end at once.

**Step 4, encounters: the wave spawner (user-confirmed 2026-10-14).** The
user's call: "lets do waves… constantly spawn enemies so that there are always
6 at the same time, when we spawn we randomly assign a weapon to them." The
test map is a square arena.
- **`AEncounterDirector`** (`Gameplay/EncounterDirector.h/.cpp`) is placed
  one per arena.
  - **Settings:** `EnemyClass` (`BP_Enemy_Test`), `SpawnPoints` (Target
    Points, per instance), `WeaponPool`, `MaxAlive 6`, `RespawnDelayMin/Max
    1–3` s, `TotalEnemies` (0 = endless), `MinSpawnDistance 1200`,
    `bPreferOutOfView`, `bSpawnAlerted`.
  - **`BeginPlay`** fills to `MaxAlive`.
  - **`Tick`** (0.2 s) prunes the dead or destroyed from its weak `Alive`
    list. When short, it schedules a replacement after the random delay and
    keeps retrying while no point is free.
  - **`PickSpawnPoint`** skips points within `MinSpawnDistance` of the player
    or within 1.5 m of a live spawned enemy. It prefers points outside about
    60° either side of the player's view direction, falling back to any
    usable point.
  - **`TrySpawnOne`:**
    - `SpawnActorDeferred` at the point, lifted by the class CDO's capsule
      half-height, with `AdjustIfPossibleButDontSpawnIfColliding`;
    - `UWeaponHolderComponent::SetStartingWeaponClass` from the pool, which
      must happen **before** `FinishSpawning`, because the holder equips in
      `BeginPlay`;
    - `FinishSpawning`, then `Alert(player)` if `bSpawnAlerted`.
- **Patrol points** are the old test patrol for *unaware* placed enemies;
  every placed enemy shared one list. Spawned enemies start alerted and never
  use them.

**Roaming (user-confirmed 2026-10-14):** "roam when alerted but no vision and
does not have a last known position anymore… random spot on the map OR… the
target point (the furthest one)".
- **The lead goes cold:** `bLeadGone` is set once the enemy has stood within
  2.5 m of `LastKnownPlayerLocation` for `LeadGoneAfter 3` s while alerted
  and not seeing the player. Sight and `HearPlayer` reset it.
- **`ChooseRoamSpot`:** with `RoamToPointChance 0.5`, the **furthest
  `ATargetPoint`** in the level, which includes the spawn points; otherwise
  a random reachable nav point within `RoamRadius 3000`.
- **Aim while roaming:** with the lead gone, `UpdateAim` clears the focus, so
  the enemy looks where it's going, gun up.
- **Nodes:** Gunman Move goal **`Roam`** (finishes on arrival); Gunman Check
  **`LeadGone`**.
- **`ST_Gunman`** (edited by the user): Search gains *Go Look → Roam if Lead
  Gone*, plus a new state **Roam**: Gunman Move [Roam], *On Completed →
  Roam*, and *On Tick → Go Look if NOT Lead Gone*.
  - **Not what the asset has (read 2026-11-04 from a T3D export).** Search's
    children are Go Look, Wait, Roam, with no enter conditions. Go Look has
    only *On Completed → Wait*; Wait has no transitions; Roam has only *On Tick
    → Go Look if NOT Lead Gone*. **No transition targets Roam, so Roam never
    runs.** Go Look never completes unless its move fails, and then Wait holds
    the enemy until it sees the player.

**Arena sweep (2026-11-03, applied by Claude on "apply and run"; built clean,
not yet PIE-tested).** User: "aggressive sweep to point… go from one spawn
point to the other picked randomly". Once alerted, an arena enemy never goes
back to a calm patrol.
- **Who:** only enemies an `AEncounterDirector` brings in. `TrySpawnOne`
  calls `SetSweepPoints(SpawnPoints)` for woken reserves and fresh builds
  alike. Trigger and placed enemies have none, so they roam as above.
- **The order is unchanged up to the roam:**
  1. Engage.
  2. *Has Lost Player 3 s*.
  3. Go Look at the last known spot.
  4. Wait `LeadGoneAfter`.
  5. Roam, which for a sweeper is the sweep.
- **`ChooseRoamSpot`:** with `SweepPoints`, it picks a random point more than
  5 m away (2D), so not the one it's on. If none qualifies, it falls back to
  the roam rules above.
- **Gun up throughout:** `UpdateAim` skips `LowerGunAfter` for sweepers, so
  there's no lowered stance and no re-raise reaction beat.
  - The lead-gone branch clears the Gameplay focus. Path following's Move
    focus (the next path point) then drives the control rotation, so the
    raised stance turns the body along its path.
- **Speed:** `UpdateMovementMode` uses **`SweepSpeed 450`** (`Enemy|
  Movement`) while `bLeadGone` and sweeping. Pushes still win, and sight
  resets `bLeadGone`, so a re-engage drops back to `RaisedSpeed`.
- **Hearing:** `HearPlayer` resets the lead, so a sweeper goes to the sound,
  waits there the same way, then sweeps on.
- **Connected 2026-11-04 (user: "go apply"). Code built clean and the tree
  compiled (read back: 10 compiled transitions, including both below). Not yet
  tested in PIE.**
  `ST_Gunman` lacked any transition into Roam (see *Roaming* above). Added:
  - Go Look: *On Tick → Roam if Lead Gone*.
  - Roam: *On State Completed → Roam*.
- **Stopped short of the spot:** `FGunmanMoveTask` now runs the wait itself when
  a search is idle 2.5 m or more from the last known spot (`WaitShortOfLastKnown`:
  a partial path, or none). With no path at all, a search stays Running rather
  than failing into Wait, which has no way out.
- **Sweep barks (2026-11-04, user: "bark the Lost Sight bark here and there"):**
  `UpdateSweepBark` tries `EBarkType::LostSight` every `SweepBarkIntervalMin`–`Max`
  (8–15 s, `Enemy|Barks`), first try one interval in. The bark's Chance (0.7),
  level-wide Cooldown (6 s) and 30 m earshot still apply. No bark while the player
  is dead. The user runs the Tagalog set, which has 5 Lost Sight clips. Built clean;
  not yet heard in PIE.
- **Reaches every non-holder:** these are tree changes, so non-arena enemies that
  aren't holders start roaming as designed on 2026-10-14.
- **The bridge can write StateTree transitions** (corrects *the bridge can't
  author StateTrees* above): `ObjectTools.set_properties` on the state's
  `Transitions`, same JSON as `get_properties`. It can't compile them. Use the
  `StateTreeCompileAll` commandlet with the editor closed, or the tree editor's
  Compile.
- **Not swept:** `Lvl_BackAlleys_Arena`'s `Wander_R1–3`, which aren't spawn points.

**Gunman behaviour v1 is complete.**

### Room encounters — holding enemies (2026-10-16)

**The user:** "The standard gameplay will be linear and not arena… 3 or 4
enemies waiting in the room, you jump in and do your moves to kill them all."
Choices: hold a small area; set off by sight/hearing, a trigger volume, and a
short reaction beat; out of sight, stay and cover the room.

1. **Holding (`bHoldsPosition`, `Enemy|Behaviour|Hold Position`):**
   `HomeLocation` is recorded in `BeginPlay`. `ChooseNextSpot` samples
   within `HoldRadius` 400 cm of home (the usual range/clear-shot/spacing
   score), never a push. The *Has Lost Player* check is always false for a
   holder, so `ST_Gunman` never sends it to Search/Roam: it stays in Engage,
   aims at the last known spot (`UpdateAim`), suppresses briefly, then holds.
   No StateTree change. Arena gunmen (off) are unchanged.
2. **Reaction beat (`ReactionTimeMin/Max` 0.3–0.8 s, `Enemy|Awareness`):**
   `Alert` rolls `ReactionTimeLeft`; `UpdateShooting` returns before the
   trigger check until it runs out — it still turns, tracks and moves. First
   alert only (Alert is a no-op once alerted). Applies to every enemy;
   0–0 fires at once.
3. **`AEncounterTrigger`** (`Gameplay/EncounterTrigger.h/.cpp`): a
   `UBoxComponent` (`Trigger` profile, orange, 4 × 4 × 2 m default); the
   player's begin-overlap calls `Alert(player)` on every enemy in its
   instance-set `Enemies` list, once (`bTriggerOnce`).
4. **Crouched holding (`bCrouchWhileHolding`, 2026-10-16):** a holder that
   crouches whenever its AI isn't moving (`GetMoveStatus() != Moving`) —
   waiting and fighting crouched — and stands to move between spots
   (`UpdateCrouch`, after `UpdateMovementMode`). Enemies now have
   `bCanCrouch`. Sight is from the head, so behind waist-high cover a crouched
   holder can't see (or shoot) the player. **No cover behaviour (user,
   2026-10-16):** "I dont want the enemy to explicitly take cover, I dont want
   whack a mole" — no pop-up shooting, no cover-seeking.
- **Setting up a room:** place `BP_Enemy_Test`s with `bHoldsPosition` on and
  `bStartAlerted` off; place an `EncounterTrigger` at the door and add them
  to its `Enemies`. Sight/hearing still alert them earlier, and
  `AlertAllies` spreads it.

### Searching with the gun down (2026-10-17)

The user: "when they are in a lowered stance and moving to look for me,
have their head look at the last known position within reasonable bounds…
It makes it more plausible."
- **Lowering:** after `LowerGunAfter` 4 s out of sight (not for holders,
  which keep covering the room), `UpdateAim` drops the aim and clears the
  focus. The lowered stance then turns the body to its travel direction at
  `LoweredSpeed` with the jog poses.
- **Raising:** seeing the player again raises the gun and rolls a fresh
  reaction beat (`ReactionTimeMin/Max`) before it can fire (`bGunLowered`).
- **Head look:**
  - `AEnemyBase::GetHeadLookTarget` returns the last known spot at head height
    while it's alerted, lowered and still has a lead, and is further than
    `HeadLookMinDistance` 3 m from that spot. It's a virtual on
    `ABopisCharacterBase`; the player returns false.
  - `UProjectBopisAnimInstance::UpdateHeadLook` turns the head toward it within
    `HeadLookMaxYaw` 70° and `HeadLookMaxPitch` 30°. A target past
    `HeadLookGiveUpAngle` 130° isn't looked at. The turn eases at
    `HeadLookSpeed` 5.
  - The result goes out as `HeadLookRotation`: half each on `neck_01` and
    `head`, via two Transform (Modify) Bone nodes (add to existing, component
    space) at the end of `ABP_Player`'s AnimGraph, after the DeathSlot.
- **Not yet:** hearing gunfire while lowered moves the search target but
  doesn't raise the gun.

### Three families

> ⚠ **Superseded 2026-10-09:** the Aswang are dropped (lore doc PART 1 — user:
> "Aswang is not a thing anymore"). Kept as history; the enemies built since are
> human (`BP_Enemy_CC` Thug/Goon).

| Family | Share | Behaviour | Build cost |
|---|---|---|---|
| **Mature Aswang** | The overwhelming majority | Gun users. Composed, clothed, armed. Always already in monstrous form when combat is possible. | The main enemy. Full ranged AI. |
| **Ferals** (newly turned) | Deliberately rare — ~3 encounters in the campaign | Mindless melee chargers. No firearms. | **Cheaper than a gun user**, not harder. |
| **Humans** | Kept rare and deliberate | Ordinary ranged enemies. | Reuses the Aswang rig. |

**Humans stay rare on purpose.** If almost nothing the player kills is human,
the few humans who are killed carry weight. This is a design rule, not a
content shortfall.

**Ferals are the cheap one.** A mindless charger needs no cover reasoning, no
line-of-sight firing logic, no aim, no engagement-range decisions — navigate
to player, attack in range. That is a markedly simpler StateTree than the
ranged Aswang. The cost sits in model and animation, which scripting the
encounters would not have avoided, so **build it properly rather than
scripting three one-offs**.

### What the design buys us

> ⚠ **Superseded 2026-10-09:** the Aswang are dropped (lore doc PART 1 — user:
> "Aswang is not a thing anymore"). Kept as history; the enemies built since are
> human (`BP_Enemy_CC` Thug/Goon).

- **No mid-combat transformation.** Aswang aware of a threat are already in
  monstrous form. The model/skeleton swap — previously the most expensive
  unknown here — is off the table.
- **Aswang and humans share a skeleton, rig and animation set.** They wear
  ordinary clothes and keep human proportions; the difference is head mesh,
  hands and materials. This makes the one-base-actor approach *more* valuable,
  not less.
- **No companion AI.** The protagonist has no human allies. The femme fatale
  is a scripted set-piece at most, never a general system. Companion AI is one
  of the most expensive things in a shooter and it is simply not needed.

### Two-layer health — required, not cosmetic

> ⚠ **Superseded 2026-10-09:** the Aswang are dropped (lore doc PART 1 — user:
> "Aswang is not a thing anymore"). Kept as history; the enemies built since are
> human (`BP_Enemy_CC` Thug/Goon).

Aswang are tanky and do not die to a single headshot. Implemented naïvely as a
larger `Health` number this **breaks the bloom skill test**: when everything
takes a magazine, shot placement stops mattering and the correct play becomes
holding the trigger, which is the opposite of what the accuracy model rewards.

Model it as Halo's shields instead — two distinct pools:

1. **Supernatural resilience** — the outer pool. Soaks punishment. Depleting
   it fires a **break event**.
2. **Mortal health** — underneath. Small, and precision matters again.

The break event is the point. A single sliding health value gives nothing to
react to; two pools produce a discrete transition that can be announced,
which is what tells the player *precision pays now*. Tankiness, preserved
trigger discipline, and a dramatic beat all fall out of one decision.

**Headshots:** no precision-damage system exists yet — deferred out of Phase 3.
"Doesn't die to one headshot" need not mean "headshots aren't special": a
heavy multiplier that isn't an instant kill still rewards placement.
`HitResult.BoneName` already comes back from the existing trace.

**Knock-on:** ammo values (pistol 12/60/120, close rifle 30/60/120, battle
12/60/120) were tuned against enemies that don't exist. Expect a retune once
something can actually die.

### Vocalization system

> ⚠ **Superseded 2026-10-09:** the Aswang are dropped (lore doc PART 1 — user:
> "Aswang is not a thing anymore"). Kept as history; the enemies built since are
> human (`BP_Enemy_CC` Thug/Goon).

Aswang must not read as reskinned human shooter enemies. Growls, screams and
animalistic gestures are **state telemetry**, not flavour — the Halo
precedent, where an Elite's shield breaking is announced audibly because the
player can't see a health bar across a firefight.

Triggers worth announcing:

| Trigger | Purpose |
|---|---|
| `Alert` | Spotted the player. |
| `ResilienceBroken` | The most important one — the only mid-fight state change the player must be told about. |
| `Enrage` | Only if behaviour *actually* changes. Announcing a state that plays identically trains players to ignore the audio. |
| `Pain` / `Death` | Cheap, high value. |
| `AmbientIdle` | The horror one. Fires **outside** combat, from somewhere unseen. |

Shape it like the systems already built: an enum plus
`TMap<EAswangVocalization, FAswangVocalization>` on the enemy, where the
struct pairs a sound with an optional montage so audio and body language fire
together. One `PlayVocalization(ETrigger)` entry point, called from the
StateTree and the damage handling. Same pattern as `FireMontages` /
`ReloadMontages` on the character.

Three things that bite if left late:
- **Throttling** — a pain grunt on every hit becomes comedy. Per-category
  cooldown plus priority (death > enrage > pain).
- **Concurrency** — eight Aswang roaring at once is mud. `USoundConcurrency`
  handles this as configuration, not code.
- **Attenuation** — for `AmbientIdle`, direction and distance *are* the
  mechanic.

**Design the base enemy with state-change broadcasts from day one.**
Retrofitting announcements onto a finished state machine is how transitions
end up silently doing nothing.

### Readability layers by distance

> ⚠ **Superseded 2026-10-09:** the Aswang are dropped (lore doc PART 1 — user:
> "Aswang is not a thing anymore"). Kept as history; the enemies built since are
> human (`BP_Enemy_CC` Thug/Goon).

The old tension (horror wants unreadable enemies, design wants legible ones)
is **resolved**: no mid-combat transformation means enemies in combat are
always revealed, and the "ordinary people may not be human" dread lives
outside combat. Full readability applies again.

One catch remains. Ordinary clothes and human proportions mean **silhouette
alone will not separate an Aswang from a human at range** — which is normally
where readability comes from. So it layers:

- **Close** — face, eyes, mouth, coloration, fingernails.
- **At range** — **motion**. Posture, gait, how they close and take cover.
  This makes animalistic locomotion a readability mechanism and it should be
  specced that way, not treated as set dressing.
- **Unseen** — vocalization as positional information.

---

## Animation architecture (AnimBP) — 2026-10-04, logic moved to C++ 2026-10-05

`ABP_Player` (named `ABP_FirstPersonArms` until 2026-10-05) drives the third-person body. **Lyra is the animation
source** for all weapons (Shotgun Locomotion Pack rejected on quality; only its
lowered shotgun idle is used). The AnimGraph was built mostly through the editor
bridge — see the ProjectPlan Gotchas for what the bridge can and can't do in
AnimBPs.

### Logic — `UProjectBopisAnimInstance` (C++, 2026-10-05)
The AnimBP's parent class. `NativeUpdateAnimation` computes every value the
AnimGraph reads; **the AnimBP's Event Graph is empty** and it has no variables of
its own. Previously ~140 Blueprint nodes, unreadable and undiffable; moved so
logic changes are code edits instead of bridge wiring.

Source: `Source/ProjectBopis/ProjectBopisAnimInstance.h/.cpp`. Steps per frame:
`UpdateLocomotion` → weapon state → `UpdateUpperBody` → `UpdateLeftHandGrip` →
`UpdateArmAlphas` → `UpdateRecoil` → `UpdateTurnInPlace`. With no pawn (AnimBP
preview) everything stays at defaults. The character calls the public
`AddRecoil(bool bOffhand)` on every shot that fires.

| Property (AnimGraph reads) | Value |
|---|---|
| `Speed` | velocity length |
| `Direction` | travel yaw relative to actor yaw, −180..180 |
| `CardinalDirection` | nearest of 0/−90/90/180; only switches when `Direction` is >55° from the current one (10° dead zone past each 45° boundary) |
| `WarpAngle` | `NormalizeAxis(Direction − CardinalDirection)` |
| `AimPitch` | normalized control pitch |
| `bIsCrouched` | character `bIsCrouched` |
| `bIsWeaponRaised` | character `IsWeaponRaised()` |
| `CurrentAnimType` | equipped weapon `AnimType` |
| `UpperBodyAlpha` | target = 1 if raised OR `IsSlotActive("DefaultSlot")` (fire/reload), else 0. Eases up (`UpperBodyInterpSpeed` 12). **Snaps down only with a shared grip (not dual, not `PistolOneHanded`) AND standing upright AND `Speed < StationarySpeed` (10) AND not latched** — every other drop eases |
| `bIsPistolHold` | `IsPistolAnimType(CurrentAnimType)` — Pistol or PistolOneHanded. Every pistol-vs-long-gun switch in the graph (aim offsets, hip-fire idle, crouch idle) reads this, not `== Pistol` (2026-10-07) |
| `bIsDualWield` | the weapon's `IsDualWield()` (exposed 2026-10-07; was private) |
| `bDualSpread` | `bIsDualWield AND NOT bIsAiming` — picks the spread dual idle (see *Dual spread*) |
| `FreeArmAlpha` | `PistolOneHanded` only: `UpperBodyAlpha × FreeArmReloadBlend` — the free-arm layer's weight. `FreeArmReloadBlend` eases 1 → 0 while reload-animating and back after (speed 12), so the two-handed reload blends in instead of snapping |
| `SpineRecoilAlpha` | `max(MainRecoil, OffhandRecoil)` — see *Procedural recoil* |
| `ArmRecoilAlpha` | `MainRecoil` on pistol holds, else 0 (two-handed guns kick through the torso so the grip doesn't split) |
| `OffhandArmRecoilAlpha` | `OffhandRecoil` on duals, else 0 |
| `FreeArmRecoilAlpha` | `PistolOneHanded` only: `MainRecoil × FreeArmAlpha` |
| `FreeArmSwingRotation` | procedural free-arm swing from the feet — see *One-handed pistol* |
| `DualLoweredPlayRate` | `LocomotionPlayRate × DualLoweredRateScale` — despite the name, **every lowered walk/jog** since 2026-10-23: the dual layer plus the Move state's six lowered players (`BS_MM_Unarmed_Jog_Walk` ×3, `BS_Rifle_Lowered_Jog_Walk` ×3; wired by the user — the bridge can't add nodes inside states). The dual's own Move player had been unwired at 1.0, so a dual reload (which drops the dual layer) sped the legs up. Raised strafes and idles stay on `LocomotionPlayRate` |
| `LeftArmAlpha` | duals only: `UpperBodyAlpha` (2026-10-06: crouched duals no longer force the arm up — lowered and crouched, the left hand comes from the crouch clip) |
| `DualLoweredAlpha` | duals only: `(1 − UpperBodyAlpha) × (1 − DualCrouchBlend)` |
| `LeftHandIKAlpha` | target = 1 **only while aiming (ADS) a long gun** (not Pistol, not dual) and not reload-animating, else 0; eases up (10), snaps down. Every other pose — lowered, hip-fire raised, moving, pistols — keeps the clip's hand-authored left hand (2026-10-06) |
| `LeftHandGripLocation`, `LeftHandGripAlpha` | the weapon's `LeftHandGrip` socket position relative to `hand_r` (from world transforms); alpha 1 if the weapon has the socket, else 0 (falls back to the clip's `ik_hand_l`) |
| `RootYawOffset` | turn-in-place — see below |

Private state (no `UPROPERTY`): `bEaseLowering` (latch: `IsSlotActive(DefaultSlot)
OR (latch AND lowering)` — the drop after a montage ends eases), `bIsDualWield`,
`DualCrouchBlend` (eased `bIsCrouched` — fades the standing lowered-dual layer
out while crouched, since it would stand the character back up; easing it
means standing up blends it back in), and the turn-in-place bookkeeping.

Tuning on the AnimBP class defaults: `UpperBodyInterpSpeed`,
`LeftHandIKInterpSpeed`, `RootYawRecoverySpeed`, `StationarySpeed`,
`TurnThreshold`, `MaxRootYawOffset`, `TurnLeftMontage`, `TurnRightMontage`,
**`LocomotionPlayRate`** (C++ default 0.8, **0.75 on `ABP_Player`**; clamp
0.5–1), **`DualLoweredRateScale`** (0.7 default, **0.8** set),
**`FreeArmSwingFull`** (roll 25 default, **10** set), **`FreeArmMinStride`** (8), **`RecoilImpulse`** (15), **`RecoilStiffness`** (150),
**`RecoilDamping`** (0.7).

**AnimGraph-facing reals are `double`.** Blueprint "Float" is double in UE5, and
on reparenting a Blueprint variable only merges into a same-named native
property of exactly the same type. Declared as `float`, the editor renamed the
Blueprint copies (`Speed_0`…) and the getters kept reading them.

**Why the snap, and why so narrow:** easing the raised layer out on a two-handed
grip moved the left arm through the torso. A snap hides that, but read as a pop
everywhere except standing still upright — so moving, crouched, duals, the
one-handed pistol (no shared grip, 2026-10-07) and post-montage drops all ease. `IsSlotActive("DefaultSlot")` (not
`IsAnyMontagePlaying`) so turn montages don't count as a fire/reload.

### AnimGraph (top level, in evaluation order)
1. **Locomotion state machine** (Idle/Move). Move: per-weapon Blend Poses →
   `BS_Rifle_Strafe` (rifle, shotgun) / `BS_Pistol_Strafe` (pistol), both
   Direction (X ← `CardinalDirection`) × Speed (Y). 4-way Lyra walk (250) / jog
   (500) / idle (0). Idle: per-weapon clips; shotgun lowered idle from the pack.
   **Crouch branch** (2026-10-05, top level — the bridge can't add nodes inside
   states): Blend by bool `bIsCrouched` (0.25 s; True ← crouch, False ← state
   machine) where crouch = Blend by bool `Speed > 10` (0.2 s) between crouch idle
   (long guns: **`anim_shotgun_crouch_idle`** from the Shotgun Locomotion Pack —
   a kneeling crouch with the gun at neutral, swapped in by the user 2026-10-06;
   Lyra's own crouch is weapon-up and sitting. Pistols: `MM_Pistol_Crouch_Idle`)
   and crouch walk (`BS_MM_Rifle_Crouch_Walk` /
   `BS_MM_Pistol_Crouch_Walk`, 1D, X ← `CardinalDirection`), each picked by
   `bIsPistolHold`. Since crouch is stationary-only, the walk is a
   fallback for a ceiling blocking the uncrouch. Each Blend Poses by Enum has
   `PumpShotgun` and `PistolOneHanded` pins (user-added). **Every clip player**
   — 20 inside the Idle/Move states, 12 at the top level — has its Play Rate
   pin wired to **`LocomotionPlayRate`** (2026-10-07, see *Gait*).
2. **Orientation + stride warping:** Local→Component → `OrientationWarping`
   (Manual, angle ← `WarpAngle`, spine_01–05 distribute 0.5, IK foot root/feet)
   → **`StrideWarping`** → **`LegIK`** → Component→Local → **`TurnSlot`**
   (turn-in-place montages) → **Save Cached Pose `Loco`**. Orientation warping
   plays the cardinal clip and rotates the legs by the remainder — fixes the
   forward-left/back-right scissoring that Lyra's side clips produce when
   blended (each side clip only matches one diagonal pair). Stride warping and
   Leg IK: see *Gait*.
3. **Upper-body layer** (`spine_01`, mesh-space rotation): Base ← Use `Loco`;
   Blend ← **`DefaultSlot`** whose source is the hip-fire idle — Blend by bool
   `bDualSpread` (0.2 s): True ← `MM_Pistol_Idle_Hipfire_Dual` (spread), False ←
   (bool: pistol ? `MM_Pistol_Idle_Hipfire` : `MM_Rifle_Idle_Hipfire`); weight
   `UpperBodyAlpha`.
   (`DefaultSlot` → dual-reload spine hold `LayeredBoneBlend_14` → cached
   pose; see *Dual reload*.)
   Montages are therefore upper-body only (legs keep stride), and the raised
   pose holds between shots.
4. **Aim offsets, chained** (2026-10-05): `AO_MM_Rifle_Idle_Hipfire` →
   `AO_MM_Pistol_Idle_ADS`. Both X (yaw) ← −`RootYawOffset`, Y ← `AimPitch`.
   Alphas are exclusive: rifle = `UpperBodyAlpha` unless `bIsPistolHold`,
   pistol = `UpperBodyAlpha` only for pistol holds. Chaining two players
   avoids needing a second Use Cached Pose. The rifle AO on pistol poses
   twisted the wrists.
5. **Recoil + left-hand IK**: Local→Component → **three recoil Transform
   (Modify) Bones** (`spine_05` / `lowerarm_r` / `lowerarm_l`, see *Procedural
   recoil*) → CopyBone `hand_r` → `ik_hand_gun` →
   **Transform (Modify) Bone `ik_hand_l`** (translation Replace, Parent Bone
   Space — the parent is `ik_hand_gun`, i.e. the hand; ← `LeftHandGripLocation`,
   alpha ← `LeftHandGripAlpha`; rotation Ignore) → TwoBoneIK `hand_l` → effector
   `ik_hand_l` (bone space, take rotation), joint target `lowerarm_l`, alpha
   `LeftHandIKAlpha` → **Modify Bone `ik_hand_l`** (rotation Replace, Parent
   Bone Space ← `LeftHandGripRotation`, alpha `LeftHandGripAlpha`) → **Copy
   Bone `ik_hand_l` → `hand_l`** (rotation only, component space, alpha
   `LeftHandGripRotationAlpha`; both 2026-10-26, see *Per-gun hand angle*) →
   Component→Local. The Modify Bone replaces the clip's
   `ik_hand_l` (which assumes Lyra's rifle) with the weapon's `LeftHandGrip`
   socket, so the hand lands on *our* foregrip/pump. Sockets on
   `Assault_Rifle_A`, `Shotgun_A`, `Pistols_A` skeletons; none yet on
   `Sniper_Rifle_A`. See *Left-hand IK history* below. Because the recoil nodes
   run before the CopyBone, the IK target follows the kicked hand.
6. **One-handed free arm** (2026-10-07): layered blend from **`clavicle_l`,
   local-space rotation**; Blend ← `MM_Pistol_Idle_OneHanded` (the user's copy
   of the hip-fire idle with the left arm at the side); weight `FreeArmAlpha`.
   → Local→Component → **Modify Bone `upperarm_l`** (procedural swing; additive,
   component space, rotation ← `FreeArmSwingRotation`, alpha `FreeArmAlpha`) →
   Transform (Modify) Bone `lowerarm_l` (yaw +15°, additive, bone space; alpha
   `FreeArmRecoilAlpha`) → Component→Local. The one-handed **Idle-state**
   players are mirrored (right foot forward). See *One-handed pistol*.
7. **Dual left-arm layer** (`clavicle_l`): Blend ← Blend by bool `bDualSpread`
   (0.2 s; True ← `MM_Pistol_Idle_Hipfire_Dual`, False ← `MM_Pistol_Idle_Hipfire`)
   → **`OffhandSlot`** → off-hand shoulder hold (`LayeredBoneBlend_15`, see
   *Dual reload*)
   → `AO_MM_Pistol_Idle_ADS` (X ← **+**`RootYawOffset`, the mirror flips it) →
   Mirror (`MDT_Mannequin`); weight `LeftArmAlpha`.
8. **Dual lowered layer** (`pelvis` — whole body): Blend ← unarmed walk/jog
   blend space (play rate **`DualLoweredPlayRate`** = `LocomotionPlayRate` ×
   `DualLoweredRateScale` — C++ default 0.7, **0.8 on `ABP_Player`** (matched to
   the one-handed jog by eye, 2026-10-08) — since its stride is quicker than the
   pistol jog's;
   restored 2026-10-08 after the gait wiring had replaced the old fixed 0.7 with
   the global rate) / `MM_Unarmed_Idle_Ready` (bool Speed > 10)
   → finger layers (thumb + metacarpals: `_r` from pistol idle, `_l` from
   mirrored pistol idle — closed grips); weight `DualLoweredAlpha`.
9. **Rotate Root Bone** (Yaw ← `RootYawOffset`; a local-space node) →
   **Inertialization** (2026-10-06; idle unless something requests a blend —
   kept for future use) → Output.

### Left-hand IK history (2026-10-06)
The clip-driven IK misaligned on our guns in every pose. What was tried:
1. Socket position, IK in **every** pose → hand on the grip, but wrist wrong at
   idle and slight drift moving/aiming.
2. + socket **rotation** and an **attachment-chain** offset (to remove the
   one-frame world-transform lag) → "all messed up"; rolled back.
3. Socket position, IK raised only → issues on the aim offset; the
   attachment-chain offset alone, retried → "bunch of issues"; rolled back.
4. **Final:** socket position (world-transform offset), IK **only while aiming a
   long gun**. Lowered/hip-fire hands are left to the animation (user edits the
   FK). The shotgun's pump went out of arm reach when the torso twisted left →
   **`TurnThreshold` 90 → 45** so the twist never gets that far.
5. **2026-10-19 → 2026-10-26:** widened to whenever the gun is up (aimed or
   raised), then to long guns lowered too — the user edited the lowered
   idle/jog clips' left hand near the grip, and the IK closes the gap.
6. **2026-10-26:** per-gun hand angle from the socket's rotation, opt-in
   (below) — the clips' wrists gave a different angle on the gun in each pose.
Open: the rotation route needs socket orientation tuned against `hand_l` axes;
the attachment-chain offset is mathematically sound but misbehaved here — the
cause wasn't isolated.

**Hand rotation lock — tried and reverted (2026-10-26).** The left-hand Two
Bone IK (`TwoBoneIK_0`, effector `ik_hand_l`, bone space) has **Take Rotation
From Effector Space off** and **Maintain Effector Rel Rot on**, so the hand
keeps its twist from the arm animation. Flipping both (the hand takes
`ik_hand_l`'s rotation, fixed to the gun) was tried for the Mossberg's
rotating hand (user: "The left hand keeps rotating when looking around"): it
twisted enemies' hands and didn't fix the Mossberg (user: "enemies hands
twist ... Your current fix did not work"), so it's back to off / on. The
M4's steady hand comes from a comfortable reach, not the node; the Mossberg's
problem is its `LeftHandGrip` reach (see *Mossberg 500*). (The AnimGraph
steps above say "take rotation"; the node is deliberately off.)

**Per-gun hand angle (2026-10-26).** The IK places only the wrist; with
Maintain Effector Rel Rot the hand keeps its angle to the *forearm*, so each
clip's elbow and wrist gave it a different angle on the gun (user, M4 jog:
"its just the hand is the wrong angle and position. If i adjust the HandGrip
for the jog, it becomes busted for the idle"). Now a weapon can lock the angle
to itself: **`AWeaponBase::bLockLeftHandRotation`** (default off) makes the
hand take the **`LeftHandGrip` socket's rotation**. `UpdateLeftHandGrip`
stores the socket's rotation relative to `hand_r` (`LeftHandGripRotation`,
from the same relative transform as the location);
`LeftHandGripRotationAlpha` = `LeftHandIKAlpha × LeftHandGripAlpha` for
locking weapons, else 0. AnimGraph, after `TwoBoneIK_0` (whose flags are
unchanged): Modify Bone `ik_hand_l` (`ModifyBone_39`) turns the effector to
that rotation in `ik_hand_gun`'s space (lag-free, like the location), then
Copy Bone (`CopyBone_5`) copies its component-space rotation onto `hand_l`.
Nothing downstream reads `ik_hand_l`/`hand_l` (checked). Clips now decide only
the elbow. **Calibration:** `Bopis.LeftHandGripCalibrate 1` (cheat CVar) shows
on screen the socket rotation (relative to the socket's bone, as X/Y/Z =
roll/pitch/yaw) that reproduces the player's current hand — read it with the
lock off where the hand looks right, type it into the socket, then tick the
lock. Unlike the reverted lock, the angle comes from our socket, not from
Lyra's `ik_hand_l` keys. Limit: only the hand turns, not the forearm twist, so
a clip whose forearm points far off can over-bend the wrist (fix the elbow).
**State (user, 2026-10-26):** locked on `BP_PumpShotgun` and
`BP_CloseRangeRifle` (sockets calibrated); "lowered idle and jog is fine
now. Mossberg hold is ok". Not locked: `BP_Shotgun`, `BP_BattleRifle`,
`BP_GrenadeLauncher` (silver placeholders — lock their replacements).
**Open:** lying **backwards** after a shootdodge (prone on the back), the
left hand can't reach `LeftHandGrip` — deferred by the user.

**Forearm Twist (2026-11-10).** The limit above showed once the shoulder swap
put the left wrist in view (user: "the left wrist does a overtwist of some
sort, I never noticed until the switched angle"; "this only happens when
aiming with 2 hand weapons"). The locked angle was calibrated on the lowered
idle/jog, whose forearms sit near that roll; the aiming pose (and its aim
offset) holds the forearm at another roll while the hand keeps the gun's angle,
and the body's `lowerarm_twist_01_l` / `_02_l` keep the clip's roll, so the
whole difference pinched at the wrist. A support hand's grip doesn't change
between lowered and aimed; the forearm turns. So the fix spreads the roll
along the forearm rather than giving aiming its own angle.
- **`FAnimNode_ForearmTwist`** (`Source/ProjectBopis/AnimNode_ForearmTwist.h/.cpp`,
  a `FAnimNode_SkeletalControlBase`): `LowerArm`, `Hand`, `TwistBones`. The
  axis is the hand's reference offset from the forearm; the roll is the hand's
  twist about it against its rest rotation (`GetTwistAngle`); each twist bone
  (a child of `LowerArm`; skipped if a LOD drops it) gets its reference rotation
  turned by roll × its share, the share being how far along the forearm its
  reference position sits. Needs `AnimGraphRuntime`.
- **`UAnimGraphNode_ForearmTwist`** (`Source/ProjectBopisEditor/`, "Forearm
  Twist" in the AnimGraph menu). The editor module now needs `AnimGraph`,
  `AnimGraphRuntime`, `BlueprintGraph`.
- **In `ABP_Player`** (bridge, on the user's ask, 2026-11-10 22:41: the top-level
  AnimGraph takes new nodes; only state graphs don't): `AnimGraphNode_ForearmTwist_0`
  after the Copy Bone `ik_hand_l` → `hand_l` (`CopyBone_5`), before
  `ComponentToLocalSpace_1`; Alpha ← `K2Node_VariableGet_97` (`LeftHandIKAlpha`).
  Compiled (the tool reports no errors, but anim compile messages only show in the
  editor's Compiler Results), saved; backup of the asset before the change in the
  session scratchpad. Lower Arm `lowerarm_l`, Hand `hand_l`, Twist Bones
  `lowerarm_twist_01_l`, `lowerarm_twist_02_l`; Alpha ← `LeftHandIKAlpha`
  (every hold where the IK sets the hand; in the lowered stances the mismatch
  is small).
- Compiled clean 2026-11-10 22:33. Tested (user, 2026-11-10): "looks good".

**Upper Arm Twist, and the right arm (2026-11-11, user, with a one-handed pistol aimed high: "the right hand
twists the higher you point, also, the twist messes up the shoulder here").** Measured in the pistol aim-offset
poses (roll about each bone's X, local): the upper arm rolls −19° (aim down) / 39° (straight) / **92°** (up)
against the clavicle while `upperarm_twist_01/02_r` stay at 0 (turning fully with it, so the shoulder skin
tears), and the hand rolls 132° / 134° / **115°** against the forearm while `lowerarm_twist_*_r` stay at −1.3
(a pinch at the wrist). The mannequin's own fix is its post-process rig (`CR_Mannequin_Procedural`, a Control
Rig, in `Characters/Mannequins/Rigs/`); not used, for its per-character game-thread cost.
- **`FAnimNode_UpperArmTwist`** (`Source/ProjectBopis/AnimNode_UpperArmTwist.h/.cpp`; editor node
  `UAnimGraphNode_UpperArmTwist`, "Upper Arm Twist"): `UpperArm`, `LowerArm` (gives the axis: its reference
  offset), `TwistBones`. The roll is the upper arm's twist about its axis since rest, in its own frame
  (`RefRot⁻¹ × (ParentCS⁻¹ × UpperArmCS)`); each twist bone (a child of `UpperArm`) gets its reference rotation
  turned by −roll × (1 − how far along the upper arm it sits): all of it at the shoulder, none at the elbow.
- **In `ABP_Player`** (bridge, compiled, saved 2026-11-11): after the head look (`ModifyBone_27`), before
  `ComponentToLocalSpace_4` (→ `SaveCachedPose` 'PreAdditive'): `UpperArmTwist_0` (left), `UpperArmTwist_1`
  (right), `ForearmTwist_1` (right: `lowerarm_r`, `hand_r`, `lowerarm_twist_01/02_r`), all alpha 1 (every
  pose). The left forearm's node stays where it was, on `LeftHandIKAlpha`.
- Compiled clean 13:45. Not seen in Play. It fixes the skin, not the gun's angle: the aim-up pose itself rolls
  the hand ~19°, so the pistol still cants a little; a "keep the gun upright" correction would be separate.

**Gun Upright (2026-11-11, user, after the twist nodes: "still an issue").** Measured headless in the pistol aim
poses (the gun's sideways axis through the `HandGrip_R` socket, barrel along gun Y): the gun rolls −1.9° aimed
straight (CC), **+14.6°** up (CU), −11.5° down (CD), +10° / +11° up-left / up-right. The aim poses themselves cant
it; the skin nodes can't fix that.
- **`FAnimNode_GunUpright`** (`Source/ProjectBopis/AnimNode_GunUpright.h/.cpp`; editor node
  `UAnimGraphNode_GunUpright`, "Gun Upright"): `Hand`, `BarrelAxis` (−1, 0, 0), `SideAxis` (0, 1, 0), both in the
  hand bone's space (the `HandGrip_R` socket's yaw 90). It rolls the hand about the barrel until the sideways
  axis has no Z, at any pitch (straight up and down too). Of the two level answers it takes the smaller turn
  (`Atan2(−Side.Z · sign(Top.Z), |Top.Z|)`, Top = Barrel × Side, which points out of the gun's bottom), so it
  never turns more than 90° and never flips the gun. The first build used `Atan2(−Side.Z, Top.Z)`, which picks
  the half-turn for an upright gun; fixed before any test (rebuilt 15:13).
- **`GunUprightAlpha`** (`UProjectBopisAnimInstance`): eases to 1 while aiming or raised, and to 0 while
  shootdodging, reloading, equipping or throwing a grenade (`UpperBodyInterpSpeed`).
- **In `ABP_Player`** (bridge, compiled, saved 2026-11-11; backup `ABP_Player_2026-11-11_before_GunUpright` in
  the session scratchpad): `GunUpright_0` (Hand `hand_r`, Alpha ← `GunUprightAlpha`) after the recoil
  (`ModifyBone_2`), before `CopyBone_0` (`hand_r` → `ik_hand_gun`), so the left hand, fitted to the gun later,
  follows it. Only the right hand: the duals' left gun isn't covered.
- Tested (user, 2026-11-11, M4 firing): "looks good".

**Right-hand grip style (2026-10-26).** Every clip's right-hand fingers are
posed for a pistol grip; on the Mossberg's straight stock the thumb went
through the wood (user: "the normal right hand gun grip does not fit ... the
thumb penetrates through the model becuase of the Straight Stock"). Per the
architecture rule (weapon = identity, holder = skeleton data):
`EWeaponGripStyle` { `PistolGrip`, `StraightStock` } and
`AWeaponBase::GripStyle` (default `PistolGrip`); the anim instance owns
`RightHandGripPoses` (`TMap<EWeaponGripStyle, UAnimSequenceBase>`, set in
`ABP_Player`'s Class Defaults — one-frame finger poses on `SK_Mannequin`).
`UpdateRightHandGrip` sets `RightHandGripPose` (kept while easing out, so the
fingers never pass through the bind pose) and `RightHandGripPoseAlpha`
(eases in when the grip has a pose; out while drawing or tossing a grenade;
`UpperBodyInterpSpeed`). AnimGraph: `LayeredBoneBlend_16` between
`ComponentToLocalSpace_1` and `LayeredBoneBlend_5` — Base the pose, Blend
`SequenceEvaluator_0` (Sequence pin ← `RightHandGripPose`), weight
`RightHandGripPoseAlpha`, filters `thumb_01_r`, `index_metacarpal_r`,
`middle_metacarpal_r`, `ring_metacarpal_r`, `pinky_metacarpal_r` (depth 0,
local space). Fingers only — the wrist (and so the gun and aim) is
untouched; tilt a gun in the hand with `GripRotationOffset`. Montages play
upstream (`DefaultSlot`), so the grip holds through fire and reload.
**Tested (user, 2026-10-26): "grip works"** — `/Game/StraightStockGripPose`
(authored on `CCMH_Skeleton`, which lists `SK_Mannequin` as compatible and
vice versa) on `BP_PumpShotgun`. Edits to the pose flow through on save (and
in PIE before saving) — no rebuild or re-hookup while it's the same asset.
**Lowered pistol (2026-10-26, user: "when using one handed pistols and not
raised. The right hand is not using the gunhold"; "apply and run").** A
lowered pistol plays Lyra's *unarmed* idle and jog (`MM_Unarmed_Idle_Ready`,
`BS_MM_Unarmed_Jog_Walk`), whose right hand is open, and the pistol grip has
no style pose, so nothing closed it. New **`LoweredPistolGripPose`** on the
anim instance (`ABP_Player`: `MM_Pistol_Idle_Hipfire`, whose first frame
grips a pistol): `UpdateRightHandGrip` uses it when the grip style has no
pose and a pistol hold (`bIsPistolHold` — single, two-handed and duals'
right hand) is neither aimed nor raised, and no reload is playing; the same
finger layer plays it. Raised, the clips' own fingers come back as the layer
eases out. Duals' left hand stays open (a mirrored pose would be a separate
change). Set over the bridge, an object reference: restart the editor before
judging it in PIE (see the gotcha). **Tested (user, 2026-10-26): "grip works".**

**Trigger finger (2026-11-10, user: "can you help me curl the finger into a trigger press
possition?"; picked "on trigger + squeeze" and "you pose it").** While the gun is up (aimed or
hip-fire raised) the right index finger rests on the trigger, and presses it on each shot;
lowered, the clip's finger stays. Enemies share `ABP_Player`, so theirs press too.
- **C++** (compiled clean 23:10): `FTriggerFingerPoses` { `Rest`, `Press` } and
  `TriggerFingerPoses` (`TMap<EWeaponGripStyle, FTriggerFingerPoses>`, Class Defaults; a style
  with no pair keeps the clips' finger). `UpdateTriggerFinger` sets `TriggerRestPose` /
  `TriggerPressPose` (kept while easing out), **`TriggerFingerAlpha`** (eases in while aimed or
  raised, out lowered or while a reload, draw or toss uses the hand; `UpperBodyInterpSpeed`) and
  **`TriggerPressAlpha`** (1 while `AWeaponBase::GetTimeSinceLastShot()` < `TriggerPressHold`
  0.08 s, eased at `TriggerPressSpeed` 40, so full-auto holds it). Duals: either gun's shot
  presses the right finger.
- **AnimGraph** (bridge, saved 2026-11-10): `LayeredBoneBlend_18` after the grip layer
  (`LayeredBoneBlend_16` → `_18` → `_5`): Base the pose, Blend `TwoWayBlend_2` (A
  `SequenceEvaluator_1` ← `TriggerRestPose`, B `SequenceEvaluator_2` ← `TriggerPressPose`, Alpha
  ← `TriggerPressAlpha`), weight `TriggerFingerAlpha`, filter `index_01_r` depth 0, local space.
  The evaluators' Sequence pins were exposed through `ShowPinForProperties` (a new Sequence
  Evaluator has none). Backup of the asset before the change in the session scratchpad.
- **Poses, made in Blender (2026-11-10, user: "can you do it via blender yourslef?"; the user's
  hand-keyed attempts were deleted on their say, "feel free to delete the ones I added"):**
  `/Game/ThirdPerson/Animations/TriggerFinger/TriggerRestPose` and `TriggerPressPose`, set in
  `ABP_Player` Class Defaults → `TriggerFingerPoses` → PistolGrip (bridge, compiled, saved 23:44).
  Made by `Tools/AnimAuthoring/TriggerFinger/` from `MM_Rifle_Idle_Hipfire` frame 0 with
  `SK_AR4_CompactStock` on `hand_r` as the game places it (`HandGrip_R` + `BP_AssaultRifle`'s grip
  offset (1, 0, −2)). The blade is the mesh skinned to `b_gun_trigger` (0.6 cm thick, on the gun's
  centre line; its front is deepest, y −6.31 in gun cm, at z ~4). The pad (the skin weighted to
  `index_03_r`) is solved onto (0, −7.0, 4.0) for Rest and 0.45 cm further back for Press: the knuckle
  curls −14° (eases back) and tilts −8.5° / −10° about its local Y (drops the finger into the guard),
  the middle joint curls 76° / 83.5°, the last only 0.15 of that (11.4° / 12.5°), within 3 mm of the
  target; curl is each joint's local +Z in Blender (Unreal's yaw). **Shape (2026-11-11, user, of a
  pistol in Play: "the finger doesnt go like an L shape, its more like a C shape which makes the grip
  look weird", "L or J shape"):** the first solve let the last joint follow the middle at 0.65
  (66° / 43°), which wrapped the tip into a C; now the base segment runs along the frame, the middle
  joint takes the bend and the last stays nearly straight (`DIP_SHARE` 0.15). **Deeper (2026-11-11,
  user: "i need the tip further into the trigger"):** the pad's target moved from 0.7 cm in front of the
  blade on its line to 0.6 cm past the line and at its front: Rest (0.6, −6.5, 3.9), Press (0.6, −6.05,
  3.85). Solved: knuckle −10° curl, −9.5° / −11.5° tilt; middle 81° / 86.5°; last 12.2° / 13°. Saved
  00:3x the same way (unset, delete, headless import, set, compile, save). **Swapping poses the editor
  holds:** clear `TriggerFingerPoses` and delete the old pair through the bridge, import headless under
  the same names (new assets then), set the map again, compile, save. Both clips span two identical keys (1/30 s, "one frame"; one key
  won't import: "Animation Stack Scene does not contain any valid key"). Checked after import: every
  other bone matches the clip's frame 0 (worst 0.0004). Not seen in Play yet. A `StraightStock` pair,
  or a Handgun grip style with its own pair, only if the Mossberg's or a pistol's finger misses.
- **Duals' left hand (2026-11-11, user: "dual left hand is not using the curled finfer", "left hand i
  mean"; applied by Claude, "apply and build", compiled clean 01:48):** the same pair, mirrored.
  `TriggerFingerAlphaLeft` (gun up, duals only) and `TriggerPressAlphaLeft`; each finger now pulls only for
  its own gun (`AWeaponBase::WasLastShotOffhand()`: the right press skips offhand shots, the left takes only
  those), so alternating fire alternates the fingers. AnimGraph (bridge, saved): `LayeredBoneBlend_19`,
  filter `index_01_l`, weight `TriggerFingerAlphaLeft`, **after the left-arm layers**: `ComponentToLocalSpace_5`
  → `_19` → `LayeredBoneBlend_4`. (First placed right after `_18`, it did nothing (user: "did not work"):
  `LayeredBoneBlend_5` (the one-handed free arm) and `LayeredBoneBlend_1` (mesh-space left arm from a cached
  pose, the duals') both replace everything from `clavicle_l` down, fingers included. A left-hand finger
  layer has to come after them.) blend pose `Mirror_4`
  (`MDT_Mannequin`, the duals' existing table) of `TwoWayBlend_3` (`SequenceEvaluator_3` Rest,
  `SequenceEvaluator_4` Press, alpha `TriggerPressAlphaLeft`). Its own evaluators: a pose output feeds one
  node only, and the bridge can't make Use Cached Pose. Not seen in Play.
- **Tracking the trigger (2026-11-12, user: "can we do something to make the trigger finger track
  the trigger?", then "go ahead with the trigger finger").** The fixed pair misses on every gun but
  the old AR4: each puts its trigger elsewhere in the hand, and the M4 at 1.33 is out of the L's
  reach. Every gun mesh has a trigger bone: `b_gun_trigger` (AR4, AK), `trigger` (1911, Uzi, Benelli),
  `Trigger` (Beretta, revolver). The Mossberg is `/Game/Mossberg/Mossberg-500`, not checked yet. Plan:
  1. **`FAnimNode_TriggerFinger`** (+ editor `UAnimGraphNode_TriggerFinger`, "Trigger Finger").
     **Built 2026-11-12 15:50** (applied by Claude, "apply and build"). Component space; `Hand`,
     `Knuckle`/`Middle`/`Last` (index_01/02/03), `Target` (a pin, in the hand bone's space).
     - It keeps the incoming shape (the Rest layer's L). The pad is `PadLength` (2 cm) past the
       last joint along its bone, with the X axis sign checked against the middle→last direction.
     - **Curl:** the bend axis comes from the incoming curl, or for a straight finger (<~3°) the
       finger × the direction to the target. It bisects (24 steps) on the middle joint's curl θ,
       with the last at `LastJointShare` (0.15) × θ and θ in [0, `MaxCurl` 110°], until the pad's
       reach from the knuckle equals the target's distance.
     - **Swing:** then a minimal swing at the knuckle (`FindBetweenVectors`) lands the pad on it,
       capped at `MaxSwing` 40°.
  2. **Anim instance + weapon. Built 2026-11-12 16:02** (applied by Claude, "apply and build").
     - **No press any more** (user: "I dont really need a press anim, I just want the finger on the
       trigger, the kick will sell the trigger pull already"). The press timing (`TriggerPressHold`,
       `TriggerPressSpeed`) is deleted. `TriggerPressAlpha`/`Left` stay at 0 and `TriggerPressPose`
       is no longer set, all three kept only because the AnimGraph's press blend still reads them.
       Step 4 removes that blend, then those, `FTriggerFingerPoses::Press` and the Press clips.
     - **Weapon:** `AWeaponBase::TriggerFingerSocketName` ("TriggerFinger") and
       `GetTriggerFingerLocation(bOffhand, OutLocation)`, false without the socket.
     - **Anim instance:** at the end of `UpdateTriggerFinger`, the socket goes into
       `hand_r`'s / `hand_l`'s space (`GetSocketTransform(...).InverseTransformPosition`) →
       `TriggerTarget` / `TriggerTargetLeft`. The gun is rigid on the hand, so last frame's pose is
       fine. `TriggerTrackAlpha` = `TriggerFingerAlpha` while the socket exists, else 0;
       `TriggerTrackAlphaLeft` likewise for duals. The layer now needs only a Rest pose
       (`bHasPoses` = Rest).
  3. **`TriggerFinger` sockets on the 8 gun meshes. Placed 2026-11-12 16:20** (user: "go ahead,
     place them after the renders"; bridge `SkeletalMeshTools` add/set/read back, saved). Each is on
     its trigger bone; the duals use the singles' meshes.

     | Mesh | Bone | Offset in the bone's space (cm) |
     |---|---|---|
     | `SK_AR4_CompactStock` | `b_gun_trigger` | (−0.15, 2.03, 0.13) |
     | `SK_KA74U_Stockless` | `b_gun_trigger` | (0.93, 2.09, 0.26) |
     | `SK_P1911` | `trigger` | (0.00, 0.25, 1.19) |
     | `SK_Beretta_92FS` | `Trigger` | (−0.12, 0.75, −1.28) |
     | `SK_Uzi` | `trigger` | (0.78, 0.00, −1.45) |
     | `SK_Benelli` | `trigger` | (0.18, 0.14, −1.24) |
     | `_357Revolver_Rig` | `Trigger` | (−0.0143, 0.0162, −0.0002) × the bone's 100 scale |
     | `Mossberg-5001` | `trigger` | (−0.19, −1.49, 0.32) |

     - **Found by** `Tools/AnimAuthoring/TriggerFinger/sockets_export_ue.py` (headless `-Render`: each
       gun Blueprint's mesh as FBX, its trigger bone and muzzle socket, into `Saved/TriggerSockets/`)
       and `sockets_find_bl.py` (Blender; run blender.exe directly, as `RunBlender.ps1` stops on
       Blender's stderr). The blade is the vertices skinned > 0.5 to the trigger bone. "Down" is from
       the barrel line (the muzzle socket's X) to the bone. The pad sits in the slice 45–85% down the
       blade whose front is furthest back (the bottom of the curve), nearest 62%, on the blade's
       centre line, **0.6 cm in front of its face** (`CLEARANCE`). The script renders `sheet.png`,
       which was sent to the user.
     - **The mesh's own bone, not the skeleton's:** a mesh's reference pose can differ from its
       skeleton asset's. The Benelli's trigger bone is 15 cm off; the 1911's 0.4 cm. A socket rides the
       mesh's bone, so offsets come from the FBX (the mesh's bind pose). Where the two agree, the
       offsets matched the skeleton-based ones exactly, the revolver's 100× scale included.
     - **The revolver:** its C-shaped trigger curves back hardest near the top. A search over 30–90%
       put the pad 1.1 cm down, hence 45–85%.
     - **Tuning:** drag the socket in the mesh editor. A new gun: run both scripts, then place its
       socket.
  4. **AnimGraph. Done 2026-11-12 16:47** (user: "go ahead"; bridge, compiled, saved; no errors in
     the log, though anim compile messages show only in the editor's Compiler Results). Backup of the
     asset before the change in the session scratchpad; it was also clean in git.
     - **Press blend out:** `TwoWayBlend_2`/`_3`, `SequenceEvaluator_2`/`_4` (Press) and their getters
       are deleted. `SequenceEvaluator_1` (Rest) feeds `LayeredBoneBlend_18`'s blend pose directly, and
       `SequenceEvaluator_3` feeds `Mirror_4`.
     - **Right:** `LayeredBoneBlend_18` → `LocalToComponentSpace_6` → **`TriggerFinger_0`** (`hand_r`,
       `index_01_r`/`02_r`/`03_r`; Target ← `TriggerTarget`, Alpha ← `TriggerTrackAlpha`) →
       `ComponentToLocalSpace_6` → `LayeredBoneBlend_5`.
     - **Left:** `LayeredBoneBlend_19` → `LocalToComponentSpace_7` → **`TriggerFinger_1`** (`hand_l`,
       `index_*_l`; `TriggerTargetLeft`, `TriggerTrackAlphaLeft`) → `ComponentToLocalSpace_7` →
       `LayeredBoneBlend_4`.
     - **Class Defaults:** `TriggerFingerPoses` gained `StraightStock` (the Mossberg) with the
       PistolGrip pair, so the node has the L to start from.
     - **Bridge type ids:** `Animation|SkeletalControls|TriggerFinger`,
       `Animation|ConvertSpaces|LocalToComponent` / `ComponentToLocal`, `Variables|Weapon|Get<Var>`.
       `find_node_types` matches type ids, not display names.
  5. **C++ cleanup built 2026-11-12 16:53** (applied by Claude, "apply and build"):
     `TriggerPressAlpha`/`Left`, `TriggerPressPose` and `FTriggerFingerPoses::Press` are deleted;
     the struct holds `Rest` only.
  6. **Assets cleaned 2026-11-12 18:44** (the user: "ok go"): `ABP_Player` re-saved, and its file no
     longer names `TriggerPressPose`. Both `pistolGrip` and `straightStock` keep the Rest clip. The
     `TriggerPressPose` clip is deleted; nothing else referenced it. `TriggerRestPose` is the only clip
     left in `Animations/TriggerFinger/`.
     - **Gotcha, re-saving to drop a removed property:** `save_assets` skips a package that isn't
       dirty, and writing back the same value doesn't dirty it. Make a real change and revert it
       (here: drop a map key, then restore it), then compile and save.
  7. **Curled fingers, 2026-11-12** (user, with a Play screenshot of a pistol: "fingers look curled").
     Checked offline with `Tools/AnimAuthoring/TriggerFinger/check_export_ue.py`, which writes
     `Saved/TriggerSockets/grips.json` with every gun Blueprint's grip offsets and mesh scale.
     `check_solve_bl.py` then runs a Python copy of the node's maths on Manny's hand, with the
     incoming Rest finger and every gun on `HandGrip_R`, and renders a sheet per mode into
     `Saved/TriggerSockets/check/`.
     - **What the Rest finger does:** it comes in straight (1° at the middle joint) and already aims
       at the trigger. Every trigger is within 1 cm of the finger's line. Only the distance from the
       knuckle varies: M4 8.57 cm (pad reach 8.67), pump 7.15, AK 6.03, Beretta 5.72, revolver 5.34,
       Benelli 4.91, .45 4.35, Uzi 4.23.
     - **Fault 1, the curl axis:** with no incoming bend, the axis falls back to the plane through the
       finger and the target, which is effectively arbitrary. Fingers curled up over the slide (AK,
       .45, Uzi) or sideways.
     - **Fault 2, triggers too close for the pad:** the .45 and the Uzi (single and dual) are inside
       the full curl's reach (4.51 cm), so they hit 110°. The pistols and shotguns need 86–104°, and a
       30–60° knuckle swing to bring the hooked pad back onto the trigger. The result is an up-and-over
       hook.
     - **What Manny's fingers flex about:** each bone's −Z, on both hands. The middle, ring and pinky
       curls in `MM_Rifle_Idle_Hipfire` all lie within 8° of it.
     - **The fix (checked offline, `sheet_bone_wrap50.png`):**
       - The node curls about the middle joint's own `CurlAxis` (default (0, 0, −1)).
       - `MaxCurl` becomes the wrap limit, 50°. A trigger closer than the pad reaches at 50° rests
         further back along the finger: the point on the finger as far from the knuckle as the trigger
         is, with the rest wrapping round. That point is middle phalanx 6–21% on the .45 and the Uzi,
         84–98% on the Beretta and the AK.
       - Swings drop to 8–37°, and the pad reaches the M4 as before (17° curl).
       - 35° and 70° were also tried. At 70° the Beretta and AK still rose over the guard; at 35° the
         finger poked further out.
     - **Replaced, on the user's word: "try using the 2nd bone on the trigger"**
       (`sheet_bone_second50_tip40.png`). The trigger rests on `index_02` (the middle segment).
       - **Where on it:** `ContactAlong` 0.5 of the way along it. The middle joint curls until that spot
         is as far from the knuckle as the trigger: .45 87°, Uzi 92–94°, Benelli 57°, revolver 16°.
         Swings stay at 12–24°.
       - **The tip:** the last joint wraps 40° round the trigger (`TipWrap`).
       - **Far triggers:** if the trigger is further away than that spot reaches with the finger
         straight, the finger stays straight and the contact slides out along it: Beretta and AK
         middle 63–75%, pump last segment 24%, M4 last segment 95%. The last joint straightens once
         the contact is past the middle segment.
       - **Removed:** `LastJointShare` and the pad-reach solve. `MaxCurl` is just the search's bound,
         120°.
       - **Tried 80% along:** the .45 and Uzi needed 97–101° and swings of 22–36°, which curled more.
     - **Status: built 2026-11-12 20:18** (applied by Claude, "apply and build"). DLL newer than the
       sources, files read back, bridge answers. Both nodes keep the defaults: `CurlAxis` (0, 0, −1) is
       right for both hands, so the AnimGraph needs no change. `check_solve_bl.py` now defaults to this
       node, and its numbers match the sheet. To do: the user's Play test.
     - **Tuning, live in `ABP_Player`** (each node's Details): `ContactAlong` moves the trigger along
       the middle segment, where less curls less; `TipWrap` sets how far the tip wraps.
     - **Contact Along 0.75 on both nodes (2026-11-12 21:35, through the bridge; user: "too far in,
       something in between maybe", then "go set it in the bridge").** The C++ default stays 0.5; the
       AnimGraph holds 0.75 (`sheet_bone_second75_tip40.png`).
       - Middle-joint bends: .45 95°, Uzi 99°, Benelli 77°, revolver 60°, Beretta 39°.
       - Swings 20–34°. The AK, pump and M4 are unchanged (their contact slides out).
       - 1.0 (at the last joint) was tried: .45 and Uzi 102–106°, and the Benelli hit the 40° swing
         cap, so the curl comes back.
     - **Accepted 2026-11-12** (user: "keep this fir now, make all tests ok. I'll bring it up again if
       its broken").
- **Hand-keying gotcha (the user's attempts):** in the Animation editor a bone that's rotated but not
  **Keyed** is dropped on save, and a key made with the gizmo in World space adds roll and pitch, not
  only the curl. Their Rest held a key on `index_03_r` only (roll −21°, pitch −16.5°).

### One-handed pistol (2026-10-07)
`EWeaponAnimType::PistolOneHanded` (appended; `BP_Pistol` uses it, duals stay
`Pistol`). `IsPistolAnimType()` in `WeaponBase.h` covers both pistol types.
The two-handed `Pistol` type is kept for the planned high-powered pistol.
Lowered locomotion is shared with `Pistol` (user's call). Raised, the pistol
clips are two-handed, so the **free-arm layer** replaces the left arm from
`clavicle_l` with `MM_Pistol_Idle_OneHanded`. Montage maps on
`BP_PlayerCharacter`: fire → `AM_Pistol_Fire`, reload → `AM_Pistol_Reload`
(two-handed; the free arm fades out for it).

How the layer settled:
- **Branch at `clavicle_l`, local-space rotation.** Mesh-space rotation pinned
  the arm to the mesh (feet) direction, so the aim-offset torso twist left it
  behind. With local space it rides the spine: it follows the twist and moves
  with the fire montage's torso motion.
- **Branching at `upperarm_l` was tried.** The clavicle then came from the
  two-handed clips and pulled the arm forward while strafing. Reverted.
- **Free-arm jog swing was tried twice** (2026-10-07 and 2026-10-09) and dropped.
  - **Setup:** a `MM_Unarmed_Jog_Fwd` player as an Always Follower in the
    `Locomotion` sync group, blended in by speed from `clavicle_l`.
  - **Why it never synced to the feet:** the raised legs come from
    `BS_Pistol_Strafe`, whose Lyra pistol clips have **no foot sync markers**
    (only `AN_FootPlant_*` notifies). `MM_Unarmed_Jog_Fwd` has a
    `FootSyncMarkers` track, so UE fell back to normalized-time sync and the
    swing ran out of phase.
  - **Swapping the swing source** to `MM_Pistol_Jog_Fwd` doesn't help: that
    clip is two-handed.
  - **If a clip-based swing ever comes back:** add sync markers (same names as
    the unarmed jog) to the pistol strafe clips first.
- **Procedural arm swing (2026-10-09, user-confirmed)** — replaces the
  clip-based attempts.
  - **C++ (`UpdateFreeArmSwing`):** each frame, the fore-aft gap between
    `foot_r` and `foot_l` along the **actor's forward** vector, read from last
    frame's pose. A + value means the right foot leads.
  - **Auto-gain:** the gap is divided by `FreeArmStridePeak`, the largest
    recent gap. The peak rises at once and falls back toward a floor over about
    a second; the floor is `FreeArmMinStride`, 8 cm. This lets small side-step
    gaps still give a full swing; with a fixed 50 cm stride, strafing barely
    swung.
  - **Smoothing:** the phase is smoothed (FInterpTo 12) and faded in by speed
    (full at 300).
  - **Output:** `FreeArmSwingRotation = FreeArmSwingFull × phase`. The user
    set `FreeArmSwingFull` to 10° (the C++ default is roll 25).
  - **Graph:** `ModifyBone_5` on `upperarm_l` — additive, **component
    space**, Rotation pin ← `FreeArmSwingRotation`, alpha `FreeArmAlpha`. It
    sits between the free-arm layer's Local→Component and the free-arm recoil
    node (`ModifyBone_4`).
  - **Why it works everywhere:** it reads the real feet, so it stays in step
    whatever clip drives the legs: forward, backpedal (the body-relative
    opposite-arm rule holds), both strafes, any gait rate.
- **Reload:** `FreeArmReloadBlend` eases the layer out and back in, instead of
  switching off.
- **Lowering:** the one-handed pistol is exempt from the raised-to-lowered snap.
- **Stance flipped to right foot forward** (user, 2026-10-09).
  - **How:** *Mirror with MDT_Mannequin* nodes on the one-handed pistol's
    **Idle-state** players — the lowered unarmed idle and the raised hip-fire
    idle — on their own players, so other anim types aren't flipped.
  - **Why the gun stays right:** only the legs and pelvis of the mirrored
    hip-fire clip survive. The raised upper-body layer replaces everything from
    `spine_01` up, blended in mesh space. The gun stays in the right hand and
    the torso doesn't flip.
  - **Not affected:** moving (Move state), crouch, duals.
  - **Considered and dropped:** a bladed stance, either a procedural pelvis yaw
    or an authored shoulder-forward clip. The plain flip looked better.
  - **A mirror on the top-level lowered-dual idle** flips only duals, since
    that layer is weighted by `DualLoweredAlpha`. It was tried and removed.

**Free arm on physics (2026-10-17):**
- **When:** with the one-handed pistol raised (not reloading or equipping),
  the free left arm (`upperarm_l` and below) goes on physics.
- **Behaviour:** the motors hold it toward the at-side pose and its
  procedural swing (`FreeArmHoldStrength` 600), so the arm lags turns, sways
  with strafing and settles after recoil. It blends on and off over
  `FreeArmBlendTime` 0.2 s.
- **Code:** `ABopisCharacterBase::UpdateFreeArmPhysics` and
  `WantsFreeArmPhysics()` (virtual; the player adds "not diving, not
  rolling"). Settings are under *Animation|Free Arm*, `bFreeArmPhysics`.
- **Yields:** to a dive's loose arm, a hit reaction, a stagger or death.
- **Enemies:** they share the base class, so one with a one-handed pistol
  gets it too.

**Bladed stance (2026-10-18, user: "looks good"):** a moderate one-hand
blade, right hand forward, for the one-handed pistol raised. **Player only
(2026-10-19):** the arm turn aims at the camera's crosshair, so AI got the chest
turn without the correction and aimed left; the condition now includes
`IsPlayerControlled()`. The reference was
Chow Yun-fat's one-hand stance, less side-on, and it has to work while
strafing.
- **Why it's needed:** the one-handed pistol's raised strafe is
  **`BS_Rifle_Strafe`** (the Move state's `EWeaponAnimType` blend, slot 4),
  bladed to the *right*. A right-hand-forward blade would twist the torso
  about 90°.
- **Lower body (mirrored):** at the top level, a second `BS_Rifle_Strafe`
  player is fed `CardinalDirectionMirrored` (= −`CardinalDirection`), so the
  mirrored feet step the way you're moving. Its Y is `Speed`, its play rate a
  fixed 0.75 (the ABP's `LocomotionPlayRate`; the pin isn't exposed). It goes
  through a Mirror (`MDT_Mannequin`), then **`LayeredBoneBlend_10`**: filter
  `pelvis`, weight `StrafeBladeAlpha`.
  - It reads the existing `Loco` cache as its base and feeds the upper-body
    layer `_0`. That layer blends from `spine_01` in **mesh space**, so the
    torso keeps its orientation over the mirrored hips.
  - `StrafeBladeAlpha` eases in with the one-handed pistol raised, standing,
    not diving. Switch it off with `bBladeStance`.
  - Known gap: the mirrored copy skips the Orientation and Stride Warping,
    which run before `Loco`.
  - **Waist twist spread (2026-10-22):** with `_0` taking over at `spine_01`,
    the whole hips-vs-torso difference sat on the pelvis → `spine_01` joint,
    which on CC characters swung the jeans' waistband out from under the shirt
    hem. `LayeredBoneBlend_13` is a copy of `_0` (same base, same
    `UpperBodyAlpha`, mesh-space rotation) with `spine_01` **blend depth 3**,
    so the torso fades in over `spine_01`/`02`/`03`; `TwoWayBlend_0` picks
    between `_0` (A) and `_13` (B) by `StrafeBladeAlpha` and feeds
    `RotationOffsetBlendSpace_0`. Other stances are untouched.
  - **Blend depth 0, tried (2026-10-31)** against the bladed-run head bob
    (user: "when running bladed raised, the head is bobbing up and down but
    the body is still"; "The bob is only for bladed stance"):
    - **The idea:** at depth 3, `spine_01`/`02` keep about ⅔ and ⅓ of the
      mirrored run's sway.
    - **What was done:** `_13`'s `spine_01` filter was set to depth **0**
      through the bridge, and the user saved it ("waist looks fine").
    - **Result:** user: "bob is actually still there". So that wasn't the
      cause. Back to **3** (user: "put it back to 3"): set through the
      bridge, compiled and saved, 2026-10-31.
  - **Neck and head frozen on the chest** (2026-10-31, user: "just stop any
    animation related movement above the clavicle level … only on bladed
    stance"):
    - **What was added:** `LayeredBoneBlend_17`, between
      `RotationOffsetBlendSpace_2` and `LocalToComponentSpace_1`.
      - Branch `neck_01`, depth 0, **local space**.
      - Blend ← `SequenceEvaluator_1` (`MM_Pistol_Idle_Hipfire` at explicit
        time 0: a still frame).
      - Weight ← `StrafeBladeAlpha` (`K2Node_VariableGet_58`).
    - **Effect:** in the blade, `neck_01`/`neck_02`/`head` keep one fixed
      pose relative to `spine_05`, so they only move with the chest.
    - **What still applies:** the blade's head counter-turn (`ModifyBone_30`
      /`31`) comes after it.
    - **What's dropped:** the aim offsets' neck and head share of looking up
      and down. The spine's share stays.
    - **Result** (user: "that did not work either, rollback that"): the
      three nodes were deleted and `RotationOffsetBlendSpace_2` was
      reconnected to `LocalToComponentSpace_1` through the bridge. Never
      saved.
  - **Stride follow** (2026-10-31, user: "try making the bladed stance
    follow the walking movement somehow"):
    - **The idea:** the bladed upper body is the still aim pose over the
      running legs. It bobbed with the hips but never rocked, which read as
      a dance.
    - **How:** `UpdateLean` now reads the pelvis's mesh-space rotation each
      frame (`GetBoneQuaternion`, `ComponentSpace`) and keeps a slerped
      average (`BladeStrideAverageSpeed` 2/s).
      - The difference, `Pelvis × Average⁻¹`, is turned into a rotator with
        yaw zeroed, so the spine rocks with the hips but doesn't turn.
      - It's added to `LeanSpineRotation`, times `BladeStrideFollow` (0.6) ×
        `StrafeBladeAlpha` ÷ 3.
      - It reuses the lean's Modify Bones (`ModifyBone_36`–`38`,
        `spine_01`–`03`, component-space additive). The lean itself is off
        while raised, so they're free in the blade.
    - **Reset:** the average restarts each time the blade eases in.
    - **Result:** the user tested it: "still bobbing … keep the stride
      follow, look better". Then: "his waist it twisting now, so roll that
      back". The source was restored from git (never committed) and
      rebuilt (user: "run the script"; DLL 14:53).
  - **`LayeredBoneBlend_10` goes through a Save Cached Pose `BladeLegs`**
    (2026-10-23), read by one Use Cached Pose each for `_0` and `_13`. Wired
    straight into both, its mirrored strafe player was updated twice a frame
    while the TwoWayBlend had both sides relevant: double-speed legs for the
    second or two `StrafeBladeAlpha` took to settle after a shot from a jog.
    **Rule: a pose feeding two parents goes through a cached pose.** (The
    bridge can't create a Use Cached Pose for a cache made in the same
    session — its node list doesn't refresh; the user placed them.)
- **Upper body (`UpdateBlade`):** weighted `StrafeBladeAlpha × (1 −
  ProneReloadAlpha)`, so it's off for reloads and draws.
  - **Chest:** `BladeAngle` (35°) about the vertical, half each on
    `spine_03`/`spine_05` (`BladeSpineTurn`).
  - **Head:** turns back by the same, half each on `neck_01`/`head`
    (`BladeHeadTurn`).
  - **Arm:** `upperarm_r` turns so the shoulder-to-hand line points at the
    camera-traced aim point (`BladeArmTurn`, cap `BladeArmMaxAngle` 60°).
  - **Hand:** `hand_r` then lines the barrel up with the crosshair
    (`BladeHandTurn`, cap `BladeHandMaxAngle` 45°).
  - Both corrections are worked out fresh each frame, with their own turn
    taken back out, as for the dive. They're Transform (Modify) Bone nodes on
    the standing branch (add, component space) after `LocalToComponentSpace_1`
    and before the spine recoil.
  - **The aim point** (2026-11-11, `GetCrosshairAimPoint`, shared with the dive's
    aim correction). The user: "happens on doors when aiming", "happens even when the
    door is open". In a doorway the crosshair landed on the jamb beside the
    shoulder, since the camera sits 65 cm right, and the arm swung up to its caps.
    Now:
    - the trace starts level with the character along the crosshair's ray, so
      nothing between the camera and the character counts;
    - the point is held at least `AimMinReach` (150 cm) past the character; nearer,
      the guns point that far out along the ray.
    Built 2026-11-11; tested (user): "tested, all good". The shots got the same
    trace start on 2026-11-12, but keep their own clamp (`MinConvergenceDistance`,
    50 cm past the muzzle; see *Trace source — two-stage*).
  - **Stiff shooting shoulder, open** (2026-10-31, user: "when shooting
    pistols, I am not getting any motion on the shooting shoulder, it looks
    stiff"):
    - **Tried and rolled back the same day:**
      - The corrections were held still while the recoil spring was up
        (they re-aim the kicked pose at the crosshair each frame).
      - A `BladeShoulderKick` turned `upperarm_r` up.
      - User: "The arm movement increased but I dont see the kick in the
        shoulder", then "roll back". The files were restored from git
        (never committed).
    - **What the user wants:** the shoulder itself to move (the clavicle,
      the shoulder pushed back and up), not the arm swinging from it.
      Deferred ("dont fix the kick now").
- **Tried and dropped:**
  - the arm turned from the shoulder to aim the *muzzle*: the hand stayed at
    the chest and the body hid the arm;
  - Two Bone IK on `hand_r` along the shoulder line: the arm didn't follow;
  - the hand turn alone, without the arm turn.
- **Left arm:** still the free-arm pose `MM_Pistol_Idle_OneHanded`, which the
  user re-authored for the blade. An unused `_Bladed` copy from 10-09 was
  deleted.
- **Equip:** the free arm now eases out for equip montages too
  (`bEquipAnimating`), so the one-handed draw plays its own left arm.

**Backsteps (2026-10-18):** `UpdateLocomotion` picks the strafe clip with
hysteresis (`CardinalSwitchAngle` 55°). Strafing right and then moving
back-right kept the forward-facing side clip, and Orientation Warping twisted
it about 45° toward the back: the torso over-twisted.
- Now travel at or past **`BackstepMinAngle`** (105°) from forward always
  picks the 180° backstep, whichever way the strafe came from. It stays there
  until the travel is `BackstepHysteresis` (10°) further forward.
- It covers every weapon's strafe, and the mirrored blade copy too.

### Lean into turns (2026-10-23)
Walking or jogging with the gun lowered, the torso banks into a turn by the
turn rate — the free run's own rotation toward the movement direction, so
enemies lean too. Never with the weapon raised (a strafe turn is the camera,
not the body), nor crouched, diving, rolling or in the air.
- **C++ (`UProjectBopisAnimInstance::UpdateLean`):** `YawRate` = the actor's
  yaw delta per second; `LeanAngle` eases (`LeanInterpSpeed` 6) toward
  `clamp(YawRate × LeanPerYawRate (0.1) × min(Speed / LeanFullSpeed (500), 1),
  ±MaxLeanAngle (15))`, or 0 when the gate fails. `LeanSpineRotation` =
  `LeanPerDegree × LeanAngle / 3`. `LeanPerDegree` (default pitch 1, i.e.
  about the component's Y = the body's forward axis, positive banking right)
  is the escape hatch if it banks the wrong way or axis — flip it on the ABP
  defaults, as with `FreeArmSwingFull`. `bLeanIntoTurns` switches it off.
- **Graph:** three Transform (Modify) Bone nodes (`ModifyBone_36/37/38`:
  `spine_01/02/03`, additive, component space, alpha 1, Rotation ←
  `LeanSpineRotation`) on the standing branch right after
  `LocalToComponentSpace_1`, before the blade's chest turn.

### Gait — slower cadence with stride warping (2026-10-07)
Lyra's locomotion was accurate but read as cartoonish; Max Payne 1–2 is the
reference. Every locomotion/idle clip player runs at `LocomotionPlayRate`
(0.75 on `ABP_Player`). Movement speeds are unchanged, so the feet would slide.
**Stride Warping** (Graph mode) lengthens each step to match the capsule speed:
- `LocomotionSpeed` ← `Speed`; it compares that against the clips' root-motion
  speed (Lyra clips carry root motion), so it compensates for the slower rate
  by itself.
- Stride-scale clamp 0.5–1.5. Pelvis `pelvis`, IK foot root `ik_foot_root`,
  feet `ik_foot_l/r` / `foot_l/r` / `thigh_l/r`.
- **Leg IK** (`ik_foot_*` → `foot_*`, 2 bones) then solves the legs onto the
  warped IK feet.

Graph mode was chosen over Manual: Manual needs a stride-direction vector in
component space from C++. A C++ `StrideScale` added for Manual mode was
removed unused. Keep `LocomotionPlayRate` ≥ 0.75; below that the stretched
strides show.

### Procedural recoil (2026-10-07)

**Fast guns (2026-10-16):** at the assault rifle's 0.1 s the fire montage
restarted mid-kick and the spring saturated, holding the gun up above where
the rounds go for a whole burst. `PlayFireAnimation` now plays the fire
montage at clip length ÷ `TimeBetweenShots` (1–`MaxFireMontageRate` 4×) and
scales the spring impulse by `TimeBetweenShots ÷ FullKickInterval` (0.25 s;
clamped 0.25–1) via `AddRecoil(bOffhand, Strength)`. Slow guns unchanged;
enemies share it. User-confirmed: "works".

**Why:** the fire montage restarts from frame 0 on every shot (`Montage_Play`,
0.25 s blend-in), so spam fire never reaches the kick — invisible while
strafing. Setting the fire montages' blend-in to 0 looked worse and was
reverted.

**How:**
- Two springs in `UProjectBopisAnimInstance`, main hand and off hand
  (`UKismetMathLibrary::FloatSpringInterp`, target 0, clamped 0..1).
- `AddRecoil` adds `RecoilImpulse` to the matching spring's **velocity**. Rapid
  shots stack up to 1 instead of restarting.
- Hitting a clamp zeroes the velocity, so the spring saturates at 1 and stops
  dead at 0 with no undershoot.
- One shot peaks at about 0.56 with the defaults.
- The fire montage still plays on top.

**AnimGraph** (step 5 above):
- Three Transform (Modify) Bones — rotation **Additive, bone space**,
  translation and scale Ignore.
- **Yaw is the bend axis** on these mannequin bones (found by testing).
- Full-kick angles, tuned on each node's Details:

| Bone | Yaw (full kick) | Alpha |
|---|---|---|
| `spine_05` | −6° (lean back) | `SpineRecoilAlpha` |
| `lowerarm_r` | +20° (forearm up) | `ArmRecoilAlpha` |
| `lowerarm_l` | +20° | `OffhandArmRecoilAlpha` |
| `lowerarm_l`, after the free-arm layer | +15° | `FreeArmRecoilAlpha` |

**Pins:** the Translation/Rotation/Scale pins are hidden on all four nodes —
see *Engineering gotchas*.

### Turn-in-place (2026-10-05)
Lyra approach; built in the AnimBP, now in `UpdateTurnInPlace` (C++). The capsule still follows the camera
(`bUseControllerRotationYaw`), so gameplay and aim are untouched; only the
visible mesh lags.

- **Can turn** = raised AND raised last frame (`bWasWeaponRaised` — the raise
  frame keeps the hip-fire yaw snap) AND `Speed < 5` AND NOT crouched.
- **Planted feet:** if can turn, `RootYawOffset = Clamp(NormalizeAxis(Offset −
  capsule yaw delta), ±120)`; otherwise FInterpTo → 0 (speed 10). Rotate Root
  Bone counter-rotates the body; the aim offsets twist the torso back to the
  camera.
- **Trigger:** `|Offset| > TurnThreshold` (**45** since 2026-10-06, was 90) and
  `TurnSlot` inactive → `Montage_Play` (`AM_Rifle_TurnRight_90` if Offset < 0,
  else `AM_Rifle_TurnLeft_90`) with `bStopAllMontages = false`. *(Correction
  2026-10-06: that flag only stops montages in the same slot group — here
  `TurnGroup` — not fire/reload, so `true` would also have been safe.)*
  `TurnScale = |Offset| / 90` is stored at trigger.
- **Wind-down:** `C = RemainingTurnYaw / TurnYawWeight` (when weight > 0.01);
  `Offset −= (C − PrevTurnYawCurve) × TurnScale` once a previous value exists.
  `TurnScale` makes a turn close exactly the gap that triggered it (≈0.5 at
  45°). 45° caps how far the aim offset twists the torso — the shotgun's pump
  went out of left-arm reach beyond that.
- **Cancel:** when turning isn't allowed → `Montage_StopGroupByName(TurnGroup,
  0.2)`. **Not** `StopSlotAnimation` — that only stops dynamic montages.
- **Clips:** `MM_Rifle_TurnLeft/Right_90` with **Enable Root Motion off** —
  with it on, the montage locked movement input until the turn ended. Rifle
  clips serve every weapon: when raised, the upper body comes from the
  hip-fire layer, so only legs/pelvis show the turn.
- **Crouched turns (2026-10-15).** "No leg movement when looking around on
  crouch": crouch was excluded from *can turn*, so the mesh turned rigidly with
  the capsule.
  - `CrouchTurnLeftMontage` / `CrouchTurnRightMontage` (Class Defaults → Turn
    In Place). With both set, *can turn* allows crouch and crouched turns play
    them; with either empty, crouch behaves as before.
  - Assets: `Pistol/AM_Pistol_Crouch_TurnLeft_90` / `_TurnRight_90`, made
    through the bridge by **duplicating** the rifle turn montages and pointing
    their segment at `MM_Pistol_Crouch_TurnLeft/Right_90` (same `TurnSlot`,
    blends, curves). The pistol crouch clips serve every weapon.
  - **The clips came with Enable Root Motion ON** (the rifle turn clips have
    it off): each step rotated the capsule while the Aiming stance snapped it
    back and turn-in-place counter-rotated the mesh — a constant re-stepping
    stutter. Turned off on both clips.
  - The Right montage's length first read the source's 1.70 s (clip 1.633 s);
    by 2026-10-16 it read 1.633 s — the editor recalculated it once the
    segment had changed. No fix needed.
- **Quick turn to aim (2026-10-15).** "When rolling and not facing forward
  then shooting, there is a snap to face forward, this needs a quick lerp."
  - Entering the Aiming stance with the body more than 1° off the camera sets
    `bTurningToAim` and leaves `bUseControllerRotationYaw` off;
    `UpdateAimTurn` (Tick, after `UpdateMovementStance`) turns the actor
    `FMath::FixedTurn` at **`AimTurnRate` 1080°/s** (world time), then locks to
    the camera. 0 = the old snap.
  - The fire code's instant `SetActorRotation` from the lowered stance was
    removed; the stance change does the turn. The first shot leaves mid-turn
    (under 0.17 s); it still goes to the crosshair.
  - **Turn-in-place sits the turn out:** the anim instance reads
    `IsTurningToAim()` and *can turn* requires it false. Otherwise it would
    counter-rotate the mesh and cancel the visible turn.

### Slots
`DefaultSlot` (DefaultGroup), **`OffhandSlot` in its own `OffhandGroup`**, and
**`TurnSlot` in its own `TurnGroup`** — separate groups so off-hand reloads and
turns can play alongside fire/reload montages (playing a montage stops others
in its group).

### Sync groups
Leg blend spaces in the Move state carry group `Locomotion` (CanBeLeader) from an
experiment; **sync to top-level arm players never demonstrably worked**. Cause
found 2026-10-09: the Lyra **pistol** locomotion clips have no foot sync markers
(the unarmed ones do), so a follower falls back to normalized-time sync and
drifts out of phase with the feet. The
lowered-dual branch avoids the need by taking the whole body from one clip. The
settings are harmless; treat sync between in-state and top-level players as
unreliable.

### Decided against
- Shotgun upper body layered over Lyra legs (looked bad).
- ~~One-handed single pistols with an unarmed free arm (every variant looked
  worse) — single pistols keep the two-handed grip.~~ **Reversed 2026-10-07** —
  built with a dedicated at-side pose; see *One-handed pistol*.
- Fire montage blend-in 0 (tried 2026-10-07 for rapid-fire recoil) — looked
  worse; procedural recoil instead.
- Free-arm jog swing on the one-handed pistol (2026-10-07) — removed by the user.
- Procedural dual arm spread, and a runtime run-and-gun spread alpha
  (2026-10-07) — see *Dual spread*.
- Left strafe as the right strafe mirrored, via the blend space's per-sample
  **Mirror** flag + `MDT_Mannequin` (tried by the user 2026-10-08, rolled back):
  the torso over-twisted. Likely cause: the mirrored clip also flips the
  pelvis/spine twist, and the raised layer blends from `spine_01` in mesh space
  over it. If it's revisited, mirror only the legs — a layered blend from
  `thigh_l`/`thigh_r` over a mirrored copy — rather than the whole sample.

### Open
- Turn-in-place extras: 180° turns, crouched turns (crouch clips exist),
  per-weapon turn sets.
- Inertialization for the remaining two-handed snap, if it ever reads badly:
  the node is now in place; request `RequestSlotGroupInertialization
  ("TurnGroup", 0.3)` on the snap frame (TurnSlot is always evaluated; a slot
  forwards requests even with nothing playing — checked in engine source).
  **Request from inside the anim update** (e.g. `NativeUpdateAnimation`) — from
  the character's Tick it lands a frame after the discontinuity and smooths
  nothing.
- Shotgun-specific idle: `MM_Shotgun_Idle_Hipfire` exists in the Lyra set and
  could replace the borrowed rifle hip-fire pose.
- ~~Strafe jog play rate / stride warping if feet slide at 500.~~ Done
  2026-10-07 (*Gait*).
- Recoil per weapon: angles and impulse are global today. They could move
  onto the weapon as data, as `AnimType` does, if pistols and shotguns need
  different kicks.
- Dual left-arm recoil sign (`lowerarm_l` +20°) is set by symmetry, not yet
  checked on duals.
- Shotgun aim offset: uses the rifle AO (fine so far); unarmed AO samples
  probably have the same missing-base-pose fault if ever used.

## Combat abilities — dual-wield, shootdodge, Focus (slow motion)

Designed 2026-09-30. **Dual pistols built 2026-10-04**; shootdodge not built; slow motion built 2026-10-09 as *Focus*. Recorded because the animation
constraints shape the code, and the approaches below were worked out against
what the project actually owns.

### Dual pistols — built 2026-10-04 (demo)

**One weapon, two meshes.** `AWeaponBase` has an `OffhandMesh` component
(present on every weapon, unused unless `bDualWield`), plus
`OffhandGripLocationOffset`/`RotationOffset`. The holder attaches it to
`OffhandAttachSocketName` (`hand_l`) on equip and re-attaches it to the weapon on
unequip (while equipped it lives on the character's skeleton). Ammo, bloom and
fire rate are one shared pool; the holder, fire input and HUD stay
single-weapon.

- **Alternate fire** (L/R): `GetFiringMesh()` picks the hand; `GetMuzzleLocation()`
  follows it, so the two-stage trace needs no change; sound/flash/weapon fire
  anim play on the firing mesh; `WasLastShotOffhand()` tells the character which
  arm to animate (`OffhandFireMontages`, falling back to `FireMontages`).
- **Reload normally** (user decision 2026-10-04) — **supersedes the earlier
  "throw them away when dry" design.** One reload timer refills the shared pool;
  the character plays `ReloadMontages[type]` plus, for dual weapons,
  `OffhandReloadMontages[type]` in `OffhandSlot` (own slot group).
- **Animation:** see *Animation architecture* — mirrored pistol idle on the left
  arm when raised, off-hand montages mirrored onto it, whole-body unarmed
  locomotion with finger grips when lowered.
- `BP_DualPistols`: mag 24, reserve 120 (max 240), **`AnimType Dual`** (was
  `Pistol` until 2026-10-07).

### Dual spread (2026-10-07)
**Problem:** from the right-shoulder camera, the mirrored left gun sat behind the
head while running and gunning.

**Final design — authored, keyed by anim type:**
- **`EWeaponAnimType::Dual`**, shared by dual pistols and the planned **dual
  SMGs**. `IsPistolAnimType` includes it, so every pistol-vs-long-gun switch
  treats duals as a pistol hold. Ammo stays per weapon (`AmmoType`).
- **Hip-fire and run-and-gun:** spread poses.
  - Idle: `MM_Pistol_Idle_Hipfire_Dual` (the user's copy with the right arm
    spread out; the Mirror makes the left arm match).
  - Fire: `AM_Dual_Fire` / `AM_Dual_Fire_Offhand`, on `MM_Pistol_Fire_Dual`.
    Its upper arm sits 5° off the idle's on purpose, so the arms visibly move
    between shots. Additive base: **Local Animation Frame, frame 0** (pure kick;
    see below).
- **Aiming:** the original narrow poses.
  - Idle: `bDualSpread` is false, so the graph's bools pick `MM_Pistol_Idle_Hipfire`.
  - Fire: the character's new **`AimFireMontages` / `AimOffhandFireMontages`**
    maps (`dual` → `AM_Pistol_Fire` / `AM_Pistol_Fire_Offhand`).
- **Montage lookup order** in the character's fire code: aimed off-hand →
  off-hand → aimed → plain (a `TryMap` lambda; the first entry found wins).
  Other anim types have no aim entries, so they're unchanged.
- **Asset locations:** the recreated `AM_Pistol_Fire_Offhand` lives in
  `Characters/Mannequins/Anims/Pistol/` and uses that folder's template
  `MM_Pistol_Fire` (Local Animation Frame base). The main-hand `AM_Pistol_Fire`
  uses Lyra's clip in `Characters/Heroes/.../Actions/`. The user is happy with
  the mix.

**Why the fire clip's base pose mattered:**
- Lyra's `MM_Pistol_Fire` is a mesh-space additive with base type *Selected
  animation frame*, but **no base animation set**. Engine source: that mode
  needs one. The delta was baked against some other pose.
- Layered over the spread idle, each shot dragged the arms back toward the
  narrow grip; they spread again once the montage ended.
- A base of the clip's own frame 0 makes the delta pure kick, so it rides on
  whatever pose is underneath.

**Tried and dropped:**
- Procedural `upperarm_l` spread (Modify Bone, pitch +20°) — deformed the
  shoulder.
- A dual-only aim pose clip (2026-10-25, for the jacket seams bending in the
  dual aim) — wired in, then rolled back before posing: the user judged the
  pose fine.
- Camera pull-in for duals — not pursued.
- A runtime run-and-gun alpha blending the spread clip under, then over, the
  slots — never held through shots (the base-pose problem above). Reverted.

The old note about dual SMGs needing a `bOneHanded` flag is superseded:
`AnimType Dual` covers them.

**Dual reload: torso and off-hand shoulder held (2026-10-25; was an accepted
quirk since 2026-10-05).** The reload montage, authored for a two-handed
reload, leaned and twisted the torso, dropped the left shoulder and pushed
the left armpit into the body (user: "I want no movement on lower to middle
spine ... the shoulder on the left dips hard"). Instead of the no-spine clip
copy considered then, the AnimGraph holds bones to the idle while duals
reload, by `UProjectBopisAnimInstance::DualReloadHoldAlpha` (FInterpTo toward
`bIsDualWield && bReloadAnimating`, `DualReloadHoldSpeed` 10):
- **Spine hold** — Layered Blend per Bone `LayeredBoneBlend_14` between
  `DefaultSlot` and `SaveCachedPose_1`: Base = the slot (montage), Blend =
  its own `MM_Pistol_Idle_Hipfire` player, filters **`pelvis` 0 +
  `spine_04` −1**, local space. A negative blend depth subtracts that
  branch's weight (`FAnimationRuntime::CreateMaskWeights` adds
  `(1/depth)·(depth+1)` per bone, clamped), so only the pelvis and
  `spine_01`–`03` are held; the upper chest and arms still reload. To hold
  `spine_04` too, change the −1 filter to `spine_05`. Everything reading
  that cached pose gets it.
- **Off-hand shoulder hold** — `LayeredBoneBlend_15` between `OffhandSlot`
  and its aim offset (pre-mirror): filters **`clavicle_r` 0 + `upperarm_r`
  −1**, so just the collarbone — mirrored, the left shoulder.
The dive/prone reloads use their own branch and are untouched.
**User-tested 2026-10-25:** "reload works" (spine hold as built, `spine_04`
free).

### Dual pistols in the dive: off-hand montages and recoil (2026-10-18, user-confirmed)

- **The off-hand montage reaches the dive branch:** the standing chain is
  Off-hand Slot → off-hand aim offset → `Mirror_0`, now saved as the cached
  pose **`OffhandMirror`**. It's read twice:
  - by the standing left-arm layer (`LayeredBoneBlend_1`, from `clavicle_l`);
  - by a new dive-branch layer, `LayeredBoneBlend_9`. It sits after the
    upper-body reload layer (`_8`), filters from `clavicle_l` with mesh-space
    rotation, and is weighted by `ProneDualOffhandAlpha`
    (`ProneReloadAlpha` while dual-wielding, else 0).
  - So dual reloads and draws in the air and prone mirror the right hand, not
    the two-handed pistol's left half.
- **Standing left-gun kick:** the duals' left-arm recoil (`ModifyBone_3`,
  `lowerarm_l`, weighted by `OffhandArmRecoilAlpha`) was before `_1` and got
  overwritten by the mirrored arm. It now sits after `_1` (L2C → recoil →
  C2L → `_4`), as the dive branch's `ModifyBone_8` already did.
- **Bridge limits hit here:**
  - a second Slot node with the same name is rejected ("SLOTNODE: 'OffhandSlot'
    … already exists"), and its montage never plays;
  - the bridge can create a Save Cached Pose, but not a Use Cached Pose for a
    new cache. The user placed those.

### Shootdodge

#### Built — step 1, the dive (2026-10-10, user-confirmed in PIE)

**Design (user):**
- **Space bar**, action `IA_Shootdodge` (Shootdodge). *(Built on Left Shift; the
  user moved it to Space in `IMC_Default`. Since 2026-11-13 Left Shift is Focus.)*
- Dive **in the movement input's direction relative to the camera**, in any
  stance. The body snaps to the camera first. No input = forward.
- **Focus:** needs ≥ `MinFocusToDive` (25) to start. *(Revised 2026-10-17; before,
  it spent `FocusCost` 25 once and the flight's slow motion was free.)* The
  slow motion now **drains `FocusDrainPerSecond` 5 per real second** from
  take-off to landing (`UFocusComponent::BeginFreeFocus(DrainWhileFree)`), and
  **running dry mid-dive doesn't end it**: `TakeOff` sets
  `Focus->SetHoldOnEmpty(true)`, `EndSlowMotion` clears it — which also keeps
  the player's own Focus (if it was on) from cutting out mid-dive. The user:
  "it drains continuous as the shootdodge is happening… running out will not
  stop the shootdodge focus". The roll's free moment and the death slow motion
  stay free (drain 0).
  Slow motion on after take-off and off on landing comes in step 2; a Focus
  already running stays on.
- Fire and aim freely; no supernatural speed-up of anything.
- Prone until the first movement input; can fire prone.
- **Pistol, one-handed pistol and duals only** (`IsPistolAnimType`).
- **No wind-up:** launch on the press.

**Asset: `Content/Dodge_Prone_Anim_Set/`** (re-imported 2026-10-10 after a
rollback, below). 131 clips, all `_P` (pistol).
- `Dodge/`:
  - `anim_Dodge_Start / Loop / End / Getup_<dir>_P` for 8 directions (Fwd,
    Fwd_Right, Right, Bwd_Right, Bwd, Bwd_Left, Left, Fwd_Left);
  - `anim_Dodge_Idle_P`;
  - `anim_Prone_<dir>_Aim_Up / Mid / Down_P`: 24 full poses, a 360° × pitch
    aim set for lying down (step 3's blend space).
- `Prone/`: crawl, transitions, prone fire, prone turn-in-place. Unused.
- **Clip setup:**
  - the pack ships with **root motion off**;
  - all 131 clips: **Force Root Lock on, `RootMotionRootLock` = Anim First
    Frame**;
  - **except the 8 `anim_Dodge_End_*_P` → Ref Pose**: their first frame is
    still airborne, so Anim First Frame floated the landing above the floor,
    then prone pulled it down;
  - the pack's `SK_Mannequin` is a Compatible Skeleton on ours;
  - **the Right clips' glitch** (a sudden shift at the peak, then a swing back)
    was **fixed by the user keying corrections on the track** (additive keys
    in the clip). The pack's Right set is authored separately from Left (e.g.
    Getup_Right is 2.63 s against Left's 1.77 s); no clip setting differed.

**`UShootdodgeComponent`** (`Gameplay/ShootdodgeComponent.h`) on the player:
- `TMap<EShootdodgeDirection, FShootdodgeAnims> Animations`:
  - `FShootdodgeAnims` = `Start`, `StartOffset`, `Loop`, `Land`, `LandOffset`,
    `Prone`, `Getup` (offsets −1 = use the component default);
  - enum order Forward, ForwardRight, …, ForwardLeft **is** the octant order;
  - bridge JSON keys are lower camel (`forward`, `forwardRight`, …).
- **`TryStart`:**
  - gates: on the ground, not crouched, not equipping, a pistol type, meter ≥
    min, a Loop clip present;
  - `PickDirection` takes `GetLastMovementInputVector()` in the camera's yaw
    frame and rounds to the nearest 45°;
  - `UFocusComponent::SpendMeter`;
  - snaps yaw to the camera, `SetAnimationDrivenRotation(true)` (stance
    `AnimationDriven`);
  - then **`TakeOff` immediately**.
- **`TakeOff`:**
  - saves, then overrides, on the movement component: `GravityScale` ×
    `DiveGravityScale` (0.6) and `BrakingDecelerationFalling` =
    `DiveAirBraking` (0). The player's 1500 air braking had stopped the dive
    mid-air.
  - `LaunchCharacter` along camera yaw + octant × 45°: `DiveSpeed` 650,
    `DiveLift` 450, both axes overridden. That's ~1.7 m peak, ~1.5 s up.
  - Plays Start from `StartClipOffset` (0.4 s, the push-off frame, in clip
    seconds), then Loop when it ends.
  - **First-dive bug — fixed 2026-10-16 (user-confirmed):** the very first
    dive of a session played the Start clip **from 0** — its standing
    wind-up, slow-motioned into seconds of "standing on one leg, arms out",
    which read as a hit reaction. The Start blend space reads its Start
    Position pin **once, when it initializes**, from the last value its
    exposed inputs saw; later dives inherit the previous dive's (correct)
    value, but the first saw the anim instance's default 0. The 10-12 attempt
    (setting the component's `PhaseStartPosition` in `BeginPlay`) couldn't
    work: the AnimBP initializes before the component's `BeginPlay`, and only
    copies the value per frame. **Fix:**
    `UShootdodgeComponent::GetRestStartPosition()` (the Forward clip's
    push-off, normalised, computed from the `Animations` defaults, so it's
    valid from construction) is read in the anim instance's
    `NativeInitializeAnimation` into `ShootdodgeStartPosition`. Found by
    stepping a screen recording frame by frame with `showdebug animation`
    on (Start state, P 0.36, body still at standing height).
- **`NotifyLanded`** (from `ACharacter::Landed`):
  - restores gravity and air braking;
  - **slide:** saves the walking braking settings, then sets
    `BrakingDecelerationWalking` = `LandSlideDeceleration` (800),
    `bUseSeparateBrakingFriction` true, `BrakingFriction` 0, and `Velocity.Z`
    0. Horizontal speed bleeds off at a constant rate: ~2.6 m.
  - Plays Land from `LandClipOffset` (0.5 s), skipping the clip's airborne
    lead-in so the impact lands at touchdown.
- **Then:** Prone (`Aim_Mid` pose, looped) → first movement input → Getup →
  `Finish`, which restores everything and returns to the FreeRun stance.
- **Play rates** (all directions): `StartPlayRate` 2, `LoopPlayRate`,
  `LandPlayRate`, `PronePlayRate`, `GetupPlayRate` 1. Offsets stay in clip
  seconds.
- Clips play as dynamic montages in `DeathSlot` (full body), with 0.1 s
  blends.
- **Player:**
  - `DoMove` routes to `NotifyMoveInput` while dodging (no air or slide
    steering);
  - `DoFire` doesn't snap yaw;
  - `UpdateCrouch` is skipped.
- **Known limits:**
  - sliding off a ledge while prone falls in the prone pose (the second landing
    isn't a dive landing);
  - arms follow the clips, not the aim, until step 2.

**Lessons from the first attempt (rolled back 2026-10-10, then re-applied):**
- A Ref Pose root lock on *all* clips flattened the dive into a slide. That
  needed the launch arc and lighter gravity, and it floated or misaligned
  some clips.
- The Lyra dash as a wind-up didn't match the pack.
- The Dodge Start clips are 1.2–1.4 s long, too slow as a wind-up. Hence
  "launch on the press, play Start from the push-off".
- Considered and set aside: **Motion Warping**, and **using the pack's root
  motion**. Root motion stays off; code drives the arc.

#### Built — steps 2–5 (2026-10-11, user-confirmed in PIE)

Some step 1 details above are superseded: the body no longer snaps to the
camera, and Start/Loop/Land/Prone are no longer dynamic montages.

**Design (user):**
- The dive's stages are **blend spaces** (Start, Loop, End), keyed on the dive
  direction relative to the body. The prone blend space is used **only after
  landing**. (My first version put the prone poses on an upper-body aim layer
  for the flight; the user corrected it.)
- **No snap on the press:** the body turns toward the camera smoothly.
- **Slow motion** after take-off, off on landing, free of meter cost.
- **Getting up is the drawback:** no firing during the get-up ("it gives you an
  extended focus but leaves you vulnerable on the ground").
- **No reload** in the dive's flight. ~~A reload press while prone gets you
  up~~ — superseded 2026-10-14: **reloading prone** happens on the floor (see
  *Dodge roll and the moves around it → Reloading*).
- **A reload running into the get-up freezes and carries on (2026-11-15).** User: the get-up
  "cancels the reload anim … I need it to resume the reload anim at the current time the reload is
  at". The get-up's `DeathSlot` is in its own `DeathGroup`, so it never stopped the reload montage
  (`DefaultGroup`), and nothing cancelled the gun's reload: the reload ran on underneath the get-up,
  covered by it, and often finished before he was up. Now `RequestGetUp` calls
  `ABopisCharacterBase::PauseReload` once the get-up montage starts, and `Finish` calls
  `ResumeReload` after `EndSlowMotion`. Pause freezes the gun's reload timer and its own animation
  (`AWeaponBase::PauseReload`: `PauseTimer`, play rate 0) and `Montage_Pause`s the body's reload
  montage (and the dual off-hand one), keeping their positions. Resume unpauses them; a montage
  stopped meanwhile is played again from its saved position while the gun is still reloading. A
  speed change while frozen (`SetReloadSpeed`) keeps the timer paused and the gun's rate at 0.
  `UpdateReloadMontage` skips while paused (a paused montage reads as not playing). Trade-off: the
  reload takes the get-up's length longer. Applied by Claude ("go and apply and rebuild"); tested by the user, works.
- **Focus Max Bloom Multiplier:** a tunable bloom scale during Focus (1
  normal, 0.5 half, 0 none). It replaced a "full accuracy in a shootdodge"
  request. Renamed **`FocusSpreadMultiplier`** 2026-10-15, and a dive is now
  exempt from the moving-spread penalty.

**Code:**
- **Direction:** `DiveYaw` = camera yaw + octant × 45°, fixed at take-off.
  `GetDirectionAngle()` = `NormalizeAxis(DiveYaw − actor yaw)`, −180..180.
  The blend spaces read it as `ShootdodgeDirection`.
- **Facing:** during Start/Loop/Land/Prone the tick `RInterpTo`s actor yaw
  toward camera yaw at `FaceAimSpeed` (10; 0 snaps). The flight path doesn't
  turn; the blend spaces swing the dive to match.
- **Phases:** `EShootdodgePhase` {None, Start, Loop, Land, Prone, GettingUp}.
  Start → Loop and Land → Prone on timers: the clip length minus the offset,
  over the play rate (`PhaseLength`). GettingUp ends when its montage ends.
- **AnimBP getters:** `GetPhasePlayRate()`; `GetPhaseStartPosition()`, the
  offset normalised 0..1 (blend space Start Position is normalised).
- **Anim instance vars:** `bShootdodging`, `ShootdodgePhase`,
  `ShootdodgeDirection`, `ShootdodgePlayRate`, `ShootdodgeStartPosition`,
  `ShootdodgeAimYaw`, `ShootdodgeAimPitch`.
- **Get-up:** still a dynamic montage in `DeathSlot` at `GetupPlayRate`. The
  clip is chosen from the octant the body lies in now
  (`OctantOf(GetDirectionAngle())`), because the player may have turned while
  down.
- **Free Focus:** `UFocusComponent::BeginFreeFocus` / `EndFreeFocus`
  (`bFree`).
  - No drain; ignores the meter.
  - Does nothing if Focus is already on.
  - A Toggle during free Focus claims it as the player's own — **except
    during a dive (2026-10-23):** `UShootdodgeComponent::CancelSlowMotion`,
    called first by `DoToggleFocus` and by `DoShootdodge` while
    `IsDodging()`, ends the slow motion instead (the dive's own via
    `EndFreeFocus`, or a Focus that was already on via `StopFocus`; the
    hold-on-empty is released); the dive carries on at full speed. With none
    running, the Focus key toggles the player's own Focus as usual and the
    dive key does nothing (`TryStart` refuses mid-dive). Landing's
    `EndSlowMotion` is a no-op after a cancel.
  - `TakeOff` begins it; `NotifyLanded` / `Finish` end it.
- **Get-up rules:**
  - `IsGettingUp()`: `DoFire` returns early (held fire goes through
    `DoFire`).
  - `RequestGetUp(bool bThenReload)`: `NotifyMoveInput` forwards to it.
  - *(Superseded 2026-10-14 by the prone reload: `DoReload` now reloads on
    the floor while `IsProne()`, and returns without reloading anywhere else
    in the dive.)* `DoReload` while `IsDodging()` calls `RequestGetUp(true)`
    and returns.
  - `Finish()` sets the phase to None first, then runs the queued reload via
    `AProjectBopisCharacter::ReloadAfterShootdodge()` (→ `DoReload`), so it
    can't re-queue.
  - An empty-magazine auto-reload while prone also gets you up (it goes
    through `DoReload`). *(Superseded the same way: it reloads prone.)*
- **Bloom** *(superseded 2026-10-15 — now `FocusSpreadMultiplier` /
  `GetSpreadMultiplier()`, applied in `AWeaponBase::GetCurrentSpread()`)*:
  `UFocusComponent::FocusMaxBloomMultiplier` (default 1, 0..1).
  - `GetBloomMultiplier()` returns it while active, otherwise 1.
  - `AWeaponBase::GetCurrentBloom()` (moved out of line) returns raw bloom ×
    the holder's multiplier, found with `FindComponentByClass`. It's used by
    `Fire`'s spread lerp and by the reticle.
  - Raw bloom still builds and decays during Focus.
  - Covers manual Focus and the dive (free Focus counts as active).
- **Camera:** while the phase isn't None or GettingUp, the boom eases to
  `ShootdodgeCameraHeight` (−60), `ShootdodgeArmLength` (300) and
  `ShootdodgeSocketOffset` (0, 50, 0), via `UpdateCameraTransition`.
- **User-tuned play rates:** Start 1.5, Loop 1, Land 1.5, Prone 1, Getup 3.

**Assets (`/Game/ThirdPerson/`):**
- `BS_Dodge_Start` / `BS_Dodge_Loop` / `BS_Dodge_End`: 1D, Direction
  −180..180, 9 samples (±180 both Backward); only Loop loops.
- `BS_Shootdodge_Aim`: the prone pose, 2D. X = dive direction, Y = aim pitch;
  27 poses. Weight interpolation set to 0.
- `ABP_Player`:
  - a user-built Shootdodge state machine (Start / Loop / Land / Prone, Always
    Reset on Entry), behind Blend Poses by bool `bShootdodging` (Reset Child
    on Activation);
  - each state's blend space takes X ← `ShootdodgeDirection`, PlayRate ←
    `ShootdodgePlayRate`, StartPosition ← `ShootdodgeStartPosition`; Prone's
    Y ← `ShootdodgeAimPitch`;
  - `DeathSlot` sits after it, for the get-up.

**Gotchas:**
- **A blend space written through the bridge doesn't build its sample grid**
  until it's opened, edited and saved in the editor. Until then it plays
  sample 0 only, so every dive started "forward".
- **A duplicated blend space keeps `TargetWeightInterpolationSpeedPerSec`.**
  `BS_Shootdodge_Aim` had 5, which lagged the pose; set it to 0.
- `ABP_Player` also runs on every enemy: a debug Print String in it fires per
  character (misread values came from enemies, not the player).
- The bridge can read state machine graphs but not create nodes inside
  states, and it can't see AnimBP compile errors.

**Step 6, recoil in the dive (2026-10-11, user-confirmed in PIE):**
- **Cause:** the Shootdodge state machine fed Blend Poses by bool's True pin
  directly, so the normal chain's recoil nodes never ran while dodging.
- **Fix (bridge):** the shootdodge branch has its own recoil:
  Shootdodge → Local to Component → Modify Bone `spine_05` / `lowerarm_r` /
  `lowerarm_l` (copies of the main chain's: additive, bone space, −6° / 20° /
  20°; alphas ← `SpineRecoilAlpha` / `ArmRecoilAlpha` /
  `OffhandArmRecoilAlpha`) → Component to Local → True.
  - The new nodes are `ModifyBone_6–8`, `LocalToComponentSpace_3` and
    `ComponentToLocalSpace_3`.
- The fire montage is deliberately left out: its upper body is the standing
  hip-fire pose.
- **Bridge gotcha:** a Transform (Modify) Bone created through the bridge
  exposes Translation/Rotation/Scale as pins. An unconnected pin overrides the
  node's value with 0. Hiding the pins (copying `showPinForProperties`) writes
  the pin defaults back into the node, so **set the rotation after hiding the
  pins**.

**Step 7, legs through the floor (2026-10-11, user: "looks ok for now"):**
- **Cause:** `BS_Shootdodge_Aim` blends each bone's local rotation. Between
  dissimilar lying-down poses that averaging sinks the legs: knees between Fwd
  and Fwd_Left/Right, legs lifting or feet sinking between Right/Left and
  Bwd_Right/Left. The forward landing clip itself also sinks the legs.
- **Fix 1, hold the pose, then transition**
  (`UProjectBopisAnimInstance::UpdateProneDirection`):
  - Prone's blend space X reads **`ProneBlendDirection`** instead of
    `ShootdodgeDirection`.
  - Front span (<45°): holds Fwd_Left/Right, swapping to Fwd within
    `ProneForwardSnapAngle` (10°).
  - Back-side span (90–135°): holds Bwd_Right/Left, swapping to Right/Left
    within `ProneSideSnapAngle` (22.5°).
  - `ProneForwardSnapHysteresis` (5°) applies to both.
  - Elsewhere the pose follows the direction.
  - The pose eases at `PronePoseSwapSpeed` (5) along the shorter arc,
    `NormalizeAxis` (easing the raw number across ±180° swept the pose
    through the front).
  - `ProneBodyTurn` turns `root` by the difference, so the body still lies
    along the dive. `ProneSpineCounterTurn` turns `spine_01` and `spine_03`
    back by half each, so the gun still points at the aim.
- **Fix 2, mid-swap leg fix** (`UpdateProneFeet`):
  - Weight `ProneFootIKAlpha = |sin 4θ|` of `ProneBlendDirection`, in those
    two spans only. It's 0 on every authored pose and peaks halfway, so held
    poses are untouched. Eased at 10.
  - Front: the pelvis lifts (`ProneHipLift`) by the lower knee's shortfall
    under `ProneKneeClearance` (7). The user accepts a torso lift
    mid-transition.
  - Both spans: foot IK targets = animated foot + max(hip lift, the foot's own
    shortfall under `ProneFootClearance` 10). Feet are only raised, never
    pulled down.
  - **Feedback-free reads:** Copy Bones write `foot_*` → `ik_foot_*` and
    `calf_*` → the spare `ik_hand_*` before the fix. Those bones hang off the
    root, so C++ reads the legs as animated.
    - `ik_hand_l/r` are free on the shootdodge branch: the hand-grip IK only
      lives on the normal branch, which rebuilds them.
- **Fix 3, physics legs on landing**
  (`ABopisCharacterBase::SimulateLegs` / `EndSimulatedLegs`):
  - `NotifyLanded` puts `thigh_l/r` and below on physics with world-space
    physical-animation motors (`LandingLegHoldStrength` 2000), and turns on
    mesh physics collision. The floor pushes back on sunk legs.
  - `EnterProne` (and `Finish`) fade the legs back over
    `LandingLegBlendOutTime` (0.25 s).
  - It doesn't switch mesh collision off underneath a running hit reaction,
    or the reverse.
  - Settings: `bLandingLegPhysics` and the other options are on the
    Shootdodge component (*Landing Legs*).
- **Shootdodge branch now:** SM → L2C → twist ×3 → recoil ×3 → Copy Bones ×4 →
  pelvis lift → Two Bone IK foot_l/r (effector component space, joint target
  calf bone space, no effector rotation) → C2L → True.
- **Tried and dropped (don't retry):**
  - Mesh-space blending on the blend space: no effect. It's still on, and
    harmless.
  - Always-on foot IK: it bent the authored poses.
  - A pelvis lift everywhere: the body floated. It also probably fed back on
    itself, because it read the rendered knee.
  - Knee pull-back from the rendered knee: it hunted and jittered.
  - An exact knee solve (bisection over the IK geometry): still jittered.
  - An inertialized pose swap: it snapped. The Blend Poses by bool request
    never reached the Inertialization node, or the setup was off; not
    pursued.
  - Physics legs through all of prone, or weighted across the front span:
    too much jitter.
  - Foot planting on the back poses: didn't work, and the back turned out not
    to be the problem span.
- **Bridge gotchas:**
  - Nodes can't be created inside a state, and an existing getter's variable
    can't be repointed. The user rewires state internals.
  - The rebuild script's editor close saves dirty assets. Bridge-built graph
    changes survive it, but so does anything half-done.

**Step 8, wind-up (2026-10-11/12, user: "all sorted"):**
- **Design (user):** Max Payne 3's step into the leap.
  - It's an extra animation **before** the shootdodge, not part of it: no
    Focus spent, no slow motion, no launch until it ends. The dive itself is
    unchanged.
  - It plays **only when diving from a held aim** (`IsAiming()`, the aim
    button). Otherwise the dive goes on the press.
  - The run keeps going and slows gradually.
  - No firing, reload, weapon switch or jump during it.
- **Clips:** the first `WindUpLength` (0.2 s) of a Lyra dash, as a dynamic
  montage in `DeathSlot` at `WindUpPlayRate`.
  - Forward and its diagonals: `WindUpForward` (the user set
    `Unarmed/Jump/MM_Dash`).
  - Right and Back-Right: `WindUpRight`. The user made `MM_Dash_LeftMirrored`
    with an animation modifier.
  - Left and Back-Left: `WindUpLeft` (`MM_Dash_Left`).
  - Straight back, the Backward octant within 22.5°: `WindUpBackward`
    (`MM_Dash_Backward`).
  - A missing clip dives straight away.
- **Code (`UShootdodgeComponent`):**
  - `EShootdodgePhase::WindUp` is added **last**, so the AnimBP's enum
    comparisons don't shift.
  - `TryStart` runs the checks, sets animation-driven rotation, then
    `BeginWindUp` or `Launch`.
  - `Launch` holds what `TryStart` used to do after its checks:
    `SpendMeter`, stop movement, `DiveYaw` from the camera **at launch**, then
    `TakeOff`.
  - **During the wind-up:**
    - the body eases toward the aim, as in the dive;
    - root motion is ignored (`SetRootMotionMode`, restored at launch);
    - the run bleeds off at `WindUpDeceleration` (800 cm/s²), with braking
      friction off, restored at launch. Without this, ignored movement input
      let the normal braking stop the character dead.
  - **At launch:** `Montage_Stop(WindUpBlendOutTime 0.08)`.
  - **`IsWindingUp()`** stays true until the wind-up montage is fully blended
    out (the tick clears `WindUpMontage` once `!Montage_IsActive`).
    - Slow motion starts at launch, so a 0.15 s blend-out ran about 0.5 s of
      real time with the dash still showing while bullets flew.
    - It guards `DoFire`, `DoJumpStart` and `DoSelectWeaponSlot`. Reload is
      already blocked, because a reload press outside prone does nothing.
  - The anim instance's `bShootdodging` and the dive camera both exclude
    `WindUp`.
- **Tried and dropped:** playing the Start clips' own skipped lead-in
  (0..`StartClipOffset`) as a push-off. The user wanted the Lyra dash's
  running wind-up; the Start clips have no running start.

**Aim correction (2026-10-12, user: "looks good"):**
- **Problem:** the dive and prone clips aim where they were authored, while
  the shots go to the crosshair.
- **Fix:** `UProjectBopisAnimInstance::UpdateShootdodgeAimCorrection`, active
  only while `bShootdodging`.
  - Traces the camera view to the crosshair target (`GetPlayerViewPoint`, out
    to the weapon's max range; it ignores the character and the weapon).
  - Compares the barrel (the `Muzzle` socket's X axis, from the new
    `AWeaponBase::GetMuzzleTransform`, main-hand mesh) with the direction to
    the target, in mesh space.
  - **Computed fresh each frame:** take the measured gun direction, remove the
    correction currently applied (`Applied.UnrotateVector(gun)`), and use
    `FindBetweenNormals(pose gun, wanted)` as the target.
    - The first version accumulated instead (`FindBetween(gun, wanted) ×
      current`). Roll about the barrel is invisible to aiming, so it piled up
      and twisted the torso, head and dual left wrist (2026-10-12, fixed).
    - The head and the off-hand arm use the same fresh measure.
  - Capped at `AimCorrectionMaxAngle` (70°), slerped at `AimCorrectionSpeed`
    (12), and eased back to identity outside the dive.
  - Output: `ShootdodgeAimCorrection`, half the total, applied to **both**
    `spine_03` and `spine_05` (Modify Bones 13/14, additive, component space).
    They sit after the twist nodes and before the recoil.
  - It needs no per-weapon aim poses, so it should carry over to other weapons.
- **Assumption confirmed in Play mode:** the pistol's `Muzzle` socket X axis
  runs down the barrel. Other weapon meshes need the same check.

**Long guns and duals (2026-10-12, user: "looks good"):**
- **Gate:** `bPistolsOnly` on the component (default off), so every weapon
  can dive. There are no long-gun dive clips; the pistol dive is reused.
- **Long guns:**
  - **Arm hold:** a Layered Blend per Bone (`clavicle_l` + `clavicle_r`, local
    space) over the dive SM with `MM_Rifle_Idle_Hipfire`, weight
    `ShootdodgeLongGunAlpha`.
  - **Left hand:** Two Bone IK `hand_l`, effector in **`hand_r` bone space**
    at `LeftHandGripLocation` (the standing grip offset; it moves with the gun,
    no lag), joint target `lowerarm_l`. Alpha `ShootdodgeLeftHandAlpha`.
  - **Aim split:** the rifle hold needs far more lift than the pistol arms;
    putting it all on the spine bent the back.
    - Each frame: `Whole` = the fresh turn from the gun with (Arm × Chest)
      removed; swing/twist about up.
    - The chest gets clamp(tilt, `LongGunMaxPitch` 20°) × clamp(yaw,
      `LongGunMaxYaw` 35°) on `spine_04/05`.
    - The arms get exactly the rest (`Whole × Chest⁻¹`, capped
      `LongGunArmMaxAngle` 60°) on `upperarm_l/r`.
    - A straight split, because an earlier version that switched the arms on
      at the chest limit jittered.
    - Lying back, a turn about the vertical is a sideways bend, hence the yaw
      cap.
  - **Head look:** `neck_01/head` (half each) turn the head's forward toward
    the target, capped `HeadLookMaxAngle` 60°. The head's forward is from the
    reference pose (`FAnimationRuntime::GetComponentSpaceTransformRefPose`;
    mesh +Y).
  - Pistols keep `spine_03/05`. The outputs cross-fade by
    `ShootdodgeLongGunAlpha`.
- **Duals:**
  - **Left arm:** the dive clips are two-handed, which clasped the left gun to
    the right one. A Layered Blend per Bone (`clavicle_l`) now takes
    `MM_Pistol_Idle_Hipfire` → Mirror (`MDT_Mannequin`), weight
    `ShootdodgeDualAlpha`.
  - **Left gun aim:** its own self-correcting aim on `upperarm_l` from the
    off-hand muzzle (`GetMuzzleTransform(true)`), capped `OffhandAimMaxAngle`
    60°.
- **Back-pose gun lift (pistols and duals):** the back poses held the guns at
  the hips, between the legs.
  - Both upper arms rotate by +θ, and both hands by −θ, about (gun × up), so
    the guns rise without changing aim.
  - θ = `BackGunLiftAngle` (35°) × clamp((|dir| − 90)/45), eased.
  - The nodes sit right after the twist, before the corrections.
- **Shootdodge branch order now:** SM → rifle arm layer → dual left-arm layer
  → L2C → twist ×3 → lift ×4 → pistol correction (spine_03/05) → long-gun
  chest/arms/head → off-hand `upperarm_l` → recoil ×3 → long-gun left-hand
  IK (`TwoBoneIK_3`) → leg-fix Copy Bones → pelvis → foot IK ×2 → C2L.
- **Left-hand slide, so the hand reaches (2026-10-30; tested, user: "not
  perfect but serviceable").** User: in the back poses and those next to
  them, dive and prone, the left hand fell short of `LeftHandGrip` on long
  guns.
  - **Cause:** the arm turns and the back lift turn each upper arm about its
    own shoulder. The gun rides the right hand, so off the shoulder line the
    grip drifts further from the left shoulder than the arm stretches. The
    IK then points the arm straight and stops short.
  - **First fix, dropped (don't retry):** pulling the gun in toward the left
    shoulder (a Two Bone IK on `hand_r`). In those poses the shoulder is
    toward the head, so the stock went through the head (user, same day).
    Moving the gun to meet the hand has that risk in general.
  - **Fix:** `UpdateShootdodgeLeftHandSlide`. The gun stays put; the left
    hand's target slides back along the barrel (the muzzle's X axis, in
    `hand_r`'s space) toward the receiver until it's in reach.
    - Reach = the left arm's two reference bone lengths minus
      `LeftHandReachMargin` (3 cm, keeps an elbow bend).
    - The slide is the smaller root of |shoulder→grip − t·barrel| = reach;
      if the barrel line never comes within reach, its closest point. Capped
      at `LeftHandMaxSlide` (15 cm, keeps clear of the right hand), scaled by
      `ShootdodgeLeftHandAlpha`, eased at `AimCorrectionSpeed`.
    - Only the left arm moves, so neither the shoulder nor the grip depends
      on it: no last-frame correction needed.
  - **AnimGraph:** `TwoBoneIK_3`'s effector reads
    **`ShootdodgeLeftHandGripLocation`** (the slid grip) instead of
    `LeftHandGripLocation`. The standing IK still reads the real grip.
- **Open:** looking down through the legs on back dives. The lift seemed
  enough; a camera pitch clamp for back dives was proposed but not built.
  The wind-up still shows the dash's empty-handed arms with long guns.

**Capsules (2026-10-13, user: "will work for now"):**
- **Main capsule:** `ShrinkCapsule` at `TakeOff` brings it to
  `DiveCapsuleHalfHeight` (35).
  - The bottom stays put: actor down by the difference, mesh relative +Z by
    the same. The camera is re-derived from the capsule size every frame.
  - `RestoreCapsule` runs on `RequestGetUp`: an `OverlapBlockingTestByChannel`
    with the full capsule. If blocked, the get-up (and a reload-to-stand
    press) is refused and the body stays down. `Finish` also tries it.
- **Body shape (queries only, no component):** `GetBodyShape` gives a capsule
  laid flat along `DiveYaw`, centred on the actor, resting on the main
  capsule's bottom (`BodyCapsuleRadius` 18, `BodyCapsuleHalfLength` 90).
  **2026-10-21:** shaped from the body each frame instead: laid along feet→head
  (flattened), spanning the furthest of feet, head, hands and the muzzle along
  that line + `BodyEndMargin` 10, so turned bodies and outstretched guns are
  covered. The fixed length is the fallback without bones. Reading bones on the game thread
  crashed ("index 71 from an array of size 0", as on 10-18): it now waits for the
  parallel evaluation first (`HandleExistingParallelEvaluationTask`) and checks
  the bone buffer isn't empty; `UpdateWeaponBlocked` does the same. **Rule: any
  game-thread read of bone/socket positions outside the anim instance waits first.**
  - The body never turns from the dive line, so it's one fixed shape until
    standing (user's call: no pose sampling, no turn checks).
  - `KeepBodyOutOfWalls`, while `IsBodyDown()`:
    - sweeps it 2 cm off the floor by this frame's horizontal move (or a
      hair, lying still);
    - skips floor-like hits (normal Z ≥ 0.7);
    - if it starts inside a wall, pushes the actor out along the normal by
      the depth, capped `BodyPushOutPerFrame` (10);
    - removes the velocity into the wall.
  - `IsBodyDown()` / `GetBodyShape()` are public and Blueprint-callable, for
    explosions, melee and AI to query later.
- **Crash, two lessons:**
  - **Never `AddTickPrerequisiteComponent` from the character movement to
    this component.** It reorders the frame so the landing's `SimulateLegs`
    (called inside the movement update) races the mesh's worker-thread anim
    evaluation. Result: an engine-only crash, "Array index out of bounds: 71
    from an array of size 0", every landing. The wall trim takes effect one
    frame late instead.
  - The first body capsule was also a runtime-created `UCapsuleComponent` with
    overlap events, moved per frame. It was rolled back too, so queries only
    from here on.

**Ledges (2026-10-13, user: "falling works"):**
- `FallOffEdge` runs if the movement is falling during Land or Prone:
  - restores the walking braking first, so the next landing saves the real
    values (otherwise `Finish` would restore the slide's 800/friction 0 and
    leave movement slippery);
  - sets the air braking to `DiveAirBraking` (the slide's speed carries on);
  - gravity stays normal;
  - eases off the landing physics legs;
  - sets Phase = Loop.
- `NotifyLanded` (airborne = Start/Loop) then runs a full second landing.
- **AnimBP (user):** Land → Loop and Prone → Loop transitions in the
  Shootdodge state machine, rule `ShootdodgePhase == Loop`.

**Aim pitch clamp (2026-10-13, user request, Max Payne style):**
- The poses follow the aim up and down only within `ShootdodgeAimPitchMin` /
  `ShootdodgeAimPitchMax` (−35° / +45° from level).
- `ClampElevation` applies to the wanted direction for the right gun, the
  left gun and the head, and `ShootdodgeAimPitch` (the prone blend space's Y)
  is clamped too.
- Shots are unaffected: `FireEquippedWeapon` fires from the muzzle to the
  crosshair's aim point.
- This likely covers "looking down through the legs" on back dives as well.

**Follow-ups (2026-10-13, user-tuned, "works"):**
- **Pitch limits split:**
  - pistols/duals: `ShootdodgeAimPitchMin/Max` (user: −15/45);
  - long guns: `LongGunAimPitchMin/Max`;
  - picked by `AimPitchMin()/AimPitchMax()` on `bIsPistolHold`.
  - Tune on the ABP's Class Defaults: Preview-window edits aren't saved.
- **Back-pose lift, extended:**
  - Long guns use their own `LongGunBackLiftAngle`. The left hand follows the
    grip through its IK after the lift.
  - The duals' left arm lifts `BackOffhandExtraLift` further, about its own
    gun (`ShootdodgeArmLiftL` / `ShootdodgeHandCounterLiftL`, on the
    `upperarm_l`/`hand_l` lift nodes). Its one-handed hold sat lower and
    clipped the legs.

**Next:** the shootdodge list is done. Open extra: the long-gun wind-up
showing empty-handed dash arms.

#### Refinements (2026-10-17)

**Flight limbs on physics:** the legs (`thigh_l/r` and below) go on
physics from take-off to landing, using the landing legs' `SimulateLegs`
machinery. Settings are under *Shootdodge|Flight Legs*.
- **Firm, then loose:** `FlightLegStartHoldStrength` 6000 at take-off eases
  to `FlightLegHoldStrength` 800 over the Start phase
  (`ABopisCharacterBase::SetLegHoldStrength`, re-applied each tick). The firm
  start stops legs caught mid-stride from flopping into a split. The user:
  "there are some positions in the walk anim where if I trigger the
  shootdodge, he flops with the leg split".
- **Landing:** the legs firm up to `LandingLegHoldStrength`. `FallOffEdge`
  goes back to the flight strength.
- **One-handed pistol, left arm (`bFlightLeftArmPhysics`):** `upperarm_l` and
  below join the legs, easing from `FlightArmStartHoldStrength` 3000 to
  `FlightArmHoldStrength` 150. The motors pull toward the clip's two-handed
  clasp, so the flight strength stays low. `FreesLeftArm()` checks for
  `PistolOneHanded`.
- **Base-class plumbing:**
  - `SimulateLegs(Hold, bWithLeftArm, ArmHold)` keeps the limb roots in
    `SimulatedLimbs`, and the fade and stop loop over them
    (`StartLimb`/`StopLimb`).
  - `EndHitReactions` resets everything below `spine_01`, so it puts a loose
    dive arm straight back on.
- **Tried and dropped (don't retry):**
  - **Hips on physics:** the pelvis is the root body, so the torso has to be
    handed back to the animation, and the waist seams. User: "I dont think we
    can do that".
  - **Late start at the clip's push-off frame**, for back dives: the physics
    came on mid-swing and the legs twitched. The user opened the legs in the
    back-dive Start clip (`anim_Dodge_Start_Bwd_P`) instead. The firm motors
    follow the authored opening.

**The Start state runs on a Blend Space Evaluator:** a Blend Space Player
reads its `StartPosition` only when the state initializes, and at that
moment it still has the value from its last update.
- **The bug this caused:** every dive started from the previous dive's start
  point, and the first from the `NativeInitializeAnimation` seed. Before
  back dives got their own offset, every dive used the same one, so it never
  showed. Found with a temporary per-frame log (since removed).
- **The fix:** `BS_Dodge_Start` is now an evaluator in the Start state. Its X
  comes from `ShootdodgeDirection`; its **Normalized Time** comes from
  `ShootdodgeStartTime` (`UShootdodgeComponent::GetStartNormalizedTime()`:
  from `PhaseStartPosition` to 1 over the Start phase, then held at 1).
  Teleport To Normalized Time is on, so skipped frames fire no notifies.
  **Loop is off**, or the held 1.0 wraps to frame 0 during the blend into the
  Loop.
- **Land still uses a player**, reading `ShootdodgeStartPosition`, so the seed
  (`GetRestStartPosition`) stays for it.

**Back dives play their push-off:** `BackStartOffset` (Backward and its
diagonals, from any stance) replaces `StartOffset`/`StartClipOffset` for
those dives. The user set it to **0**: the whole crouch and push-off. Before,
the 0.4 s default cut the jump and he seemed to float off the ground.

**Jog dives jump forward, then spin:**
- **From a jog** (gun lowered, `bFromJog` at the press), with the body facing
  within `JogForwardStartMaxAngle` 90° of the dive, the Start is the
  **forward** clip. It plays at the forward offset, along the run.
- **The hold:** for `ForwardJumpHoldTime` 0.1 s, the body keeps its facing
  (`IsHoldingForwardJump`, which skips the face-aim turn) and the blend spaces
  get 0°.
- **After the hold:** the body turns to the aim, and `ShootdodgeDirection`
  eases from 0° to the live direction at the anim instance's
  `ShootdodgeDirectionCatchUpRate` 720°/s. Only after a forward jump
  (`EasesAnimDirection`); every other dive follows the live direction
  outright, as before.
- **A jog reversal** (facing more than 90° off) gets the real direction's
  Start.
- **Tried and dropped:**
  - turn-to-run before strafe back dives, then with a jog delay;
  - a back-dive wind-up from the strafe stance;
  - an inertialized locomotion→dive blend (B; it broke nothing, but wasn't
    needed);
  - a two-evaluator crossfade in place of the direction ease. The user
    preferred the ease.

**Camera on capsule resizes:** the boom height is re-applied the moment the
capsule changes (`AProjectBopisCharacter::ApplyCameraHeight`, called from
`OnStartCrouch`/`OnEndCrouch` and from `ShrinkCapsule`/`RestoreCapsule`), as
well as each tick. Both resizes happen after the character's tick, so the
camera used to show one frame at the old height: a flicker going from a
crouch into a dive.

#### Original plan (pre-asset)

An asset exists: a **two-handed pistol shootdodge that lands prone, with a
prone turn-in-place**. That is the full Max Payne loop — dive directionally,
land, reacquire, keep firing, get up.

**Adapting it to other weapons.** The dive's lower body and spine are
weapon-agnostic; only the arms differ.
- **Dual pistols** — the same mirror rig as the standing pose. Build it once,
  it serves both.
- **Rifles** — the **left-hand IK backlog item** (Two Bone IK onto the weapon
  foregrip) does most of the work: weapon stays on `hand_r` and follows the
  dive, left hand IKs to the foregrip. No rifle dive needs authoring. It won't
  be perfect — a pistol dive extends the arms further than a rifle grip wants
  — but a dive is the most forgiving place in the game for an approximate
  pose: one second, moving camera, and under slow-motion the player is
  watching the spectacle, not the elbow.

**Keying:** `TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> DodgeMontages` on
the character — same shape and lookup as `FireMontages`/`ReloadMontages`.
Because those already use "only play if a montage was found", **an empty
Rifle entry means rifles simply don't dodge, with no special-case code.**
Worth considering as a deliberate choice rather than a fallback: it reinforces
*weapons dictate playstyle* (pistols move-and-gun, rifles stand-and-fight) and
is honest about where the animation looks good.

**Directional dodge only makes sense while aiming.** In the aim state yaw is
locked to the camera and the character strafes, so "left" is unambiguous and
maps onto the strafe input already driving movement. In free-run the character
orients to its own velocity, so direction has no stable meaning. Rule:
**directional while aiming, forward-only or disabled while free-running** —
which also halves what the animation set must cover.

Before planning further, check the asset for: **root motion** (interacts with
the rotation-mode toggling), and **whether the right arm crosses the body**
(the one failure mode of the mirror trick — mirrored frames can clip the
torso).

### Dodge roll and the moves around it (2026-10-14 / 15)

**The user's ask (2026-10-14):** "more moves for the player", starting with a
dodge roll. Choices: the **Roll** animation set, its **own key** (`IA_Roll`),
**evasive** (enemies' ×`EvadingHitMultiplier`), **no firing** during it,
**no Focus cost**. All compiled; the kneel, the quick aim turn and crouch turns
are not yet playtested.

**`URollComponent`** (`Gameplay/RollComponent.h/.cpp`, on the player):
- **`TryRoll`** (from `DoRoll`): on the ground, not rolling, off `Cooldown`
  0.25 s, not dead, not in a shootdodge. Crouch doesn't block it.
  - Direction: 8-way from the movement input relative to the camera
    (`PickDirection`, the shootdodge's `EShootdodgeDirection` octants; no
    input = forward).
  - **The body squares up to the camera first** (`SetActorRotation` to the
    control yaw): the clips are picked camera-relative but play
    body-relative. *(User: "its rolling relative to the character front
    direction".)*
  - Plays a random clip from `Animations[direction].Clips` as a dynamic
    montage on **`DeathSlot`** (full body), `PlayRate` 1, blend 0.1 in / 0.2
    out. Root motion carries it; `SetAnimationDrivenRotation(true)` so
    turning the camera doesn't steer it.
- **`TickComponent`, in order:**
  1. **Roll Focus:** at `RollFocusStartAt` 0.3 of the clip, a free Focus
     (`BeginFreeFocus`, no cost) for `RollFocusDuration` **1 real second**
     (`FApp::GetDeltaTime`), once per roll; it runs its course even past the
     roll. *(User: "you cant shoot because you are in a roll, but you can line
     up shots".)* Skipped if the player's own Focus is on.
  2. **Kneel cut-in:** the stick let go (`!IsPushingStick()`) at or after
     `CrouchOutAfter` 0.5 →
     `EndRoll`, `StartPostRollCrouch`, then `Montage_Stop(CrouchOutBlendTime
     0.15)` — in that order, so the roll blends out into a body that's already
     crouched (see the kneel).
  3. **Move-out:** movement input at `MoveOutAfter` 0.6 → `Montage_Stop
     (MoveOutBlendTime 0.15)`; with `bCarryMomentum` the velocity is set to
     full run speed the way the input points. *(User: "I need to be able to
     move immediately after the roll".)*
  4. **Played out:** ends as the blend-out starts.
- **`Cancel`** (death): stops the montage at once, ends the roll's Focus.
- **Fire delay after a roll (2026-10-28).** User: "the roll transitions too
  quickly to shooting, theres a couple of frames where he shoots the ground".
  - `EndRoll` (every ending: kneel cut-in, move-out, played out, `Cancel`) sets
    `FireDelayLeft = FireDelayAfterRoll` (0.2 s, Roll component, *Roll*).
  - It counts down in game time, so it stretches with the roll's slow motion
    as the aim-pose blend does.
  - `IsBlockingFire()` = `IsRolling() || FireDelayLeft > 0`; `DoFire` checks
    it in place of `IsRolling()`. A trigger held through the roll fires the
    moment the window ends.
  - Tested; the user tuned the value on the player Blueprint's Roll
    component (the code default stays 0.2).
- **Guards** on the character while `IsRolling()`: fire, jump, weapon select,
  reload, crouch update, shootdodge. `DoRoll` itself clears a kneel and
  uncrouches first.
- **One button for roll and crouch (2026-10-28).** User: crouch and roll on
  the same button — "If the player has no (use a threshold) input crouch,
  otherwise roll in the input direction". `DoRoll` checks `IsPushingStick()`
  (`GetMovePush() >= RollInputThreshold` 0.3); below it, it calls
  `DoCrouchStart` instead.
  - `GetMovePush()` reads `MoveAction`'s live Enhanced Input value: the stick's
    magnitude after the IMC dead zone, clamped to 1, with WASD as a full push.
  - Gamepad: map Roll to one button; crouch can leave the pad. Keyboard keeps
    its crouch key, and the roll key with no WASD crouches too.
  - This assumes toggle crouch (`bCrouchIsToggle`, the default). The roll
    action has no Completed binding for hold mode.

**Evasion linger** (`EvadeLingerTime` 2 s, `Combat|Evasion`):
`IsEvading()` = `IsEvadingNow()` (the dive's flight or a roll) **or** within
2 s of the last evading frame (`LastEvadingTime`, stamped in Tick). So a
landed dive and a finished roll stay evasive for 2 s. *(User: "Give a
timewindow where the effect of the accuracy reduction is maintained".)*

**The kneel — Vanquish's roll into a crouch** (character, `Combat|Roll`):
- **Trigger (2026-10-28):** let go of the stick during the roll. At or after
  `CrouchOutAfter`, with the stick under `RollInputThreshold`,
  `URollComponent` cuts into the kneel. Still pushed, the roll runs out at
  `MoveOutAfter`.
  - **Why:** on a controller, holding the roll button (a right-hand button)
    meant giving up the aim stick. User: "You cant use any inputs on the
    right side of the controller because you need to aim"; "no input kneel
    was what I was thinking too".
  - **History:** first built as "fire held as the roll ends, kneel for
    2 s", then "hold the roll button" (2026-10-15).
- **On/off:** `bPostRollCrouch`. The cut-in checks `CanPostRollCrouch()`
  (`bPostRollCrouch` and alive), so with it off a held roll plays out
  normally instead of being cut short (2026-10-15).
- **`StartPostRollCrouch`:** with `bPostRollCrouch`, sets
  `bPostRollCrouching` and calls `Crouch()` **at once** — waiting for the next
  `UpdateCrouch` let the roll blend into the standing pose first (the "stands
  up, then crouches" hitch).
- **Latched (2026-10-28):** down with no button held, until one of:
  - the stick: `DoMove`, once the slide has settled (speed under
    `PostRollStandSpeed` 50 cm/s) and the push is past the threshold;
  - the crouch key: `DoCrouchStart`, so the shared button with no stick
    stands up;
  - another roll: `DoRoll`, the button with the stick pushed.
  - `UpdateCrouch` just keeps the character crouched while
    `bPostRollCrouching`.
  - `IsRollHeld()` / `IsInputHeld()` were removed, replaced by
    `GetMovePush()` / `IsPushingStick()`.
- **`bPostRollCrouchHoldsPosition`:** the stick doesn't steer the slide; once
  settled, a push stands up and moves off.
- **The dive from a kneel** is refused while crouched (`TryStart`), so the
  player stands first. A one-press "stand and dive" was offered and is
  undecided.
- **Camping heat:** *(revised 2026-10-17)* the clock no longer pauses for the
  kneel. It waits only **while evading** (`IsEvading()`: a dive or roll and
  its `EvadeLingerTime` linger), then runs as normal — knelt, crouched or
  standing. User: "After the linger, regardless if you are crouched or not.
  Build up camp as per the setting." (Before, a kneel never built heat, so it
  was never punished.) The user set `CampGraceTime` **1** and
  `CampTimeToFullHeat` **2** on `BP_PlayerCharacter`: 100% 3 s after stopping,
  5 s after a roll ends.
- **Evasion:** only the 2 s linger from the roll's end.
- **Blend tuning (no code):** `CrouchOutAfter` on the roll frame closest to a
  kneel; `CrouchOutBlendTime` ~0.2–0.3; the AnimBP's stand→crouch transition.

**Crouch combat stance** (2026-10-15, `bCrouchCombatStance`, category
*Crouch*, on by default): crouched (the kneel included), Tick keeps
`TimeUntilWeaponLowered` at `LowerWeaponDelay`, so the weapon stays raised —
the same Aiming stance as the aim button (body locked to the camera, feet
turning in place), with the hip-fire pose and no aim zoom. The camera eases
down by **`CrouchCameraOffset` −40 cm** (was 0; only applied in the stance).
Standing up, the gun lowers after `LowerWeaponDelay` (C++ 1.5 s; the user set
**4 s** on `BP_PlayerCharacter`, 2026-10-15, so the gun stays up through
corner peeks). Off: the old crouch.

**Reloading** (2026-10-14):
- **Auto-reload** (`bAutoReload`, `AutoReloadDelay` 0.2 s): an empty gun
  reloads by itself once the player is free to (standing or prone, not
  mid-dive or mid-roll, not equipping) — `UpdateAutoReload`, through
  `DoReload`.
- ~~**Reloading ends Focus** (`bStopFocusOnReload`)~~: removed 2026-10-30;
  reloading now speeds up in Focus instead (see *Focus reload speed*,
  below).
- **Focus reload speed (2026-10-30; tested, user: "tested, works").** User: "When
  on focus, your reload speed is accelerated. When in the middle of the
  reload and you get off focus, it should go back to normal speed from that
  frame... both ways."
  - `AProjectBopisCharacter::GetReloadSpeed()`: `AirReloadSpeed` (3) in a
    dive's flight, else `FocusReloadSpeed` (3) while `IsFocusActive()` (any
    slow motion: the player's own, a kill's, a roll's), else 1. Focus runs
    the world at 0.3, so 3 is roughly a normal reload in real time.
  - `DoReload` starts at that speed; `UpdateReloadSpeed` (Tick, player
    only) re-picks it every frame and, on a change, calls
    `AWeaponBase::SetReloadSpeed` and `ABopisCharacterBase::SetReloadPlayRate`.
  - **`SetReloadSpeed`:** a timer can't change pace, so it restarts with the
    remaining time × old/new speed, same callback (`FinishReload` or
    `LoadRound`). Later shell cycles use the new speed. Floor 0.001 s (a zero
    rate clears a timer).
  - **`ReloadCycleStart`** keeps `GetReloadProgress` continuous across the
    restart: progress = start + (1 − start) × elapsed/rate. It's reset on
    `Reload` and on each new shell cycle. The roll's keep check reads it.
  - **`SetReloadPlayRate`:** `Montage_SetPlayRate` on `ActiveReloadMontage`
    and the duals' off-hand montage, and updates `ActiveReloadPlayRate` for
    the per-round Loop restarts. Timer and montage scale their remaining time
    by the same factor, so they stay in step.
  - A reload started in the air carries into the landing at whatever the
    slow motion then gives (3 while it lasts, 1 once it ends).
- **Prone reload:** lying prone after a dive, `DoReload` reloads on the floor
  instead of getting up; the rest of a dive (wind-up, flight, landing,
  get-up) refuses it.
- **AnimBP wiring (bridge):** `Slot_0` (DefaultSlot) → `SaveCachedPose`
  **"UpperBodySlot"**; `UseCachedPose_1` feeds the standing upper-body layer
  (`LayeredBoneBlend_0`) as before; a new **`LayeredBoneBlend_8`** (branch
  filters `clavicle_l` / `clavicle_r`, local space) after the shootdodge
  branch's `LayeredBoneBlend_7` lays `UseCachedPose_2` over it at
  **`ProneReloadAlpha`** (the anim instance eases it 0↔1 at
  `ProneReloadBlendSpeed` 6 on `bReloadAnimating`). Output →
  `LocalToComponentSpace_3`.
  - A second `DefaultSlot` node (the first attempt) warned about duplicate
    slots and made dive fire montages show the two-handed pose; the cached
    pose replaced it.
- **No torso bend during a prone reload:** the shootdodge aim correction lets
  go while `bReloadAnimating` (it was bending the torso to point a gun that's
  down by the chest at the crosshair).
- **A held trigger doesn't break into a reload** (2026-10-15; see *Combat →
  Firing*).

**Dual shootdodge arm spread** (2026-10-15): "the shootdodge duals are mostly
blocked by the players head or body". Both guns aim at one point, so from
behind the right shoulder they converge in front of the head and chest.
- Each arm swings out to its own side of the screen by
  **`DualDiveSpreadAngle`** 20° (anim instance Class Defaults, `Shootdodge`),
  about the **camera's up** axis in component space, eased by
  `ShootdodgeDualAlpha`; the hand turns back by the same, so the gun keeps
  pointing where it did.
- Folded into the existing lift rotators: `LiftFor` composes `Spread × Lift`
  for the arm and its inverse for the hand. No AnimGraph change. Single guns
  get the identity.

**Shootdodge state machine — Inertialization (2026-10-15):** a sporadic
`No Inertialization node found for request from transition 'Land' to 'Loop'
in state machine 'Shootdodge'`. All six Shootdodge transitions are Standard
Blend (0.2 s); the machine raises the request itself, most likely on a
Land → Loop re-entry while the Loop → Land crossfade is still running (a bump
on landing). The only Inertialization node was on the locomotion branch. Fix
(bridge): **`StateMachine_0` → `Inertialization_1` → `LayeredBoneBlend_6`**.

**Tried and reverted (2026-10-15):**
- **A slide into the kneel** (`CrouchSlideTime`: the roll's speed easing to a
  stop by the foot plant). The user preferred to fix the blend instead.
- **An inertial roll-to-kneel blend** (`Montage_StopWithBlendSettings` with
  `EMontageBlendMode::Inertialization` + an Inertialization node after
  `DeathSlot`). Reverted, node removed.
- **Held roll Focus** (Focus on the meter while the roll button stayed held
  after the roll). Removed entirely.
- **Roll hold → prone slide** (the user's first idea): dropped; holding roll
  now goes into the kneel.


**Weapon pickup mid-roll (2026-10-17):** rolling over a gun (or switching
slots mid-roll) no longer cuts the roll with the equip montage. The montage
shares the roll's slot group. Instead, `PlayEquipAnimation` returns early
while `ShouldSkipEquipAnimation()` is true (virtual; the player returns
`IsRolling()`). The gun is in the hand at once, and `IsEquipAnimating()`
stays false. The user: "just switch the weapon instantly… maintain the
roll".

### Prone as a transient state

The dive lands prone, but this does **not** reverse the no-prone decision of
2026-09-25. Two different things:

- **Prone as a stance** — ruled out. Needs standing→prone transitions,
  crawling, prone locomotion, getting up from arbitrary states.
- **Prone as a post-dive state** — what the asset gives. Entered only by
  diving, exited by getting up. No crawl, no prone-walk, no manual entry. A
  fraction of the cost, and the animations came with the pack.

Stance model: **standing, crouched (toggle — stationary only since 2026-10-05,
see *Crouch*), prone (transient, dive-only).**

Landing prone is also what makes the dive *cost* something. A dive that only
evades is free; one that puts you on the floor for a second is a trade. That
comes from the animation set rather than needing to be designed in.

**The rotation gotcha.** In the aim state `bUseControllerRotationYaw` snaps
capsule yaw to the camera instantly, while a prone turn-in-place animates a
slow rotation. Run both and the capsule spins while the body lags, firing
where the body isn't pointing. **Prone must hand rotation authority to the
animation** — disable controller yaw for the duration and let root motion or
the montage drive it.

Consequence for the TPS work: the `ApplyMovementMode` helper in
[ProjectPlan.md](ProjectPlan.md) Phase 4.5 is **three states, not two** —
non-aim, aim, and prone-with-animation-authority. Cheaper to write that way
than to retrofit.

Smaller ones: the crouch half-height is almost certainly fine as the prone
capsule for a two-second transient (don't build a second capsule config unless
it visibly floats), and the spring arm will need its own length/offset near
the floor or the camera looks at concrete.

### Focus (slow motion) — built 2026-10-09
**Name:** "Focus", **not "bullet time"** — that name is trademarked (Max
Payne). Renamed the same day: code, assets and docs. Older entries in this file
and the ProgressLog still say "bullet time".

**The player's rounds fly 2x in Focus (2026-11-06; compiled, not playtested).** User:
"can we 2x the bullet speed only for the player guns when in focus mode?"
- **How:** `FireProjectile` calls `AProjectileBase::ApplyFocusSpeed` on a round the player
  fires while `IsFocusActive()`, so a dive's slow motion counts and the kill cam alone
  doesn't. It scales `Velocity` and `MaxSpeed`: the rounds' Blueprints have `MaxSpeed` equal
  to `InitialSpeed`, so the movement component would clamp the velocity straight back.
- **Tuning:** `FocusSpeedMultiplier` per round class, 2 by default. `AGrenade` sets 1, since
  an arc would carry much further. Thrown grenades don't go through `FireProjectile`.
- **Speeds:** pistols, machine pistols, revolver and shotguns 160 → 320 m/s; rifles and sniper
  480 → 960 m/s. Enemy rounds and their leading (`GetProjectileSpeed`) don't change.
- **Set when fired:** it stays if Focus ends mid-flight, and an earlier round doesn't speed up
  when Focus starts. Rounds are only drawn in slow motion, so each shows for half as long.

**Design (user):**
- toggle on **Q**;
- the world runs at **0.3×** and the **player is slowed with it** (Max Payne),
  but **aiming stays normal**;
- a **meter**: refill on kills, an optional passive-regen switch, an infinite
  switch;
- default feedback: HUD meter, screen effect, audio;
- the shootdodge comes later, as a separate feature.

**`UFocusComponent`** (`Source/ProjectBopis/Gameplay/FocusComponent`), created
on the character as `Focus`:
- **Toggling:**
  - `Toggle()` → `StartFocus()` / `StopFocus()`, `IsFocusActive()` (not
    `Activate` / `Deactivate` / `IsActive` — `UActorComponent` already has
    those).
  - It refuses to start below `MinMeterToActivate` (10), to stop flicker.
  - It switches off by itself when the meter empties.
  - `EndPlay` restores normal time.
- **Slowing:** `UGameplayStatics::SetGlobalTimeDilation(WorldTimeDilation)`. The
  player isn't compensated. Mouse look stays responsive because it's applied
  per input event, not per second.
- **Meter (real seconds):** `RealDelta = DeltaTime / GlobalTimeDilation`.
  - `MaxMeter` 100, `DrainPerSecond` 15 (≈6.7 s).
  - `bPassiveRegen` (**on** until enemies exist) at `PassiveRegenPerSecond` 5.
  - `bInfinite`.
  - `AddMeter(Amount)` / `KillRefill` 20 — Phase 5 calls it on kills.
- **Input:** `IA_Focus` (a copy of `IA_Reload`) on **Left Shift** in `IMC_Default`
  (on Q until the user moved it, 2026-11-13; Q is now unbound),
  bound by the character's `FocusAction` → `DoToggleFocus`.
- **HUD:** `UFocusWidget` (`GetMeterFraction`, `IsFocusActive`); the user's
  `WBP_Focus` progress bar sits in `WBP_PlayerHUD`.
- **Health bar (placeholder, 2026-10-14, user-confirmed):** `UHealthWidget`
  (`UI/HealthWidget.h/.cpp`, a `UPlayerHUDElementWidget`) exposes
  `GetHealthFraction()` (health ÷ max from the player's
  `UHealthComponent`; 0 with no character).
  - The user's `WBP_Health` has a red Progress Bar whose Percent is
    *bound* to it, which polls every frame. That's fine for a placeholder;
    the real HUD should update on change.
  - It sits in `WBP_PlayerHUD`.
- **Feedback:**
  - **Screen:** `FocusPostProcess`, an unbound `UPostProcessComponent` on the
    character. Defaults: saturation 0.5, vignette 0.8, scene fringe 1.5;
    tweak them on the Blueprint. Its `BlendWeight` is faded 0↔1 in **real**
    time over `FeedbackFadeTime` (0.25 s). `UFocusComponent` finds it with
    `FindComponentByClass`.
  - **Audio:** `SetGlobalPitchModulation(FocusPitch 0.6)` over the same fade,
    restored on stop and in `EndPlay`.
  - **Optional sounds** (empty — no assets yet): `EnterSound`, `ExitSound`,
    `LoopSound` (a 2D loop, faded out on stop).
- **Rename hygiene:** `[CoreRedirects]` in `DefaultEngine.ini` maps the old
  class, function and input-property names. **Don't** redirect a renamed
  *component* member onto its old subobject. Doing that made
  `BP_PlayerCharacter` keep the old `BulletTime` subobjects beside the new
  ones; the fix was reverting that Blueprint to before the feature and
  re-setting `FocusAction`.
- **What slows with it:** everything on game time — fire rate, reloads, the
  equip animation, the weapon lowering, camera blends.
- **Bullets** become visible automatically: `AProjectileBase` shows all its
  visuals below 0.9 dilation. `bKeepEffectsVisible` now defaults to **off**, so
  tracers hide too. A temporary `[BulletVis]` log confirmed every round is
  fully hidden at spawn at 1.0 dilation.
- **The user's rounds:** `BP_Cal45Bullet_Projectile` (a bullet model with a
  tracer) and `BP_RifleRound_Projectile` (faster). Both are hidden in real time
  and visible in Focus.

**Superseded:** the earlier plan to keep the player near normal speed with
`CustomTimeDilation`. The user chose a slowed player. A partial player speed-up
would be one line (`CustomTimeDilation` on the character) if ever wanted.

---

## Levels

Mostly a level-design job, but it puts one constraint on the code: the system
deciding where enemies spawn and when waves trigger **can't assume anything
about a room's layout** — no hardcoded "sniper lane" or "flank route" —
because the whole point is that the same room supports different playstyles.

Spawn points and encounter pacing should be data placed by hand using a shared
tool, not assumptions baked into game code.

**Linear levels (2026-11-07).** The user asked for a level of 30-45 minutes without
loading. The plan, taken up by the user ("take into account the section setup we were
planning"):
- **Structure.** One small persistent map, not World Partition. Each section is two
  streamed sublevels, `_Art` and `_Gameplay`. The section you're in and the ones either
  side are loaded. Whichever way you walk, crossing into a section loads the next one
  beyond it and unloads the one furthest behind.
  - **For now, one map (user, 2026-11-09):** "I would rather not have them as sublevels at
    this point if you have to add them headless everytime", "only if we can still do
    Sections 1-7 split even without sublevles". The editor bridge can only place into the
    persistent level. `Lvl_01_Slum` is one map (`flatten_sections_ue.py`); each actor
    carries its section as an actor tag, `S1`-`S7`, and keeps its folder. When streaming
    is built, a script splits the map into `_Art` / `_Gameplay` sublevels by tag.
- **Both ways, no drops (user, 2026-11-08: "We have doors now. The use of one way drops
  in the current level, I do not like").** This replaces the first plan's one-way drops,
  which kept section n−2 out of reach. Now every border is a swinging door
  (`ASwingDoor`) or a bend, and you can walk back.
  - A border door stays shut until the section behind it has loaded.
  - Unloading waits until you're a few metres past a door, so stepping back and forth
    reloads nothing.
  - A section keeps what's done when it unloads: fights finished, pickups taken,
    inspects seen. Walking back never brings the dead back. Guns dropped there aren't
    kept.
  - Nothing locks behind you; whether a door should for a story reason is the user's call.
- **Checkpoints.** A death reloads only the current section's `_Gameplay` from its
  last checkpoint, never the map.
- **Borders.** Every section border is a door or a bend, so sections that aren't
  neighbours can't see each other.
- **Not built:** streaming, checkpoints and inspects.

**First one: the missing patrolman (paper layout, 2026-11-07).** Built from the user's
scenario (lore *LEVEL SCENARIO — THE MISSING PATROLMAN*).
- **Files:** `Design Document/Linear_Slums_Layout.html` and `.json`, both written by
  `Tools/LevelGen/layout_linear_slums.mjs`. The script is the source: edit it and run
  `node Tools/LevelGen/layout_linear_slums.mjs`, never the outputs.
- **Shape (since 2026-11-12, the way back):** 7 sections, 17 fights, 71 gunmen (≤ 6 per fight),
  9 inspects (3 needed), 13 checkpoints. The route is 340 m in and 224 m back, about 20-35
  minutes on the script's time model (below). *Until 2026-11-12 it said 12 fights, 49
  gunmen, 8 inspects, 8 checkpoints and "34-48 minutes": hand guesses that ran about three
  times long (the user: the eskinita "takes 10 secons to cross").*
- **Sightlines:** the script rasterises each floor at 0.25 m and casts 1.2 m-wide lines
  from every 0.75 m. The longest in a fight space is 25.3 m; the walk-around street's
  is 25.8 m.
- **Grid:** building faces on the 1.5 m grid; partitions and openings may sit off it.
- **Revised 2026-11-08: doors and steps for the drops** (user: "only those bits", "try not
  to resize the buildings when looking for a solution"). Nothing else in the layout
  moved, and no building changed size.
  - **2→3:** a 1.1 m door in the yard wall at the eskinita's level (+1.8), then a railed
    landing (2 × 1.5 m) and steps down into the yard (2.5 m at the kit's 36°). The car is
    in view from the landing. The garage roof's back edge has to clear it, at about
    4.2 m at the wall.
  - **H4 (inside section 4):** the floor hole is now a stair in H4's back room. Two 2 m
    flights turn at a half landing at +2, and the foot faces the back door, which is the
    4→5 border. F4's third gunman holds the stair head; CP4 is just outside the door.
  - **5→6:** the bodega's back door, a 1.1 m landing, then steps down 1.8 m through the
    passage. Their foot comes through a doorway without a door (`open`) into the guard
    room. CP6 is at the foot.
  - **Sightlines:** the yard wall shortens the lines through the old drop. The longest
    in a fight space is now 24.8 m (it was 25.3); the street's is still 25.8 m.
  - **New layout data** (the generator doesn't read these yet; it only matters if it
    builds new pieces from this plan):
    - the opening kind `open`, missing from `OPEN_H` in `story_interiors.py`;
    - a stair's foot off the floor's datum (`z0`);
    - `landings`;
    - `wall` barriers.
    - New stairs are appended, because `story_interiors.py` finds the mezzanine's stair
      by index 2.
- **Revised 2026-11-12: the way back** (user: "how about we just do the whole map in
  reverse? it ends back at the yard gate where you need to meet up with arriving cops, also
  work narratively becuase the cop's body is there"; "Yes add it"). Lore: the scenario's
  beat 9. No geometry changed: the areas, openings, stairs, cover, mass and sightlines in
  the JSON are identical to the 2026-11-08 version.
  - **Route:** after I8, sections 7 to 3 in reverse, then the yard gate. Sections 1 and 2
    are crossed once.
  - **Fights F13-F17 (`ret: true`), 22 gunmen.** Each takes a room from the side you left
    it by, with its gunmen coming from ahead, through the doors you're heading for. This
    follows the loop rule (Claude-Rules §8, *Loops*): a reverse run only where every fight
    on it has a new angle.
    - F13: the hall, from the gallery.
    - F14: the guard room, from the cells, with them on the passage steps.
    - F15: the bodega, from its back door, one on the mezzanine.
    - F16: up H4's back stair into a held floor, then the front rooms below H2's stair.
    - F17: the yard, from H1's back door. The last fight and the kill cam (F12 lost it).
    - The covered alley and the cells stay quiet.
  - **Armed by I8:** F13-F17's triggers are off until the documents are taken, since you
    cross their rooms on the way in. I8 saves CP9 and arms them. That needs an
    "arm on event" for encounter triggers, alongside the inspect events.
  - **The end, I9 (needed):** the yard gate, where the cops arrive down the lane. It ends
    the level through `ALevelExitTrigger::Fire()`, which moved here from I8. The lane stays
    out of bounds; the gate opens from the cops' side. Whether I9 is pressed or plays when
    the yard is clear is open.
  - **Checkpoints CP9-CP13:** the documents, the corridor's end door, the foot of the
    passage steps, inside H4's back door, H1's kitchen.
  - **Section memory is now required, not optional:** the way back walks every cleared
    room, so a section must keep its dead, opened doors and taken pickups when it
    unloads.
  - **Rough guides (user, 2026-11-12):** "placements of enemies for the paper layout are
    rough guides and may not strictly be followed, same goes for pickups. The layout, I'm
    willing to follow no problem". The geometry is built as drawn; gunmen and pickups are
    starting points.
  - **Time model (the script):** the route is waypoints through the doors and up the
    stairs (`ROUTE_IN`, `ROUTE_BACK`), measured in plan. Time is that route walked at
    2.5 m/s, plus 12-20 s a gunman and 15-45 s an inspect, for a first play with no deaths.
    The user's target was 30-45 minutes (above). This plan sits at about 20-35.
- **Arms (user, 2026-11-07: "Remove ammo drop and weapon suggestions. For Level 1,
  only .45 pistols and shotguns", then "and revolvers actually"):**
  - Navarro and the gunmen carry .45 pistols, revolvers and shotguns only.
  - No ammo, weapons or grenades are placed; first aid is the only pickup (3).
  - Fights have no per-fight weapon lists (`ARMS` in the script).
  - Enemy drops still work as they do everywhere (`AWeaponPickup`, 1-1.5 magazines).
- **New gameplay it needs:**
  - **Inspects** (the user: "interactable inspects for story beats"). The patrol car's
    saves a checkpoint, then starts the first fight. The documents' saves CP9 and arms
    the way back; the yard gate's (I9) ends the level through
    `ALevelExitTrigger::Fire()` (I8 did, until 2026-11-12).
  - Encounter triggers armed by an event (the way back's, by I8).
  - A fight started by an event rather than a volume.
  - Street civilians (≤ 12).
  - Optionally, a scripted flee for "drives off".
- **What `gen_level.py` has to learn:**
  - levels as data (the deferred split; `Lvl_BackAlleys_Arena` must regenerate
    identically);
  - rooms per storey, with partitions and inside faces;
  - openings: 1 m and 2.25 m doors, 3 m knock-throughs, a garage opening,
    open-fronted rooms;
  - slabs with stairwells, a double-height hall with a railed gallery, and a wooden top
    storey (the one-way floor hole is gone, 2026-11-08);
  - indoor stairs at least 1.8 m wide;
  - ground heights per open area (+1.8 / −1.8);
  - 3 m eskinitas (the arena is all 4.5 m);
  - one `_Art` sublevel per section;
  - night: lights on, plus interior bulbs and tubes.
- **Checked (2026-11-08):** the Favela tiles and AsiaSlum wall pieces are closed boxes
  with full inside faces. The jalousie window is a one-sided plane, so entered rooms
  get a second one facing in.
- **Storeys:** 4 m with 18 cm slabs leaves 3.8 m clear, above the dive camera's
  3.5 m. The wooden storey is 3.6 m.

**Built (2026-11-08): `Lvl_01_Slum`** (user: "LevelName is 01_Slum"; asked, the `Lvl_`
prefix). See `Tools/LevelGen/README.md` and LESSONS, *Levels as data*.
- **Generator, levels as data:** `gen_level.py <level>` runs a level's passes
  (`Tools/LevelGen/passes/`) over its data (`levels/linear_slums.py`). The arena's plan is
  byte-identical after the split, and must stay so.
- **Maps:** the persistent map `/Game/ThirdPerson/Lvl_01_Slum` (not World Partition) and
  `Lvl_01_Slum_S<n>_Art` / `_Gameplay` for sections 1-7 in `/Game/ThirdPerson/01_Slum/`, as
  `LevelStreamingDynamic`, loaded and visible from the start until the streaming code
  exists. Built headless by `Tools/LevelGen/build_story_ue.py`. Each piece goes into its
  section's `_Art`. The player start goes into section 1's `_Gameplay`; the nav bounds
  and the Lightmass volume into the persistent map. The `_Gameplay` sublevels are
  otherwise empty.
- **Coordinates:** layout (80, 60) at the world origin.
- **Ground:** each area is a slab at its section's height (+1.8 the eskinita, −1.8 the
  holding and trap houses; the bodega's back passage stays at 0 and drops into the guard
  room). A street house stands on the lowest ground beside its block; its faces toward
  higher ground show above it only.
- **Street houses:** the layout's built-up mass, cut into blocks (thin strips merged
  into the block beside them), then the arena's house passes: storeys, setbacks,
  balconies, terraces, metal roofs, paint, bands, drips. The arena's dressing passes are
  off here.
- **Entered buildings:** walls are boxes in the world-mapped CHB, paint and board
  materials, with the layout's openings at their exact size:
  - doors 2.25 × 2.4 m, 1 m doors 2.2 m, knock-throughs 3 × 2.6 m, the garage 3 × 2.85 m,
    open fronts 2.55 m, the drop 2.32 m;
  - windows (jalousie, a grille on the ground floor) only on outside walls that can be
    seen;
  - plywood cells and rooms, a board-walled wooden storey, the metal roofs from the
    street houses' roof builder;
  - stairs: concrete steps of about 18.5 cm with a block balustrade on the open side,
    and open wooden treads on stringers for the wooden stair;
  - AsiaSlum bar rails round stairwells, the gallery and the mezzanine. The H4 floor
    hole has none: it's the one-way exit.
- **Night:** a bare bulb with a Static point light in each room (6 cd); cobra lamps (60
  cd) and door bulbs (8 cd) on the street houses. Judged unbaked; look again after a bake.
- **Not placed yet:** fights, inspects, checkpoints, first aid, civilians, cover props.
- **After the user's first walk-through (2026-11-08):** stairs are the AsiaSlum kit's,
  as `Demomap_AsiaSlum` builds them: three `SM_Stair_A_002` flights per storey, with
  `SM_StairRail_C_002` balusters and the `SM_StairRail_A_001` pipe handrail on the open
  side. The block balustrades are gone. Entered buildings are 3.5 m floor to floor (the
  wooden storey 3.2 m, the holding house 4.3 m). Sections 3-7 are one compound (design
  notes): street houses there are plain (unpainted, hollow block where windowless, few
  barred openings, no balconies, two storeys at most, no street lamps). Box walls use the
  user's hollow-block texture world-mapped (`MI_BackAlleys_HollowBlocks_World`). Open ground inside
  the compound is walled: a one-storey hollow-block wall round the yard, the alleys and the
  courtyard, 6 m of walled-off ground behind it and the buildings beyond (user: "push these
  buildings back so they look like distant buildings"). Rebuilt into the map
  2026-11-08 (8,201 pieces).
- **Sections 1-2, the slum, dressed (2026-11-09; user: "first do passes on Sections 1
  and 2. Dressings, also makes sure that each house is unaligned with the adjacent house.
  Also we need a curb and actual street"):**
  - **Street:** a concrete road in poured panels (3.6-4.6 m, 4 cm dark joints) and a
    1.1 m sidewalk 15 cm up along the slum house fronts. Its road edges are a row of curb
    stones (user: "cap the curb edge", then "you should be using the main border stone"):
    Favela's `SM_MainBorder_04`, 26 cm wide, from 1 cm under the road to 1 cm over the
    sidewalk, 3 cm proud of its face, 1 cm joints. It stops at the house corners where an
    eskinita opens off the street. The eskinitas get a 30 cm
    drain along one side.
  - **Unaligned houses:** every slum house face on the slum's ground steps back 0, 30,
    60 or 90 cm, at least 30 cm off each neighbour's (30 cm is the smallest return the
    wall builder handles). Terrace strips step back too, staying at least 1.2 m deep.
    Faces on the compound keep their own setbacks. Neighbours' storey heights differ by
    20 cm or more.
  - **Dressing:** the arena's building and street dressing, posters, wires, poles and
    graffiti, on the slum's houses only (`dress_house`). Not yet: ground dirt, litter,
    props. The street lights carry the arena's values (bulb 4.5, tube 6, lamp 40 cd),
    unjudged at night.
  - **AsiaSlum cables (user: "dont eliminate using the current ones, I just think those
    fit better in some instances"):** alongside the thin wires, the pack's cable bundles
    (`SM_Cable_B_001` / `B_003`) on ring brackets (`SM_Cable_C_001`) along a few top
    storeys, one across the main street, and trunks from pole to pole
    (`passes/asia_cables.py`). Brackets follow the wall-dressing rules (none on hollow
    block), so they fit only a few houses here.
  - **Main road clearance (user: "Trucks should be able to pass through"):** no wire or
    cable lower than 5 m over section 1's road (`ROAD_CLEAR`, `passes/story_road_clear.py`).
    The low layer stays over the sidewalks and in the eskinitas; over the road its crossings
    were lifted where a wall allowed (one) and taken out elsewhere, as most ended on 1-storey
    fronts.
  - **Fill lights (user: "always put a point light that is shadowless, like ambient light
    around the source"):** every spot light has a point light under its head, 12% of its
    intensity, half its reach, a 40 cm source so its shadows are very soft and faint.
  - **Even light (user: "need to add more lights to Section 1 and 2, light are unevenly
    distributed"):** `passes/story_light_fill.py` (`LIGHT_FILL`) measures sections 1-2's open
    ground on a 1 m grid, lit where a light's pool reaches it (lamp 5 m, tube 3 m, bulb 2.6 m,
    and only what the light can see past the houses). It then places, one at a time, the
    fitting that lights the most dark ground: a cobra lamp on a second storey (its arm may
    cross a one-storey roof), a tube on a plain wall or over a window with no awning, a bulb
    over an unlit door. It stops when none would light 6 m² more. It follows the street pass's
    rules: no fittings on hollow-block, thin or stair walls, clear of pipes and placed
    dressing, lamps 4 m apart if in sight of each other. Every lamp gets its fill. 8 lamps and
    3 tubes (33 pieces) take the lit share from 51% to 89%. What stays dim is the wash
    yard's north-west corner and an eskinita corner: their walls are hollow block or the
    stairs', which take nothing. The pass only adds pieces; with it off, the plan is the same.
  - **Section 4's fitted baseline (user: doors "only 1 door wide except for the broken down
    wall", "sils or door frames ... we should be using what assets we have instead", stairs
    to "conform" to the user's rebuilt section 7 stair):** for the buildings in `FITTED`
    (the row houses), `story_interiors` makes each door one leaf wide (110 x 218 cm) in
    Favela's wooden jamb, puts each window in Favela's wooden window (frame, outside sill,
    inside board) around the two jalousie planes, and builds stairs the user's way: steep
    kit flights (27 cm treads, 19.4 cm risers), each a step down the last, from the top.
    Door slots go to `Saved/LinearSlums/doors.json`. Knocked-through walls (user: rubble
    "around the door frame") get broken plaster down both sides and over the top on both
    faces (Favela's broken-corner mesh decal) and a debris heap at the foot on each side.
  - **Swinging doors (user: "Max Payne 1 system should work, it opens both ways, whichever
    side anyone is pushing through"):** `ASwingDoor` (C++, the user types it). The actor's
    origin is the doorway's centre on the floor, local X along the wall. A hinge component
    at one jamb turns the leaf, whose mesh is scaled to `LeafWidth` x `LeafHeight` with its
    edge on the hinge. Pawns in a trigger box (`PushDepth` either side) push it away from the
    side they stand on. The direction is picked when it's nearly shut and kept while anyone
    is in the box, kicked by their speed toward the doorway (`PushKick`). A spring
    (`Stiffness`, `Damping`) swings it open, and back through shut after `CloseDelay`, with a
    stop past `OpenAngle`. The leaf ignores pawns and the camera (it never traps anyone, the
    camera doesn't snap) and doesn't affect navigation. It blocks shots. It ticks only
    while someone's at it or it moves. Compiled 2026-11-09 (Claude wrote it, on the user's
    one-time "Apply and build").
    - `BP_SwingDoor` (`/Game/ThirdPerson/Blueprints`) gives the leaf Favela's `SM_Door_01`.
      One child per door type in `Blueprints/SwingDoors/` (`BP_SwingDoor_<pack>_<mesh>`, 14 so
      far) changes only the leaf mesh.
    - **Nav link (2026-11-11):** the user: "The nav does not go thru doors it seems. So When I
      spawn from enemies in the room to rush me outside, they cant get out".
      - **Why:** the navmesh keeps `AgentRadius` 35 cm (saved on the level's
        `RecastNavMesh-Default`) off every wall, rounded up to 2 cells of 19 cm, so 38 cm off each
        jamb. That closes a 105.8 cm doorway. On the saved navmesh, all 6 doors had navmesh on both
        sides and paths that stopped in the doorway (partial, 53–90 cm; `Tools/LevelGen/analysis/check_door_nav_ue.py`,
        headless).
      - **Fix:** `NavLink` (`UNavLinkComponent`, Movable, on the root), one link both ways from
        75 cm in front of the doorway to 75 cm behind, on the floor. Its ends can be dragged per
        door. Pawns walk straight through (capsule 34 in 105.8); the leaf ignores them and the push
        zone swings it. The links are baked into the navmesh, so a level needs Build Paths and a save.
      - **The alternative, not taken:** a finer navmesh (10 cm cells) with a smaller radius. It costs
        more everywhere and means editing the level's navmesh actor.
      - Built 2026-11-11 (applied by Claude, "apply and build").
      - **Checked 2026-11-12:** after the user's Build Paths and save, `check_door_nav_ue.py` found
        all 6 doors OK, with full paths of 240–246 cm and none partial. Not yet seen in Play.
    - **Sounds (stand-ins, user: "actually use the stand ins"):** the project has no door
      sounds. Our own cues in `/Game/Audio/Doors/`, so real door sounds can replace their waves
      later without touching the Blueprints: `SC_Door_Push` (a copy of CharacterCustomizer's
      `Bump_Cue`, Bump_01/02) as `OpenSound`; `SC_Door_Shut_Wood` (Footstep_Casual
      `LowWood_01`) and `SC_Door_Shut_Metal` (`LowMetal_01`) as `CloseSound`, metal on Favela
      metal and AsiaSlum `A_002`, `A_004`, `A_005`. All three use `ATT_Footstep` (full volume to
      3 m, silent 22 m further); the original `Bump_Cue` had no attenuation and would have
      played at full volume everywhere.
    - Placing one: centre on the doorway's floor, local X along the wall; `LeafWidth` x
      `LeafHeight` = the jamb's clear opening less 1 cm a side and `FloorGap` (the row houses'
      jambs: 105.8 x 215.7 clear, so 103.8 x 213.7). A door hinged on the right goes in turned
      180 degrees and hinged left, so a handle modelled on the mesh's +X edge stays on the free
      edge. The 6 row-house doors are in `Lvl_01_Slum`.
    - `LeafQuarterTurns` (0-3): the leaf mesh is turned about Z before it's fitted, its box
      taken once turned (`FBox::TransformBy`), and on a quarter turn the width scale goes on
      the mesh's Y (a component scales before it rotates). 2 puts a handle modelled on the
      mesh's -X edge on the free edge: set on the 9 variants that need it (Yakohama
      `SM_GlassDoor_02`, every AsiaSlum `SM_HouseDoor_*`). 1 or 3 is for a mesh modelled along
      Y; the MiddleEast doors that would use it were dropped (user: "forget the middle eastern
      variants actually"). Compiled 2026-11-09 (Claude wrote it, on the user's one-time
      "Apply and build").
    - **H4's doors (2026-11-14, user: "Replace the H4 doors with one without windows on the
      door"):** the back door (`ROW_F0_Y84p00_66p00_SwingDoor0`) and the upstairs front-to-back door
      (`ROW_F1_X64p50_78p00_SwingDoor0`) keep their actors (and their baked nav links); on each,
      the leaf's mesh is AsiaSlum's plain `SM_HouseDoor_A_003` and `LeafQuarterTurns` is 2. The
      back door is green painted metal (`MI_MetalDoor_A_002_GREEN`, metal shut sound), the inner
      door wood (`MI_WoodDoor_A_001`, wood shut sound). A_003 ships with no material (the engine's
      grid); the AsiaSlum demo map pairs the A-series doors with those two. Of the 14 variants,
      only A_003 and the louvred `B_003` have no glass or bars; the Yakohama doors look plain in
      renders but have glass slots. A_003's mesh is 151 cm wide, so its knob is squashed to 69%
      in a 104 cm doorway.
    - **Closing:** after the last pawn has been out of the push box for `CloseDelay`, the spring
      swings it shut. Underdamped (`Damping` 6 against 2 x sqrt(`Stiffness` 60) = 15.5), it
      swings about 25 degrees past shut, then about 7, and settles; `CloseSound` plays as it
      passes through shut if it was open past 30 degrees.
  - **Blockers fixed:** no parapet across the eskinita's mouth (parapets measure the
    ground at the edge), the garage roof ends short of the drop.
  - **Into the map:** headless, with the editor closed (`swap_sections_ue.py`): sections
    1-2, every slum house wherever it went, the compound houses touching them and the
    garage roof, with loose pieces near the seam matched by shape. The rest of the map,
    the user's from here, isn't touched.

**Level naming (user, 2026-11-07):** arena levels end in `_Arena`. "This naming
convention is what we will use to split Story vs Arena levels." The first is
`Lvl_BackAlleys_Arena` (was `Lvl_BackAlleys`). The name is for people and tools;
no code reads it. An arena has no exit: resets will come from the menu screen, and
until then a cleared arena's director restarts it (user, 2026-11-07; see *Level exit*).
- **How it was renamed:** in the editor with the level open, so its 7,207 actor
  files and 46 object files moved with it and `_BuiltData` was renamed too. No
  redirector was left. The editor refuses while any editor setting names the level
  (the "Source code, config INI… may need Find/Replace" prompt, cancelled when no one
  can click it). Here they were `GameMapsSettings` (the default maps, set through the
  bridge first) and two per-user maps in `Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini`,
  `EditorViews` and `PerWorldEditorSettings`, whose entries were removed with the editor
  closed. Then `DefaultEngine.ini`, `DefaultGame.ini` (`MapsToCook`) and the
  `Tools/LevelGen` scripts were pointed at the new path.

**Second one: Mission 2, the restaurant block (paper layout, 2026-11-13, revised 2026-11-14 and 2026-11-25).** Built
from the user's scenario (lore *LEVEL SCENARIO — MISSION 2*). Not in UE5; name `Lvl_02_Restaurant`
(set 2026-11-29). **Day** (user, 2026-11-14: "make it day"): lamps, bulbs and tubes as
unlit fittings, no light actors (`STREET_LIGHTS_ON` off), as the arena.
- **Files:** `Design Document/Linear_Restaurant_Layout.html` and `.json`, both written by
  `Tools/LevelGen/layout_linear_restaurant.mjs` (Mission 1's script with new data; same
  raster, sightline, mass and time code). Edit the script, never the outputs.
- **Shape:** 9 sections, 19 fights, 100 gunmen, 6 inspects (4 needed), 17 checkpoints, 552 m
  walked, about 25-42 min on Mission 1's time model. Storeys 3.5 m (`Lvl_01_Slum`'s), two floors
  (0 and +3.5).
  - 1 the street (the informant), 2 the restaurant (two storeys), 3 the back lanes (service lane,
    courtyard, chained lane), 4 storage, 5 rooms over storage + the workshop's flat roof + a plank
    over the lane + the flats next door, 6 workshop + back yard, 7 the back alleys, 8 the safe house
    (two storeys, its back room knocked through into the print shop), 9 print shop (press floor;
    upstairs the document lab, photo room and the passport maker's office), out by a steel side
    stair and a gate to the next street.
  - History: the first draft (2026-11-13) was 7 sections and 17-31 min; the back alleys and the
    safe house took it to 25-45; the 2026-11-14 revision moved time from the burn yard into the
    restaurant; on 2026-11-25 four inspects went (below), which took it to 25-42.
- **The chase (user, 2026-11-25: "De-emphasize the goons trying to destroy evidence. Focus on the
  chase, for inspects. Just a revelation on what illegal activites these guys are doing is enough").**
  No evidence-destroying beats: nobody burns papers, carries boxes off or pulls a press apart, and the
  burn yard is a plain back yard. Survivors fall back building to building. Inspects: the four the route
  needs (I1 the informant, I4 the document lab, I5 the passport maker, I6 the way out) and two short
  optional reveals of what the ring runs (I2 smuggled goods in storage, I3 the safe house's stash of
  cash and blank booklets). Cut: the safe room, the burn drums, the pulled-apart press, the photo room
  (its photos are part of the lab's reveal).
- **Chase cutscenes (user, 2026-11-25: "not in real gameplay, in short cutscenes done via trigger, ie;
  you go thru a door and it show the guy running out of the immediate room with some voice lines").**
  The passport maker is only seen in these. Data: `CHASE` / `chase_cutscenes` in the JSON (trigger
  point, section, what it shows, his run as a path). Six, a few seconds each (5-10 s in the time
  model, about 25-43 min now):
  - C1 the recognition cutscene: he bolts up the bar's stair, the grille locked behind him; F1 on its end.
  - C2 the kitchen's back door: he ducks into the storage side door across the courtyard (F4).
  - C3 the roof door: he crosses the plank into the flats (F7).
  - C4 the workshop's back door: he goes out the yard's side gate into the alleys (F11).
  - C5 the half-court's mouth: he runs east toward the safe house (F14).
  - C6 the knock-through into the print shop: he goes up the stair to his office, where he's cornered (I5).
  - Each has him leave by the way the route goes on, and ends by starting that room's fight. To build:
    a trigger (door or volume) that plays a Level Sequence once, with voice and subtitles, then hands
    back and fires the fight; the inspects' cutscene double and skip carry over. A checkpoint after each
    (the checkpoint work, plan 55: "checkpoint after cutscences"). The voice lines are the user's.
- **The restaurant (revised 2026-11-14; user: "make the restaurant bit more prominent. Expand the
  restaurant's area, 2 floors even, make waves for each of them if appropriate. I would shrink the
  burnyard part in place of restaurant").** 24 × 16.5 m, the biggest building on the street, both
  storeys entered.
  - Ground: the dining room (15 × 9, open front on the street) and a videoke bar beside it (9 × 9,
    shutters down), joined by a doorway at the north end (at the south end it let a 29 m line in from
    the street); the kitchen and dry store behind, the kitchen door from the dining room barricaded.
  - Up: the family's rooms over the bar (the stair from the bar arrives here, behind a grille at its
    foot), a function hall over the dining room with a videoke stage and a balcony over the street,
    and staff rooms over the kitchen with a back stair down into the dry store.
  - **F1 (wave encounter, ground):** 4 at the tables and bar, 4 in at the front off the street, 3 down
    the bar's stair; kill 11, at most 5 up. The last wave unlocks the stair's grille: the way on.
  - **F2 (wave encounter, upstairs):** 4 waiting in the function hall, 3 onto the balcony from the
    street, 3 out of the staff rooms; kill 10, at most 5 up. The staff-room door the last wave comes
    through is the way on.
  - **F3 (room fight):** the kitchen, from the foot of the back stair. Then the back door into the
    service lane (moved 1.5 m north with the bigger kitchen).
  - The pattern for both waves: the last wave comes through the door the count opens, so the event
    reads as them opening it.
- **The back yard (shrunk 2026-11-14; the burn yard until 2026-11-25):** 15 × 4.5 m (was 24 × 6), the multicab gone, F11 3 + 1.
  The side gate to the alleys moved to y 22.5-24, and the owner-type jeep in the first alley moved to
  its south side so no line runs through the gate down the alley.
- **The back alleys (user, 2026-11-13: "add more backalleys, somilar to what we have in the
  arena", "except linear", "linear or looping"):** the arena's 4.5 m alleys, laid as a ring round a
  block of houses: west, south, west under a lean-to, north into a 12 × 10.5 m half-court (F14), east
  to the safe house's side door. That's the first alley's corner again from the north, behind a
  chained gate that F15's wave opens: loop 2. Every leg 15 m or less.
- **Loop 1 (Claude-Rules §8, *Loops*):** the courtyard is crossed twice. First west to east out of
  the kitchen (F4); then from the north, out of the flats' front door after section 5 (F9). The lane
  north is chained the first time; F9's wave opens the gate, which is the way on.
- **Sightlines:** longest in a fight space 24.5 m (the half-court into the alley east), the street
  25.0 m, the restaurant 24.0 m. Lines broken on the way: street → front → bar doorway (29 m; the
  doorway moved north); the safe house's back room → knock-through → the print shop's 18 m front
  (32.5 m; the hole moved north, shelving inside it); street → front → kitchen door → back door into
  the lane (the kitchen door moved west); the bunks door → safe-room door → across the roof
  (staggered).
- **Wave encounters (user, 2026-11-13: "for this level, we can start using wave stlye encounters, in
  the restaurant is a good spot to put it, where you have to kill x amount of enemies for the next
  event that would open the door start").** New encounter type beside room encounters. Data:
  `kind: "waves"`, `waves` (count and where from), `max` alive at once, `killTo`, `opens` (the
  event). F1 and F2 above. The 6-per-fight cap is for room encounters, not waves.
  - **To build:** an encounter that spawns waves at set points, keeps a live cap, counts kills and
    fires an event at the target. Mission 1's fights have a single top-up wave; this is the general
    case, and the arena director (Arena mode) already wants count + alive cap + waves, so build it
    once for both.
- **Streaming as a graph:** the courtyard borders four sections, so "loaded" is the section you're
  in plus every section it borders (not "either side"). The workshop's roof is walked in 5 but is
  section 6's building, so 6 loads with 5. Section memory is required: the courtyard and the alleys'
  first corner are each fought twice.
- **New gameplay it needs** (beyond Mission 1's): a talk inspect (the informant, money changes
  hands); a recognition cutscene that gets the customers and staff out (no live civilians: "remove
  the civilians in real time,we will evacuate them via cutscene"), F1 starting on its end; wave
  encounters; survivors who fall back to the next building; gates and doors
  opened by an enemy wave (F1's grille, F2's staff door, F9's and F15's gates) and a door unbarred by
  an event (the office, after I4); a non-hostile NPC for the passport maker, whose interrogation is a
  mini cutscene (I5).
- **Generator needs:** the arena's alleys and their dressing laid as a chain or ring; a two-storey
  restaurant (dining room with an open front, videoke bar, kitchen, function hall with a stage and a
  balcony, staff rooms, two stairs, one behind a grille); a walkable flat roof with a parapet, a plank
  bridge into a knocked-out window, an outside steel stair, print-shop props (presses, guillotine,
  paper, light table, laminator: likely not in any pack), shut shop fronts.
- **Arms:** not set; Mission 1's assumed (.45s, revolvers, shotguns, nothing placed, first aid the
  only pickup).
- **In UE5: `Lvl_02_Restaurant`, shell (2026-11-29) + dressing (2026-12-14).** One map, every piece tagged `S1`-`S9`.
  - **Shell** (`shell_plans.mjs`, `build_shells_ue.py`): the entered buildings as boxes in the frame X = lx × 100, Y = ly × 100;
    folders `Shell/*`. No stairs, gates, cover or plank.
  - **Dressing** (user, 2026-12-14: "Do the same process from Level 1 to do the dressing on the level"):
    `gen_level.py linear_restaurant` (`levels/linear_restaurant.py`) is Level 1's process on every house, since this level has no
    compound: 101 street houses from the layout's mass, unaligned fronts, the street (panels, sidewalks, curb stones), the arena's
    dressing, ground and props passes; `passes/restaurant_extras.py` adds the two lean-to roofs and the workshop roof's parapet and
    keeps wires and hanging dressing out of the shell's buildings and the walked roofs. Day: fittings unlit, no light actors.
    `dress_shell_ue.py` (headless) takes out the shell's 41 backdrop blocks and 20 outdoor ground slabs and places the plan, turned
    a quarter turn into the shell's frame, folders `Block/*`, tag `GenDress`.
  - **Nothing unseen** (user, same day: "remove any objects inside the external houses ... make sure those that are not visible
    at all are deleted"): `analysis/cull_unseen_shell_ue.py` (line of sight from the layout's floors, both sheets) and
    `dress_cull_ue.py`: 1,521 of 8,925 generated pieces deleted, 7,404 in the map. `culled.json` keeps them out on a re-run.
  - **Re-running:** `dress_shell_ue.py` replaces every `GenDress` piece, so once the user works in the map by hand it runs only
    on their say. Backups: `Saved/Backups/Lvl_02_Restaurant_shell_before_dressing_20261214.umap`,
    `..._dressed_before_cull_20261214.umap`.
  - **Not built:** the shell buildings' outsides (bare boxes), stairs, the plank, gates, cover, patios, a tindahan, lighting, nav.
    Details: `Tools/LevelGen/LESSONS.md`, *Dressing a shell level*.

**Third one: Mission 3, the construction site (paper layout, 2026-11-25).** Built from the user's
scenario (lore *LEVEL SCENARIO — MISSION 3*). Not in UE5; name `Lvl_03_Construction` (set 2026-11-29). Set at **night** (user, 2026-11-26): the site is lit by its own work lights, floods and bulbs, so lights are on
and every one that shines one way gets its fill point light (Claude-Rules §8). Mission 2's daylight-off rule doesn't
carry over.
- **Files:** `Design Document/Linear_Construction_Layout.html` and `.json`, both written by
  `Tools/LevelGen/layout_linear_construction.mjs` (forked from Mission 2's; same raster, sightline,
  mass and time code). Edit the script, never the outputs. Changes from the fork: floors 0-4
  (`FLOORS`, `fName`), a `slab` area kind (inside the frame, no walls drawn or rasterised; partitions
  are `BARRIERS` and cover), columns generated on the 6 m grid as 0.5 m tall cover, upper sheets draw
  the floor below and the open slab edge, connectors and section labels per floor, `CUTS` (cutscenes
  on a trigger, `cutscenes` in the JSON) in place of `CHASE`.
- **Shape:** 9 sections, 14 fights (3 wave encounters), 100 gunmen, 7 inspects (4 needed), 3
  cutscenes, 16 checkpoints, 474 m walked, about 25-43 min. Storeys 3.5 m. The frame is 36 × 24 m
  on a 6 m column grid, ground to the top deck at +14.
  - 1 the street, 2 the yard (hoarding, gate, guard hut, materials, bunkhouse), 3 the ground floor
    (lobby, equipment store, a hall of shoring round the open atrium), 4 floor 1 west (the plank
    walkway across the atrium, the timber stair), 5 floor 2 west (shoring) + the north scaffold and its
    ladder, 6 floor 3 west, 7 the top deck, 8 the site office (floor 3's east wing: records, meeting
    room, the foreman's office), 9 the way down (east stair, floor 2 east, the east scaffold stair
    tower, floor 1's workers' quarters, the material ramp), then the yard again and out by the gate.
- **Up the west, down the east** (Claude-Rules §8, *Loops*: a reverse run only where each fight meets
  its room from a new side). The climb and the way down share no floor area: plywood hoarding splits
  floors 1 and 2 at x = 42, and the atrium between the halves lets him see across. The yard is the
  loop: F1 north from the gate, F14 from the ramp in its north-east corner.
- **Every way up is a different site feature:** the concrete west stair (0→1); the timber stair (1→2,
  where the west stair's next flight isn't poured), reached over the plank walkway; the scaffold's
  ladder (2→3); the west stair again (3→4). Down: the east stair (4→3→2), the east scaffold stair
  tower (2→1), the 1:4 material ramp (1→0). Cores: west flights 0→1 and 3→4 only, east 2→3 and 3→4
  only; each flight 1.8 m wide, 4.2 m run, 0.9 m landings.
- **Fights on more than one floor:** F3, F4, F6, F11 and F12 have gunmen on another floor (the
  atrium's edges, the scaffold's next lift, the stairwell above and below). Per-floor sightlines are
  measured; cross-floor ones aren't.
- **Waves:** F1 the yard (kill 10: 4 + 3 out of the bunkhouse + 3 out of the lobby, 5 up); F10 the
  office after the voicemail (kill 11: 4 up the east stair + 4 through the office's plywood door, which
  they break, + 3 down from the deck, 5 up); F14 the yard again (kill 12: 4 + 4 out of a van at the gate
  + 4 out of the lobby, 6 up).
- **Cutscenes:** C1 in the yard, they realise he's after the delivery (F1); C2 after the voicemail, the
  rest converge on the office (F10), with a *Checkpoint Before* (CP12); C3 at the ramp's top, a van of
  reinforcements at the gate (F14, a suggestion).
- **Inspects:** I1 the guard hut (after-hours vehicles), I2 the equipment store (packages and
  paperwork), I3 the meeting room (taken over), all optional; I4 the delivery paperwork and "2 loads",
  I5 the blueprints, I6 the voicemail (a specific time; saves CP12, then C2), I7 the way out, needed.
- **Longest sightlines** (1.2 m-wide line): inside the frame 25.8-29.0 m (floor 2 28.5, the deck
  29.0, the ground floor 28.8 through the lobby's open front), the yard 35.5, the street 28.3. Longer
  than Mission 2's 24.5: open slabs; columns, props and stacks break them.
- **Gameplay it needs:** gunmen holding another floor and firing down (spawns and cover on slab
  edges and the scaffold, navmesh per floor); falling (fall damage or edges you can't walk off: the
  user's call); a ladder (or a steep stair); a door the enemy breaks (F10); a voicemail inspect (a
  sound, then C2); streaming that loads the floors an opening joins.
- **Generator needs:** a concrete frame (slabs, columns, open slab edges), slab holes (atrium,
  stairs), cores with missing flights, shoring props, scaffold lifts with bracing and a ladder, a
  scaffold stair tower, a timber stair, a plank walkway, the material ramp, a site yard (hoarding,
  gate, guard hut, bunkhouse, cement shed, sand and gravel, rebar and block stacks, container, dump
  truck, mixer, portalets), the top deck (column formwork and starter bars, a crane mast), a finished
  office wing.
- **Arms:** not set; Mission 1's assumed.

**Fourth one: Mission 4, the rooftop chase (paper layout, 2026-11-28).** From the user's campaign breakdown
(`Project_Bopis_Complete_Mission_Breakdown.txt`, a working draft; lore *LEVEL SCENARIO — MISSION 4*), then re-laid the same day
on the user's word: "legthen it, make it so that its a rooftop only chase. like this, dont follow the arrow" (a concept sheet:
night, wet roofs, rooftop rooms, tank stands, aerials, laundry, tin, ladders, planks). The first draft (two walk-up blocks round a
courtyard, 61 gunmen, 15-26 min) and its files are gone. Not in UE5; name `Lvl_04_Rooftops` (set 2026-11-29); night and rain taken
from the sheet, not confirmed.
- **Files:** `Design Document/Linear_Rooftops_Layout.html` and `.json`, both from `Tools/LevelGen/layout_linear_rooftops.mjs`.
  Edit the script, never the outputs. It shares Missions 1-3's drawing and time model but not their floors:
  - **Two sheets.** f0 is every roof, each area with its own height `h` (m); f1 is his building's top floor (+10.5).
  - **Area kinds:** `flat`, `tin`, `room`, `plank`, `void` (streets and eskinitas: see-through, no floor), `off` (roofs not walked,
    at their height).
  - **Height-aware raster:** a line from a roof at `h` runs over anything no higher and stops at anything higher, so a lower roof
    never sees into a higher one. Measured per section: *one level* (ends on the same height, same section), *looking down* (ends
    lower, same section) and *view* (anywhere, console only).
  - **New lists:** `LADDERS` (both ways), `DROPS` (one way, never climbable), `STAIRS` with a base height (the fire escape ramps).
  - **Profile:** the height walked along `ROUTE`, sampled from the raster; fights and cutscenes placed on it in the order played.
  - **`TRAIL`** is generated from the route (every 6 m from his door, off the I2 detour).
- **Shape:** 9 sections, 16 fights (1 wave encounter), 127 gunmen, 3 inspects (1 needed), 3 cutscenes, 17 checkpoints, 11 first
  aid, 554 m, **about 30-49 min** (the 12-20 s a gunman spread puts the top past 45). Roofs at +9, +10.5, +12, +14, +17.5.
  - 1 his flat (+10.5); 2 the corridor west and his building's stair **up** (the van's in the street); 3 his roof (+14);
  - 4 the tin roofs: D1 2 m down onto tin (+12), down to a terrace (+10.5) and the low roof (+9), up on the drums (L1) to a
    concrete roof (+10.5), plank P1 over the eskinita; a +12 tin roof the squad holds can't be climbed;
  - 5 the water-tank roof (+10.5, 36 x 40 m): the mid room, crossed west to north (F6), up L2;
  - 6 the rooftop village (+14): lanes between rooftop rooms, through a family's room (F8, I3), L3 up;
  - 7 the high roof (+17.5): billboard frame, cell site, down the fire escape;
  - 8 the east roofs: a +14 roof, D4 down to tin (+12), plank P3, the long tin roof (+12) that backs onto section 5;
  - 5 again: **D5, 1.5 m down into the water-tank roof from the east** (C2, then F13);
  - 9 the road roofs: the footbridge (padlocked until F13), +10.5, D6 to +9, L4 up to +10.5, L5 up to the last roof (+14) over
    the main road; C3.
- **Drops gate the loop:** every step down is one way, and the long tin roof is 1.5 m above the water-tank roof, so the way back
  in can only be taken from the east, at the end of the loop. Edges that aren't a drop, ladder, plank or bridge need a parapet
  plus a blocking volume.
- **Waves:** F13 the water-tank roof again (kill 14: 5 on the roof, 5 over the parapet from the village and down L2, 4 across the
  footbridge; 6 up; opens the footbridge's gate).
- **Cutscenes:** C1 at the start (F1); C2 at the edge above the water-tank roof (a suggestion: it filling up again; F13), after
  CP13; C3 at the last roof's corner over the road (the pier warehouse, the shot, Isa on the roof across the road), after CP17;
  **the level ends on C3**.
- **Inspects:** I1 his table (needed), I2 the neighbour's flat, I3 the family's rooftop room.
- **Longest sightlines** (1.2 m-wide line, in a section): one level 29.8-41.5 m on the roofs (the village 41.5, the water-tank
  roof 39.5); looking down 35.3-39.8 m, except 51.5 m in section 8, from the long tin roof to the lower east roof through the gap
  the plank crosses. The views across the district run to 120 m and are a backdrop, not a fight. They're cut by height steps,
  rooftop rooms, tank stands, laundry, a pump shed, stacked drums and lean-tos.
- **Gameplay it needs:** ladders (him and the AI); one-way drops of 1.5-2 m with AI nav links; blocked edges (what going over
  does is open); AI fighting up and down across heights, over planks; the tin roofs' metal surface; open and end on a cutscene;
  F13's wave over a parapet and a footbridge whose gate opens when it's done; rain if the weather is confirmed.
- **Generator needs:** roofs at set heights wall to wall (concrete with parapets and pipe rails, corrugated tin), finished edges,
  rooftop rooms (one entered), stair heads, tank stands (the packs' tank and stand), laundry frames, a pigeon coop, aerials and
  dishes, ladders (none in the packs), planks, a steel fire escape, a footbridge with a gate, a billboard frame (Megapack's
  `SM_Billboards_*` to check), a cell site, a sign frame (blank), the streets below seen from the edges, the town and a skyline
  backdrop (an asset gap), his floor, blood-trail decals (none in the packs).

**Fifth one: Mission 5, the pier warehouses (paper layout, 2026-11-28).** From the campaign breakdown (lore *LEVEL SCENARIO —
MISSION 5*; the end of Act I). Not in UE5; name `Lvl_05_Pier` (set 2026-11-29); time of day open.
**Inspiration (2026-12-08):** "take inspiration from hardboiled's warehouse shootout for this". Hard Boiled's warehouse fight is the
reference for the level's action and look; a reference to learn from, not a scene to recreate. Stills and what to take from them:
`ArtSource/Reference Images/HardBoiledWarehouse/` (README). **Not a clean warehouse (2026-12-09):** "bottomline is, the warehouse is
not the "clean" warehouse type". No tidy logistics hall with neat racking and swept floors: crowded, cluttered and lived-in, worn
and dirty, stuff everywhere.
- **Files:** `Design Document/Linear_Pier_Layout.html` and `.json`, both from `Tools/LevelGen/layout_linear_pier.mjs` (Mission
  4's script forked). Edit the script, never the outputs. Changes from the fork:
  - **Sheets:** f0 is the ground and the container stack tops (`h` per area: 0, 2.6 one high, 5.2 two high); f1 is the upper
    floors inside the warehouses.
  - **Stacks** are `off` areas at `n x 2.6` m; a third container is tall cover.
  - **Horizon test:** a target's head (1.6 m) must clear every top the line passes over. A two-high stack hides a lane far
    behind it from someone on another two-high stack; Mission 4's measure didn't do this.
  - **Upper floors measured apart** (`SIGHTUP`): catwalk-to-catwalk lines cross the warehouse air and aren't floor fights.
  - **A `survive` fight kind** (`secs`), an `extraS` for the boss, and `fence` barriers (stop movement, not sight).
  - **Checks:** the script reports any gunman, pickup or route point standing in something solid. `SIGHTDBG=1` lists every
    distinct line over 38 m.
- **Shape:** 8 sections, 14 fights (1 survival), 108 gunmen plus F13's, 3 inspects (1 needed), 4 cutscenes, 16 checkpoints, 11
  first aid, 588 m, about 30-48 min.
  - 1 the gate (C1, the radio call); 2 the storage sheds (through two sheds); 3 the container yard on the ground (rows of one-
    and two-high stacks, 4-5 m lanes);
  - 4 the trafficking warehouse (76 x 32 m; racking rows gapped at alternate ends; the mezzanine office at +3.5 up a steel stair,
    I1);
  - 5 the cargo berth (I2 the empty slot, needed; the container on its chassis; C2 the rescue, the people out by the berth's gate);
  - 6 the stack tops: L1 up the two-high row's quay face (ground to +5.2), south along it, D1 to the one-high row (+2.6), west,
    D2 down over the boss's yard wall;
  - 7 the boss's yard and front office (I3); 8 the boss's warehouse (70 x 36 m; his office and catwalks at +4.5).
- **The loop:** the yard is the mid room, crossed on the ground (west to north), then from the east on top of the stacks. The
  customs fence (y 46) and the yard's east fence make the stacks the only way; the drops are one way.
- **Survival:** F13, 180-240 s on a timer, 6 up at most, in at the quay door, the side door and the front office and along the
  catwalks; then C3 (the boss comes down his office stair) and F14 (the boss and two). C4 at the body (the can, the last two
  bullets, the empty gun, the woman) ends the level.
- **Longest sightlines in a section** (ground and stack tops, with the horizon test):
  - 23.3-44 m everywhere but the survival floor; the survival floor is 48.5 m (the biggest room, its cover spread for moving);
  - the two-high row looking down: 28.5 m;
  - upper floors: the office 19.5 m, catwalk to catwalk 69.5 m across the boss's floor.
- **Gameplay it needs:** a timed survival encounter that ends on a cutscene; a boss (undefined); ladders and one-way drops
  (shared with Mission 4); gunmen on catwalks and stack tops firing down; doors that open for a wave; end on a cutscene.
- **Generator needs:** warehouse shells (steel frame, corrugated, roll-up doors), racking rows, mezzanine offices and catwalks,
  container stacks walkable on top, a container that opens with an interior, the quay (edge, bollards, fenders, water), a reach
  stacker, site cabins, chain-link and customs fences, the storage sheds and their stock, the boss's warehouse set.

**Sixth one: Mission 6, The Despot's headquarters (paper layout, 2026-11-28).** From the campaign breakdown (lore *LEVEL
SCENARIO — MISSION 6*; Act II, chapter 1). Not in UE5; name `Lvl_06_HQ` (set 2026-11-29); office hours suggested.
- **Files:** `Design Document/Linear_HQ_Layout.html` and `.json`, both from `Tools/LevelGen/layout_linear_hq.mjs` (Mission 5's
  script forked). Edit the script, never the outputs. Changes from the fork:
  - **One sheet a floor,** -1 to 4, 3.8 m a storey. Every sheet is solid wherever nothing is listed.
  - **"No floor" is -99,** so floors below ground (-3.8) count as floors.
  - **Stairs are walkable on any sheet;** the upper sheet has the hole.
  - **`glass` rooms and barriers** stop movement but not sight.
  - **`waves` fights may carry `protect`** (a defence).
  - The profile's start label is `PROF_START`; Mission 5's script got the same fix.
- **Shape:** 8 sections, 13 fights (2 wave encounters, one a defence), 130 gunmen, 3 inspects (1 needed), 3 cutscenes, 15
  checkpoints, 13 first aid, 456 m, about 30-50 min (the 12-20 s a gunman spread puts the top past 45).
  - **The building:** a 48 x 30 m plate with three cores along the north side: the fire stair (west), the main stair and lifts
    (middle), the service stair (east). The route takes a different core down each floor: E 4→3, W 3→2, M 2→1, E 1→0, W 0→-1.
  - 1 his office (floor 4; C1, F1, I1);
  - 2 the executive floor (reception, lounge, glass boardroom, assistants; the main stair shut, they hold it);
  - 3 the campaign floor (open plan, poster boards, a print room);
  - 4 the conference floor (glass meeting rooms, the function hall, the press room, the pantry);
  - 5 the gallery round the atrium (floor 1), the east offices;
  - 6 back of house (the kitchen, the canteen, behind a staff door);
  - 7 the lobby (double height under the atrium, the glass front, F10 waves), security (I2) and the mail room;
  - 8 the car park (-3.8: columns, three rows of cars, the ramp; C2, F13 the defence at his car, I3, C3).
- **The loop:** the atrium is the mid room: fought round from the gallery (F7, two gunmen below in the lobby), then fought in
  from the floor, entered from the canteen on the far side (F10).
- **Waves:** F10 the lobby (kill 16: 5 there, 6 in off the street, 5 down the main stair; 6 up). F13 the car park (`protect`:
  The Despot in his car; kill 14: 4 there, 5 down the ramp, 5 from the lift lobby and the service stair).
- **Fire doors:** a propped 1.9 m leaf across each upper corridor leaves 1.1 m to walk past and breaks the corridor's 48 m line.
- **Longest sightlines in a section:** 14.3-39.8 m on the floors (the executive floor 35.8 through the boardroom's glass), 45.3 m
  in the car park.
- **Gameplay it needs:** a defence (a protected thing that can be lost); breakable glass that's seen and shot through; gunmen
  firing across the atrium between floors; open and end on a cutscene.
- **Generator needs:** the office building (plate, cores, lift lobby, glass front, atrium and gallery), office interiors and
  their furniture and finishes (almost none in the packs, per `Documentation/Mission_Asset_Coverage.md`), glass walls, the car
  park.
- **Office pass (2026-12-06):** `Tools/LevelGen/office_hq_ue.py`, headless, re-runnable (tag `QAOffice`). It furnishes
  each `cover` spot from `kit/qa_office.py` by label, inside the spot's rectangle.
  - **Which way pieces face:** a desk's worker side faces the room when the desk is flush on a wall, and the wall otherwise;
    open-plan rows take the roomier side. Rows along a wall face away from it. Sofas face the room's middle. Chair rows
    face the lectern or stage in the same room. The lectern's raised front (+X) faces the chairs.
  - **Workstations:** none for now. Our PC set was removed 2026-12-07 ("remove the pc set from the project, I will buy an actual asset for that"), so `CRT`, `TOWER`, `KEYB` and
    `MOUSE` in `office_hq_ue.py` are `None` and desks get no computer. When the bought set's paths go in, check which way its
    fronts face (ours faced +Y and were turned desk yaw - 90).
  - **Ceiling fittings:** a 3 m grid of `SM_CeilingLampA` at the slab's underside, unlit. They get rect lights and §8
    fill lights when the level is lit.
  - **Kept clear:** doors (1.2 m each side), stairs and the holes above them, first aid, checkpoints, inspects, the start,
    and the spots of labels with no piece yet. Columns are tested against the walls only.

**Seventh one: Mission 7, the drug den (paper layout, 2026-11-29).** From the campaign breakdown (lore *LEVEL SCENARIO —
MISSION 7*; Act II, chapter 2). Not in UE5; name `Lvl_07_DrugDen` (set 2026-11-29); time of day open.
- **Files:** `Design Document/Linear_DrugDen_Layout.html` and `.json`, both from `Tools/LevelGen/layout_linear_drugden.mjs`
  (Mission 6's script forked). Edit the script, never the outputs. Changes from the fork:
  - **Two sheets,** 0 and 1 (+3.5, the slum's storey). Stairs go up as well as down (`dir`).
  - **`off` areas carry their own height** (the houses round the compound, about 7 m) and stop sight.
  - **New barrier kinds:** `plastic` (hanging sheeting: rastered solid, so it stops sight; walked through at slits), `shutter`
    (not rastered: rolled up when he goes through), `wall` (a yard wall). `grille` is a locked steel gate, seen through.
  - Cutscene labels on the profile sit lower, clear of the fight labels.
- **Shape:** 8 sections, 14 fights (1 wave encounter), 133 gunmen, 4 inspects (2 needed), 3 cutscenes, 14 checkpoints, 12
  first aid, 340 m, about 30-51 min (the 12-20 s a gunman spread puts the top past 45).
  - 1 the eskinita (a 4.5 m dead end off the street; C1, F1);
  - 2 the den downstairs (four houses knocked together: front room, kitchen through a knocked-out wall, bunk room, back room
    with the stair up; F2, F3);
  - 3 the den upstairs (the same houses the other way round: lookouts, bedrooms, back rooms, the front room onto a balcony
    and its outside stair; F4, F5, I1);
  - 4 the yard (walled, a gate onto the street; F6 from the balcony, then across to the warehouse's side door);
  - 5 the processing hall (the warehouse's south half, bays of hanging plastic; F7, F8; the professional men start here);
  - 6 storage (the north half, racks in aisles; F9, F10, I2);
  - 7 the garage under the office, out of its shutter into the yard from the north (F11, C2, F12 waves);
  - 8 the office up an outside stair (outer office, radio room, counting room I3, the manager's office I4; F13, F14, C3).
- **The loop:** the yard is the mid room: started from the balcony 3.5 m above its west side and crossed (F6), then fought in
  from the north out of the garage, facing the street gate (F12). The den's upstairs runs over the downstairs the other way
  round: other rooms on another storey, not a reverse run.
- **Waves:** F12 the yard (kill 18: 5 there, 7 through the street gate as two vans ram it, 6 down the office stair; 6 up),
  then the office stair's grille is open.
- **Longest sightlines in a section:** 14-36.5 m (the eskinita 36.5, the yard 31). The street is broken by a jeepney, a
  tricycle, a cart and a truck; the yard is walled to the street except its gate.
- **Gameplay it needs:** plastic sheeting that hides, moves and lets shots through; shooting through plywood; two kinds of
  gunmen (the den's street guards, the professional men from S5 on); a gate rammed by vans.
- **Generator needs:** knocked-together slum houses (two storeys, broken party walls, plywood partitions, a balcony and an
  outside stair), a walled yard, a warehouse (processing hall, racked storage), hanging sheeting, an office over a garage
  with a roller shutter. Asset gaps per `Documentation/Mission_Asset_Coverage.md`.

**Eighth one: Mission 8, the luxury hotel / casino (paper layout, 2026-11-29).** From the campaign breakdown (lore *LEVEL
SCENARIO — MISSION 8*; Act II, chapter 3). Not in UE5; name `Lvl_08_Hotel` (set 2026-11-29); time of day open.
- **Files:** `Design Document/Linear_Hotel_Layout.html` and `.json`, both from `Tools/LevelGen/layout_linear_hotel.mjs`
  (Mission 7's script forked). Edit the script, never the outputs. Changes from the fork:
  - **Three sheets,** 0 (ground), 1 (the function floor, +5) and 2 (the guest floor, +10); `off` areas on any sheet.
  - **A fire stair of two flights** side by side (2 → 1 down south, 1 → 0 down north) with a landing between.
  - **`glass`** barriers (the atrium's and the VIP gallery's balustrades): not rastered, so they're seen through.
  - A cutscene with no fight after it sits on the profile within its own section (C4 ends where C1 began).
- **Shape:** 10 sections, 16 fights (1 wave encounter), 128 gunmen, 4 inspects (2 needed), 4 cutscenes, 16 checkpoints, 16
  first aid, 611 m, about 31-51 min.
  - 1 the drive and the lobby (C1, F1);
  - 2 the mezzanine round the atrium, the prefunction (F2, F3);
  - 3 the ballroom, the fundraiser (F4, F5, I1);
  - 4 the servery, the banquet kitchen, the service corridor, the service stair up (F6);
  - 5 the guest floor: the corridor, two guest rooms by their connecting door, the lift lobby, the suite (F7, F8, F9, I2); the
    fire stair down two floors;
  - 6 the back of house below: laundry, staff canteen, receiving (F10, F11);
  - 7 the casino's cage and security room (F12, I3 needed);
  - 8 the casino floor (C2, F13 waves), the VIP stair;
  - 9 the VIP salon over the floor: gallery, salon, bar, private room (F14, C3, I4 needed);
  - 10 out with him: the floor's south side, the arcade, the lobby from the east, the front doors (F15, F16, C4).
- **The loop:** the lobby is fought from the front doors (F1), looked down on across the atrium (F2), and come back into from
  the arcade on the east (F16). The casino floor is crossed twice, north half then south half, each from a new side.
- **Waves:** F13 the casino floor (kill 18: 6 there, 6 in from the arcade, 6 down the VIP stair; 6 up), then the VIP stair.
- **Longest sightlines in a section:** 21-38 m. The guest corridor is broken at the lift lobby by a lift core; the lobby's front
  doors have a screen inside; the casino floor has a centre bar and banks of slots across it.
- **Gameplay it needs:** glass that breaks (galleries over the lobby and the floor); slots and tables that break up; him with
  The Despot following for F15-F16 (not an escort mission).
- **Generator needs:** a hotel wing (lobby with atrium and mezzanine, function floor with a ballroom and airwall, guest floor
  with rooms and a suite), back of house (kitchen, laundry, canteen, receiving), a casino (double-height floor, cage, security,
  VIP salon with a gallery), an arcade of shops. Asset gaps per `Documentation/Mission_Asset_Coverage.md` (about 10%).

**Level names (user, 2026-11-29: "for all the levels Name them Lvl_01_LevelName"):** story levels are `Lvl_NN_Name`, the
mission's number two digits; arena levels end in `_Arena` instead (2026-11-07).
- 01 `Lvl_01_Slum`: the streets / residential district (built)
- 02 `Lvl_02_Restaurant`: the restaurant / smuggler compound
- 03 `Lvl_03_Construction`: the construction site
- 04 `Lvl_04_Rooftops`: the apartment complex and the rooftop chase
- 05 `Lvl_05_Pier`: the pier warehouses
- 06 `Lvl_06_HQ`: The Despot's headquarters
- 07 `Lvl_07_DrugDen`: the drug den
- 08 `Lvl_08_Hotel`: the luxury hotel / casino
- 09 `Lvl_09_FishPort`: the commercial fish port, part I
- 10 `Lvl_10_FishPortEscape`: the commercial fish port, part II
- 11 `Lvl_11_Palengke`: the palengke / public market
- 12 `Lvl_12_GunWorkshop`: the illegal gun workshops
- 13 `Lvl_13_Ship`: the dockside / trafficking ship
- 14 `Lvl_14_Estate`: The Criminal's estate, part I
- 15 `Lvl_15_EstateFinale`: The Criminal's estate, part II
- The epilogue (dawn on the hill) is a cutscene, not a level.

**Shells (2026-11-29; user: "start shells for each level? only rooms, no obstacles, or stairs, just the rooms, although pick appropriate texture
if you can?").** Missions 2-15 each have a map made from its paper layout's JSON: `node Tools/LevelGen/shell_plans.mjs [key]` writes
`Saved/Shells/<key>/plan.json` (and a top-down `preview.html`); `Tools/AnimAuthoring/RunUnreal.ps1 Tools/LevelGen/build_shells_ue.py` (headless,
`SHELL_ONLY` in the environment to limit it) makes only maps that don't exist, so a shell the user has worked in is never rebuilt over. Rules:
- One 5 cm raster per sheet; areas overwrite in list order, as on the page. Pieces are `SM_Cube` boxes merged greedily, folders `Shell/<kind>`,
  tagged `S<n>` by section (off and void areas untagged).
- At each spot the lowest floor is solid down to the level's bottom (30 cm under its lowest floor or drop), the others 30 cm slabs; raised ground
  more than 0.9 m up is a mass in the area's mass material under a floor slab. Off areas are masses to their height (on an upper sheet from that
  sheet's floor). Voids on the ground sheet are drops (`h - 1.5`, or `h` when negative), with water, road or pool tile at the bottom.
- Indoors: rooms; open floor inside a building (an upper sheet's flat areas unless named as a balcony, terrace, roof, deck, walk, yard and the like;
  on the ground sheet only a lobby, corridor, car park, ramp, reception, foyer or covered way); and wells (a void over indoor floor). An indoor
  space's height is the lowest floor or block over it at least 2.2 m up, else its rule's `ceil` or the storey; it gets a roof where nothing
  is at that height, and none under a well, which carries the space up.
- Walls: a room's edge, each side 10 cm in its own material (inside: the room's; outside: its `ext`), up to the slab's underside inside and to the
  roof's top outside. Open indoor floor is walled only against blank ground and off blocks. No outer half where the backdrop or an as-tall off block
  already stands. Openings cut the wall to their kind's height (2.25 m doors, 3 m fronts and roller doors, stair openings full height).
  Across storeys a room's inside face wins over another storey's outside face in the same place.
- Backdrop: blank cells within 8 m of the play space become masses a storey above the tallest thing near them (whole metres).
- Stairs aren't built; a stair outside every area is flat floor at its foot, counted indoor.
- Materials per level: defaults and rules by area name in `LEVELS` (`shell_plans.mjs`). Box faces need world mapping: `M_Shell_World` picks the
  plane by the face normal (x, y on floors; y or x with z on walls), with Tile, Tint, TexAmount and Roughness; the back alleys' wall families
  (painted walls, CHB, hollow blocks, plywood) map along walls only, so they go on walls only.
- Lights are Movable (no lighting build needed to see a shell); each level's real lighting is later work.
- Check: `node Tools/LevelGen/analysis/check_shell_faces.mjs` lists coplanar same-facing faces in different materials that are open to the air.

**Missions 9-15 (paper layouts, 2026-11-29; user: "go all the way to Level 15 with the paper layout").** Each script is Mission
8's generic part (raster, horizon test, profile, checks) with a shared page part driven by a `META` block in the mission's data;
the scratch build joins data + generic + page and runs it. Edit the scripts, never the outputs. New in the generic part: a
`boss` fight kind (`boss`, `phases`, its minutes as `extraS`), a raster grid from -16 m, and stair rows by height.
- **Ninth: Mission 9, the commercial fish port, part I** (`Lvl_09_FishPort`): `Design Document/Linear_FishPort_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_fishport.mjs`. 8 sections, 12 fights (F4 waves), 100 gunmen, 3 inspects (1 needed), 4 cutscenes, 12 checkpoints, 392 m, about 23-39 min. The gate and the yard, the ice plant and the cold room (I1), the auction hall (C2, waves) and its gallery and office (C3, I2), the back lane and the packing room, the brine room and the quay, the cold storage (I3: The Criminal named), the east quay (C4: the frame-up and the capture). Longest in-section sightline 38.5 m. Notes: the port's geometry is shared with Mission 10 (one copy in each script); the half Mission 9 doesn't play is drawn without a section. Not in UE5.
- **Tenth: Mission 10, the commercial fish port, part II** (`Lvl_10_FishPortEscape`): `Design Document/Linear_FishPortEscape_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_fishportescape.mjs`. 9 sections, 11 fights (F8 waves), 89 gunmen, 2 inspects, 2 cutscenes, 11 checkpoints, 274 m, about 20-34 min. Mission 9's port east to west: the net shed (C1), the fuel depot (I1, re-arming), the dock and the cold storage from the south, the quay going west, the west quay, the auction hall from the north (waves, I2), the ice plant east to north, the landing ramps, the breakwater (C2: The Criminal; shot, into the harbour). Longest 37.5 m. Notes: damage states on Mission 9's pieces (a burning boat, a burnt-out truck, fallen stacks); each shared room met from a new side. Not in UE5.
- **Eleventh: Mission 11, the palengke / public market** (`Lvl_11_Palengke`): `Design Document/Linear_Palengke_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_palengke.mjs`. 9 sections, 9 fights (F8 waves), 80 gunmen, 1 inspect, 4 cutscenes, 10 checkpoints, 487 m, about 19-32 min. The street and in (C1), the carinderias upstairs (C2 the reveal, C3, F1: Isa beside him from here), the dry goods upstairs, the vegetables, the storage, the service lane (I1), the covered passage, the wet section from the west (waves), the street and her car (C4). Longest 38.0 m. Notes: two sheets (ground, upper floor +4.5); stall rows staggered so no aisle runs straight. Not in UE5.
  **Look (2026-12-08):** the user's covered-market screenshots in `ArtSource/Reference Images/CoveredMarket/` set the feel, "especially the dirt and
  grit": stained wet concrete, grime bands and drifted litter at wall feet, rust streaks from every fixing, chipped tiles, dirty roof sheets. The
  folder's README lists what to take. "do not change the layout of the level, but take inspiration for the look and feel when it makes sense":
  the paper layout stands as drawn. Feel only: not the layout, and none of its American set dressing. The fish hall shots serve Missions 9-10 too.
- **Twelfth: Mission 12, the illegal gun workshops** (`Lvl_12_GunWorkshop`): `Design Document/Linear_GunWorkshop_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_gunworkshop.mjs`. 10 sections, 10 fights (F3 waves, F8 boss), 83 gunmen, 3 inspects (1 needed), 4 cutscenes, 10 checkpoints, 453 m, about 21-37 min. The yard (C1), the storage, the machine shop (waves) and the offices over it (I1), the metal shop, his office and the bunkroom (I2), the assembly room, the test range (the right-hand man, boss; C2), the armoury (the gear-up; I3: the stock wrecked; C3: Isa's call), out across the yards (C4). Longest 38.0 m. Notes: a boss fight kind (`kind: "boss"`, its minutes as `extraS`); nothing shows how a gun is made. Not in UE5.
- **Thirteenth: Mission 13, the dockside / trafficking ship** (`Lvl_13_Ship`): `Design Document/Linear_Ship_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_ship.mjs`. **Redrawn exterior only (2026-12-09):** "the ship part of that needs to be exterior only, ending in finding the container at the last section of the ship". 10 sections, 11 fights (F9 waves), 92 gunmen, 1 inspect (needed), 3 cutscenes, 11 checkpoints, 295 m, about 20-34 min. The road, the dock houses, the warehouse and the quay with Isa's rifle (C1, C2), then the deck only: the crossdeck at the gangway (F6), aft along the quay-side walkway to the aft deck (F7), round the stern and over the deckhouse's boat deck by its outside ladders (F8), forward along the basin side back into the crossdeck (F9 waves, the loop), the forward hatch's walkways (F10), the foredeck with their container (F11, I1, C3 ends the level). Longest 35.5 m. Notes: one sheet, heights per area (the dock 0, the deck +3, the boat deck +5.8); the two hatches are stacked two containers high (`STACK_H`), so the deck is two 3 m walkways joined by the crossdeck, the aft deck and the foredeck; the wheelhouse and the forecastle are shut. How much Isa still helps aboard (C2 says the containers and the deckhouse cut most of her lines) is the user's call. Not in UE5.
- **Fourteenth: Mission 14, The Criminal's estate, part I** (`Lvl_14_Estate`): `Design Document/Linear_Estate_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_estate.mjs`. 10 sections, 11 fights (F5 waves), 93 gunmen, 1 inspect, 3 cutscenes, 11 checkpoints, 416 m, about 21-36 min. Deal with the Devil (C1), the service gate (C2), the service yard, the motor pool (I1), the staff quarters and the kitchen garden, the barracks (waves), his cockpit, the parterre, the fountain court, the pool terrace, the pool house, the front terrace to the residence's doors (C3). Longest 38.5 m. Notes: the estate's geometry is shared with Mission 15; garden walls cut the grounds into courts. Not in UE5.
- **Fifteenth: Mission 15, The Criminal's estate, part II** (`Lvl_15_EstateFinale`): `Design Document/Linear_EstateFinale_Layout.html` + `.json` from
  `Tools/LevelGen/layout_linear_estatefinale.mjs`. 9 sections, 9 fights (F9 boss), 66 gunmen, 1 inspect, 5 cutscenes, 9 checkpoints, 210 m, about 17-31 min. In at the front doors: the sala, the great hall, the dining room, the trophy room, the east court (C1 Isa's rifle, C2 she breaks away), the master suite, his study (I1), the gallery (C3), the great hall from the grand stair (The Criminal, boss), the execution (C4), the epilogue (C5). Longest 36.8 m. Notes: the residence of Mission 14's estate, two floors. Not in UE5.
- **Arms:** not set (what he keeps at home is the user's); Mission 1's assumed after that.

---

## Narrative

The protagonist is now an **authored character** (2026-09-13). The previous
"no dialogue choices, no conversation system" rule was derived from the
neutral protagonist and is no longer settled either way — it's a design
question. Until it's decided: no conversation system gets built, and nothing
in the code should assume one won't exist. The story itself is the current
major design task and is not an engineering input yet.

---

## Architecture principles

### Animation feedback data belongs to the animator, not the weapon

Established 2026-08-18. The first pass put `FireMontage` directly on
`WeaponBase`. That broke under a simple test: an `UAnimMontage` is authored
against one specific skeleton, so a single montage property on the weapon
could only ever be correct for one skeleton — wrong the moment the same weapon
is fired by a different one (a future AI enemy).

The rule: a weapon may state its own *identity* (`AnimType`), but never
*what* the holder plays. (Until 2026-10-26 it could also say *whether* it
wanted animation-driven feedback; that switch is gone.) Each
animator — the player character now, each enemy archetype later — owns its own
skeleton-appropriate lookup.

Applied as: `EWeaponAnimType` on the weapon; `FireMontages`,
`OffhandFireMontages`, `AimFireMontages`, `AimOffhandFireMontages`,
`ReloadMontages` and `OffhandReloadMontages` maps keyed by that enum on the
character. A second identity followed on 2026-11-02: `EChargingStyle` (how a
long gun is charged), with `ChargingReloadMontages` on the character (see
*Charging styles: the M4 reload*). A weapon-side `ReloadMontage` was tried
first and replaced for breaking this rule.

**Exception that proves the rule:** `FireAnimation` (the weapon's *own* mesh
animation — slide racking, bolt cycling) lives on the weapon, because it's
authored against the weapon's own skeleton. Weapon-skeleton data is the
weapon's; holder-skeleton data is the holder's.

### Render-affecting properties need their setters

Any `UPROPERTY` that affects how something renders should be set through its
paired setter, not assigned directly — the setter is what invalidates render
state. Learned from a bug where the equipped pistol rendered in the wrong
place, but only sometimes: correct on a fresh editor start, wrong after a
Stop→Play in the same session, different again between first-person and
external views. The transform data was correct the whole time;
`FirstPersonPrimitiveType` had been assigned directly instead of through
`SetFirstPersonPrimitiveType()`, leaving a stale render proxy.

This matters most at runtime; construction-time assignment is harmless, since
there's no proxy yet.

### First-person projection is a separate rendering path — *historical*

> **No longer applies (third person since 2026-09-30).** `FirstPersonMesh`,
> `FirstPersonPrimitiveType` tagging and the first-person FOV/scale are gone;
> every mesh renders through the normal projection. Kept because it explains
> several earlier bugs and decisions in the progress log.

Anything tagged `FirstPersonPrimitiveType::FirstPerson` renders through a
different projection (`FirstPersonFieldOfView`, `FirstPersonScale`) from
normal world-space primitives. Consequences:

- A world-space effect attached to a first-person mesh draws in the wrong
  place. Spawned muzzle flashes need
  `SetFirstPersonPrimitiveType(FirstPerson)` too.
- The gun's *apparent* on-screen position is not its true world transform, so
  reasoning about where the muzzle "looks" is unreliable.
- Zoom narrows the main `FieldOfView` only. `FirstPersonFieldOfView` is
  separate, which is why the arms don't magnify — and why scoped zoom hides
  them Halo-style instead.

---

## Character rig (third person, 2026-09-30 →)

- **One mesh.** `ACharacter::GetMesh()` — the full-body mannequin — is the only
  character mesh, visible to everyone including its owner. Animation:
  `ABP_Player` (parent class `UProjectBopisAnimInstance`; see *Animation
  architecture*), Lyra's library on the same skeleton.
- **Camera.** `CameraBoom` (`USpringArmComponent`) on the capsule owns control
  rotation (`bUsePawnControlRotation`) and wall collision; `FollowCamera` rides
  its end. `UpdateCameraTransition` pulls arm length, socket offset and FOV
  toward hip or aim values every frame (`HipArmLength`/`AimArmLength`,
  `HipSocketOffset`/`AimSocketOffset`, `CameraTransitionSpeed`; zoom FOV only
  for weapons with `HasZoom`), and sets the boom height from the capsule so
  crouching doesn't move the camera (see *Crouch*). Pitch limits −70/+80 in
  `AProjectBopisCameraManager`.
- **Shoulder pivot (2026-11-13; user, with screenshots of the camera inside the head and right behind it: "need to avoid
  these when back agains the wall and in tight spaces").**
  - **Cause:** the boom sweeps from its pivot (the middle of the head) to the camera, and `SocketOffset` only shifts the
    end. With a wall behind, the only clear spot on that line was in the head.
  - **Fix:** `UpdateCameraTransition` eases `CurrentCameraOffset` (the old socket-offset target: hip, aim, dive, mirrored
    on the left shoulder). `ApplyCameraPivot` then turns it by the control rotation into `TargetOffset`, the boom's pivot,
    and sets `SocketOffset` to zero. In the open, the framing is the same. Against a wall the camera closes in to over the
    shoulder.
  - **Pivot check:** a sphere sweep (`ProbeSize`, `ProbeChannel`) from the boom to the shoulder point stops the pivot short
    of a side wall. If the sweep starts inside something, the pivot falls back to the head.
  - It also runs in `FollowBodyWithCamera`, so the death camera turns with it.
  - Compiled clean 2026-11-13 14:10. Works (user, 2026-11-13: "works").
- **Body hiding (2026-11-13; user: "hard hide first").** The backstop for corners, where even the shoulder point has no
  room.
  - **When:** `AProjectBopisCameraManager::UpdateViewTarget` calls `UpdateBodyHiding(POV.Location)` last, after shakes and
    the kill cam blend, so it uses the camera's final place that frame.
  - **Test:** `GetMesh()->GetClosestPointOnCollision`, the physics-asset bodies, which read 0 inside. It works in any pose
    (prone, ragdoll). Below `CameraHideDistance` (Camera, 20 cm) the body hides. It never hides while the actor is
    hidden, as the inspect double is.
  - **What hides:** the actor's own `UMeshComponent`s, so the Character Customizer's pieces too, plus other actors' meshes
    under the body (the gun in hand, a grenade). They get `SetOwnerNoSee`, which hides them from the player's own view
    only. Nothing else sets it, so holster and muzzle-flash hiding is untouched. It re-applies every frame while hidden,
    to catch a gun drawn meanwhile. The setters are no-ops when nothing changes.
  - **Shadow:** `SetCastHiddenShadow` is set on our own meshes only, so the shadow stays. A holstered gun is hidden as an
    actor and would cast a shadow with it set.
  - **Gotcha (C4458):** a local named `Mesh` hides `ACharacter::Mesh`, and UE builds treat that as an error.
  - Compiled clean 2026-11-13 14:17. Works (user, 2026-11-13: "works"). A dither fade comes later only if the cut bothers
    the user.
- **Shoulder swap (2026-11-10, user: "We are adding shoulder switch").** `ShoulderSwapAction`
  (`/Game/Input/Actions/IA_ShoulderSwap`, a copy of `IA_Interact`, Boolean; set on `BP_PlayerCharacter`,
  inherited by `BP_Player_CC`) toggles `bLeftShoulder` (`DoShoulderSwap`, not during the kill cam;
  `IsOnLeftShoulder()` for Blueprints). `UpdateCameraTransition` mirrors the target socket offset's Y
  (hip, aim and shootdodge alike), and the existing ease (`CameraTransitionSpeed`) carries the camera
  across. Camera only: the gun stays in the right hand and shots still leave its muzzle toward the
  camera's aim point, so on the left shoulder a corner on the left can stop them. Resets to the right
  on a new pawn (level load, restart). Compiled clean 2026-11-10 21:20. Keys (user): **V** and
  **D-pad Down** (Heal moved to D-pad Up). Works (user, 2026-11-10).
  - **Gotcha: a key on two actions in one context.** `H` was on both `IA_Heal` (row 36) and
    `IA_ShoulderSwap` (row 42); Heal comes first and consumes it (`bConsumeInput`), so the swap never
    saw it. Read the rows headless (`IMC_Default` → `default_key_mappings.mappings`) to find clashes.
  - **Gotcha: Blueprint defaults set through the bridge, then Play.** The action was set on the player
    Blueprints' CDOs and saved (read back), but Play in that editor session never bound it ("debug says
    its triggering", camera unmoved); after an editor restart it bound at once. Restart the editor before
    testing a Blueprint default set through the bridge.
  - The diagnostic `UE_LOG`s are out again (with the Forearm Twist build, 22:33).
- **Rotation.** Stance-driven (`ApplyMovementStance`): free-run faces travel,
  aiming or a recent hip-fire faces the camera and strafes. Turn-in-place hides
  the capsule snapping when standing still.
- **Weapons.** Attached to `GetMesh()` at `WeaponAttachSocketName` (`hand_r`);
  dual-wield off-hand at `OffhandAttachSocketName` (`hand_l`).
  `GripLocationOffset`/`GripRotationOffset` are per-weapon corrections on
  equip, **in socket space** (hand-bone axes, so X/Y/Z are not
  forward/right/up); re-tuned for the body mesh 2026-10-03.
- **Shots** come from the camera trace and leave from the muzzle — see *Trace
  source — two-stage*.

### Historical: the first-person rig (2026-08-30 → 2026-09-30)

The camera and arms attach the opposite way round from the FPS template: the
camera hangs off the capsule, and `FirstPersonMesh` hangs off the *camera*, so
the arms rigidly follow where you're looking rather than needing skeletal
aim-offset blending to fake it.

`FirstPersonMesh` is a **full body** mesh positioned under the camera (feet at
ground level), so it supplies both arms and the legs you see looking down.
`GetMesh()` stays `SetOwnerNoSee(true)` — it's the world-space representation
for other viewers and shadows only. `HiddenFirstPersonBones` trims what the
camera physically sits inside (default: `head`).

`GripLocationOffset`/`GripRotationOffset` are per-weapon corrections applied on
equip, so a weapon whose mesh pivot doesn't line up with the hand socket can be
nudged from data. **Both are in socket space** — relative to `HandGrip_R`,
whose axes come from the hand bone — so X/Y/Z are not forward/right/up.

---

## Current state

See [ProgressLog.md](ProgressLog.md) for dated detail and
[ProjectPlan.md](ProjectPlan.md) for the phase breakdown.

**Update 2026-10-15:** Phase 5 has enemies that take bullets, die, shoot
(the hit-chance model, attack tokens) and fight in waves (gunman behaviour v1,
`AEncounterDirector`). The player has the shootdodge, Focus, death, a dodge
roll with a held-button kneel, auto/prone reload, crouched turn-in-place, and
the Max Payne shooting model (hold to fire, small per-weapon spread). Ammo HUD
and pickups were done 2026-10-08. The summary below is kept as of 2026-10-05.

Summary as of 2026-10-05:

- **Phases 0–3 complete**: project cleanup, weapon foundation, bloom accuracy,
  reticle/aim/zoom.
- **Phase 4 (weapon content & feel)** nearly complete: fire feedback, hit
  decals, projectile system, weapons configured (plus shotgun and dual
  pistols, 2026-10-03/04), fire-rate cap, full-auto, per-weapon animation,
  scoped zoom, ammo phases A–B. Outstanding: ammo HUD and pickups.
- **Phase 4.5 (third-person conversion) complete** 2026-10-05: spring-arm
  camera, stance-based movement, two-stage firing, hip-fire raise/lower, Lyra
  animation with strafing, aim offsets, left-hand IK, turn-in-place, dual
  pistols, stationary crouch, anim logic in C++. Optional polish left: shotgun
  per-round reload loop, 180°/crouched turns.
- **Phase 5 (enemies)** not started. This is when the damage code — dispatching
  correctly but inert since Phase 1, because nothing has `Health` or overrides
  `TakeDamage` — finally does something. Enemies will be human, per the
  setting change.
- **Setting changed 2026-09-13** — see the implications section at the top.
  No code changed as a result; the weapon art is now placeholder.

### Vendor content

Marketplace packs live in their own top-level folders, **untouched**:
`MilitaryWeapSilver` (weapons — conventional firearms, replaced
`SciFiWeapDark` on 2026-09-21), `CleanFlatIcons` (reticle art), `UWC_Bullet_Holes`
(decals), `ImpactsVFXVol1` (Niagara per-surface impacts, in use since 2026-10-09 — see *Impact effects*),
and the migrated Lyra animation library under `Content/Characters/Heroes/`.

Moving or renaming assets inside a pack breaks its internal cross-references —
treat them as read-only and reference them from our own Blueprints and data.

---

## Environment art packs (2026-11-02)

User: "I now have the assets, analyze the models, see what we can use"; "also
evaluate for performance". Three packs under `Content/`: `Philippines_Markets`,
`Megapack` and `AsiaSlum`. They're for `Lvl_BackAlleys_Arena`, the back-alley arena
copied from the Sandbox.

The numbers come from a headless read of every static mesh, texture and
material (3,816 assets), taken **before the prep pass** below. There were no
load errors or missing references in 5.8.

| | Philippines_Markets | AsiaSlum | Megapack |
|---|---|---|---|
| What | Filipino market and street props: metal and tiled stalls, rice bags, monobloc chairs, crates, cardboard, umbrellas, buckets, water meters, electrical cabinet | A modular Asian slum kit: house walls, corners, door frames, windows, doors, floors, roofs, balconies, stairs, roll-up shop shutters, security grilles, pipes, cables, laundry, tarps, AC units, signs, debris; interiors | Three city sets: **Favela** (brick and plaster walls, tarps, awnings, poles and wires, jalousie windows, water tanks, graffiti, garbage) · **Yakohama** (Japanese street: signage, escalators, monorail, poles) · **MiddleEast** |
| Fit for 2002 Philippine back alleys | Dressing, very good. No buildings | Structure, very good | Favela good; Yakohama only generic pieces (poles, wires, AC, vending machines); MiddleEast no |
| Static meshes | 206 · LOD0 median 781 tris, max 22k | 273 · median 960, **max 842k** | 618 · median 444, max 104k |
| LODs | **205 of 206 have 4** | **none** | 207 of 618 (33%) |
| Heavy, no LODs | none | 18 over 20k: balconies 177k, security grilles 82–85k (×5), electric box 45k; the merged prefabs 195k–842k (one with 214 material slots) | 3: electric pole 97k, `MiddleEast/SM_House_06` 48k (11 slots), a street lamp 26k |
| Lightmap UVs (light-map index) | **84 meshes on UV 0** (none): generate before baking; the rest on UV 1 | UV 1 (all but one) | UV 1 |
| Collision | Simple shapes on 189 (convex 147, box 43) | Convex hulls on 272 (auto) | Simple on 531 (box 261, convex 281), complex-as-simple on 68 |
| Textures | 154, 38 at 4K: ~0.9 GB full size, ~0.5 GB at a 2K cap | 336 at 2K: ~1.5 GB | 1,139: **669 at 4K, 4 at 8K**, ~13 GB full size, ~4.7 GB at a 2K cap (only what a level uses gets cooked) |
| Materials | 105, opaque but 3 glass | 129: 11 translucent, 9 masked | 492: **99 translucent**, 38 masked, 52 two-sided |
| Nanite | off on all | off | off |
| Physical materials | none (engine default) | none | none |

**Performance read** (Deck GPU was 17.6 ms against 16.6 before any art):
- Philippines_Markets is ready to place.
- AsiaSlum and the heavier Megapack pieces needed a prep pass first (done,
  below).
  - Nanite is off in this project, so a mesh without LODs is drawn at full
    detail at any distance.
  - The AsiaSlum grilles and balconies would cost millions of triangles
    across a single facade.
  - Translucent materials (Megapack signboards, glass, clear tarps) are the
    Deck's known weak spot. Fight translucency was a main GPU cost in the
    traces.
- Short alleys with full-height walls will help a lot: hidden pieces aren't
  drawn (hardware occlusion).

### Prep pass (applied 2026-11-02)

User: "use the slum arena as basis and do a prepass"; "yep 1 and 2" (the
layout plus the prep pass). The pass is scripted, so it ran on every mesh,
material and texture in the three packs, not only the pieces used. The
exceptions are AsiaSlum's merged `Prefab/ActorMerge` meshes and Megapack's
`BGPlaneBuildings`.
- The packs aren't committed yet. The changes are in the pack files on disk
  and go into git with them.
- The script is `prep_ue.py`: a dry run first, then the apply in a full
  editor. LOD reduction and lightmap-UV generation need the static-mesh editor
  subsystem, which a commandlet lacks. It lives in the session scratchpad,
  not the repo; this section is its record.
- 0 errors; 1,333 assets saved, plus 714 textures in a second headless run.

| Step | Rule | Applied | Read back |
|---|---|---|---|
| LODs | One-LOD meshes of 2,000+ triangles get LOD1–3 at 50/25/10% (engine reduction, auto screen sizes) | 151 | 151 |
| Lightmap UVs | Meshes lightmapping off UV 0 get UVs generated from UV 0 into channel 1, and lightmap index 1 | 85 (84 market props, 1 AsiaSlum) | Settings on all 85. The built channel only shows at the first bake (Map Check flags missing or overlapping lightmap UVs) |
| Lightmap resolution | Raised, never lowered, by size: 64 under 2 m, 128 under 5 m, 256 under 10 m, 512 above | 405 | 405 |
| Collision, architecture | Walls, floors, roofs, frames, windows, balconies, shutters and the like collide on their own triangles (complex as simple), on the first LOD of 8,000 triangles or fewer, so doorways and the undersides of balconies stay open. Stairs keep their ramp hulls | 295 | 289. The other 6 are the 82k grilles and 177k balconies, whose lowest LOD is still 8–18k (never used, below) |
| Collision, props | Props of 30 cm or more with no shapes get a box (not decals or flat cards) | 45 | 45 |
| Surface types | A physical material from `ImpactsVFXVol1/Materials/Physical_Materials` by material name: the instance's own name first, then its parent's (not Megapack's catch-all `M_Asphalt` / `M_Bricks_01`) | 604 of 727 (most had no effect until 2026-11-06: see *Impact effects*). The rest are decals, graffiti, emissives, particles, guns and Yakohama/MiddleEast-only pieces | 604 |
| Textures | Over 2K: Max Texture Size 2048 (the source stays) | 714 | 714 |

Surface types still on the default, to set if the piece gets used:
- Favela: `MI_Fencing_02` (fences → Metal), `MI_IntProps_01` (stoves and
  fridge → Metal), `MI_SceneProps_01` (rails → Metal), `MI_Slate_01`,
  `MI_StopSupport_03` (street lamp).
- Yakohama: `MI_TrashBo_01`, `MI_WaterDispenser`.

**Script gotchas (5.8):**
- **Texture sizes read wrong in a full editor.** Textures compile
  asynchronously there, and `blueprint_get_size_x()` returns the placeholder's
  size. So the full-editor apply capped none. Size checks go headless
  (`-run=pythonscript`), where the sizes are real.
- **Out of memory.** One headless run that loads ~700 4K/8K textures ran out
  of memory at 22 GB after 665. Call `unreal.SystemLibrary.collect_garbage()`
  every 20.
- **Reading UVs and build settings:**
  - `StaticMesh.source_models` can't be read from Python.
  - `EditorStaticMeshLibrary.get_num_uv_channels` returns 0 headless.
  - The subsystem's `get_num_uv_channels` reads the source mesh description,
    which never holds generated lightmap UVs (they exist only in the built
    data).
  - Read the build settings with `sms.get_lod_build_settings` instead.
- **A crash with no Python exception:**
  `StaticMeshDescription.get_vertex_instance_uv` on a channel past the last
  asserts and crashes the editor.

### AsiaSlum's building prefabs are high-rises

Read from each prefab's construction script. (In 5.8,
`SubobjectDataSubsystem.k2_gather_subobject_data_for_blueprint` returns every
component twice. The counts below are halved for that.)

| Prefab | Size (m) | Static mesh components | LOD0 triangles |
|---|---|---|---|
| `Prefab_BP_TypeA/B/C_00x` (15 houses) | 7–28 wide, 21–45 tall | 143–668 | 55k–252k |
| `Prefab_BP_Type*_Stair_0x` (4) | 22–41 tall | 6–263 | 2k–321k |
| `Prefab_BP_DecoHouseA` | 6.5 × 6.8 × 6.2 | 65 | 16k |
| `Prefab_BP_DecoHouseB` | 4.0 × 7.5 × 6.6 | 43 | 19k |

- The Type houses are the pack's Kowloon-style backdrop towers. One of them
  costs more than the arena's whole budget, so **don't place them**.
- The two DecoHouses are two storeys, the right scale for the shanties. Use
  them as the model.
- The pieces themselves are light: walls 12–96 triangles, door frames up to
  560, windows up to 544. **The cost is the count.**
  - Most wall pieces have 3–4 material slots.
  - Every slot of every component is its own draw call.

**How the blocks get built:**
1. Build each block from the AsiaSlum modules, and only on the sides that
   face a lane. The layout's blocks are solid, and their insides are never
   seen.
2. Build each block as a Level Instance, then convert it to a **Packed Level
   Actor**. That gives one instanced component per mesh, so draw calls follow
   the number of different pieces in a block, not the number of pieces.
3. Each packed block still culls as a unit.
4. Keep each block's palette small.

**Module grid:**
- AsiaSlum walls are 3 m wide and 4 m tall, with 1.5 m and 2 m halves.
- One storey is 4 m, so the second-storey floor is exactly the layout's +4 m
  gallery.
- Two storeys reach 8 m to the eaves. The layout says +7 m; the difference
  doesn't matter.
- Block sides that are off the 3 m grid (the 14 m ones) close with the
  halves.

**Stairs:**
- `SM_Stair_A_001` rises 2.15 m over 4.5 m (about 25°).
- The gallery's 4 m rise needs one of:
  - two flights with a landing;
  - about 8.5 m of straight run;
  - a steeper stair (about 39°) that fits the layout's 3 × 5 m footprints.
- Settle it while building. Extending into the S3/S4 stubs is an option.

### Kit list for the slum arena (`Arena_Slums_Layout.html`)

| Layout element | Pieces | Leave out |
|---|---|---|
| Shanty blocks (6) | AsiaSlum: `SM_HouseWall_A_*`, `SM_HouseWallCorner_A_*`, `SM_HouseWallDoorFrmae_A_*`, `SM_HouseWindow_A/B_*`, `SM_Trim_A_*`, `SM_TrimWall_A`, `SM_Roof_A/B_*`, `SM_MetalPlate_A/B/C_*` (corrugated sheets, patching). Favela: `SM_Wall_02`–`15`, `SM_Wall_Tile_*` (3 m tall, 2.25 or 5 m wide: hollow-block and plaster patches), `SM_Wall_Column_*`, `SM_Pillar_01`. Yakohama: `SM_Jalousie_01`–`04` (jalousie windows) | `SM_HouseWallDoorFrmae_B_001/002` (glass) |
| Spawn doors S1–S8, recessed at the stub ends | `SM_HouseDoor_A_002`–`005`, `SM_HouseDoor_B_003`; Favela `SM_Door_01` / `_Blue` / `_Green` (1,192, LODs), `SM_Metal_Gate_01`, `SM_Metal_Door_01` | `SM_HouseDoor_A_001`, `SM_HouseDoor_B_001/002` (glass) |
| Sari-sari row (north) | AsiaSlum: `SM_Shop_A_001`, `SM_RollupDoor_A` + `SM_RollupDoorFrame_A` (roll-up shutters), `SM_SecurityWinodw_A_001` (the store's grille window, 896), `SM_Sign_A/B`, `SM_ShopProps_A`. Markets: bottle crates, rice bags, styrofoam boxes, plastic crates, monobloc chairs and stools, cardboard, the water-cooler bottle, `ElectricalCabinet`, `Water_Meter_*`, the wing lights | `SM_SecurityWinodw_B*` (82–85k), `SM_ShopFrige_A_004` (glass) |
| Row house, 2 storeys + the +4 m gallery (east) | The walls above, two storeys. Deck: `SM_Floor_A_001` (3 × 3 m) on `SM_Pillar_01` / `SM_Wall_Column_*` posts, with Favela `SM_Wooden_part_01`–`05` planks and `SM_Concrete_Beam_01`. Railings: `SM_Rail_A_*`, `SM_Balcony_A_*`, `SM_Balcony_B_001/002/004/006/009` (1.5–2.5k). Stairs: `SM_Stair_A_001/002` + `SM_StairRail_A/B_*`, or Favela `SM_Old_Stair_01/02` | `SM_Balcony_B_003/005/007/008` (9k–177k), `SM_BalconyWindow_A_*` (glass) |
| Half-court | Ground: the Sandbox floor in a concrete material. Cover "blocks": MiddleEast `SM_Concrete_Block_01/02` (0.7 × 2.4 × 1.1 m, 3.5k) or stacked Markets rice bags | No court surface, line decals or **hoop** in any pack. The lines need a simple decal material of our own |
| Jeepney (north lane, full height) | **None in any pack** | |
| Tricycle (court cover) | **None in any pack** | |
| Kiosk (south lane, full height) + drums | Markets `MarketStall_Tiled_*` or `Market_Stall_Metal_Top_*` (roofs 13–17k, with LODs), closed in with AsiaSlum `SM_TarpCover_A_*` / `SM_Fabric_A_*`. Drums: Markets `SM_Barrel_01/02` (2.1k, LODs), Favela `SM_Barrel_01` + cap, MiddleEast `SM_Water_Tank_01`–`03` (704) | |
| West lane: laundry and wires overhead | Laundry: AsiaSlum `SM_Cloth_B_*`, `SM_DryingRack_A_*`, `SM_Rope_A_*`; MiddleEast `SM_clothes_A/B_*` (0.4–5.8k). Wires: AsiaSlum `SM_Cable_A/C/D_*`, Markets `SM_WIRE_01/02`, MiddleEast `SM_Wires_01` (one 27 × 37 m web, 916). Poles: MiddleEast `SM_Electric_Pole_01`–`05` (1.3–5.1k) | `SM_Cloth_A_*` (7–21k), Favela `SM_ElectricPole_0x` (merged, 58–104k), `SM_Clothes_0x` (mannequin clothing) |
| Stub alleys and lanes, dressing | Markets cardboard, crates, buckets, styrofoam; MiddleEast `SM_Garbage_bag_*` (4.6–5.1k); AsiaSlum `SM_Debris_A_*`, `SM_Pipe_A/B/C_*`, `SM_PipeValve_*`, `SM_MailBox_A_*`, `SM_AirConditionerFrame_A`; Favela `SM_Rain_Pipe_01`, `SM_Gas_Pipe_*`. Sparingly: `SM_AirConditioner_A` (13k), `SM_Antenna_A_*` (5–11k) | `SM_Gas_A` (28k), `SM_ElectricBox_C` (the 45k one), `SM_ElectricBox_B_*` (glass) |

**Never:**
- AsiaSlum: `Prefab/ActorMerge/*` and the Type prefabs.
- Favela: `ChristStatue`, `FootbalGoal` / `SoccerNet` (Brazil), `Mannequin`
  (41k), `AK47A`, `ScaneTarpaulinClear` (translucent, 7–17k).
- Yakohama: signage, escalators, monorail, train.
- MiddleEast: buildings and windows.
  - Its generic street props are in the list above: blocks, water tanks,
    garbage, laundry, poles, wires.
  - This narrows the 2026-11-02 "leave out MiddleEast". Those props carry
    nothing regional.

**Translucent pieces:** 61 meshes.
- In AsiaSlum, 22 share `MI_Glass_A_001/002`: some house doors, the B door
  frames, every `SM_Window_A/B`, the balcony windows, the shop fridge, the
  electric box, kitchen props.
- Switching those two instances to opaque through their Blend Mode override
  (dark, dirty glass) would make all 22 usable at once. **The user's call**
  (it changes the look).
- The rest are Megapack decals, graffiti cards and Yakohama/MiddleEast glass.
- **Done 2026-11-02** (user: "make the glass opaque"):
  - `MI_Glass_A_001/002` are now children of `M_BaseMaterial` with
    `MI_Glass_A_003`'s values (the pack's own opaque dirty glass). They keep
    the Glass surface type.
  - All 22 meshes are usable.

### `Lvl_BackAlleys_Arena`: first build (2026-11-02)

User: "blockout stand-ins for now, make the glass opaque, go build. The
basketball court, I will add assets, hold on". The court is left bare until
then.

**How it was built:**
- Two scripts, `gen_level.py` and `gen_dress.py` (session scratchpad), turn
  the layout into placement lists. Those go into `Saved/BackAlleys/plan_*.json`,
  and one bridge batch per file places them.
- **Coordinates:** layout metres (lx east, ly south, from the NW corner) map
  to Unreal as X = (20 − ly) × 100 and Y = (lx − 24) × 100. North is +X, the
  arena is centred on the origin, and the ground is at z 0.
- **Wall convention:**
  - AsiaSlum wall, frame and window pieces have their pivot at a bottom
    corner and run along local +X. Their outside face is local y = 0, so a
    wall facing n gets the yaw whose local +Y is n (east 0, west 180, north
    −90, south 90).
  - Doors sit at frame-local (205, 5, 0), the pack's own offset.

**What's in it** (outliner `BackAlleys/…`, about 540 actors):

| Folder | Contents |
|---|---|
| `Blocks` | 8 blocks, lane-facing sides only. Two 4 m storeys of walls, door frames with doors, and windows, with a parapet trim. The sari-sari row has shop fronts |
| `SpawnDoors` | A wall with a door across each stub's dead end (S1–S8), plus a backing wall behind each door |
| `Lids` | A lid on every block at 7.8 m, and a dark core box 1.5 m behind its lane faces that runs on past the arena edge (`MI_BackAlleys_Interior`) |
| `Gallery` | A +4 m deck (`SM_Floor_A_001` × 5), 5 posts, a plank rail. `SM_Stair_A_001` at both ends, scaled to 4 m up over 5 m (39°, traced: 400 / 238 / 74) |
| `Cover` | Jersey barriers (MiddleEast `SM_Concrete_Block_01` × 2) and four sets of three blue drums |
| `StandIns` | Grey cubes for the jeepney (7 × 2.4 × 2.6 m) and tricycle (2.4 × 1.3 × 1.5 m) |
| `Kiosk` | A one-storey shack built from wall pieces, with a shop front facing the court and a tin roof |
| `Dressing` | Awnings over the shop fronts and every other door; tin patches; two cables across each stub; the MiddleEast wire web over the court; laundry lines on a power pole across the west lane; roof tanks and antennas; garbage; the sari-sari sign, crates, rice sacks and a monobloc chair |
| `Gameplay` | PlayerStart at START, 8 spawn points 1.6 m in front of the doors, the EncounterDirector |
| `Pickups` | Rifle (a `BP_WeaponPickup` with `BP_AssaultRifle`) and rifle ammo on the gallery; the shotgun in the west lane; grenades by the jeepney; the launcher and its ammo in the south lane; .45 ammo at the court corners |

**Settings and assets:**
- **Ground:** the template floor at 44 × 52 m with `MI_BackAlleys_Ground`
  (`M_BaseMaterial` with Favela main-road textures, U/V tile 15, Asphalt).
- **Volumes:** the nav mesh and lightmass volumes cover the arena.
- **EncounterDirector:**
  - 8 spawn points; `MaxAlive` 4 (the layout's "4 at a time").
  - `TotalEnemies` kept at the Sandbox's 20, because "goal or endless" is
    still open in the layout.
  - Unchanged: `MinSpawnDistance` 12 m, `bPreferOutOfView`.

**Why the lids and cores:**
- The pack's window walls are open holes:
  - `HouseWindow_A_001`: 140 × 160 cm at s 80–220, z 110–270;
  - `HouseWindow_A_002`: 120 × 80 cm at s 90–210, z 130–210.

  Both were measured with traces.
- The pack's door is about 12 cm narrower than its frame on each side.
- A hollow block with no back wall showed sky through all of these.
- The lid puts each block's inside in shadow, and the core gives every
  opening a dark room 1.3 m deep.
- That's 16 actors instead of hundreds of window inserts.
- The upper wall on each spawn-door end wall is plain wall: nothing is behind
  it.

**Collision:**
- Overhead dressing has its component profile set to `NoCollision`: wires,
  cables, laundry, awnings, tin, the sign. A trace through the wire web
  reaches the ground.
- The house pieces (doors included) collide on their own triangles, from the
  prep pass.

**Performance, not yet measured:**
- About 540 actors, and most wall pieces have 3–4 material slots. So it's
  roughly a thousand mesh draws before any merging.
- **Next:** merge each block (`SceneTools.merge_actors`) or turn each into a
  Packed Level Actor (editor), then measure on the Deck.

**The court (2026-11-02).** User, through a peer session: "they've added a
basketball court asset… You might have to cut it in half… include it in the
prep pass". The pack is `Content/BasketballCourt/` (349 MB): 21 meshes, 52
materials (all opaque but one additive), 91 textures (8 at 4K).

- **The half-court:**
  - `SM_Basketball_Court` is one 2-triangle quad, 19 × 32 m: FIBA 15 × 28
    with 2 m run-off. There are 6 colour variants, `MI_Court_1`–`6`.
  - It was cut at its centre line with Geometry Script, headless, into
    `/Game/ThirdPerson/BackAlleys/SM_BackAlleys_HalfCourt`: 19 × 16 m, 3
    triangles, pivot on the centre line, baseline at +Y.
  - 5.8 names:
    - copy with `GeometryScript_AssetUtils.copy_mesh_from_static_mesh`;
    - cut with `GeometryScript_MeshBooleans.apply_mesh_plane_cut`;
    - create with `GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh`;
    - `unreal.MathLibrary.make_transform` doesn't exist; build an
      `unreal.Transform` directly.
  - Placed at **0.8 scale** (yaw −90, pivot X −680, z 1, no collision; the
    floor collides). That's 15.2 × 12.8 m with run-off, filling the layout's
    16 × 12 zone, baseline at the north (ly 14).
- **The hoop:**
  - `SM_Stands`, `SM_Backboard`, `SM_Rim` and `SM_Net` share one pivot frame,
    with the board facing local +Y.
  - Placed full size at (499, 0), yaw 90, so the board is 1.2 m (scaled)
    inside the baseline.
  - The rim and net have no collision.
- **Prep (bridge, in the open editor):**
  - LODs at 50/25/10% on the 14 meshes over 2,000 triangles.
  - LOD thresholds instead of `MinLOD`, which the bridge can't write. The net
    draws LOD2 (22k, from 89k) and the rim LOD1 (24k, from 47k).
  - Own-triangle collision on `SM_Stands`, whose single convex hull blocked
    the space under the arm.
  - Surface types on all 49 instances; 2K caps on the 8 court textures.
  - The props on lightmap UV 0 (benches, lights, bin, ball) use volumetric
    lightmaps.
- **Placed in `BackAlleys/Court`:** the half-court, the hoop, two benches,
  two court lights (emissive lamps, for night later), a bin, a ball.
- **Leave out:** the chain-link fence (`SM_Wire_Wall` / `Door` / `Doorframe`,
  130k / 90k / 32k LOD0, modelled wire) and the gym props (cones, hurdles,
  training rods, scoreboard).

**Second layout: wider ring, full-size court (2026-11-02).**

User: "the space between the court and the building need to be much wider.
Put the court in 1.0 scale and widen the space… try 2x the size of the
jeepney placeholder". Asked which size: "2× its width: ~5 m".

**What changed:**
- The arena is now **53 × 46 m** (was 48 × 40). The court is 19 × 16 m with
  run-off, centred on the origin.
- New mapping: X = (23 − ly) × 100, Y = (lx − 24.5) × 100.
- Gaps from the court edge:
  - 5 m to B2 (north), B7 (south) and B4 (west);
  - 5 m to the gallery posts on the east, with the row house 4 m further.
- Blocks keep their depths, the alleys stay 4–5 m wide, and there are still
  8 doors:

  | Block | lx | ly |
  |---|---|---|
  | B1 | 0–14.5 | 0–9 |
  | B2 | 18.5–30.5 | 0–10 |
  | B3 | 34.5–53 | 0–9 |
  | B4 | 0–10 | 14–32 |
  | B5 | 43–53 | 14–32 |
  | B6 | 0–14.5 | 37–46 |
  | B7 | 18.5–30.5 | 36–46 |
  | B8 | 34.5–53 | 37–46 |

- Gallery: lx 39–43, ly 15–31. Stairs: lx 40–43, ly 10–15 and 31–36. The
  hoop is on the north baseline.

**How it was rebuilt:**
- `gen_level2.py` (scratchpad) builds everything from that block table:
  - which sides face a lane, and which corners are visible (those on the
    arena edge are hidden);
  - lids and cores, doors, gallery, kiosk, court, cover and dressing.
- 544 actors placed, the old 537 removed. The gameplay actors were moved,
  not recreated.

**Ground fix:**
- The template floor's collision box is about 88% of its visible size.
- After transform changes, the editor's physics kept stale extents. Traces
  missed the outer metre at the door ends.
- **`Floor_Collision`** (`BackAlleys/Lids`) is an invisible slab, 54 × 60 m,
  with its top 5 mm under the floor surface. It's hidden in game and casts no
  shadow.
- The floor itself is 5.6 × 6.4 at (0, 200), with ground tiling 18. It's
  **Movable**, as in the Sandbox: set it to Static before the bake.

**Third layout: all alleys (2026-11-02, current).**

User: "redesign, remove the court, make it exclusively alleys. The long sight
lines are not great for arena level style"; "also, remove the grenade
launcher".

**The layout** comes from the "Arena Level Design: Slums" session:
`Design Document/Arena_Slums_Layout.json` (and the `.html` plan).
- 54 × 48 m, 29 blocks, all alleys 4.5 m wide, everything on a 1.5 m grid.
- Longest sightline about 25 m.
- 8 dead-end door alleys.
- A +4 m deck along B11's south face, with 3 × 5 m stairs at both ends.
- Mapping: X = (24 − ly) × 100, Y = (lx − 27) × 100.

**Built by `gen_level3.py`** (scratchpad), which reads that JSON:
- **Walls go per storey and per 1.5 m cell**, on every block side whose
  outside is open at that storey. That includes a 2-storey block's upper
  floor above a 1-storey neighbour. Runs fill exactly with 3 m modules and
  1.5 m halves, with no overshoot.
- Thin 1.5 m blocks (B17, B19, B21, B22) and B10 get plain walls only.
- Every block gets a lid and a dark core. The core is inset 1.5 m behind
  exposed sides, or 0.3 m on thin blocks.
- 1-storey blocks get tin roof sheets (`SM_MetalPlate_C_001`), since they
  can be seen from the deck.
- Specials: shop fronts on B2's south face (the sari-sari row); door frames
  on B11's upper south face, onto the deck.
- A check confirmed every open cell on the arena edge is covered by a door's
  end wall.

**What's in the level:**
- 892 actors from the plan, plus 9 pickups and 3 `Wander_R*` TargetPoints.
  The wander points aren't wired to anything yet.
- No court and no grenade launcher. The court pack and
  `SM_BackAlleys_HalfCourt` stay in Content, unused.
- **Goal: "20 kills"** (user, through the design session). The
  EncounterDirector already has `TotalEnemies` 20, `MaxAlive` 4 and
  `bKillCamOnClear`, so the final kill plays the kill cam.
- Nothing acts on the clear beyond that. An exit, message or menu needs a
  hook: e.g. the director calling an `ALevelExitTrigger::Fire()`, or an
  `OnCleared` event. That's C++, the user's call.
- **Checked:**
  - all 8 spawns have ground and headroom;
  - the start and every pickup sit on a surface;
  - both stairs trace 400 → 238 → 74;
  - the deck is at 400.

**Bridge gotchas found:**
- `AssetTools.read_file` reads up to 80 KB, which is how the bulk placement
  data reaches a script.
- `CaptureViewport` returns its PNG as base64 text (about 1.9M characters).
  Claude Code saves that to `tool-results/`; decode it to a PNG to look at.
- `ObjectTools.set_properties` can't replace a whole parameter array ("insertion
  points are ambiguous"). Use `MaterialInstanceTools` (`set_parent`, `set_*_parameter`).
- In tool scripts, `find_actors` needs `name`, `tag` and `collision_channels`.
  The sandbox's dicts don't take a `.get` default.

**Fourth build: Favela walls (2026-11-03, current).** User: "Favela walls,
4 m storeys", after an analysis of how the Favela map builds houses
(`Tools/LevelGen/LESSONS.md`).

**The generator** now lives in **`Tools/LevelGen/`**, which supersedes the
scratchpad scripts:
- `gen_level.py`;
- `place_plan_ue.py`, the bridge placer: five calls, constants set per call;
- analysis tools;
- a README and `LESSONS.md`.

**A storey:**
- **Tile:** a Favela 3 m wall tile.
  - `SM_Wall_Tile_Blue` / `_01`, or `SM_WallDoor_01` / `SM_Wall_Windows_01`,
    all 2.25 m.
  - `SM_Wall_Tile_03` (1.125 m) for runs under 1.7 m.
  - Pivot at the bottom corner, running along local +X, with the outside
    face at local y 0: the same yaw rule as AsiaSlum.
  - Each run is filled by stretching (×0.89–1.33).
- **Band:** a 1 m concrete band, `SM_Wall_14` with `MI_Concrete_01`, scale z
  0.943. It runs along its local +Y, so its yaw is the tile yaw − 90. It
  reads as the floor beam, or as the parapet on the top storey.
- **Trims:** `SM_MainBorder_04` at +3 m over the seam, 6 cm in, plus a cap at
  +4 m on the top storey.

**Openings** (Favela offsets, scaled with the tile):
- **Door:** `SM_Door_01` (or `_Blue` / `_Green`) at (111, −11, +5) and
  `SM_Door_Jamb_01` at (112, −9, +5).
- **Window:** `SM_windows_02` at (111, −11, +90), turned 180.
- **Glass:** slot 1 on both is additive. It's overridden with
  `MI_Glass_A_001` (opaque).

**Mix and materials:**
- **Openings:**
  - street floors: 12% doors, 9% windows;
  - upper floors: 13% windows;
  - a blank run of 3 or more tiles gets one window;
  - B11's deck face alternates door and window.
- **Materials** (per-slot overrides from `/Game/Megapack/Material/Favela/`):
  - **Per block:** a main plaster from yellow, white, blue or concrete.
  - **Street floors:** 30% are old brick.
  - **Patches:** 1–2 tile patches of old brick or concrete.
  - **Openings:** in `M_Bricks_Bland_01` or old brick.

**What else changed:**
- The B2 shop fronts keep the AsiaSlum pieces.
- The spawn-door end walls are Favela: a door tile centred on the door, a
  tile each side, a plain upper storey, and a dark cube backer.

**Dressing:**
- 159 DecalActors (`BackAlleys/Decals`, cap 160):
  - `MI_Decal_02/05/08` grime around doors at 1.2–1.9 m;
  - `MI_Decal_Dirt_06` splash at the foot and streaks under the band;
  - roll 90, scale y = height, z = width (`DecalSize` is an extent).
- 14 leaning TV antennas on brackets at the roof line, replacing the AsiaSlum
  roof antennas.
- Favela water drums on stands on some roofs.

**Placer additions:** each plan item now has `mats` (per-slot override
paths) and `decal` (place a DecalActor and set `DecalMaterial`). Re-running
it doesn't duplicate the wander points.

**Result:**
- 2,248 plan actors with 0 failures; 2,270 in `BackAlleys/` with the
  gameplay actors. Saved.
- **Traces:** the spawns have ground and headroom; the start and pickups sit
  on surfaces; the stairs trace 400 → 238 → 74; the deck is at 400.
- **Nav mesh, from two captures with the nav overlay on:** it covers the
  deck, and both stairs connect.
  - The block lids also get unreachable nav islands. The cheap fix is to
    turn off "can ever affect navigation" on the lids.

**Revision, same day: corners and materials.**
- **Corners** (user: "overlapping faces… corners of the buildings"): the
  20 cm wall thickness put each wall's end cap in the other wall's face.
  - `corner_adjust()` in `gen_level.py`: inside corners run on 10 cm into the
    wall ahead.
  - At outside corners, north/south runs stop 20 cm short and the east/west
    trims run on 7 cm.
- **Materials** (user: "mostly the concrete material… red brick… need to be
  non-red hollow blocks"):
  - **New:** `/Game/ThirdPerson/BackAlleys/Materials/`, made headless by
    `Tools/LevelGen/create_materials_ue.py`, with the Concrete surface type.
    - `MI_BackAlleys_HollowBlock` (`M_Bricks_01` + MiddleEast
      `T_Brick_wall_BC/N/ORM`);
    - `MI_BackAlleys_ConcreteOverBlock` and `_Paint{White,Yellow,Blue}OverBlock`:
      `M_Bricks_Bland_01` with `Second_*` (the red brick) swapped for the
      blocks.
  - **Mix:** concrete over blocks 42%, plain `MI_Concrete_01` 38%, bare
    blocks 18%. No `MI_OldWall_01`, `MI_Wall_Brick_*` or `M_Bricks_Bland_01`
    remain.
  - **Headless quirk:** `set_material_instance_texture_parameter_value`
    returns False headless, but the values are stored.
- **Rebuilt:** 2,242 actors, 0 failures, 2,257 removed. Traces unchanged.
  Saved.
- **The block texture:** it reads as rough stone blocks, not smooth CHB. No
  pack has a CHB texture.

**Revision 2: CHB material, trims, AC units (2026-11-03, current).**

**`M_BackAlleys_CHB`** (user: "Make a CHB material"; made headless by
`Tools/LevelGen/create_chb_material_ue.py`):
- **The blocks:** procedural concrete hollow blocks, drawn in four Custom
  HLSL nodes in world space (u = (x + y) / 40, v = z / 20).
  - Running bond, 1 cm mortar, a tone change per block.
  - Detail comes from a desaturated concrete texture, `Tile` 200 cm.
- **Render:** an optional layer over the blocks (`RenderBC/N/ORM`,
  `RenderTint`), chipped where `ChipH` (`T_Wall_H`) is below
  1 − `Coverage`, with a dark rim at the chip edge.
- **Parameters:** `Coverage`, `BlockW` 40, `BlockH` 20, `Mortar` 1,
  `BlockTint`.
- **Instances:** `MI_BackAlleys_CHB_Bare` (0), `_CHB_Concrete` (0.8),
  `_CHB_PaintWhite/Yellow/Blue` (0.75), `MI_BackAlleys_Concrete` (1.0, the
  bands).
- **Isolated** (user: "isolate any new materials we created outside the
  external assets"):
  - Our materials are under `/Game/ThirdPerson/BackAlleys/Materials`, with
    copies of the 13 pack textures they use in `.../Textures` (about
    170 MB).
  - The surface type is the project's `ImpactsVFXVol1/.../Concrete`.
  - The first five MIs (`*OverBlock`, `_HollowBlock`) have pack parents and
    are now unused. Delete them in the editor when convenient.
- **Headless quirks:**
  - `unreal.CustomInput` takes no constructor arguments: set `input_name`.
  - A duplicated asset must be saved explicitly (`save_asset`).

**Corners and trims:**
- **Outside corners** (user: overlap the walls, but no shared faces): both
  runs go 2 cm past the corner and intersect.
  - The east/west trim reaches 7 cm past the corner; the north/south trim
    stops 21 cm short of its run end, behind it.
- **Inside corners:** both runs go 10 cm into the wall ahead.
  - The east/west trim follows; the north/south trim stops 7 cm before the
    other wall's face.
  - Door end walls: north/south-facing ones span the alley less 7 cm each
    side; east/west-facing ones run 10 cm into the side walls.
- **Lids:** inset 5 cm and 5 cm lower, off the band's face and top.
- **Check:** `Tools/LevelGen/analysis/check_overlaps.py` finds 0 problems;
  the pre-fix flush corners show as 20 cm overlaps.

**Air conditioners** (user: "add ocasional air conditioners"):
- 12 AsiaSlum sets (`SM_AirConditionerFrame_A_001` + `SM_AirConditioner_A_001`
  + `SM_AirConditionerFan_A_001`) on plain tiles.
- Offsets from the pack's demo map; 2.3 m up on street floors, 1.5 m up on
  upper floors.

**Rebuilt:** 2,283 actors, 2,302 in `BackAlleys/`. Traces unchanged. Saved.
- One laundry item failed to place (a bridge glitch); it was re-placed by
  hand with the plan's transform.
- **Captures:** the corner, a bare CHB wall and an AC unit look right; no
  material errors in the log.

**Blockouts only (2026-11-03, current; standing rule):** "forget all the
dressings and, just make the building block outs. No other objects in the
level besides building blockouts as a rule."
- **Kept** (the user's answer): the buildings, the gameplay actors, the
  gallery deck and stairs.
- **Removed:** cover (stand-ins, kiosk, barriers, drums), pickups, dressing
  (including the AC units and antennas), decals.
- **Generator:** the `COVER`, `PICKUPS` and `DRESSING` switches are False; the
  code stays behind them.
- **Level:** 1,927 actors in `BackAlleys/`.

  | Folder | Actors |
  |---|---|
  | `Blocks` | 1,631 |
  | `Lids` | 75 |
  | `SpawnDoors` | 192 |
  | `Gallery` | 16 |
  | `Gameplay` | 13 |

  - Outside it: only engine and environment actors (sky sphere, sun, sky
    light, fog, reflection capture, floor, nav and lightmass volumes).
- **Checks:** traces unchanged; the overlap check is clean. Saved.
- **More windows, as the default** (user: "increase the number of windows",
  "increase it by default"): `P_GROUND` windows 0.25 (was 0.09), `P_UPPER`
  0.40 (was 0.13).
  - 106 window tiles (was 50).
  - Rebuilt: 1,966 actors (`Blocks` 1,683). Traces unchanged. Saved.
- **One material per block face** (user: "Keep the texturing consistent per
  block face"):
  - `face_mats[side]` is picked once per block side from `FACE_MATS`
    (concrete over blocks 0.45, plain concrete 0.2, bare blocks 0.15, white,
    yellow and blue paint 0.1 / 0.06 / 0.04).
  - The pick covers every storey and opening; each door end wall gets one
    material too.
  - The patchwork rules (street-floor block, patches, patched-in openings)
    are removed.
  - **Result:** 90 faces, 0 mixed; 104 windows.
  - Rebuilt: 1,960 actors (`Blocks` 1,677). Traces unchanged. Saved.
- **Per storey, more colours** (user: "second floor material can differ from
  ground floor"; "make more variant colors of MI_BackAlleys_CHB"):
  - **Per storey:** `face_mats[(side, storey)]`; an upper storey keeps the
    lower one's material 40% of the time.
  - **14 new instances of `M_BackAlleys_CHB`:**
    - 10 paints: tinted `T_plaster_01`, coverage 0.72. Mint, Pink, SkyBlue,
      Cream, Peach, Lime, Lavender, Teal, Salmon, PaleYellow.
    - `_ConcreteWarm` and `_ConcreteDark` (coverage 0.8).
    - `_BareLight` and `_BareDark` (`BlockTint`).
  - **`FACE_MATS`:** concrete 0.5, bare blocks 0.15, paints 0.35.
  - `create_chb_material_ue.py` now creates missing assets only.
    `REBUILD = True` rebuilds them, with the editor closed only.
  - **Result:** 165 face-storeys, 0 mixed.
  - Rebuilt: 1,958 actors. Traces unchanged. Saved.
- **Corner columns** (user screenshot: "This corner pattern is bad"):
  - 55 outside corners get a 20 × 20 cm `SM_Cube` in
    `MI_BackAlleys_Concrete`, 2 cm proud of both faces, top 5 cm over the
    band.
  - Both wall runs stop 10 cm inside the column.
  - The east/west trim runs 7 cm past the corner; the north/south trim stops
    9 cm short of its run end.
  - **The other cause:** `SM_Wall_Tile_03`'s second material slot is now
    overridden too; the pack brick showed through at corners.
- **Bands:** tried in the wall's material, then rolled back to
  `MI_BackAlleys_Concrete` (user).
- **Stain decals** (user: "I want stain decals next"; the one exception to
  blockouts only):
  - `STAINS = True`, `DECAL_CAP` 200, in `BackAlleys/Decals`.
  - **Mix:** grime around doors (`MI_Decal_02/05/08`), foot splash, streaks
    from the band and from window sills (`MI_Decal_Dirt_06`, 139 of 200).
  - These are pack decal materials; the isolation rule covers materials we
    create.
- **Rebuilt:** 2,213 actors (`Blocks` 1,730 with the columns, `Decals` 200).
  Traces unchanged. Saved.
- **Stains reworked** (user: "meant to be stretched to the entire wall", a
  hand-placed reference, "only use the dirt decal", "not all of them"):
  - **The decals:** Favela's wall decals are whole-wall masks (drips
    `T_decal_07`, damp `T_decal_08`, colour wash `T_decal_02`).
  - **Wall runs:** the generator records every visible wall run per storey
    (`wall_runs`, including the 4.5 m of each door end wall that shows).
  - **Placement:** 35% of the ≤ 5 m stretches get `MI_Decal_Dirt_06`.
    - Box 500 cm tall, 1.23 × the stretch wide, centre at storey +162.
    - The mask's hard edge lands at +292, behind the trim.
    - Roll 90, depth scale 0.03.
  - **Result:** 98 decals.
  - Rebuilt: 2,111 actors. Traces unchanged. Saved. The capture matches the
    user's reference.
- **Grouped drips** (user: "stretch the decal accross up to 3 walls
  instead"):
  - Per wall tile, p 0.35. Adjacent picked tiles merge into one decal over
    up to 3 tiles (`STAIN_SPAN`), and the next tile is skipped.
  - Each run records its tile widths (`wall_runs[...]["widths"]`).
  - **Result:** 121 decals, 1.0 to 6.4 m wide.
  - Only the `Decals` folder was swapped in the level. Saved.
  - **Single-tile drips are shorter:** `DRIP_H_SINGLE` 300 cm, same edge at
    +292, so the streaks end about 1.1 m up. 94 single-tile, 27 grouped
    (500 cm). Decals swapped and saved.
  - **Then up to 4 tiles, length by span:** `STAIN_SPAN` 4; height
    300 → 500 cm linearly with the tiles covered (1–4).
    - This build: 94 / 21 / 5 / 1 decals.
    - Decals swapped and saved.
  - **Whole faces, no half blocks** (user):
    - Drips are picked per wall run (p 0.35), covering every tile of the
      run, the end half tile included. A coverage check confirms that the
      decal widths add up to each run's tiles.
    - Runs of more than 4 tiles split into equal groups of ≤ 4.
    - `STAIN_WIDEN` 1.12.
    - **Result:** 57 decals over 54 runs.
    - Decals swapped and saved.
  - **Shorter drips** (user: "shorten the length more"): `DRIP_H_SINGLE`
    230, `DRIP_H` 380, so 230 → 380 cm over 1–4 tiles, edge still at +292.
    Decals swapped and saved.
- **Decals removed, then restored as `Dirt_08`** (user: "forget the decals
  completely", then "bring it back but use decal dirt 8"):
  - `STAINS = True`, `DRIPS` = `MI_Decal_Dirt_08`. Same 57 placements, plan
    2,070 actors.
  - **In the level:** swapped to 57 `Dirt_08` drips and saved.
  - **Note:** `Dirt_08` (Decal Color 0.09/0.08/0.07) barely reads on dark
    concrete in flat lighting. `Dirt_06` (0.27/0.24/0.20) is the lighter
    one.
- **One wall material** (user: "remove the material variation"; asked:
  "All of it: one material"):
  - `ONE_MATERIAL = True`, `WALL_MAT` = `MI_BackAlleys_CHB_Concrete` for
    every face and storey.
  - The window layout and drips are unchanged.
  - Rebuilt: 2,070 actors. Traces unchanged. Saved.
  - `Blocks` reads 1,731 against the plan's 1,730: one actor not from the
    generator, left alone.
- **Covered roof terraces** (user: study Favela's corrugated-roof balcony,
  then "Yes, build them"):
  - `TERRACES = True` on the five 1-storey blocks: 142 pieces in
    `BackAlleys/Terraces`.
  - **Floor:** the lid in `MI_Concrete_01`.
  - **Parapets:** `SM_Wall_14`, 1.06 m, inset 1 cm. They run 10 cm into
    taller neighbours, and the north/south one is cut 20 cm at outside
    corners.
  - **Sheets:** a row of `SM_Slate_01`, underside 2.75 m up, 30 cm laps.
  - **Frame:** plank-pair posts (≤ 1.9 m apart) and beams on open long
    sides.
  - The tin roof sheets are removed. The face check is clean.
  - Rebuilt: 2,196 actors. Traces unchanged. Saved.
  - The full rebuild also cleared the one extra `Blocks` actor that wasn't
    from the generator.
- **Balconies** (user: "replace some of the block's second story as
  balconies instead"):
  - Six 2-storey blocks lose a 1.5 m strip of their upper storey along one
    face: B28 W, B3 W, B7 N, B26 N, B25 N, B8 N.
  - The generator splits each into a main block and a 1-storey strip
    (`<id>b`). The strip is roofed by the terrace builder.
  - The upper wall behind alternates doors and windows.
  - The layout JSON is unchanged; the split happens in `gen_level.py` after
    loading (`BALCONY_FACES`).
  - Rebuilt: 2,409 actors (`Terraces` 282). Traces unchanged. Overlap and
    face checks clean. Saved.
- **Wide roof terraces** (user's reference picture: "cut off the second story
  section completely and build on it"):
  - **Where:** 4 blocks ≥ 6 m deep lose half their upper storey along one
    face: B20 W 3 m, B24 N 6 m, B18 N 3 m, B4 S 6 m.
  - **Built:** each gets an open terrace with parapets on all open sides
    (arena edge included), and a lean-to (`lean_to()`): `SM_Slate_01` down
    the slope, 2.4 m reach, 9° fall, underside 2.9 m above the floor at the
    wall, 9 cm side laps.
  - **Supports:** plank-pair posts on the floor and a beam.
  - **Narrow balconies** re-picked: B26 N, B8 N, B7 W, B23 S, B6 S, B9 N.
  - Rebuilt: 2,541 actors (`Terraces` 408). Traces unchanged. Checks clean.
    Saved.
  - **Not built:** the reference picture's water tanks (dressing).
- **Terrace edges** (user: "main border on top of a stone bannister" and
  "wooden window frame as banisters … as variation"):
  - **Parapets:** now capped with `SM_MainBorder_04` (`ParapetCap_*`).
  - **Banisters:** 40% of terraces (`BANISTER_SHARE`, seed 41) get
    `SM_Window_Frame_02` panels at 0.74 (about 81 × 118 cm), Favela's
    banister, instead of a parapet.
  - **Parapet ends:** use `taller_at`, so the arena edge no longer counts
    as a wall to run into.
  - Rebuilt: 2,651 actors (`Terraces` 518). Traces unchanged. Checks clean.
    Saved.
- **Jalousie windows** (user's texture): `T_BackAlleys_Jalousie_BC/_N` and
  `M_BackAlleys_Jalousie` (ours, made headless by
  `Tools/LevelGen/create_jalousie_ue.py`).
  - The 98 window inserts are now the engine plane: 1.10 × 1.33 m, 9 cm into
    the opening, roll +90 so it faces out. Fixed in place in the level and
    in the generator. Saved.
  - **Textures:** set to stretch to a power of two and capped at 1024; they
    first built at 1254 px uncompressed. They recompress on next load.
  - **Then replaced** by the user's double-pane set (1024 × 1024):
    `T_BackAlleys_JalousieDouble_BC/_N` and `MI_BackAlleys_JalousieDouble`.
    The 98 windows were switched in the level, and the generator uses it.
    Saved.
- **Doors:** AsiaSlum `SM_HouseDoor_B_003` replaces Favela's `SM_Door_01`
  plus jamb, and the AsiaSlum `SM_HouseDoor_A_004`. 43 doors.
  - Scaled to the Favela door opening (110 × 218 cm × the tile stretch),
    10 cm into the wall. The jamb is removed (the door has its own frame).
  - The fit is checked in numbers and in a capture.
  - Rebuilt: 2,608 actors. Traces unchanged. Saved.
  - **Then replaced by the user's five plane doors** (2026-11-03): timber,
    green plywood, blue plywood, corrugated metal and painted steel.
    - Each is 1024 × 2048 with its own frame. Imported by
      `Tools/LevelGen/create_doors_ue.py` into `BackAlleys/Textures` and
      `/Materials` (`MI_BackAlleys_Door_<Name>`, parent
      `M_BackAlleys_Jalousie`; Wood or Metal surface type).
    - Placed as an engine plane filling the 110 × 218 slot, 2 cm in, with
      one texture per door chosen at random.
    - All 43 wall doors were swapped in place and saved. The B2 AsiaSlum
      frames keep `SM_HouseDoor_B_003`.
  - **Then mixed with AsiaSlum steel** (user, same day). Each slot is one of
    the five planes or the louvred `SM_HouseDoor_B_003` alone.
    - Half the planes sit behind a grille (`SM_HouseDoor_A_002/_004/_005`),
      fitted by bounds (`steel_door()` in `gen_level.py`).
    - Doors open right-handed: hinges on the right seen from the alley. The
      planes are mirrored for this.
    - In the level: 43 doors plus 25 grilles. Saved.
    - The grilles are turned so their hinges face inside: yaw + 180 plus a
      mirror along the run, which keeps them right-handed (user: "Turn the
      grilles").
- **Houses, heights, setbacks and metal roofs** (2026-11-03, user: "All four
  at once", after a back-street photo). Details in `Tools/LevelGen/LESSONS.md`.
  - **Houses:** blocks 9 m or longer split into houses 4.5-7.5 m wide.
  - **Heights:** free houses get 3.4-4.2 m storeys. Some get a third storey;
    4 inner ones become 1-storey corrugated-roof houses.
  - **Setbacks:** open street faces are set back 0, 0.3 or 0.6 m, inward
    only.
  - **Fixed:** the deck, stairs, spawn-door, shop-row, B10 and B11 houses
    keep 4 m storeys and their walls, so the gameplay geometry is unchanged.
  - **Walls:** exposure is now computed geometrically per house and height
    (`side_intervals`, `cover_top`), not on the 1.5 m grid.
  - **Roofs:** sloped corrugated roofs (`SM_Slate_01`), single slope 5-10
    deg or two-sided 12-15 deg, never flat (3 deg minimum). The gaps under
    them are filled in the wall material, with `SM_Ramp` gables. About 10%
    of houses keep flat concrete roofs.
  - **Rebuilt:** 3,195 actors (was 2,594). Traces unchanged (stairs
    400/238/74, deck 400, spawns clear). Saved.
  - **Nav checked offline** (`analysis/check_nav_roofs.py`). No roof joins
    the deck or stairs, and enemies only pick reachable points.
  - **Not checked yet:** the Deck budget at the higher actor count.
- **Metal roofs redone with a kisame** (2026-11-03, user's shanty photo and
  "theres usually a kisame there", answered "Both"). Details in
  `Tools/LevelGen/LESSONS.md`.
  - **Slope:** mostly single slopes (two-sided 15%).
  - **Sheets:** patchwork corrugated `SM_MetalPlate_A_001`–`004` (mixed
    lengths, real laps, skew, ragged eave). They replace `SM_Slate_01`:
    364 tris against 2,872. Finishes are our own
    `MI_BackAlleys_MetalSheet_Galv/RedOxide/Rust`: one main finish per roof,
    and 25% of the sheets are replacements in another.
  - **Frame:** the walls stop at the flat ceiling (the lid). The roof sits on
    a frame 42 cm up. Boards in one paint per house close it in:
    - timber fascia under open eaves;
    - level kisame boards under the overhangs;
    - barge boards on open slopes;
    - one weatherboard per side, from the wall top to the kisame;
    - on sloping sides, a timber-painted wedge (`SM_Ramp`) above the board,
      sealing the side up to the sheets.
  - **Flashing:** galvanised strips where a roof meets a taller wall, and a
    ridge cap on two-sided roofs.
  - **Placement:** tilted pieces use `put_axes` / `axes_rot`
    (`FMatrix::Rotator`).
  - **Wall mix:** walls are `MI_BackAlleys_CHB_Concrete`. Faces with no door
    or window on any storey are the user's `MI_BackAlleys_HollowBlocks`
    (UV-mapped, stretches with tile scale) 30% of the time (`P_HOLLOW`,
    `WALL_MIX_RNG` seed 107: 16 of 52 windowless faces, 46 tiles). A face never
    mixes; neighbours may differ. This replaced the earlier mixes.
  - **Paint:** half the houses take one `MI_BackAlleys_PaintedWall_<Colour>`
    (`P_PAINTED`, `PAINT_RNG` seed 103: 21 of 41). Faces with openings always
    take it, windowless ones half the time (`P_PAINT_SIDE`), hollow-block faces
    never. Parapets and fully painted corners follow it.
  - **Music:** `Music_Start`, an `AMusicTrigger` in `BackAlleys/Gameplay` playing
    `DarkCrimes` from the level start. `plan3_gameplay.json` has it; the placer skips it if present.
  - **Gallery rail:** `SM_Rail_A_001` scaled to 1.05 m on the deck's south, west and
    east sides. Blocks movement; bullets pass between the bars.
  - **Building dressing (2026-11-04):** a generator pass over blank tiles. Hollow-block
    faces and thin walls (1.5 m blocks with no openings, runs under 2 m) stay empty. 11
    overhanging rooms (`SM_Balcony_A_003`, 1.2-1.5 m deep, with a plane door on the wall
    behind), 11 stacked downpipes on eave faces (one per house at most), 20 wall air
    conditioners, plywood patches at real sheet size in 25 groups of two or three, 15 single
    tin patches, vent blocks on 50 tiles at one height and row count per face, door steps on 19
    of 22 doors. Nothing on the walls the stairs run against, below their top.
    `analysis/check_dressing.py` tests these. Rooms and air conditioners block shots; patches,
    vents and pipes have no collision. New materials: `MI_BackAlleys_Ply_*` (Wood surface),
    `MI_BackAlleys_VentBlock_*`, children of `M_BackAlleys_HollowBlocks`.
    *Since 2026-11-13 (user: "I added a Plywood texture on the content folder. Use that instead
    of whatever you are using"), plywood walls (the story level's alley rooms, cells and wooden
    storey) use `MI_BackAlleys_Plywood_World`: the user's `T_Plywood_BaseColor` / `_Normal_DX` on
    the world-mapped `M_BackAlleys_HollowBlocksWorld`, 122 cm a repeat, Wood surface. The
    textures are resized to 1024 at build, with mips. The patches keep the `MI_BackAlleys_Ply_*`
    above ("keep the patches as they are. The one I added is for actually plywood walls"). The
    covered alley's plywood rooms are one box per stretch of wall ("use less boards on the Alley
    section"). The studs behind plywood are `MI_BackAlleys_Timber_World` (AsiaSlum's
    `T_WoodFrame_A_001`, world-mapped 60 x 250 cm; user: "Give them timber"). LESSONS:
    *Plywood: the user's texture*.*
  - **Laundry (2026-11-04):** only where somebody could reach it, no collision. Lines on 4
    balcony strips and in 5 overhanging rooms, clothes on the gallery rail, racks under 6
    second-floor windows and beside 5 ground doors, and 3 lines over a street, each from
    beside a second-floor window to a second-floor wall. A plan item's `draw` sets
    `LDMaxDrawDistance`: 35 m here. Clothes use the pack's four LODs, lines are two engine
    cubes instead of the 1,208-tri rope mesh.
  - **Street dressing (2026-11-05):** a last generator pass with a switch per group, so nothing
    before it moves. 475 actors: 11 wire spans and 7 runs along walls (never under 5.6 m), 10 meter
    boxes with conduits, 15 water tanks, 10 aerials, 5 bulbs, 10 tubes, 8 street lamps, 4 shutters, 4
    gates, 8 tarps, 9 blank signs, 57 window sills, 5 rebar stubs, 20 peeling-paint decals. Plan items
    gain `light` (a Static point or spot light's settings) and `noshadow`; `vol` gives
    `ForceVolumetric`, so none of it adds lightmaps. Culled at 35, 50 or 80 m by kind. Lights in
    Candelas: bulb 4.5, tube 6, lamp 40, for a night version: the level stays in daylight, so `STREET_LIGHTS_ON` is
    False and only the unlit fittings are placed. Since then: long signs only,
    84 wires at the second floor, and a low layer of 115 at the top of the ground floor (never under 3 m,
    over the gallery only above 6.2 m), 969 wire actors in all, not traced on the Deck. Posters: 300 planes
    from the user's placeholder images, about 61 x 91 cm in blocks up to the trim, `M_BackAlleys_PosterPaper`
    (masked, two texture samples, brightness capped at 0.55 like the wall paints) wearing each copy by where it
    stands, on `STREET_POSTERS`. They also go on hollow-block faces, door end walls, B2's plain stretches and
    the wall under a room, stopped there only by its struts, and fit under vent blocks in shorter bands. Everything on a street-level wall stays 40 cm from
    the ends of its face (`FACE_EDGE`). Visible `SM_Shop_A_001` stalls are closed with a wall just behind the frame and a roll-up
    shutter (`BackAlleys/Shutters`); the one buried behind `B6h2` is removed. 7 power poles (`BackAlleys/Poles`, Concrete surface) with 5 pole-to-pole lines and
    24 bundles down to the houses' boxes, 1,828 wire actors in all; 30 tyres on roofs; 32 water meters at wall feet, in 20 lots spread across the level; 16
    graffiti decals from the user's masks on clear walls and shutters, not on thin walls, plus big crew tags (2-4 m) on the upper storeys of hollow-block walls. Tyres,
    meters and graffiti have no collision. Posters are 1.8 times the 61 x 91 cm sheet where the wall allows, and nothing is pasted or painted within 90 cm behind a post. Ground: 138 world-mapped planes
    (`BackAlleys/Ground`, `IgnoreOnlyPawn`, surface per piece, no nav) of poured concrete bays and repairs over the old asphalt; 140 ground decals (`BackAlleys/GroundDirt`, reaching about 1 cm above the road, wall-foot dirt and stains lined up with the floor lining's edge); 129 litter props with no collision
    (`BackAlleys/Litter`); 188 props in `BackAlleys/Props`: monobloc chairs, stools and a bench, clean wooden tables, benches and stools (these stop shots, pawns walk through), buckets, potted plants on balconies and by doors, rice sacks on balconies. New materials: `M_BackAlleys_GroundPour`, `MI_BackAlleys_Ground_*`, and:
    `MI_BackAlleys_Sign_*` (Metal surface, no lettering), `M_BackAlleys_SignBoard` and `MI_BackAlleys_SignBoard_<name>` (2026-11-07: the user's five lettered
    boards cropped onto `SM_Sign_A_001`'s street-side panel, u 0.041-0.462 v 0.788-0.963 of slot 0, Wood surface; the sign is sized to the board's shape,
    `SIGN_BOARDS`), `M_BackAlleys_PeelDecal` and
    `MI_BackAlleys_Peel_*`, `M_BackAlleys_Tyre` and its instance (`Brightness` 0.35), `MI_BackAlleys_WaterMeter` (brass),
    `M_BackAlleys_SprayDecal` and `MI_BackAlleys_Spray_<name>_<paint>` (one texture sample for the mask, one for wear).
  - **Awnings:** over windows and doors: `SM_awning_base_01` with a corrugated
    `SM_MetalPlate_A` sheet, no collision. A house has them or not, and a face has
    them on all its openings or none.
  - **Bands and borders:** on painted faces the band always matches. The border between storeys goes where wall and band
    match. Between the floors each building has one of three, from shuffle bags: no
    border, a border (always with a contrasting band), or the band 15 cm proud
    (not on houses touching the gallery). Choices draw from `shuffle_bag` so nothing
    repeats visibly (user: "have the player not see patterns").
  - **Stairs:** two `SM_Stair_A_001` flights in line, 7 m run for the 4 m rise
    (about 30 deg, risers 13-17 cm), a landing at 2 m on two pillars. They run 2 m
    past the layout's stair rect.
  - **Window grilles:** every ground-floor window, 37. Five low-poly kinds
    (`WIN_GRILLES`), from a shuffle bag per house, fitted to the opening, no
    collision.
  - **Building floors:** houses and door end walls stand on 18 cm concrete
    slabs, proud by 8 cm over open ground (`FLOOR_H`, `FLOOR_OUT`), so doors
    have a riser. A last pass lifts all building folders by `FLOOR_H`; the road,
    gallery and gameplay points stay put.
  - **Drips and treatments:** a drip's hard top edge hides behind a border or
    protruding band. With no border, lower floors get no drips; a face that had
    them gets top-floor drips instead.
  - **Textured parent:** `M_BackAlleys_HollowBlocks` (Concrete) is the master
    of the hollow-block, jalousie (overrides to Glass) and door instances.
    `M_BackAlleys_Jalousie` is unused. A material instance's physical material
    only applies with `bOverridePhysMaterial` on.
  - **Timber:** weatherboards and wedges use `M_BackAlleys_Boards`
    (`MI_BackAlleys_Boards_Natural/Blue/Green/Brown`), mapped from world
    position because the pack wood textures are atlases with smeared padding.
    Flashing and ridge caps use `MI_BackAlleys_Flashing`. The fascia, barge
    and kisame stay on the beams' own UVs.
  - **Status:** 3,602 items (roofs 762). Overlap and nav checks are clean.
    Rebuilt in the level on 2026-11-03. The flashing and weatherboards were
    then swapped in place, and the 25% wall mix was re-applied. The level
    matches the plan.
- **Implications:**
  - Encounters now play with no cover.
  - The pickups listed in the layout aren't placed.
  - The goal (20 kills) and the director are unchanged.

**Didn't fit / open:**
- No jeepney or tricycle in any pack; still stand-ins.
- Favela's green window grilles (`SM_Window_Frame_01/02`) and small concrete
  canopies are left out, because their placement wasn't clear from the dump.
- **Actor count:** about 2.5× the AsiaSlum build, so per-block merging is
  required before a Deck measurement.
- Not walked by the user in PIE yet.

### Normal map depth (2026-12-07)

No Lumen and no ray tracing, so surface detail has to come from the normal
maps, and ours read too flat (user: "we may need to exagerrate the normal map
details", "this goes for most of the generated stuff").
- **Rule:** every normal map we generate is boosted x2.5 (surface slopes
  times 2.5, renormalised) by `Tools/AssetGen/boost_normals_bl.py`, run after
  any texture generator. It keeps the first original in
  `Saved/NormalBoost/orig/` and a hash per file in `manifest.json`, so
  reruns never compound, and a map a generator rewrote is taken as the new
  original. Change `BOOST` there to tune all of them at once.
- **Covered:** ClaudeMade sets, the Tripo props (FishballCart, GasStove,
  GravelHeap, SandHeap, SantoNino, TahoBuckets), and the level's own maps in
  `Saved/LevelGen/import` (jalousies, plywood, vent blocks, sign).
- **Not covered:** pack textures and their exports, the user's hollow-block
  texture, the Favela door copy, and the jeepney (baked from its own high
  poly, so its depth is already real).
- **Wood is cut in, not raised** (user: "flip the wood normals so the grain
  goes inward"). The wood recipes raise the latewood, so the grain stood
  proud. The maps named in `INVERT` (`T_CM_Wood_N`, `T_SalaWood_N`,
  `T_BackAlleys_Plywood_N`) get their slopes negated while boosting. A new
  wood map goes on that list.
- **Into UE:** `boost_normals_reimport_ue.py`, headless with the editor
  closed (the bridge can't reimport). It finds each texture by its import
  source and keeps its settings.

### Asset manifest (`Tools/AssetGen/`, 2026-11-03)

The asset thread owns `Tools/AssetGen/`. The level generator reads from it
and doesn't edit it.
- **`measure_ue.py`** runs headless through `RunUnreal.ps1`: read-only, no
  bridge, about 3 minutes with the editor open. It writes
  `manifest/index.json`, keyed by object path, plus one file per pack.
  - Units are local, unscaled cm.
  - Per mesh: bounds, `pivot` and `extends` (which way it runs from the
    pivot); `slots` with blend mode and area share; LODs; `collision`
    (`complex` / `simple` with boxes / `none`); sockets; `sides` and
    `open_faces`; `normal_spread`; `corners` (≤ 40 vertices).
  - `openings` for wall and frame pieces (4 cm grid); `top_profile` for
    stairs, floors and roofs.
  - Field reference: `Tools/AssetGen/README.md`.
- **Rule:** fit kit pieces from the manifest, not from hand-typed bounds.
  When a new mesh enters the generator, add it to `MESHES` and rerun.
- **5.8 Python gotchas found:**
  - `MeshDescription.get_triangle_vertices` returns `VertexID` structs.
    Read the index from `.id_value`.
  - Triangles wind **clockwise** (Unreal's front face), so
    `(b − a) × (c − a)` points *into* the mesh. Negate it for the outward
    normal.
  - Enum properties stringify as `<Enum.NAME: n>`; parse out the name.
  - `FKConvexElem.vertex_data` isn't readable, so convex hulls are counted,
    not boxed.
- **Budget, 2026-11-03 build** (3,195 actors, 3.14M LOD0 triangles):
  - `SM_MainBorder_04`: 918 × 2,510 = 2.3M (73%), with complex
    collision.
  - `SM_Slate_01`: 233 × 2,872 = 670k.
  - Everything else is under 100k combined per mesh.
  - Proposed: our own low-poly trim (about 30 triangles, box collision)
    and corrugated sheet (100–200 triangles), made headless with Geometry
    Script. **TBD: the user's OK.**
- **Painted roof sheets (2026-11-03, user: "Yes, make them"):**
  `create_metal_sheet_ue.py` makes `M_BackAlleys_MetalSheet` with our own
  copies of `T_MetalPlate_A_001_D/M/N/R`, and three instances: `_Galv`, the
  pack look; `_RedOxide`, faded primer; `_Rust`, dark old rust.
  - **Paint layer:** `PaintColor` covers the sheet (`Coverage`) wherever
    the texture isn't rusty. The rust mask is `saturate((D.r − D.b) × 6)`
    against `Wear`.
  - Paint keeps the texture's shading, and painted parts go non-metallic
    at roughness `PaintRough`.
  - `BaseTint` darkens the unpainted metal.
  - Metal surface type. UV0 tiles at 1 and `MetalScale` is 0, both copied
    from the pack instance.
  - **Colours:** tuned offline with `preview_metal_sheet.ps1`. Not yet seen
    lit: the shader compiles on the first editor load.
- **Texture hollow blocks (2026-11-03):** the user had GPT turn the Favela
  red brick (`T_Bricks_01_BC`) into concrete hollow blocks, keeping the
  brick's layout and UVs.
  - **The repair:** GPT's face mask lost about a third of the joints, so
    `repair_chb_texture.ps1` rebuilt them from the source's joint grid
    (11 courses, 70 head joints).
  - **The normal map:** the repair rebuilt it as well (DirectX); GPT's
    own normal map only had the joints its mask kept.
  - **Assets:** `T_BackAlleys_HollowBlocks_BC/_N` (2048) and
    `MI_BackAlleys_HollowBlocks`, an instance of `M_BackAlleys_HollowBlocks`
    on UV0 at roughness 0.9 with the Concrete surface type.
  - It maps on the Favela tiles' UV0 as their brick did, so it stretches
    with tile X scale; the procedural `M_BackAlleys_CHB` is
    world-aligned.
  - **Repair dropped (user: "I dont want that" → "Use GPT's original"):**
    `MI_BackAlleys_HollowBlocks` now uses GPT's texture and DirectX normal
    unchanged, as `T_BackAlleys_HollowBlocksGPT_BC/_N`.
    - Re-pointed through the bridge (`MaterialInstanceTools`), because the
      open editor had the instance loaded. Then saved alone with
      `AssetTools.save_assets(asset_paths)`.
    - The repaired `T_BackAlleys_HollowBlocks_BC/_N` are unused.
  - **In the level:** faces with no door or window only, never a whole
    house. See *Wall mix* in the level's build notes.
- **Paint materials (2026-11-04):** user: "a wall material based of the look
  of the decal paints, and variants of the decal of usual philippine house
  colors, so I can use it if I want the color change outside of the tile
  face boundaries".
  - **What Favela's paint is:** `M_Decal_01` is a flat `Decal Color` through
    a mask (`T_decal_02`). All the imperfections are in that mask. The other
    `T_decal_01`–`06` are graffiti.
  - **Decals:** `M_BackAlleys_PaintDecal`, with our own copy of `T_decal_02`,
    plus `MI_BackAlleys_PaintDecal_<Colour>`.
  - **Wall material:** `M_BackAlleys_PaintedWall`, with
    `MI_BackAlleys_PaintedWall_<Colour>`. `T_Concrete_01` under the same flat
    paint, world-aligned like `M_BackAlleys_CHB`.
    - **Mask:** `T_BackAlleys_PaintChips`, the inside of `T_decal_02` cut to
      tile (`make_paint_mask.ps1`), every 2.7 m.
    - **Repetition:** two samples of it, switched by the concrete's own
      blotchy colour at 4.3 m.
    - **Not `T_Wall_H`:** it's a brick wall's height map, so it wears paint
      away in brick shapes.
  - **Colours (12):** White, Cream, Yellow, Peach, Salmon, Pink, Mint,
    AppleGreen, SkyBlue, Teal, Lavender, Terracotta. Dusty, at most about
    0.55 linear (Favela peaks near 0.34). The same values in both sets, so
    they match. Picked from general knowledge, not from photos.
  - **Cost:** the wall material is 386 pixel instructions and 7 samplers
    (`M_BackAlleys_CHB`: 408 and 9). The decal is 360 on top of the wall, per
    covered pixel. Not measured on the Deck.
  - **Not in the level:** §8 of `Claude-Rules.md` allows only
    `MI_Decal_Dirt_08` as a generated decal. These are for the user to place.
  - **Checked** only in a headless lit preview
    (`preview_painted_walls_ue.py`), not in the level's lighting.
- **Default `WorldGridMaterial` slots** need an override wherever they're
  placed: `SM_MetalPlate_C_001`, `SM_Sign_A_001`, `SM_Cable_A_005`,
  `SM_AirConditioner_A_001`, `SM_HouseDoor_A_002` slot 1, and the engine
  Plane and Cube.

## Picture doors, patios and the tindahan (2026-12-10)

House-front pieces added to the slum kit. Rules: `Claude-Rules.md` section 8. Method and history: `Tools/LevelGen/LESSONS.md`.

**Picture doors.** A door that doesn't open is one engine plane (1.10 x 2.18 m, 2 cm inside the wall face) with an instance of
`M_BackAlleys_PictureDoor`. One material draws the door picture, tints it through a mask, then lays a grille picture over it with its
own tint and an offset shadow.
- Parameters: `Door`, `DoorMask`, `DoorCrop`, `DoorTint`, `Grille`, `GrilleMask`, `GrilleCrop`, `GrilleTint`, `GrilleShadow`,
  `GrilleOn`, `ShadowDepth`, `Roughness`. No normal map.
- Pictures: 4 doors (Flush, Panel, Steel, Louvre) and 3 grilles (Diamond, Bars, Lattice), `T_BackAlleys_PDoor_<X>_BC` and `_M`.
  The masks are `TC_Default` with sRGB off: imported as `TC_MASKS` the material fails to compile and shows the grey checker.
- Instances: 12 bare and 24 grilled, `MI_BackAlleys_PDoor_<Door>_<Tint>[_<Grille>_<GrilleTint>]`, listed in
  `Tools/LevelGen/doors/door_pool.py`. Built headless by `create_picture_doors_ue.py`.
- Placement: ground floor always grilled, upper floors always bare (`passes/walls.py`).
- If an instance shows the checker after a texture fix, recompile the parent (`MaterialTools.recompile` through the bridge).

**Gated patios.** The ground-floor front of a house is set back 1.8 m behind a low wall at the lot line (`Tools/LevelGen/patio_job.py`
writes the job, `patio_apply_ue.py` applies it through the bridge, in place).
- Pieces: return walls (`SM_Wall_Tile_03`), a soffit plane, the low wall (`SM_Wall_14`) with a stone cap (`SM_MainBorder_04`), a
  1.0 m gate opening in front of the door.
- Gate: `SM_PatioGate_Scroll_Low` (1.00 x 1.20 m) on an open patio, `SM_PatioGate_Scroll_Full` (1.00 x 2.98 m: door-height leaf with
  a sheet lower half, grille transom above) on a caged one. Cage: `SM_WindowGrille_Scroll_Window` side by side from the cap to the
  slab. All in `/Game/ThirdPerson/Props/ClaudeMade/WindowGrille/`, pivot bottom-centre, standing toward local +Y.
- Paint: cage and gate share one `MI_CM_Steel_*` per house (`STEELS` in `patio_job.py`).
- Not in a patio: awnings, posters, graffiti. No downpipe in front of a gate.
- Built so far in `Lvl_01_Slum`: `M28h3`, `M22h3` (open), `M40h5`, `M22h5` (caged). Neither generator builds them yet.

**Tindahan.** One per level. The service window is a picture on one plane (2.0 x 1.33 m, foot 0.95 m up) with
`MI_BackAlleys_Tindahan_Window`, an instance of the poster paper material with tear and fade off (`create_tindahan_ue.py`). Round it:
a stone ledge (`SM_MainBorder_04`), the kit's tin awning, a sari-sari sign board, and a `BP_Light_WallTube` under the awning. Collision
profile `PosterPaper`, so shots hit the wall behind. In `Lvl_01_Slum` it is on `M40h4`'s north face.

**Image generator.** `Tools/ImageGen/gen_image.py` calls OpenAI's Images API with the key from the user's environment and writes to
`ArtSource/Generated/<date>/`. A generated picture goes into a level only after the user approves it, unedited.

## Arena mode: 3 maps × 5 levels (planned 2026-11-08)
- **Design (user, 2026-11-08):** 3 arena maps, 5 levels each, all on the same map. Level 1 is 15 low-level
  goons; level 5 is 50, from goons up to bulletproofed pros. Lore: *Arena mode: 3 maps × 5 levels*, which
  also lists what's `[UNDECIDED]` (structure, failure, roster, armour, scoring). Nothing built yet.
- **Counts are totals, not alive at once.** `AEncounterDirector::MaxAlive` is 6 for the Deck budget; a level's
  count is the kills to clear it, topped up to the cap. Difficulty rises through the mix (tougher types,
  armour), top-up pace and spawn directions before the cap, which is the expensive lever. Any cap above 6
  needs a Deck trace.
- **Likely shape (to confirm against the design answers):**
  - An arena level as data: total count, alive cap, a mix that changes over the level (goons first, pros
    late), optional waves with a breather between them. The director reads the level it's given.
  - The arena kill cam on the last kill of a level (already the rule for fixed-count arena fights).
  - The "no exit actor in arenas" rule stands; moving between levels or back to the menu goes through the
    menu / director, not an exit.
- **New work it needs:** an armoured ("bulletproofed") enemy, meaning armour on the damage path (torso
  reduction; head and limbs as the counter), a look that reads at a glance (CC2 outfit) and its own hit
  feedback (the `Body_armor` impact sound is already in the project, kept for this).

## Main menu (2026-11-07)
- **The idea (user):** a live scene behind the menu with a static camera. `Lvl_MainMenu` is the
  menu's map; scenes are loaded into it and the menu switches cameras instead of maps. Later each scene
  is trimmed to the section its camera shows; 3-5 scenes, one menu.
- **Maps:** `Lvl_MainMenu` is the hub, a new empty map without World Partition. Scene 1,
  `Lvl_MenuScene_BackAlley`, is a copy of `Lvl_BackAlleys_Arena`, made through the bridge and saved
  (7,191 actor files after the strip). `Tools/LevelGen/menu_hub_ue.py` (headless) stripped it and made the
  hub. It removes everything in `BackAlleys/Gameplay`, any `/Script/ProjectBopis` or
  `/Game/ThirdPerson/Blueprints` actor, and `PlayerStart`, the navmesh volume and nav data. That came to 18:
  8 spawns, 3 wander points, `EncounterDirector`, `Exit_ArenaCleared`, `Music_Start`, `PlayerStart`,
  `NavMeshBoundsVolume`, `RecastNavMesh`, `AbstractNavData`. The buildings, dressing, physical props, decals,
  sky and lights stay.
- **Gotcha, copying and renaming these maps:** they keep one file per actor. Headless `rename_asset` and
  `duplicate_asset` move or copy only the `.umap` and leave the actor files behind (2026-11-07: a scene of 8
  actors). Copy and rename them in the editor (the bridge's `AssetTools.duplicate` / `move`, then save), which
  carries the `__ExternalActors__` folder along. Headless edits to a map the editor has loaded leave the
  editor's copy stale, so restart the editor before opening it there.
- **Lighting:** the copy doesn't point at the arena's `BuiltData` and has none of its own, so it starts unbaked. The
  user bakes it whole, with no cut-down (2026-11-07: "I'll bake the lights, but wont cut the level"): open
  `Lvl_MenuScene_BackAlley` itself to bake. Whether baked lighting shows when it is loaded into the hub as a level
  instance is still to check (it loads at the origin, so the lightmaps line up).
- **Camera:** `BP_MainMenuCamera` (`/Game/ThirdPerson/Blueprints/MainMenu/`), parent `CineCameraActor`
  (focal length, aperture and focus for a film look). The user places it in the map and frames the shot.
- **Loading scenes: Level Instances (user, 2026-11-07).** `Lvl_BackAlleys_Arena` (and so the copy) is a World
  Partition map with streaming off (from the template's Sandbox), so classic sublevels are out. Each scene
  is its own map, loaded at run time with `ULevelStreamingDynamic::LoadLevelInstanceBySoftObjectPtr` and
  unloaded when the menu moves on. Runtime Data Layers were the alternative (every scene in one map).
  - **Layout (user, 2026-11-07):** `Lvl_MainMenu` is a small hub (menu game mode, no geometry);
    `Lvl_MenuScene_BackAlley` is scene 1. Each scene map carries its own
    `BP_MainMenuCamera`, so the angle travels with the scene; the menu finds it in the loaded level.
  - **First PIE (2026-11-07):** the World Partition scene does load as a dynamic level instance (its own
    World Partition initializes, ~250 ms, then `UWorldPartitionLevelStreamingDynamic::RequestLevel` loads one
    cell). But its actors aren't in the instance's own level: they arrive in that **cell level, just after
    `OnLevelShown`** (60 ms later, same frame). So the camera search on `GetLoadedLevel()->Actors` found none
    ("has no camera") and the screen stayed black. Fix: look across the world's cameras after `OnLevelShown`,
    retrying briefly. **Fixed and confirmed in PIE (2026-11-07):** `FindSceneCamera` walks the world's
    `ACameraActor`s (`TActorIterator`), skipping the hub's own and the last scene's, and retries every 0.1 s for up
    to `CameraSearchTimeout` (5 s). The shot shows with black bars left and right in a wide viewport: the
    CineCamera's Constrain Aspect Ratio, likely. Baked lighting not checked yet (the scene is unbaked).
- **Code (built 2026-11-07), `Source/ProjectBopis/MainMenu/`.** Blueprints (2026-11-07):
  `BP_MainMenuGameMode` (`Scenes` = `Lvl_MenuScene_BackAlley`, `PlayerControllerClass` =
  `BP_MainMenuPlayerController`) and `BP_MainMenuPlayerController` in `/Game/ThirdPerson/Blueprints/MainMenu/`;
  `Lvl_MainMenu`'s GameMode Override = `BP_MainMenuGameMode`.
  - `AMainMenuGameMode` (abstract): `Scenes` (`TArray<TSoftObjectPtr<UWorld>>`), `bRandomScene` (else the
    first). BeginPlay → `ShowScene(Index)`: unloads the scene on show, then
    `ULevelStreamingDynamic::LoadLevelInstanceBySoftObjectPtr` at the origin and binds `OnLevelShown`. Once shown,
    the first `ACameraActor` in the loaded level is the shot, passed to the controller; none logs a warning.
    No pawn: `DefaultPawnClass` null and `PlayerCanRestart` false.
  - `AMainMenuPlayerController` (abstract): BeginPlay sets a black manual fade, the cursor and UI-only input,
    and adds `MenuWidgetClass` if set (focused). `ViewSceneCamera` cuts to the camera (`SetViewTarget`, no blend)
    and fades in over `FadeInTime` (1 s).
  - Switching scenes later: the old scene's camera goes with its level, so a fade-out before `ShowScene` is
    still to add.
- **Menu widgets (built 2026-11-07), `Source/ProjectBopis/UI/`, shared by the main menu and the future pause menu.**
  The user: "make sure the thing is reusable in the future Pause Menu. And also that it us using WBP", "not raw
  slate". Everything on screen is UMG in Widget Blueprints; the C++ is logic bound by widget name.
  - `UMenuButtonWidget` (base of `WBP_MenuButton`): a Button named `Button` (required) and an optional Text Block
    `Label`. Per copy, in the designer: `Text` and `Action` (`EMenuButtonAction`: None = greyed out, OpenPage +
    `Page` name, Back, OpenLevel + `Level` (greyed with none set), QuitGame, Custom = only `OnClicked`). The
    label and greyed state show in the designer (`NativePreConstruct`). It finds its menu with
    `GetTypedOuter<UMenuWidget>()`. Focusable, forwarding focus to its Button.
  - `UMenuWidget` (base of `WBP_MainMenu`, later `WBP_PauseMenu`): optional Widget Switcher `Pages`, first
    child = first page. `ShowPageNamed` keeps a page history; `GoBack` (Back buttons, Escape, gamepad B) pops it,
    and on the first page calls `OnBackFromFirstPage` (main menu: nothing, so Escape still stops PIE; the pause
    menu will resume). `OpenGameLevel` switches the input mode back to game-only before `OpenLevel`, because the
    viewport keeps the UI-only mode (and its ignore-input) across maps and the game's controller sets none.
  - **Focus:** the menu is focusable; its desired focus is the first usable `UMenuButtonWidget` on the page
    showing (`UWidgetTree::ForEachWidgetAndChildrenUntil`), which forwards to its inner Button. The controller's
    `SetWidgetToFocus(menu)` lands there, and a page change re-focuses. Two hops, both UMG's own
    `DesiredFocusWidget` forwarding.
  - **Main menu layout (user):** Main: Story (OpenPage StoryPage), Arena (OpenPage ArenaPage), Options (None),
    Quit Game (QuitGame). Story: New Game (OpenLevel, unset), Load Game (None), Back. Arena: Back Alley
    (OpenLevel `Lvl_BackAlleys_Arena`), Back. The earlier `UMainMenuWidget` plan is dropped: the main menu needs
    no class of its own.
  - **Assets (2026-11-07):** `/Game/UI/Menu/WBP_MenuButton` and `/Game/UI/Menu/WBP_MainMenu`, made through the bridge
    (`BlueprintTools.create` with the C++ parent as `asset_type`); `WBP_MainMenu` is `MenuWidgetClass` on
    `BP_MainMenuPlayerController`. The bridge can't build widget trees, so `Tools/MakeMenuTrees.ps1` writes them as
    UMG clipboard text to paste. WBP_MenuButton: Button "Button" (dark, 65% opaque) holding Text Block "Label"
    (Antonio Bold 30). WBP_MainMenu: Overlay "Root" → Widget Switcher "Pages" bottom-left (140 px in, 160 up) →
    Vertical Boxes MainPage, StoryPage, ArenaPage of WBP_MenuButton copies, each with its Text / Action / Page /
    Level set on the copy. A starting look for the user to restyle.
  - **Highlight (2026-11-07, user: "the button highlight needs to be more prominent"):** the focused button is the
    highlighted one: `NativeOnAddedToFocusPath` / `NativeOnRemovedFromFocusPath` swap the Button's background
    (`NormalColor` dark 65% → `HighlightColor` warm off-white 95%) and the Label's colour (white → near black). The
    mouse over a usable button moves the focus to it (`OnHovered` → `SetFocus`), so mouse and gamepad share one
    highlight. `OnHighlightChanged` (Blueprint event) for anything more. The colours are settings on `WBP_MenuButton`.
  - **Selection frame (2026-11-07, user: "When in controller mode, always have the blue highlight around a selection",
    then "remove the blue slate thing then and replace it with a BP equivalent"):** Slate's focus ring is off for the
    whole project (`[/Script/Engine.UserInterfaceSettings] RenderFocusRule=Never`). In its place, an optional widget
    `FocusFrame` in `WBP_MenuButton` (by default a blue 3 px rounded outline Image over the Button, not hit-testable):
    `ApplyLook` shows it on the highlighted button while the menu is in controller mode, and leaves it alone at design
    time so it can be styled. Controller mode: on at start with a gamepad attached, on at any gamepad key
    (`NativeOnPreviewKeyDown`) or a stick past 0.5 (`NativeOnAnalogValueChanged`), off at a real mouse move (non-zero
    cursor delta; Slate's synthetic moves have none), which also focuses the button under the cursor. A mode change
    refreshes every button's look. In controller mode, hover doesn't move the focus, so a parked cursor can't steal it.
    (Built first as focus set with `EFocusCause::Navigation`, which made Slate draw its ring; dropped for the frame.)
  - **Menu fade-in (2026-11-07, user: "let the level fade in before activating the menu. fade it in too"):** the
    main menu controller adds the menu (and the cursor and UI input) only when the scene's fade-in ends (`ShowMenu`
    on a timer of `FadeInTime`). `UMenuWidget` fades its own opacity in over `FadeInTime` (0.4 s) every time it is
    constructed, so the pause menu will too.

## Player settings (2026-11-09)
- **User:** "Lets put Mouse and Controller Sensitivity Settings on the Pause and Main Menu". Three steps: the setting (C++),
  a slider row (C++), the Options pages (assets). Plan: *Main menu*.
- **`UBopisGameUserSettings`** (`BopisGameUserSettings.h/.cpp`, on `UGameUserSettings`): the engine makes it, through
  `[/Script/Engine.Engine] GameUserSettingsClassName=/Script/ProjectBopis.BopisGameUserSettings` in `DefaultEngine.ini`.
  `Get()` casts `GEngine->GetGameUserSettings()`. Saved per machine with the graphics, in GameUserSettings.ini
  (`SaveSettings()`), not in save games. `UBopisGameInstance`'s graphics code is unchanged: it is still a `UGameUserSettings`.
  - `MouseSensitivity` and `ControllerSensitivity` (`UPROPERTY(Config)`, default 1.0 = the game's own tuning), clamped
    to `MinSensitivity`–`MaxSensitivity` (0.2–3.0) by their setters and again after `LoadSettings`, so a hand-edited file
    can't freeze or spin the view. `SensitivityStep` 0.05 is for the sliders.
  - **Mouse:** `AProjectBopisCharacter::LookInput` scales the look vector just before `DoAim`; the weapon wheel's
    pointer isn't scaled.
  - **Controller:** `UGamepadAimComponent::ApplyStick` multiplies its `Scale` (hip and aim, the hard-over boost too);
    soft lock (snap, slowdown, follow) is unchanged.
  - Not included: invert Y.
  - **Mouse Aim Sensitivity (2026-11-17; a tester on mouse: aiming "feels like it is at 1 ... even when sens is
    reduced"; user: "put this as a setting actually"):** the mouse had no aim slowdown at all, while the stick turns at
    `UGamepadAimComponent::AimSpeedScale` (0.55) when aiming. Now, aiming with the mouse, the look is Mouse Sensitivity ×
    **`MouseAimSensitivity`** (Config, 1.0 default, same range and step) × **`AProjectBopisCharacter::MouseAimSpeedScale`**
    (0.55, the stick's) × current FOV / `DefaultFOV` (a zoom slows it further). At 1.0 the mouse aims at 0.55 of hip, like
    the stick; about 1.8 matches hip. `EPlayerSetting::MouseAimSensitivity` (appended, so saved rows keep their values).
    Row in `MakeMenuTrees.ps1`'s Options page after Mouse Sensitivity; the bridge can't add widgets, so the row in
    `WBP_OptionsPage` is added by the user (done 2026-11-17). Mouse only: the controller has no aim slider. **Tested (user,
    2026-11-18): "this is ok".**
  - Compiled clean 2026-11-09 13:27.
- **Frame rate cap and V-sync (2026-11-13; user: "Add framerate cap, default at 60 and V-sync on. Add it to the options
  menu").** Both are the engine's own settings on `UGameUserSettings`: `FrameRateLimit` and `bUseVSync`.
  `UGameEngine::Init` loads them and applies them with `ApplyNonResolutionSettings` before the first frame.
  - **Defaults (step 1, compiled clean 16:45):**
    - `SetToDefaults` is overridden: Super, then `DefaultFrameRateLimit` **60** and V-sync on. The engine calls it for
      a new file, or one whose engine version it doesn't know. From its own constructor it calls the base version,
      as C++ does in constructors.
    - Files saved before this (no cap, V-sync off) get 60 and on once, in `LoadSettings`, keyed by
      `BopisSettingsVersion` (Config, now 1). After that the player's pick stands.
    - `UBopisGameInstance::ApplyDeckOverrides` no longer forces 60 and V-sync on every start, so the menu's choice
      holds on the Deck too. The defaults are the same values.
  - **The choice row (step 2, compiled clean 16:50):** `USettingChoiceWidget` (`UI/SettingChoiceWidget.h/.cpp`) on
    `UMenuItemWidget`, with `EPlayerChoice` FrameRateLimit / VSync.
    - **Choices:** caps 30, 60, 120, 144 and Unlimited (0) in a file-local array; V-sync Off / On. A cap not on the
      list, from a hand-edited file, counts as 60.
    - **Widgets:** optional `ValueText`, `PrevArrow`, `NextArrow` (Text Blocks) and `Background` (Border). The value
      and arrows take the label's colours.
    - **Input:** the row is focusable itself. Left and right step through the list, wrapping round, in
      `NativeOnNavigation`, which returns `Stop` so the focus doesn't move; up and down navigate as usual. Accept
      (`GetNavigationActionFromKey`, plus pad A) steps on. A left click on `PrevArrow` steps back, anywhere else on.
    - **Each step:** sets the setting, then `UBopisGameUserSettings::ApplyFrameRateSettings` (only `SetMaxFPS` and
      `r.VSync` at `ECVF_SetByGameSetting`, the same as the engine's start-up path), then `SaveSettings`. Not
      `ApplyNonResolutionSettings`: from Play-in-editor that would also push the game's saved quality levels onto the
      editor.
    - **PIE (2026-11-23; user: "there is screen tearing in the PIE"):** the editor never applies the saved cap and
      V-sync at start (a packaged game does), so PIE ran with `r.VSync` 0 and its own window tore.
      `UBopisGameInstance::ApplyEditorFrameRateSettings` (from `OnStart`, `GIsEditor` only) saves the editor's
      `GetMaxFPS` and `r.VSync`, then calls `ApplyFrameRateSettings`; `Shutdown` puts both back (`r.VSync` at
      `ECVF_SetByGameSetting`, so the Options page can still set it next session), so the editor isn't left capped.
      **Still tore (user, same day):** in the editor every Slate window, PIE's own included, presents by
      **`r.VSyncEditor`**, not `r.VSync` (`SlateRHIRenderer.cpp` `IsVSyncRequired`, `GIsEditor`). So it also sets
      `r.VSyncEditor` to the saved V-sync (`ECVF_SetByCode`) and puts the editor's back on `Shutdown`. Changing V-sync on
      the Options page during PIE only takes effect next PIE.
    - **In PIE** the cap and V-sync apply to the editor too, until it's restarted or they're changed back.
  - **Assets (step 3):** `WBP_SettingChoice`'s tree comes from `Tools/MakeMenuTrees.ps1 -Clipboard SettingChoice`: the
    slider row's look with "<  value  >" (a 420 px box) in place of the slider and number. `WBP_OptionsPage`'s tree now
    has `FrameRateLimit` ("Frame Rate Cap") and `VSync` ("V-Sync") above Back.
- **The Options page:** one shared `WBP_OptionsPage` placed in both menus (user: "shared options page"), as a child
  named `OptionsPage` of each menu's `Pages`. `UWidgetTree::ForEachWidgetAndChildrenUntil` doesn't enter a nested
  user widget's own tree (only panels and named slots), hence the walk below.
- **Menu items (step 2, compiled clean 2026-11-09 13:58):**
  - **`UMenuItemWidget`** (`UI/MenuItemWidget.h/.cpp`), new base of `UMenuButtonWidget` and `USettingSliderWidget`:
    `Text`, the four look colours, the optional `Label` and `FocusFrame`, the highlight on the focus path
    (`OnHighlightChanged`), `ApplyLook` (virtual: label colour and frame here, each child its own background),
    `RefreshLook`, virtual `IsSelectable` (enabled; the button adds `IsUsable`). The mouse taking the focus is now
    `NativeOnMouseEnter` on the item (was the Button's `OnHovered`), still not in controller mode. The button's
    properties moved up by name, so `WBP_MenuButton`'s values and each copy's Text carry over.
  - **`USettingSliderWidget`** (`UI/SettingSliderWidget.h/.cpp`; `EPlayerSetting` MouseSensitivity /
    ControllerSensitivity): `Slider` (required), optional `ValueText` and `Background` (a Border, tinted like the
    button's background). Range and step from `UBopisGameUserSettings`, set in `NativePreConstruct` with the stored
    value. `RequiresControllerLock` off (Slate's `SSlider::OnNavigation` then changes it on left/right and lets up/down
    navigate), `MouseUsesStep` on. A change snaps to the step, shows ("1.00"), applies at once, and saves
    (`SaveSettings`) per key or pad step, or once at the end of a mouse drag (`OnMouseCaptureBegin/End`).
    **Gotcha:** `USlider::SetValue` fires `OnValueChanged` (Slate's doesn't), so a value equal to the stored one is
    ignored; otherwise every menu opening would write the file.
  - **`UMenuWidget`:** a file-local `ForEachMenuWidget` walk (panels, plus a nested user widget's own tree, but not an
    item's insides) for the first focus (`FocusFirstItem`, was `FocusFirstButton`), the controller-mode refresh and
    the hover-on-mouse-move. `UUserWidget::SetDesiredFocusWidget` refuses a widget outside its own tree, so focus is
    chained: the menu's desired focus is the page, the page (made focusable) forwards to the item.
- **Assets (step 3, 2026-11-09):** `/Game/UI/Menu/WBP_SettingSlider` (parent `SettingSliderWidget`) and
  `/Game/UI/Menu/WBP_OptionsPage` (parent `UserWidget`, no C++ of its own), made through the bridge. Trees from
  `Tools/MakeMenuTrees.ps1` (`-Clipboard SettingSlider`, then `OptionsPage`):
  - WBP_SettingSlider: Overlay "Root" → Border "Background" (tinted by the C++ like the button's background) holding a
    Horizontal Box "Row": Text Block "Label" (Antonio Bold 30, fills), Size Box "SliderBox" 360 px → Slider "Slider"
    (bar grey 0.4, handle amber so it reads on both backgrounds), Size Box "ValueBox" 90 px → Text Block "ValueText"
    (right-justified); plus the buttons' blue "FocusFrame" on top.
  - WBP_OptionsPage: Vertical Box "OptionsList": WBP_SettingSlider "MouseSensitivity" (Text "Mouse Sensitivity"),
    "ControllerSensitivity" (Text "Controller Sensitivity"), WBP_MenuButton "OptionsBackButton" (Back), 10 px apart.
  - In each menu: a `WBP_OptionsPage` named `OptionsPage` as the last child of `Pages`; Options → OpenPage `OptionsPage`.
    The script's menu trees hold this too, but menus already in use are edited by hand, not re-pasted.

## Pause menu (2026-11-07)
- **`UPauseMenuWidget`** (`UI/PauseMenuWidget.h/.cpp`, base of `WBP_PauseMenu`), on `UMenuWidget`: `NativeConstruct`
  pauses (`SetGamePaused`) and takes the cursor and UI input; `Resume` removes it, unpauses, input back to game-only.
  **Closing with the pause key:** while it is up, input is UI-only, so `IA_Pause` never fires. `ToggleAction` (`IA_Pause` on
  `WBP_PauseMenu`) is checked in `NativeOnKeyDown`: a key the player's Enhanced Input maps to it
  (`QueryKeysMappedToAction`) resumes from any page; repeats ignored. Without one, gamepad Start only.
  `OnBackFromFirstPage` resumes, so Escape, B and a Back button on the first page all resume; Start
  (`Gamepad_Special_Right`) resumes from any page. A new instance each time, so it starts on its first page and fades in.
- **Buttons** (copies of `WBP_MenuButton`): Resume (Back), Restart (`RestartLevel`, new: `OpenGameLevel` with no level
  reloads the current one through `ULevelTravelSubsystem`), Options (None), Main Menu (OpenLevel `Lvl_MainMenu`),
  Quit Game. The fade to black runs in real seconds, so it works from the paused game.
- **Opening:** `AProjectBopisPlayerController::PauseAction` (Enhanced Input, Started) → `OpenPauseMenu`, which adds
  `PauseMenuClass` at Z-order 50 (over the HUD) unless already paused, the level-start curtain is up, the pawn is dead,
  or a level change is fading out. In PIE, Escape stops PIE before the game sees it: test with the gamepad's Start, or P (the user mapped `IA_Pause` to P too,
  2026-11-13).
- **Assets (2026-11-07):** `/Game/Input/Actions/IA_Pause` (Boolean), set as `PauseAction` on `BP_PlayerController`, with
  `PauseMenuClass` = `/Game/UI/Menu/WBP_PauseMenu` (parent `PauseMenuWidget`). Its tree comes from
  `Tools/MakeMenuTrees.ps1`: Overlay "Root" → a full-screen BackgroundBlur "Blur" (strength 10; the user: "Use a blur, not
  just a dim"), a full-screen Image "Dim" (black, 25%), and the Pages switcher
  bottom-left with one page of WBP_MenuButton copies.
- **`IMC_Default` through the bridge:** its mappings are `DefaultKeyMappings.Mappings` (37 on 2026-11-07, some with
  modifier subobjects). `set_properties` can only replace the whole list, so new keys are mapped by hand in the editor.
- **Gotcha:** a local variable named `Player` in a player controller hides `APlayerController::Player`; UE builds
  warnings as errors (C4458), so the build fails.

## Level travel (2026-11-07)
- **The user:** "when in any state where we load another level. fade out to black before loading the next level".
- **`ULevelTravelSubsystem`** (game instance subsystem, `Gameplay/LevelTravelSubsystem.h/.cpp`):
  `FadeAndOpenLevel(Level, FadeTime = 0.6)`; no level reloads the current one; repeats ignored while travelling.
  - A black `SImage` at Z-order 1000 (like the level-start curtain) fades in over everything, because the HUD and
    menus are widgets that the camera's own fade doesn't cover. Alongside, `SetManualCameraFade(Alpha, black, true)`
    fades the sound; the engine puts the volume back on load (`SetTransientPrimaryVolume(1)` in `LoadMap`).
  - Real seconds on `FTSTicker`, so pause and slow motion can't stall it. At full black, `OpenLevel`.
  - The cover stays up through the load and comes down on `PostLoadMapWithWorld`, when the next level's own black
    has taken over (the level-start curtain, or the main menu's camera fade). Viewport content isn't cleared by
    a level load on its own, so this removal matters.
- **Users:** `UMenuWidget::OpenGameLevel` (after switching the input mode back to game-only), with
  `LevelFadeOutTime` 0.6 s; `AProjectBopisCharacter::RestartLevel` (death), with `RestartFadeTime` 0.6 s after
  `DeathRestartDelay` 3 s. `ALevelExitTrigger` already fades to black itself and is unchanged.
- **Also:** `AProjectBopisGameMode::StartAt` (*Test starts*, next), with a 0.3 s fade.

## Test starts (2026-11-11, built; not yet used)
- **The user:** "I need a way to place multiple player starts so I can test each section", "and switch where I
  want to spawn".
- **Placing (in the editor, by hand):** an ordinary Player Start per section, its **Player Start Tag** set to the
  section (`S1`…`S7`), plus the same section in its Actor Tags (the one-map, sections-as-tags rule). The level's
  own start keeps an empty Player Start Tag.
- **Choosing** (`AProjectBopisGameMode::ChoosePlayerStart_Implementation`):
  1. the editor's "Play From Here" (`APlayerStartPIE`);
  2. the start whose Player Start Tag matches `Bopis.StartAt` (case-insensitive), with "Test start: S3" on screen;
  3. the first untagged start;
  4. the engine's own pick, which is random, for a level with no untagged start.

  An unknown tag shows a warning listing the level's tags and uses the untagged start. Without this, several
  starts would make the engine spawn the player at a random one.
- **Switching:**
  - **`StartAt S3`** (console, while playing; `UFUNCTION(Exec)` on the game mode) sets the variable and reloads
    through `ULevelTravelSubsystem` (0.3 s fade);
  - **`StartAt off`** clears it (the word is needed, since packaged builds can't fill a missing argument);
  - **`Bopis.StartAt S3`** in the editor's command line sets it before pressing Play.
- **The intro skips itself (2026-12-02; user: "when I use the StartAt console command, the intro cutscene still
  plays"):** `ChoosePlayerStart` sets `bTestStart` when it returns a test start or Play From Here's
  `APlayerStartPIE`; `AProjectBopisGameMode::IsTestStart(WorldContext)` reads it. An `ACutsceneTrigger` with Play
  At Start checks it in `BeginPlay` (after `RegisterPlaced`, before building its double) and, on a test start,
  marks itself played (so a checkpoint saves it as 1) and returns: no cutscene, no After list. Without this the
  intro also put the player back at its double's end spot. A tagged start that isn't found (the warning) and a
  checkpoint reload (`RestartPlayer` skips `ChoosePlayerStart`) aren't test starts. **The After list is left out
  on purpose:** it can set off the opening fight, whose gunmen would hunt the player from the level start; what it
  unlocks or enables stays shut in a test run. Running it instead is a one-line change.

  The choice lasts until the editor closes, across Plays and reloads. `ECVF_Cheat`, so Shipping can't set it.

## Build tooling

**`Tools/RebuildEditor.bat`** (wrapper for `RebuildEditor.ps1`, 2026-10-06):
closes the editor that has `ProjectBopis.uproject` open (gracefully — save
prompts still appear; waits for exit), builds `ProjectBopisEditor Win64
Development` through UnrealBuildTool (the same build VS runs; picks up new
files without regenerating project files), and reopens the editor only if the
build succeeded. Flags: `-Clean` (full rebuild), `-NoLaunch`, `-Force` (kill
after `-TimeoutSeconds`, default 300). Engine path hard-coded to
`C:\Program Files\Epic Games\UE_5.8`. Kept pure ASCII — Windows PowerShell 5.1
misreads BOM-less UTF-8 (an em dash decodes into a curly quote that breaks
string parsing). Visual Studio still needs *Generate Visual Studio project
files* to *show* new source files.

**Animation authoring scripts** (`Tools/AnimAuthoring/`, cleaned up 2026-11-02;
user: "can we clean up the tools section?", scope "AnimAuthoring only"). Clips
the Lyra library lacks are re-made by script. **The folder's `README.md` is the
reference.** It covers the project-folder template, the commands, the gotchas
and a table of what's been done.
- `lib/animlib.py` (Blender) and `lib/uelib.py` (headless editor) hold
  everything the first three projects had in triplicate:
  - the Unreal-to-FBX conversions and the gun-on-`hand_r` placement;
  - the IK, curves and renders;
  - the FBX export, asset reports and import;
  - montage and notify editing.

  A job gets its own folder of six short scripts: `project.py` with its files
  and the gun's grip, and its motion in `bl_author.py`.
- **Finished project folders are deleted** (user: "remove the weapon and
  function specific folder scripts. Those are completed so no need for
  them").
  - `M4Reload`, `RevolverReload` and `ShotgunRack` went on 2026-11-02 after
    the check below.
  - The M4's are in git history. The revolver's and shotgun's were never
    committed, so they're gone.
  - What each did is in its spec section.
- `RunUnreal.ps1 <script> [-Render]` runs a script in `UnrealEditor-Cmd` with
  the right flags and prints its log lines. `RunBlender.ps1 <script> [args]`
  runs one in background Blender 4.0. Both are pure ASCII, like
  `RebuildEditor.ps1`.
- One `.gitignore` for the whole folder; the working files (FBX, `.blend`,
  JSON, logs, renders) are regenerated by each `export_ue.py`.
- **Checked** (before the project folders were deleted): all three projects
  were regenerated from fresh exports through the new code.
  - Every animation key matched the files behind the tested assets: the
    revolver and the shotgun exactly, the M4 within 2e-6.
  - The gun FBXs came out the same.
  - The `import_ue.py` scripts were refactored too but haven't been re-run,
    since that would replace the live assets.

## Engineering gotchas

The ones most likely to bite first; the **full list** with reproduction detail
follows below (moved here from ProjectPlan.md on 2026-10-24 — add new ones there).

- **GPU Lightmass logs `Total lighting time` when a bake is stopped, too**
  (2026-11-04). That line doesn't prove a bake completed.
- **A Blend Space (or Sequence) Player reads its `StartPosition` only when
  its state initializes, and with the value from its last update.** So a
  start point that changes per use lags one use behind, and the first use
  gets whatever was there at graph start. Drive the time every frame with an
  evaluator instead: the shootdodge Start, 2026-10-17.
- **Capsule resizes after the character's tick show one camera frame at the
  old height:** crouch (applied in the movement component) and the dive's
  capsule shrink. Re-apply anything derived from the capsule at the moment
  it changes (`ApplyCameraHeight`).
- **The Unreal MCP bridge can't create nodes inside an AnimBP state's graph**
  ("Cannot cast type 'AnimStateNode' to 'Blueprint'"). Reading, deleting,
  pin values and wiring there all work. New nodes inside a state are the
  user's to place.
- **"Array index out of bounds: 71/72 from an array of size 0" crashes:**
  the mesh's physics was changed while its animation was being evaluated on a
  worker thread. The changes in question: collision (QueryOnly ↔
  QueryAndPhysics can rebuild the bodies), simulate, blend weight, motors.
  Seen 2026-10-17 at 21:16 and 00:07, after the free arm and the
  limb-physics work added more such changes.
  - Every function that changes the mesh's physics now calls
    `ABopisCharacterBase::WaitForAnimEvaluation()` first
    (`HandleExistingParallelEvaluationTask(true, true)`). That's the limbs,
    the free arm, the left-arm switch, and hit reactions and staggers.
  - Keep doing that for anything new. Not proven fixed (sporadic, no call
    stack); watch `Saved/Crashes`.
- **Physics switched on mid-motion twitches.** The bodies start with none of
  the animation's speed, lag, then snap back. Start limb physics while the
  limb is still, or blend its weight in.

- **Bridge edits to a Blueprint's defaults don't reach instances already
  placed in the open level** (2026-10-09). The BP editor propagates; a direct
  CDO write doesn't. Saving the level then bakes the stale value into the
  instance as an override. Symptom: `DeathAnimations` empty on `Enemy_Test`
  even though `BP_EnemyBase` had them. Fix: reset-to-default on the instance,
  or re-place it. **This also hits child Blueprints:** setting a new value on
  `BP_EnemyBase` and compiling did *not* update `BP_Enemy_Test`'s defaults
  (2026-10-10). After a bridge CDO write, set the child BPs and every placed
  instance too, and check them.
- **`GetLastRenderTimeOnScreen()` is not a visibility test in UE5.** Lumen and
  other off-screen passes keep it current for meshes behind the camera. Use a
  camera-cone check plus a line trace. It was found because the editor log
  file stopped flushing mid-session: the bridge Logs toolset reads the live
  log instead.
- **The engine's `Ragdoll` collision profile ignores `Visibility`.** Hitscan
  and the camera aim trace pass through ragdolls (the aim converged on the
  wall behind). Re-block it after switching profiles (`UseRagdollCollision`).
- **`AddImpulse` on a kinematic bone** logs "has to have Simulate Physics
  enabled" and does nothing. With a partial simulation, check
  `GetBodyInstance(Bone)->IsInstanceSimulatingPhysics()` first.
- **Live Coding cannot handle structural changes.** New/renamed
  `UPROPERTY`/`UFUNCTION`, changed member types, or changed constructor
  attachment hierarchy all need a full editor close + Rebuild Solution. Live
  Coding reports success and then re-instances the class, producing failures
  the diff doesn't explain. Check the Output Log for `Re-instancing` before
  forming any other hypothesis.
- **A CDO read-back is not proof.** Setting a Blueprint default through the
  editor bridge and reading it back succeeds even when the value never reaches
  spawned instances. Set → compile *that* Blueprint → save → verify against a
  live PIE instance.
- **`FHitResult::Location` vs `ImpactPoint`.** For a swept shape, `Location` is
  the shape's centre at impact — one radius off the surface. Use `ImpactPoint`
  for anything placed *on* a surface (decals, impact FX).
- **A preview asset on a socket moves the socket when you drag it.** In the
  animation/skeleton editors, a preview mesh attached to a socket (Add Preview
  Asset) is selectable in the viewport, and its gizmo edits the *socket's*
  relative transform. 2026-10-26: posing fingers against a preview gun on
  `HandGrip_R` moved the CC body's socket (a **mesh** socket on
  `CCMH_Body_Male`, which outranks the skeleton's) — every gun floated ahead
  of the hand in PIE, with nothing changed on disk (PIE uses the in-memory
  asset). Fix: Asset Actions → **Reload** (or don't save it). Pose by
  selecting bones in the skeleton tree; remove the preview asset afterwards.
- **IntelliSense false-positives on delegate macros** (`AddDynamic`). Trust the
  actual build over the editor squiggle.
- **A new Transform (Modify) Bone exposes Translation/Rotation/Scale as pins,
  and pin defaults override the node's own settings at compile** (2026-10-07).
  Writing `Node.rotation` did nothing — every recoil node applied (0,0,0), and
  the compile then copied the zeros back into `Node`. Hide the pins
  (`ShowPinForProperties`) **before** setting values, or wire/set the pin
  itself. Applies to any anim node with optional pins.
- **An additive clip's base pose decides what it carries** (2026-10-07). A
  fire clip measured against its own frame adds pure kick to whatever pose is
  underneath. One measured against a *different* pose also carries "the
  difference from that pose", and pulls a re-authored idle back toward the
  original every shot. Check *Additive Settings → Base Pose* before layering a
  stock additive over a custom pose.
- **Lyra turn clips differ on root motion** (2026-10-15). The rifle standing
  turns have *Enable Root Motion* off; the pistol **crouch** turns ship with it
  **on**. As a turn-in-place montage that rotates the capsule against the
  Aiming stance → a constant re-stepping stutter. Check the flag on any new
  turn clip.
- **A Standard Blend state machine can still request inertialization**
  (2026-10-15). The Shootdodge machine logged "No Inertialization node found
  for request from transition 'Land' to 'Loop'" with every transition on
  Standard Blend — the request comes from the machine itself (likely a
  re-entry mid-crossfade). An Inertialization node must sit **downstream of
  that machine**; one on another branch doesn't count.
- **`grep` on a `.uasset` shows FName bases, not full names** (2026-10-15).
  `AM_Rifle_TurnLeft_90` appears as `AM_Rifle_TurnLeft` (the `_90` is stored
  as the FName number), and a name-table entry doesn't tell you a property's
  value. Confirm through the bridge or the asset's own folder listing.
- **The bridge can't create montages or set `SequenceLength`** (2026-10-15).
  Duplicate an existing montage (`AssetTools.duplicate`) and rewrite its
  `SlotAnimTracks` segment (`animReference`, `animEndTime`,
  `cachedPlayLength`); the montage's own length stays the source's.
- **`ObjectTools.set_properties` takes `values` as a JSON string**, and struct
  fields use the lower-camel names `get_properties` returns (`burstShotsMin`,
  `slotName`). An unreadable/unsettable property aborts the whole script.
- **The World Partition navmesh never saved — it reverted on every restart**
  (found 2026-10-16). `Lvl_Sandbox`'s `RecastNavMesh-Default` (Dynamic, not
  world-partitioned, not spatially loaded; external package
  `__ExternalActors__/ThirdPerson/Lvl_Sandbox/1/AE/8NXSYG2EA3YFUOAUSHUREF`)
  was last written 10-09. *Build Paths* rebuilt it in memory without dirtying
  that package, so *Save All* only ever wrote the bounds volume; every load
  brought back the 10-09 tiles, and neither the editor's auto-update (dirty
  areas only) nor Dynamic generation (PIE copies the editor navmesh) rebuilt
  the rest. **Fix:** `bForceRebuildOnLoad` on that actor — a full rebuild at
  every load, editor and game — then Save All (now dirty, it saved).
  `RuntimeGeneration=Dynamic` stays in `DefaultEngine.ini`. The bridge's
  `save_actor` / `save_assets` can't save external-actor packages ("Asset does
  not exist"); use the editor's Save All. **Also (2026-10-28):** a property
  set on a placed actor with `ObjectTools.set_properties` doesn't dirty its
  external package either. Save All then skips it and the change is lost on
  reload. After a bridge edit to a `Lvl_Sandbox` actor, touch the value in
  Details (or move the actor and back) before saving, and check that the
  file's date changes. The `Unable to find RecastNavMesh
  instance … UCrowdManager` warning only appears while a PIE world tears down.
- **An anim node reads values it uses at initialization from its last update, not
  this frame's** (2026-10-16). A blend space's Start Position (bound to a
  variable) is taken when the node initializes — before that frame's exposed
  inputs are copied — so a branch's first-ever activation sees whatever the
  variable held at the graph's own start. Seed such variables in
  `NativeInitializeAnimation` (the AnimBP initializes before actor
  components' `BeginPlay`). The first-dive bug was this.
- **A Blueprint that only lost a removed property's value isn't dirty**
  (2026-10-16). Compiling and `save_assets` skip it, so the package keeps its
  old imports (`get_referencers` still lists it). Make any property write to
  dirty it (e.g. set a value to itself), then save.
- **Stop an AI's StateTree before unpossessing** (2026-10-16). Unpossess
  stops the brain with the pawn already gone, so `UStateTreeComponent::
  StopLogic` fails its context requirements and warns on every death.
  `AEnemyBase::Die` now calls `GetBrainComponent()->StopLogic("Died")` first;
  the later stop returns early (`bIsRunning` false).
- **Renaming or removing a `UPROPERTY` drops the values Blueprints stored for
  it** (2026-10-15: `FireMode`, `IntendedTimeBetweenShots`, the bloom fields,
  the enemy burst fields, `FocusMaxBloomMultiplier` on `BP_PlayerCharacter`).
  Read them through the bridge first if they matter (or add a CoreRedirect).

---

### Full list (from ProjectPlan.md, 2026-10-24)

Newest first, as they were recorded.

- **Same-named file-local helpers break the build once committed
  (2026-11-01).**
  - **What happened:** the adaptive build compiles files with uncommitted
    changes on their own. Committed files are merged into one combined file
    (`Module.ProjectBopis.cpp`). So two `.cpp` files that each define, say,
    `namespace { float IconAspect(...) }` build fine while either is
    modified, then fail with C2084 once both are committed.
  - **The case:** `AmmoWidget.cpp`'s copy of the wheel's `IconAspect` broke a
    rebuild and left the editor closed. Fixed by renaming the wheel's copy to
    `WheelIconAspect`.
  - **Rule:** give file-local helpers file-specific names, or share one
    helper.
- **Pixel Depth Offset moves where a pixel is lit, not only its depth test
  (2026-10-24).** Deferred lighting rebuilds each pixel's position from the
  depth buffer, so PDO on visible skin made it shadow itself (and subsurface
  scattering bleed orange) wherever the offset changed. Use PDO only where
  the surface ends up hidden (here: skin under worn clothing).
  *(2026-10-25: or use WPO along the camera ray instead, which moves the
  surface in the shadow pass too — what the skin does now.)*
- **CC's apparel masks are coarse (2026-10-25).** A handful of generic
  shapes (Top, TShirt, ExposedChest…) shared by many garments; a one-piece
  swimsuit uses an upper-body mask. Don't gate anything that must cover a
  garment exactly by them, and they're in the body's UV layout — meaningless
  on the head mesh.
- **An anim pose feeding two parents gets updated twice a frame (2026-10-23).** A player wired straight into two nodes advances twice per frame whenever both are relevant — the bladed legs ran at double speed. Route it through a Save Cached Pose and read it with one Use Cached Pose per parent.
- **Bridge limits in AnimBPs/materials (2026-10-23):** it can't create nodes inside a state graph ("Cannot cast AnimStateNode to Blueprint"); its node list doesn't offer a Use Cached Pose for a cache made in the same session; and `MaterialTools` can't connect or read `MP_PixelDepthOffset` (enum conversion error) — go through Material Attributes, use a view-ray WPO, or have the user make the wire. `PreSkinnedPosition` is vertex-only: pass it through a VertexInterpolator for pixel outputs.
- **A Blueprint default set through the bridge doesn't reach actors already placed in the level, nor child Blueprints (2026-10-23).** Placed instances carry their own copy; they pick up the new default only when the level reloads (spawned actors get it at once). A PIE test on placed actors right after a bridge CDO edit tests the *old* value — the "CC ragdoll looks better" false positive. **Child Blueprints' defaults (`BP_Player_CC`, `BP_Enemy_CC`, `_Thug`, `_Goon`) also keep the old parent value until they reload** — no footsteps after setting `FootstepEffects` on the two base Blueprints only. Set the leaf Blueprints too, or restart; this is probably also the sound-slot case below.
- **An object reference set on a Blueprint default through the bridge doesn't reach PIE-spawned instances until the editor restarts (2026-10-23, verified).** The CDO reads as set and the package saves correctly, but a PIE instance reads `None` — seen with the weapon sound slots (silent reloads) and `WeaponWheelAction` (probed in PIE: CDO set, instance None; a sibling set in the editor was fine). Scalars/structs set the same way (ragdoll asset, footstep data on the CC children) did arrive. **After any bridge edit of an object-reference default, restart before judging a PIE test.**
- **A C++ property on a widget class must not share a name with a designer widget in its Blueprint (2026-10-24).** The Blueprint generates a variable per widget marked *Is Variable*; if the parent already has a property of that name (one not meant for `BindWidget`), compile fails with "has a generated variable for the widget [X] but we failed to find a property for it". Seen with the wheel's `NameText`/`AmmoText` members; renamed `…TextBlock`. Either name members differently or make them real `meta = (BindWidget)` / `BindWidgetOptional` slots.
- **Adding bones to a CC body: by hand, Merge only (2026-10-24).** Copy/paste of the `ik_` bones from `CCMH_Body_Male` in the Skeleton Editing tool produced a misnamed bone (`ik_handgun_r` as `ik_hand_r`'s parent, log: "Hierarchy does not match") and the merge failed ("Skeleton can't be modified"); **Merge All** then re-merges *every* mesh on the skeleton and failed on the male. Nothing reached disk; fixed by restarting without saving, `git restore` of the female mesh, and adding the seven bones by hand with the skeleton's exact names/parents, then **Merge** (Merge All off).
- **Bridge graph DSL: name the target, load soft refs (2026-10-24).** `(Class|CCPresetDataAsset|GetBody preset)` read back as `Class|WeaponDrop|GetBody` (the reader labels a getter by the first class with that property name; the node itself worked — verified by building a female). Pass the object as `:self` anyway, and wrap a soft reference in `Utilities|LoadAssetBlocking` before using it — the writer inserts `ResolveSoftReference`, which returns nothing for an unloaded asset.
- **CC apparel: male and female MIs share names (2026-10-24).** Set MI parameters by full path, never by name; and female garments use male MIs (the female blazer's inner shirt is the male `MI_Shirt_01`), so a pass over one gender can overwrite the other's values — check shared paths afterwards.
- **GitKraken + an untracked `.gitattributes` with LFS rules (2026-10-22)** froze it and staged every asset as an LFS pointer. Fix: delete `.gitattributes`, `git reset` (unstage). Adopt LFS only as one deliberate renormalize commit.
- **Git LFS adopted (2026-10-24).** `.gitattributes` tracks `*.uasset`, `*.umap`, source meshes (fbx/obj/abc/glb), images, audio, video, fonts and archives; code, config and docs stay plain git. Two commits by the user: `4ecf87a5` (the attributes) and `111a1187` (`git add --renormalize .` — 25,467 files to LFS pointers). History before them stays plain git (4.87 GiB packed); not rewritten. New clones need Git LFS installed. An earlier abandoned attempt had left a 6 GB local LFS cache in `.git/lfs` (reused by the renormalize); `git lfs prune` after the push frees what's unused.
- **`ArtSource/` (tracked since 2026-10-23).** It holds the sources behind imported assets: rig and animation scripts (`.py`, plain git), FBX/blend/PNG (LFS; uppercase `.FBX` matches too, as `core.ignorecase` is true), and the user's Unreal exports used as inputs (`Weapons/AnimPass/`). It sits outside `Content/`, so it never ships. Per gun: `Weapons/<Gun>/` with its scripts and outputs. Third-party downloads the scripts read from `Downloads/` (the Benelli's `Shotgun+2.fbx` and texture PNGs, the Mossberg FBX) aren't in it yet. Copy them in to make the rebuilds machine-independent. *2026-10-30: the Benelli's `Shotgun+2.fbx` is now in `ArtSource/Weapons/BenelliM4/Source/` (MD5-identical copy), so `RigBenelli.py` rebuilds from the repo. `PackORM.py`'s 4K PNG inputs (~70 MB) stay in Downloads; its ORM outputs are in the repo.*
- **Scanning `.uasset`s for `/Game/` references misses FName-numbered names (2026-10-21).** Unreal stores `Turn_Left_90` as name `Turn_Left` + number 90 (any trailing `_N` without a leading zero), so a text scan sees `Turn_Left`. The CC2 migration missed four turn animations this way and `CC_AnimBP` failed to compile. After a disk-copy migration, also copy same-folder siblings named `*_<N>` from the source.
- **Blueprint compile errors + PIE = a modal dialog that freezes the bridge; a forced kill = "Restore Packages" on the next launch (2026-10-21).** Both block the game thread (bridge times out). Slate dialogs have no UI Automation tree; Escape doesn't close Restore Packages. What worked: screenshot the window (PowerShell `CopyFromScreen`) and click *Skip Restore* by coordinates (`SetCursorPos` + `mouse_event`). Fix compile errors before PIE.
- **The editor bridge goes through a local stdio proxy — editor restarts no longer break it (2026-10-03; proven 2026-10-04 across six real restarts, one a crash).** `.mcp.json` launches `node .claude/unreal-mcp-proxy.mjs` instead of connecting to `http://127.0.0.1:8000/mcp` directly. Background: as a direct HTTP server, `unreal-mcp` was marked `failed` whenever a session started with the editor closed or the editor was closed mid-session for a rebuild, and only `/mcp` brought it back (retries didn't; `reconnect_session_connector` handles claude.ai connectors only). Claude Code can always start the proxy, because it's a local process. It answers `initialize`/`tools/list` itself, since the editor's tool list is three static meta-tools (`list_toolsets`, `describe_toolset`, `call_tool`). The list is snapshotted in `.claude/unreal-mcp-tools.json` and refreshed whenever the editor is reachable. The proxy opens the upstream session lazily, per call. When the editor restarts, its old session id gets a 404 "client should reinitialize"; the proxy opens a new session and retries once, invisibly. With the editor closed, a call returns a readable "not reachable" tool error, and works again as soon as the editor is up. Needs Node 18+ (global `fetch`); no dependencies. Tested against the live editor, a dead port, and a simulated restart. To check the editor's server itself, `netstat -ano | grep LISTEN | grep :8000` should still show `UnrealEditor.exe`. `claude mcp get unreal-mcp` health-checks the proxy. Old direct config, for reference: `{"type": "http", "url": "http://127.0.0.1:8000/mcp"}`.
- **Editor-bridge limits for AnimBlueprints (learned 2026-10-04).** (1) It **cannot create nodes inside anim state graphs** (Idle/Move) — `create_node` fails with `Cannot cast type 'AnimStateNode' to 'Blueprint'` — but it **can read them and set properties on existing in-state nodes** (sync groups were set that way). (2) In the top-level AnimGraph it creates **Save Cached Pose** but **not Use Cached Pose** nodes (never listed by `find_node_types`); designs needing pose reuse need the user to drop in the Use nodes, or avoid reuse (chain layers, give each branch its own source players). (3) **Anim compile errors are invisible** — `compile_blueprint` and the log both say `Compile Errors: []`; real messages are only in the AnimBP's Compiler Results panel. (4) **`read_graph_dsl` is lossy** — drops split rotator pins and the third input of a 3-input AND — so never round-trip a graph through `write_graph_dsl`; use `create_node`/`connect_pins`, and confirm wiring with `get_node_infos`. (5) A wildcard `Equal (==)` fed an enum specialises to a **byte** compare and broke the compile; use `Utilities|Enum|Equal(Enum)`. (6) Asset-specific node types appear only once the asset exists: `Mirror with <MDT>`, `BlendspacePlayer'<asset>'`, `AimOffsetPlayer'<asset>'`. (7) Blend Poses by Enum pins can't be added (`add_node_pin` unsupported, `VisibleEnumEntries` unreadable) — use Blend Poses by bool where two branches suffice. (8) Before risky AnimBP work, save a checkpoint (or note the autosave) — a broken graph got saved once, and rollback had to be done node by node.
- **Array properties can't change size and contents in one bridge write (2026-10-04).** `set_properties` rejects it ("ArrayRemove: elements changed alongside the size change"). Two writes: first shrink/grow without changing surviving elements (or clear to `[]`), then set contents at the final size. Hit on blend-space `SampleData` and layered-blend `BranchFilters`. Writing a struct like a node's `Node` block replaces every field, so always read it first and write it back whole with only the intended change.
- **Never write blend-space samples (or other derived-data assets) through the bridge (2026-10-04).** Writing `SampleData` on a duplicated blend space bypassed the editor's post-edit rebuild; the triangulation still indexed the old 27 samples, and **saving crashed the editor** (`Array index out of bounds: 18 into an array of size 15`). Derived data (`BlendSpaceData`, `GridSamples`) isn't readable either, so the rebuild can't be verified before saving. Same class of risk: AnimSequence additive settings (recompression), Mirror Data Tables (bone-index map), probably pose assets and aim offsets. Create/edit those in the editor; the bridge is fine for simple values read directly (BP defaults, node settings, wiring).
- **Lyra aim-offset samples in this project had no base pose (2026-10-04).** `MM_Rifle_Idle_Hipfire_AO_*` were `AAT_RotationOffsetMeshSpace` with `RefPoseType AnimFrame` but `RefPoseSeq None` — lost in migration — so the aim offset added whole-body offsets and made the character giant. Fixed by setting base pose = `MM_Rifle_Idle_Hipfire_AO_CC`, frame 0, on all 15. The pistol and unarmed AO samples probably have the same fault.
- **The editor's asset registry can lose track of a loaded asset (2026-10-04).** `BP_DualPistols`, later `ABP_FirstPersonArms`: bridge `save_assets`/`exists` reported "Asset does not exist" while the asset was loaded, editable and compiling, and its `.uasset` was on disk. Saving from the editor UI still worked. Restart the editor to re-scan; don't use the bridge's save-all-dirty mode as a workaround (it saves things the user hasn't chosen).
- **Playing a montage stops other montages in the same slot group.** Two montages meant to play at once (dual-pistol main + off-hand reload) need slots in **different groups** — `OffhandSlot` lives in its own `OffhandGroup`.
- **Montage Blueprint-node traps (2026-10-05).** (1) `Montage_Play`'s **`bStopAllMontages`** (default true) stops the montages already playing **in the same slot group** — *corrected 2026-10-06: not every montage*; a turn in `TurnGroup` never cancelled fire/reload. Set it **true** when re-playing a montage to crossfade (the old copy blends out over the new blend-in); `false` leaves the old copy playing underneath — it kept a reload loop running forever. (2) **`StopSlotAnimation` only stops dynamic montages** (from Play Slot Animation), silently ignoring montage assets; use `Montage_StopGroupByName` or `Montage_Stop` with the specific montage (`Montage_Stop` with no montage stops *all*). (3) Lyra's `MM_*_Turn*` clips ship with **Enable Root Motion on** — played as a montage, root motion overrides movement input and the character can't move until it ends. Turn it off; the turn is curve-driven.
- **Anim-node pin values don't always reach the node's settings (2026-10-05).** `set_pin_value` on a Blend Poses by bool's `BlendTime_0/1` pins read back fine on the pin, but the node's `Node.blendTime` stayed 0.1 — the crouch blend snapped. Set anim-node settings through the `Node` struct (`set_properties`, read it first and write it back whole), then read the struct back after compiling.
- **`OnStartCrouch`/`OnEndCrouch` adjustments don't always pair (2026-10-05).** The engine's early-out paths (capsule already at the target size) call them with 0. Accumulating `±ScaledHalfHeightAdjust` onto the camera boom drifted it a step per crouch until it left the map. Derive anything height-related from the capsule's *current* size each frame instead.
- **Reparenting a Blueprint onto a native class: variables merge only on an exact type match (2026-10-05).** Same-named bool/enum Blueprint variables merged into the C++ properties; `float` C++ vs Blueprint "Float" (which is double in UE5) did not — the editor renamed the Blueprint copies to `Speed_0` etc. and their getters kept reading them. Declare AnimGraph-facing reals as `double`. Rehearse a reparent on a duplicate first; the bridge has `set_parent`, and `ProgrammaticToolset.execute_tool_script` batches the cleanup (138 node deletions in one call).
- **Montage sections don't blend (2026-10-06).** Jumping between sections inside one montage — including a looping section wrapping to its own start — is an instant playhead move. A loop whose first and last poses differ snaps. Fix used: re-play the montage from the loop's start a blend-time early with `Montage_PlayWithBlendIn(..., bStopAllMontages = true)`. *Not* inertialization from the character's Tick: the wrap happens inside the anim update, so a request from Tick lands a frame late and smooths nothing.
- **A new `EWeaponAnimType` value needs wiring in three places (2026-10-06):** pins on every Blend Poses by Enum in the AnimGraph (otherwise the node falls back to its Default pose — the unarmed set), and entries in `FireMontages` / `ReloadMontages` on `BP_PlayerCharacter` (otherwise nothing plays, silently). Map keys serialize lower-camel-case through the bridge (`pumpShotgun`); write the whole map back.
- **Bridge-set Blueprint defaults need a compile before PIE (2026-11-02):** `set_properties` on a CDO changes the default, but spawned actors only copy the properties on the class's post-construction list, which is built when the Blueprint compiles or loads. Until then new actors get the C++ default. After setting defaults, `compile_blueprint` each Blueprint (children too), or restart the editor. This may also explain the earlier "placed enemies keep their copy until a restart" case. See *Charging styles: the M4 reload*.
- **Montage section data isn't visible to the bridge (2026-10-06):** `CompositeSections` can't be read or written — sections and their links are editor work. `Preview All Sections` ignores loop links; use the row's own Preview.
- **A new Transform (Modify) Bone's optional pins override its settings (2026-10-07).** Created nodes show Translation/Rotation/Scale as pins at their defaults, and at compile the pin value wins — so writing `Node.rotation` through the bridge did nothing, the compile copied (0,0,0) back into `Node`, and the recoil looked "not working" for several rounds (a twist seen during one test was the aim offset, not the node). Hide the pins via `ShowPinForProperties` **first**, then write `Node`, then compile and read `Node` back. A constant-alpha test (break the alpha link, set 1, look for a permanent offset) isolates "is the node applied" from "is the driver working".
- **A stock additive fire clip can drag a re-authored idle back to the original (2026-10-07).** Lyra's `MM_Pistol_Fire` is mesh-space additive with *Selected animation frame* but no base animation set (engine source: that mode needs one), so its delta was baked against some other pose. Layered over the spread dual idle, each shot pulled the arms back to the narrow grip until the montage ended. Moving the blend after the slot didn't help either, and cost a revert. Fix: a copy of the clip with base **Local Animation Frame, frame 0** — pure kick. Check a fire clip's base pose before layering it over a custom idle; change it in the editor (recompression), not through the bridge.
- **AnimGraph getter pins can't be watched (2026-10-08).** Getters feeding anim nodes are copied by the fast path and never execute as Blueprint, so *Watch This Value* shows an empty bubble. To see live AnimInstance values, use a temporary `GEngine->AddOnScreenDebugMessage` in `NativeUpdateAnimation` (fixed key, 0 s duration) or the Rewind Debugger. Also: a value typed into an anim node's Details does nothing while its pin is wired — the wire wins.
- **In-state nodes: the bridge can expose pins and connect, just not create (2026-10-07).** Extends the 2026-10-04 limit: `ShowPinForProperties` writes and `connect_pins` work inside Idle/Move, so the user drops one getter per state and the bridge wires every player to it (20 Play Rate pins done this way).
- **Rotate Root Bone is a local-space node** (2026-10-05) — wiring it between Local→Component / Component→Local fails with incompatible pins. Connect it directly in local space.
- **The pistol aim-offset samples (`MM_Pistol_Idle_ADS_AO_*`) had no base pose either** (2026-10-05) — same fault as the rifle set; fixed by setting base pose `_AO_CC`. A rifle AO on pistol poses twists the wrists when yaw is non-zero.
- **Swapping a weapon's mesh/animation in the Details panel leaves a hidden reference behind.** After `BP_Pistol` was re-pointed to `MilitaryWeapSilver`, its `WeaponMesh` component template still held `AnimationData.AnimToPlay = SciFiWeapDark/.../Fire_Pistol_W` — a leftover from previewing the animation on the component, never shown in the Blueprint's own properties and inert at runtime (`AnimationMode` is `AnimationBlueprint`), but a real hard reference that would have kept the old pack from deleting cleanly. Found 2026-09-21 by grepping the `.uasset` for `/Game/SciFiWeapDark`; confirmed and cleared via the bridge (`ObjectTools.get_properties` on `Default__BP_Pistol_C:WeaponMesh`, set `AnimationData.animToPlay` to `"None"`, compile, save). Rule: before deleting a vendor pack, grep the binaries for its `/Game/` path, not just the Blueprint Details panel — and check component templates, not only the CDO.
- **Searching for an asset by filename convention will miss vendor/migrated content.** The 2026-08-30 (3) audit concluded "no `AnimMontage` asset anywhere in `Content/`" and flagged a fabricated blocker on `BP_Pistol` as a result — but `AM_Pistol_Fire.uasset` was sitting in `Content/Characters/Heroes/Mannequin/Animations/Actions/` the whole time. Two compounding causes: the sweep matched our own `*_Montage` naming convention rather than the asset *class*, so Lyra's `AM_` prefix slipped past; and the Lyra tree is still **untracked** in git, so anything reasoning from `git ls-files` wouldn't see it either. Rule: search assets by type/class (the editor's Content Browser filter, or `.uasset` class inspection), never by filename pattern, and remember that untracked/vendor trees are invisible to git-based searches. Corrected 2026-08-30 (4).
- **The UnrealMCP bridge only auto-starts at editor launch, so ticking the setting mid-session does nothing.** The MCP server isn't a separate process — it's Epic's engine plugin `ModelContextProtocol` (`UE_5.8/Engine/Plugins/Experimental/`), enabled in `ProjectBopis.uproject`, serving on port `8000` at path `/mcp` (name `unreal-mcp`) — defaults that already match `.mcp.json`. Auto-start is gated on `bAutoStartServer` in `Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini` but fires exactly once, at `PostEngineInit` (`ModelContextProtocolEditor.cpp:64`). So an editor instance that was already running when the box got ticked will never start the server, and Claude Code's connection is refused despite every setting looking correct. **Fix without restarting the editor:** run `ModelContextProtocol.StartServer` in the editor console (`.StopServer` and `.RefreshTools` also exist). Verify with `netstat -ano | grep :8000` — a bare `GET /mcp` returning **405** is healthy, not broken (streamable HTTP wants POST). **Separately (superseded 2026-10-03 by the stdio proxy above):** Claude Code only attaches MCP servers at its own startup, so with the old direct-HTTP config the server had to be up *before* Claude Code launched. Confirmed 2026-08-30 (4).
- **The weapon-firing pipeline currently assumes a player, not just a Pawn.** `WeaponHolderComponent::EquipWeapon`/`FireEquippedWeapon` both `Cast<AProjectBopisCharacter>(GetOwner())`, and `FireEquippedWeapon`'s aim source is `APlayerController::DeprojectScreenPositionToWorld` — an AI-controlled pawn has no `PlayerController`/viewport to deproject from at all. Confirmed 2026-08-18 while adding animation-driven fire feedback (the montage-playing code hit the same cast). Deliberately **not** fixed preemptively — `AWeaponBase`'s core firing logic (`FireHitscan`/`FireProjectile`, bloom, damage) is actually actor-agnostic and fine; it's specifically the holder/feedback layer that assumes a player. AI aiming can't reuse screen-deprojection anyway (no screen to deproject from — it'd need line-of-sight/perception-based targeting instead), so this was never going to be a small swap-a-cast-for-an-interface fix. Revisit when Phase 5 (enemies) actually defines how AI fires weapons, not before.
- **`WeaponBase::FireMontage` was skeleton-specific, which would've broken if the same weapon were ever fired by two different skeletons** (e.g. player + an enemy archetype) — an `UAnimMontage` is authored against one specific skeleton, so a single montage property on the weapon could only ever be correct for whichever skeleton it was set up for. Caught 2026-08-18 while discussing AI extensibility, **and actually fixed the same session** (see Phase 4's animation checklist item) rather than just logged: `FireMontage` moved off `WeaponBase` entirely onto `AProjectBopisCharacter`, which now plays it on its own mesh after checking `WeaponBase::UsesAnimationDrivenFeedback()` (a pure bool signal). The general lesson stands for next time this shape of problem shows up (Phase 5 enemies, most likely): the weapon shouldn't hold data about how to animate whoever's holding it — each animator should own its own lookup ("given this weapon's identity, what's *my* matching feedback"), not the weapon holding one hardcoded answer for everyone. When an enemy archetype needs its own fire animation, it should follow this same pattern (its own montage/feedback owned on the enemy class, triggered the same way), not extend `WeaponBase` with a per-consumer map.
- **IntelliSense false-positives on `AddDynamic` (and similar delegate macros).** `AddDynamic`/`RemoveDynamic` aren't real functions — they're macros doing compile-time template validation of the delegate signature, and Visual Studio's IntelliSense parser frequently can't follow that and shows a red squiggly "cannot find" error even when the actual build (via UnrealBuildTool) compiles it fine. Confirmed 2026-08-17 on `CollisionComponent->OnComponentHit.AddDynamic(...)`. Rule: if IntelliSense flags a delegate-binding line as an error, trust an actual build result over the editor's live squiggle before assuming the code is wrong.
- **Live Coding cannot handle structural changes to native classes** — confirmed for two distinct cases now. (1) A member's *type* changing (e.g. `WeaponMesh` going from `UStaticMeshComponent` to `USkeletalMeshComponent`): reports success but corrupts any Blueprint referencing that class — it becomes unusable as a parent, Blueprints built on it detach (2026-08-12, engine log: `"Live coding succeeded, data type changes may cause packaging to fail if assets reference the new or updated data types"`). (2) A constructor's component *attachment hierarchy* changing (2026-08-18: reordered `CreateDefaultSubobject` calls and changed `SetupAttachment` targets so the camera attaches to the capsule and the arms attach to the camera, instead of the reverse) — `BP_FirstPersonCharacter`'s Components panel kept showing the old hierarchy order until a full rebuild. Rule, broadened: any change to an existing member's *type*, or to *what attaches to what* in a constructor, needs a full editor restart + Rebuild Solution, not a Live Coding patch — and after rebuilding, also try closing/reopening the affected Blueprint if a Live-Coding-cached hierarchy still looks stale.
- **A rendering-affecting `UPROPERTY` set via direct assignment can leave a stale render proxy, even though the underlying data is correct.** `WeaponHolderComponent::EquipWeapon` set `MeshComp->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::FirstPerson;` directly. Direct field assignment doesn't mark render state dirty, so the unified first-person render path could pick the primitive up with a stale/incorrect transform — inconsistent between "fresh PIE run after an editor restart" (correct) and "Stop→Play again in the same session" (wrong), and also explained why the weapon looked different in FPS view vs. external/spectator view (two separate rendering paths, one working off stale state). Confirmed 2026-08-30 via a debug readout showing the actual relative transform never changed between a "correct" and "wrong" run (ruling out the offset math), plus the tell: manually nudging the weapon's Scale in the Details panel during Play visually "fixed" it by incidentally forcing a render-state refresh. **Fix:** use the paired setter (`SetFirstPersonPrimitiveType()`) instead of raw field assignment. Rule: for any `UPROPERTY` that affects how a primitive renders (not just plain data), check for and prefer a setter function over direct assignment, especially when changing it at runtime (not just at construction) — the setter is usually the one that remembers to invalidate render state.

- **Attaching to a skeletal mesh socket in `BeginPlay` can snap to a stale socket transform.** `UWeaponHolderComponent::EquipWeapon` runs from `BeginPlay`, before the arms mesh's pose is evaluated, so `AttachToComponent(..., WeaponAttachSocketName)` resolves against a socket that isn't yet where it will end up — the weapon ends up visibly misplaced. Confirmed 2026-08-30 (7) by a deliberate test: re-running the identical attach 5 seconds after start corrects the position, proving the attach logic is right and only its *timing* is wrong. Note this is a **different root cause** from the stale-render-proxy bug logged the same day — that one was fixed with `SetFirstPersonPrimitiveType()` and the symptom still came back, which is what led here. Rule: don't assume a socket transform is valid during `BeginPlay`; attach after the mesh has initialized (or re-attach once it has). **Superseded 2026-09-30.** The TEMP 5s timer was removed and the weapon position proved *identical* across a full session — so the timer was never fixing anything, and the August conclusion above was wrong about the cause. Whether a mistimed attach ever existed is now unclear; the attach target also changed from the arms mesh to the body mesh in the third-person conversion. Treat the original diagnosis as unproven rather than settled.
- **The Output Log names the Live Coding failure directly — read it before theorizing.** 2026-08-30 (7): after a structural refactor, the weapon position fixed but *firing* broke, and nothing in the C++ diff explained a firing failure. The log said exactly what happened: `LogClass: UClass WeaponHolderComponent Reload.` / `Could not find existing class ... assuming new or modified class` / `Re-instancing WeaponHolderComponent after reload.` / `LogLiveCoding: Warning: Live coding succeeded, data type changes may cause packaging to fail...`. A full Rebuild Solution fixed it. Third occurrence of the same underlying Gotcha; the lesson added here is procedural — when behavior goes strange right after a Live Coding patch, check the Output Log for `Re-instancing` before forming any other hypothesis.

- **`FHitResult::Location` and `FHitResult::ImpactPoint` are not the same thing, and the difference only bites on swept shapes.** `ImpactPoint` is the point on the surface that was struck; `Location` is where the *querying shape's origin* ended up. For a line trace (zero-thickness ray) they coincide, so hitscan code never notices. For a **swept sphere** the shape stops when its surface touches, leaving its centre one radius out — with `AProjectileBase`'s `InitSphereRadius(5.0f)`, `Location` sits 5cm off the surface. Confirmed 2026-08-31: projectile impact decals appeared on only some surfaces while hitscan decals worked fine on the *same* surfaces. Cause: a decal is a **projection box** whose `DecalSize.X` is its projection depth — also 5 — so the box reached exactly as far as the gap and the surface sat right on the boundary, painting or not depending on angle, curvature, and float precision. Note how misleading the symptom was: it read as a decal *facing* bug, and the next instinct (per-mesh `bReceivesDecals`) was also wrong. The thing that actually cracked it was the observation that hitscan worked on the same surfaces, which isolated it to the code path. **Rule: use `ImpactPoint` for anything placed *on* a surface (decals, impact FX, scorch marks); reserve `Location` for where the moving object itself ended up (stuck projectiles, ricochet origins).**
- **A one-way collision ignore isn't enough to stop a projectile hitting its firer.** `IgnoreActorWhenMoving` on the projectile's own collision component, plus actor comparisons in `OnHit`, still let rounds detonate on the player (2026-08-31). Both sides sweep, so the *other* actor's movement can generate the blocking hit even when the projectile is told to ignore it. The working fix ignores in **both directions** — the projectile ignores the actor, and that actor's root component ignores the projectile — driven by an explicit `AddIgnoredActor()` the weapon calls at spawn rather than inferring from `Instigator`/`Owner` (which is a silent hole if either is unset). `OnHit`'s guard must also return **before `Destroy()`**, or a stray self-hit still consumes the round.
- **The weapon mesh's local +X is not necessarily its barrel axis — don't derive muzzle direction from the actor transform.** 2026-08-31: `Darkness_AssaultRifle` sits at ~72° world yaw off the camera facing with `GripRotationOffset` at zero. Setting the offset to +72 made the number look right (world yaw → `-0.06`) but was **visually wrong** — you ended up sighting down the side of the receiver. Reverted. Any muzzle-position maths derived from "rotate the socket offset by the actor's rotation" inherits the same bad assumption. If muzzle position is ever needed again, measure the socket's world transform directly rather than reconstructing it. This is also why the projectile spawn origin was moved to the crosshair (`TraceStart`) instead: it removes the weapon's orientation from the trajectory entirely.

- **A CDO read-back is not proof that a Blueprint default took effect.** 2026-08-31 (2): `AnimType` was set to `Rifle` on the weapon CDOs through the editor bridge and verified by reading it straight back — but only `BP_FirstPersonCharacter` was compiled afterwards, so the *spawned* weapon instances kept the C++ default (`Pistol`). The ABP then faithfully reported `Pistol` and the bug looked like a graph problem for far longer than it should have. **Rule: set → compile that specific Blueprint → save → verify against a live PIE instance, not the CDO.** Related: `reset_properties` can return `true` without actually clearing a value (setting `"None"` explicitly worked where reset didn't), so verify that too.
- **Grip offsets are in socket space, and the first-person projection shrinks what you see of them.** 2026-08-31 (2): `GripLocationOffset` was reported as "not changing position", but a live PIE read showed the weapon mesh exactly matching the configured `(0, -10, -2)` — it was applying correctly. Two things make small values read as no change: the offset is relative to the `HandGrip_R` socket, whose axes come from the hand bone (so X/Y/Z are *not* forward/right/up), and the weapon renders at `FirstPersonScale 0.6`, so a 10-unit move shows as roughly 6. Tune with large single-axis values first to learn the mapping, then refine. Same underlying trap as the grip-*rotation* mistake logged above.
- **A world-space effect attached to a first-person-projected mesh draws in the wrong place.** 2026-08-31 (2): `SpawnEmitterAttached` returns a particle component rendered through the normal world projection, while `WeaponMesh` is tagged `FirstPersonPrimitiveType::FirstPerson` — so the muzzle flash appeared detached from the barrel even though the socket was correct. Fix: call `SetFirstPersonPrimitiveType(FirstPerson)` on anything spawned onto a first-person primitive. Worth remembering for any future attached VFX (tracers, shell ejection, impact sparks on the weapon itself).

- **A montage's `SequenceLength` is read-only through the editor bridge, but opening the asset editor recalculates it.** 2026-08-31 (4): duplicating an existing montage and repointing its `SlotAnimTracks` segment to a different animation leaves `SequenceLength` stuck at the *source* montage's value — so a 2s reload built from a 0.667s fire montage would play only a third of the way through. Setting the property directly is rejected. The fix is `OpenEditorForAsset` on the montage, which forces the recalculation; then save. Full working method: **duplicate → repoint the segment → open the asset editor → save.** This was initially written off as impossible and the tradeoff accepted on `AM_Rifle_Fire` (which sat inconsistent for a day before being fixed the same way) — worth trying the open-the-editor trick before concluding an asset can't be built through the bridge.

- **A threshold compared against a value that changes must scale with it.** 2026-08-31 (5): `M_Reticle_Corners` masked its corner brackets by testing `min(|x|,|y|)` against an *absolute* `CornerCut` of 0.11, while the idle `Radius` was 0.12. At rest the mask erased nearly the whole shape, so the crosshair looked invisible with near-zero line thickness; as bloom grew `Radius` the brackets appeared from nowhere. Thickness was never actually changing — the mask was eating it, which made it look like a completely different bug. Fixed by making the threshold **`Radius × CornerCut`**, so the brackets hold the same proportion of each side at any radius. General shape of the mistake: any cutoff compared against an animated quantity has to be expressed relative to it, or the effect inverts at one end of the range.
- **Swapping a widget's brush material every tick destroys its dynamic material instance.** 2026-08-31 (5): `SetBrushFromMaterial` creates a fresh MID, so calling it unconditionally each frame throws away every parameter written to the previous one and churns garbage — the reticle would appear to ignore its `Radius`/`Thickness`/`Color`. The fix is a stored `LastCrosshairMaterial` variable and a branch that only swaps on change. Keying off the *equipped weapon* rather than a swap event also means every future acquisition path (pickups, weapon switching) works without notifying the UI.
- **Editor-bridge API details worth remembering** (2026-08-31 (5)): a Blueprint **variable's getter/setter node types don't exist until the Blueprint is compiled** — create the variable, compile, *then* create the nodes. And overloaded functions (`SetScalarParameterValue`, `GetDynamicMaterial`, `SetBrushFromMaterial`) need `declaring_class` passed to `create_node`, or you silently get the wrong variant — the MaterialParameterCollection version, or the by-ref-Brush one that can't take a widget.

## Changelog

- 2026-10-31 — New *HUD: cinematic minimal*: GPT's bar art cut into seamless tiles + accent (4× upscaled), `M_HUDBar` designed as a length-independent Custom node, instance values and layout recorded. Not in Unreal yet.
- 2026-10-31 — *HUD: cinematic minimal* built: bars, `BarCluster` layout, `Brightness`, the background layer on `M_HUDImage`, and the Antonio font on every UI Text Block (same weights and sizes; user: "Looks good").
- 2026-10-25 (3) — Home test pass: weapon wheel (camera lock, death, cycling), female and male clothing layers, enemy search with the gun down, scripted events stage 2, background music, level exit, room cleared + waves all user-tested. Gunfire audio is to be refactored.
- 2026-10-25 (2) — Dual reload holds the pelvis, `spine_01`–`03` and the off-hand collarbone (`DualReloadHoldAlpha`, two Layered Blend per Bone holds with negative-depth filters); user-tested. The 10-05 accepted quirk is closed.
- 2026-10-25 — CC skin: the clothing push on skin is a WPO along the camera ray instead of Pixel Depth Offset (PDO had made bare skin shadow itself — seams, orange); `CC_SkelMesh` Self Shadow Only off. Gotchas: PDO and lighting, CC's coarse apparel masks.
- 2026-10-24 — Contents list added; the Aswang-era enemy sections marked superseded; the plan's gotcha list (52 entries) moved into *Engineering gotchas → Full list*.
- 2026-10-16 (8) — Focus dead on again (`FocusSpreadMultiplier` default 0); fast-gun recoil (fire montage keeps pace, kick scales with fire rate), user-confirmed.
- 2026-10-16 (7) — Enemy aim at the shot point (planned shots, aim flick, pitch override) tried and reverted.
- 2026-10-16 (6) — First-dive bug fixed: the Start blend space's start position is seeded in `NativeInitializeAnimation` (`GetRestStartPosition`).
- 2026-10-16 (5) — Room encounters: `bHoldsPosition` + `HoldRadius`, reaction beat (`ReactionTimeMin/Max`), `AEncounterTrigger`.
- 2026-10-19 (2) — Explosives (AExplosion, AGrenade, kill slow motion, quick throw, grenade launcher, grenade ammo and HUD count); revolver; two-handed left-hand IK at hip, hip aim hand turn, blade turns minus the root offset; bSeenSinceAlert.
- 2026-10-19 — MAC-11 placeholder (single + dual, SMG ammo, `BP_AmmoPickup_SMG`); bladed stance player-only.
- 2026-10-18 (2) — Bladed stance for the one-handed pistol (mirrored `BS_Rifle_Strafe` lower body via `LayeredBoneBlend_10`; chest, head, arm-from-shoulder and hand turns in `UpdateBlade`). Backsteps for any backward strafe (`BackstepMinAngle`). One-handed equip plays its own left arm. Orphaned `MM_Pistol_Idle_OneHanded_Bladed` deleted.
- 2026-10-18 — Reload upgrades: carried through a roll (1/3 rule; the shotgun's cycle), quick reload and quick draw mid-dive (3×, shown over the dive pose), the left arm follows mid-dive gun switches. Duals: the standing left-gun recoil fixed (node order), the mirrored off-hand montage in the dive branch (`OffhandMirror` cache, `LayeredBoneBlend_9`, `ProneDualOffhandAlpha`). Crash guard `WaitForAnimEvaluation` before mesh physics changes; gotcha added.
- 2026-10-17 — Shootdodge refinements: flight limbs on physics (legs, plus the left arm with a one-handed pistol, easing from firm to loose); the Start state on a Blend Space Evaluator driven from C++ (`ShootdodgeStartTime`); `BackStartOffset`; jog dives jump forward then spin (`ForwardJumpHoldTime`, `ShootdodgeDirectionCatchUpRate`); dive Focus drains as it goes. Camera height re-applied on capsule resizes. Free arm on physics (one-handed pistol, on foot). Weapon pickup mid-roll keeps the roll. Enemies search with the gun down and the head on the last known spot. Camping waits only while evading. Clean-up: `SpendMeter` and a spare Inertialization node removed. Four new gotchas.
- 2026-10-16 (4) — Directional hit indicator: `AddHitIndicator`, sector-based flood control, `UHitIndicatorWidget` (code-drawn arcs); Slate/SlateCore added to the module.
- 2026-10-16 (3) — Shell casings: `AShellCasing` + `UShellCasingSubsystem`, per-weapon `Weapon|Casings` settings, meshes set on all seven weapons.
- 2026-10-16 (2) — Navmesh reverting solved: `bForceRebuildOnLoad` on `Lvl_Sandbox`'s RecastNavMesh, saved via Save All (gotcha added).
- 2026-10-16 — Camping now climbs the hit chance to `CampedHitChance` 1.0 at full heat (replaces `CampingHitBonus`; the cap only limits the un-camped chance). Attack tokens removed; `MaxHitChance` 0.5 on both enemy BPs. Crouch combat stance (`bCrouchCombatStance`, `CrouchCameraOffset` −40). Kneel on/off (`CanPostRollCrouch`). Cleanup: crosshair settings + reticle materials removed; enemy StateTree stopped before unpossess. Two new gotchas.
- 2026-10-15 — **Shooting model reworked to Max Payne 1/2:** hold to fire for every weapon at `TimeBetweenShots` (Semi/Auto, `IntendedTimeBetweenShots` and the cadence penalty removed); spread replaces bloom (`Spread`, moving ×, burst wander, `FocusSpreadMultiplier`); enemy firing pattern per weapon (`FAIFiringPattern AIFiring`) with `BurstShotsMultiplier` / `BurstPauseMultiplier` on the enemy; all seven weapon BPs retuned. Attack tokens only held while usable, nearer enemies take precedence — then **removed entirely** the same day (every enemy in sight can hit; `MaxHitChance` 0.5). New section *Dodge roll and the moves around it* (roll, roll Focus, evasion linger, the kneel, auto/prone reload, dual dive spread, the Shootdodge Inertialization node, reverted experiments). Turn-in-place: crouched turns, quick turn to aim (`AimTurnRate`). `DropAsClass`. Six new gotchas.

- 2026-10-09 (5) — Bullet time renamed **Focus** (trademark): `UFocusComponent`, `UFocusWidget`, `IA_Focus`, `WBP_Focus`, CoreRedirects. Focus feedback (post-process + pitch drop, optional sounds). Projectile effects hide by default.
- 2026-10-09 (4) — Bullet time built (`UBulletTimeComponent`, Q toggle, 0.3× world, slowed player, real-time meter with kill refill / passive regen / infinite, HUD widget). Projectiles: splash opt-in, falloff from the source weapon, point damage, hidden at normal speed; `BP_Cal45Bullet` / `BP_RifleProjectile` at 9,000 cm/s, radius 1.
- 2026-10-09 (3) — Procedural one-handed free-arm swing driven by the feet (`UpdateFreeArmSwing`, auto-gain stride peak, `ModifyBone_5` on `upperarm_l`).
- 2026-10-09 (2) — Free-arm jog swing retried and dropped again; cause recorded (no foot sync markers on the pistol strafe clips).
- 2026-10-09 — One-handed pistol stance flipped (right foot forward) via Mirror nodes in the Idle state; bladed stance dropped; mirrored-strafe attempt recorded under *Decided against*.
- 2026-10-08 (3) — Equip animation on weapon change (`EquipMontages` / `OffhandEquipMontages`, holder → `PlayEquipAnimation`, fire blocked while equipping); dual lowered jog rate scale (`DualLoweredPlayRate`, scale 0.8).
- 2026-10-08 (2) — Ammo phase D done: shared per-type ammo pool on the holder (per-weapon reserve removed, caps per type), `AAmmoPickup`, unlimited carry, number-key slot selection (`WeaponSlot`, `IA_WeaponSlot1–5`), `AWeaponPickup` (fixed/random rounds, acquire / unlock duals / ammo), auto-equip option, `DualWieldClass` / `SingleWieldClass`.
- 2026-10-08 — All weapons to become projectile weapons, bullets hidden at normal speed and shown in slow motion (user decision); projectile backlog recorded (fragmentation opt-in, speed, radius, falloff, visibility rule). Content folder renamed `FirstPerson` → `ThirdPerson`.
- 2026-10-07 (3) — Reticle simplified to a static centre dot; the "bloom drives the reticle" rule suspended; crosshair settings/materials kept unused.
- 2026-10-07 (2) — Dual spread: `EWeaponAnimType::Dual` (dual pistols + planned dual SMGs), `bIsDualWield` exposed, `bDualSpread`; spread idle/fire for hip-fire, original for aiming via `AimFireMontages`/`AimOffhandFireMontages`; AnimGraph steps 3 and 7 updated. New gotcha: additive base pose.
- 2026-10-07 — One-handed pistol (`PistolOneHanded`, `IsPistolAnimType`, `bIsPistolHold`, free-arm layer at `clavicle_l` local space, reload fade, snap exemption); gait (`LocomotionPlayRate` 0.75 on all 32 players, Stride Warping Graph mode + Leg IK); procedural recoil (springs, `AddRecoil`, four Modify Bone nodes, yaw = bend axis). AnimGraph steps renumbered. "One-handed pistols" rejection reversed. New gotcha: Modify Bone pins override node settings.
- 2026-10-06 (3) — Ammo: Phase C marked done (debug lines removed); `EAmmoType` + per-weapon `AmmoType`; pickup design recorded.
- 2026-10-06 (2) — Crouch: long-gun crouch idle is the pack's kneeling neutral clip; crouched duals take the left arm from the crouch clip (`LeftArmAlpha` no longer forced up).
- 2026-10-06 — Shotgun polish: `RoundsPerLoad`, `PumpShotgun` anim type + `BP_PumpShotgun`, per-round reload montage (Start/Loop/End, crossfaded Loop restart, End via SetNextSection), IK off through the rack. Left-hand IK reworked to the `LeftHandGrip` socket, aim-only on long guns (history recorded). `TurnThreshold` 45. Inertialization node added. `bStopAllMontages` note corrected (slot-group scoped). Build script noted.

- 2026-10-05 (3) — Third-person conversion wrap-up: new *Character rig (third person)* section, old first-person rig kept as a dated note; first-person projection principle marked historical; asset rename (`ABP_FirstPersonArms` → `ABP_Player` etc.); *Current state* refreshed.

- 2026-10-05 (2) — AnimBP logic moved to C++ (`UProjectBopisAnimInstance`; Event Graph empty); *Animation architecture* rewritten around it. New *Crouch — a stationary stance* section (request vs state, `bMovementCancelsCrouch`, capsule-derived boom height). Crouch branch added to the AnimGraph description. Snap narrowed to two-handed + upright + stationary. Inertialization noted as the parked fallback.

- 2026-10-05 — Animation architecture updated: snap-down alphas + `bEaseLowering` latch, left-hand IK, chained rifle/pistol aim offsets, new *Turn-in-place* subsection, `TurnSlot`/`TurnGroup`. Dual reload torso motion marked won't-fix.

- 2026-10-04 (2) — Added *Animation architecture* (AnimBP layers, Event Graph variables, slots, sync-group caveat, rejected approaches). Dual pistols section rewritten as built; "reload normally" supersedes "throw away when dry". Hip-fire animation paragraph updated.

- 2026-10-04 — Added weapon raised/lowered (hip-fire) section; stance now
  pull-style, speed decoupled from stance.

- 2026-10-03 — Added reload styles (`PerRound`, fire-interruptible) and the
  pellets/falloff section, for `BP_Shotgun`.

- 2026-08-31 — Created, by splitting the technical half out of
  `Design Document/GameDesignDocument.md` so that document could be rewritten
  as a non-technical pitch piece. Content updated to current state along the
  way: renamed cadence parameters, added the rate-of-fire and ammo sections,
  the first-person projection principle, the projectile spawn-origin and
  self-collision rules, and the current-state summary.
- 2026-09-13 — Setting change (2098 sci-fi → 2002 Philippines noir). Added
  the implications section; removed the coilgun/fragmentation rationale from
  the projectile section (system kept, purpose open); enemies reworded from
  synthetic to human; narrative "no conversation system" rule reopened;
  weapon art marked placeholder. No parameter or architecture changes.
- 2026-09-21 — Weapon pack swapped: `SciFiWeapDark` → `MilitaryWeapSilver`.
  All three weapon Blueprints re-pointed by the user; one stale
  `AnimationData.AnimToPlay` on `BP_Pistol`'s `WeaponMesh` template cleared
  via the editor bridge. `SK_Mannequin` still carries an editor-only preview
  attachment of the old rifle (bridge can't reach it; cleared by hand).
- 2026-09-28 — Horror pivot (Aswang). Enemies are no longer human-only.
- 2026-09-30 — **Enemies section rewritten** for the Aswang direction: three
  families, two-layer health (resilience over mortal, required so the break
  event exists and the bloom skill test survives tankiness), the vocalization
  system as state telemetry, and readability layered by distance. **New
  Combat abilities section** covering dual pistols via pose mirroring,
  shootdodge adapted from the two-handed pistol asset, prone as a transient
  post-dive state, and the `CustomTimeDilation` requirement for bullet-time.
  None of it is built; all of it is design worked out against assets the
  project actually owns.
