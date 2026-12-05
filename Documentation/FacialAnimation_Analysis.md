# Facial animation for the CC2 characters: analysis (2026-11-29)

Analysis only. Nothing in `Source/`, the assets or the levels was changed. Not in
`ProjectPlan.md` until the user approves the plan below.

**How it was read (no editor bridge):** name tables and tagged properties of the
`.uasset` files, read with a small Node script. Files covered: the CC2 head, skeleton,
pose assets, AnimBPs and LOD settings in this project, plus the vendor project at
`Documents/Unreal Projects/CharacterCustomizer2`. Also the UE 5.8 engine plugin folder
and the cutscene, bark and encounter-event code on `feature/BackAlley`. Where a value
could only be inferred, it says so.

---

## Short answer

- **The face is driven by bones, not morph targets.** The head has 37 face bones. Two
  pose assets turn **52 ARKit curves** and **15 viseme curves** into poses on those
  bones. The head's morph targets are only for its shape (the customizer sliders), not
  for expressions.
- **The chain is already wired, but nothing feeds it.** The head's AnimBP copies the
  body's pose **and its curves** (Copy Curves is on), then runs both pose assets. So a
  curve such as `JawOpen` on whatever the body is playing opens the mouth. Our body
  animations (Lyra, the packs) carry no face curves, so every face sits at the neutral
  pose today.
- **It's cheap.** Moving face bones adds no GPU cost, because the head is skinned every
  frame anyway and no morph targets are involved. The pose-blend nodes already run on
  every head every frame with all weights at zero.
- **Recommendation (revised the same day, after the user pointed to OVRLipSync, which
  they've used before):**
  - **Lip sync for every voiced line** (cutscenes, barks, scripted lines):
    **OVRLipSync, baked in the editor**. CC2's viseme pose asset uses OVRLipSync's 15
    viseme names in the same order, so no remap is needed (section 3b).
  - **Blinks and eyes:** procedural, at runtime.
  - **Upgrade for hero scenes:** MetaHuman Animator audio-driven or Live Link Face, for
    brows, mood and full-face expressions.
  - **Fallback for unbaked lines:** an amplitude jaw flap.

---

## 1. What the CC2 head has

### Meshes and skeleton

**`CCMH_Head_Male` / `_Female`:** 63 bones, 4.85k / 4.87k vertices at LOD0, 5 LODs, and
the `CC_Body_LODSettings` LOD settings asset. The body (`CCMH_Body_*`, 99 bones) has
**no face bones**: everything below `head` lives only on the head mesh.

**Face bones (37, under `facial_root`):**
- `brow_center`, `brow_inner_l/r`, `brow_outer_l/r`
- `cheek_l/r`, `nose_l/r`
- `eye_l/r`, `eye_l/r_inner/outer/upper/lower`
- `eyelid_upper_l/r`, `eyelid_lower_l/r`
- `jaw`, `jaw_back`, `tongue_01`
- `mouth_l/r`
- `lip_upper_l/r`, `lip_upper_outside_l/r`, `lip_lower_l/r`, `lip_lower_outside_l/r`

That's a small game-style face rig, not a MetaHuman rig.

**Morph targets (35), none of them expressions:**
- 19 `mod_*`: the customizer's face sliders (brow, cheek, chin, eyes, jaw, mouth, nose,
  neck fat);
- 12 `shp_head_*`: the race shapes `RandomizeLook` mixes;
- 4 `debug_*`: eyes, eye AO, eye water, eyelashes.

They're set once when a character is built. Trace 6 measured morph work at about 0 ms.

### Pose assets (`Content/CharacterCustomizer/Characters/CCMH/Animation/`)

**`ARKit_Mapping_Pose_PoseAsset`: 52 poses, named exactly as Apple ARKit / Live Link
Face names its blendshapes:**
- `EyeBlinkLeft`, `EyeLookDown/In/Out/UpLeft`, `EyeSquintLeft`, `EyeWideLeft`, and the
  same seven ending in `Right`;
- `JawForward`, `JawLeft`, `JawRight`, `JawOpen`;
- `MouthClose` *(see below)*, `MouthFunnel`, `MouthPucker`, `MouthLeft`, `MouthRight`;
- `MouthSmile`, `MouthFrown`, `MouthDimple`, `MouthStretch`, `MouthPress`,
  `MouthLowerDown`, `MouthUpperUp`, each `Left` and `Right`;
- `MouthRollLower`, `MouthRollUpper`, `MouthShrugLower`, `MouthShrugUpper`;
- `BrowDownLeft`, `BrowDownRight`, `BrowInnerUp`, `BrowOuterUpLeft`, `BrowOuterUpRight`;
- `CheekPuff`, `CheekSquintLeft`, `CheekSquintRight`;
- `NoseSneerLeft`, `NoseSneerRight`, `TongueOut`.

The pose names read from the file are 51 of ARKit's 52, plus the count of 52. `MouthClose`
wasn't seen in the name table, so confirm it in the editor.

**`Viseme_Mapping_Pose_PoseAsset`: 15 poses:** `sil PP FF TH DD kk CH SS nn RR aa E ih oh
ou`. That's the Oculus/Meta (OVRLipSync) viseme set, so any tool that outputs those 15
visemes plugs in by curve name.

Both pose assets hold bone tracks for the face bones, are built from the
`ARKit_Mapping_Pose` / `Viseme_Mapping_Pose` sequences, and use `CCMH_Skeleton`. The
skeleton already registers all 67 curve names.

### `CCMH_Head_AnimBP` (our copy, with multithreaded update on since 2026-11-01)

**AnimGraph:** `CopyPoseFromMesh` → `PoseBlend` (ARKit) → `PoseBlend` (viseme) → output.
Read from the serialized node:
- `bUseAttachedParent` = **true** (it copies the body it's attached to);
- `bCopyCurves` = **true** (the body's animation curves arrive on the head).

No LOD Threshold was saved on the pose-blend nodes.

**Event graph (not empty, which corrects `CC_Character_Performance.md` finding 3):**
every update it reads 8 face-bone socket transforms (`mouth_l/r`, `brow_inner_l/r`,
`eyelid_upper_l/r`, `eyelid_lower_l/r`), remaps each with `MapRangeClamped`, and writes
them to the head's **Custom Primitive Data**.

`M_Skin_CCMH` reads those values (`Smile`, `Frown`, `Squint` and `Brow`, each `Left` and
`Right`) to blend **expression wrinkle maps** (`T_Expressions_N`, `_Curvature`, `_Alpha`,
`_Mask`). So once the face bones move, the skin creases with them for free.

### LODs

- **Bones removed:** `CC_Body_LODSettings` has 5 LOD groups. Groups 3 and 4 remove
  `facial_root` (so all face bones), along with the hands, balls, twist bones and the
  `_wt` bones. Groups 0–2 remove nothing.
- **Which LOD a head uses:** a head attached to the body uses the body's LOD by default
  (`USkinnedMeshComponent::bSyncAttachParentLOD`). The bodies now have only **3 LODs**,
  so an attached head never goes past LOD2.
- **Result:** the face bones exist at every LOD the head actually uses, and the cut
  bodies didn't remove them. The head's own LOD3/4 only matter if the head is ever
  detached or the sync is turned off.
- **Distances** (from the review's camera numbers): LOD0 is within about 4 m, LOD1 to
  about 10.7 m, and LOD2 is beyond that.
- **To confirm in the editor:** that the head's built LOD3/4 really dropped the face
  bones. It's only a curiosity, given the sync above.

### Other CC2 face-related assets

- **`CCMH_Face_Physics`:** 3 capsules (`head`, `neck_01`, `spine_05`) for the head's own
  bounds and collision. Nothing facial.
- **`CC_Dummy` / `CC_Skeleton`:** the vendor's hidden animation dummy. Its mesh carries
  dummy morph targets named after the ARKit curves, only so that imported animations
  keep those curves.
- **Control Rigs:** CC2 ships none for the face.
- **MetaHuman example (vendor project only, not migrated):** an `MH_Head_AnimBP` with the
  same CopyPose → PoseBlend pattern, using MetaHuman's own `mh_arkit_mapping_pose`.

---

## 2. What drives it out of the box

**The vendor's chain:**
1. `CC_AnimBP` runs on the hidden `CC_Dummy`, whose animations carry ARKit curves.
2. `CCMH_Body_AnimBP` retargets the dummy onto the body (`RetargetPoseFromMesh`, Copy
   Curves on).
3. The head copies the body's pose and curves.
4. The head's pose assets turn the curves into bone poses.

| Feature | In CC2? | Detail |
|---|---|---|
| Talking expressions | Yes, upper face only | `SLS/Animations/Talking/Talking_01–04` (4–8 s) key brows, squints, eye looks and eye wides. **No mouth curves**: they're "listening/talking" faces, not lip sync. `NPC.uasset` plays random `Pose_Talking_01–03` body montages (no face curves) with them. |
| Expressions | Yes, an enum | `SLS/Data/Expression`: Talking, Neutral, Looking Around, Eyes Closed, played by `CC_AnimBP`'s "Play Expression Montage" through `BPI_Animation`. |
| Eye look | Yes | `AO_Eyes` blendspace (`eyesLookDown/In/Left/Right/Up`, ARKit eye-look curves) plus a "Look At Rotation" interface call. |
| Blinking, eye darts | **No** | Nothing in CC2 blinks. `Blink` only appears as dummy curve and morph names. |
| Lip sync | **No** | The viseme pose asset is there, but nothing drives it: no audio analysis, no viseme data. |
| Live Link / ARKit capture | Compatible | No Live Link content ships, but the ARKit pose names are exactly what the Live Link Face app sends. |
| MetaHuman Animator | Not directly | MetaHuman Animator outputs MetaHuman face-board controls, not ARKit curves, so a remap is needed (section 3). |

**In ProjectBopis:** the body runs `ABP_Player` directly (Option B), so the dummy, `CC_AnimBP`
and `CCMH_Body_AnimBP` don't run. The `Talking` and `AO_Eyes` folders weren't migrated
either. Our body animations carry **no face curves**. The dodge pack's FBX metadata
mentions `jawOpen` and `eyeBlinkLeft`, but its animations hold no such curves. So every
face is neutral, and the wrinkle-map update writes the same values every frame.

**Engine side (UE 5.8, installed; none enabled in `ProjectBopis.uproject`):**
- **`LiveLink` and `LiveLinkFaceImporter`** (Experimental): imports Live Link Face CSV
  takes as animations.
- **MetaHuman Animator** (`MetaHuman` plugin):
  - `MetaHumanSpeech2Face`, an **editor-only** audio-to-face solver, with its NNE models
    in `Content/Speech2Face`;
  - options: **mood** (Auto, Neutral, Happy, Sad, Disgust, Anger, Surprise, Fear) and
    mood intensity, **Full Face or Mouth Only**, **generated blinks**, head motion;
  - a headless batch script, `Content/Python/process_audio_performance.py` plus
    `export_performance.py`.
- **`MetaHumanLiveLink`:** Live Link Face sources and a local real-time source.
- **`RigLogic`:** only needed for MetaHuman faces, so not needed here.

The engine has no runtime lip-sync from audio that would run on the Deck.

---

## 3. Options

All of these end in the same place: **curves on the body's animation** (or set on the head
directly) → the head's pose assets → face bones → wrinkle maps.

### The constraint that shapes all of them

The head is created by `BuildCCCharacter` at construction, with `AddComponentByClass`. On
`BP_Player_Cutscene` it's the same. Sequencer can't reliably bind a component that the
construction script makes, but it does animate the **body**: the actor binding, with Force
Custom Mode.

So faces in cutscenes should ride on the body. Copy Curves is already on, so that works
without touching the head binding.

To keep a face animation from overriding the body's bones, `ABP_Player` needs a **"Face"
slot whose pose contributes curves only**: a Layered Blend Per Bone with no bone branches,
blending curves. Sequencer then plays the face clip on that slot as a second animation row.
Montages and code can use the same slot.

### The routes

| Route | Quality | Authoring effort | Works with the CC2 head? | Body anim (Lyra) on the same skeleton? | Ships at runtime? |
|---|---|---|---|---|---|
| **A. Hand-keyed curves** (curve-only AnimSequences on `CCMH_Skeleton`, keyed in the curve editor; or the 15 visemes keyed per syllable) | As good as the keyer | High: roughly 1–2 h per 10 s of convincing dialogue | Yes, natively | Yes, through the Face slot | No (assets only) |
| **B. Live Link Face (iPhone, ARKit mode)**, recorded with Take Recorder or imported from CSV with `LiveLinkFaceImporter` | Good; it's a real performance, with a little jitter | Low per line once set up, but someone has to act every line | Yes, **zero remap**: names match the pose asset | Yes, Face slot | No |
| **C. MetaHuman Animator, audio-driven** (Speech2Face: WAV → face-board controls, mood, blinks; batch Python) → **remap to ARKit** → CCMH clip | Good lip sync for this rig's fidelity; mood helps; no acting needed | Low per line after a one-off remap tool; batchable over the whole voice folder | Yes, after the remap. The rig has 37 bones, so many MetaHuman subtleties (sticky lips, tongue, neck) are lost, which is fine at 360-era fidelity | Yes, Face slot | No: editor plugin only, the output is plain AnimSequences |
| **C′. MetaHuman Animator from video** (webcam or phone footage, or a stereo/depth rig) | Better than C | Medium; needs an identity setup and footage per line | Same remap as C | Same | No |
| **D. Runtime amplitude jaw flap** (`JawOpen`, plus a little `MouthFunnel` / `MouthStretch` variety, from the sound's **baked amplitude envelope**: Sound Wave *Enable Amplitude Envelope Analysis*, then `UAudioComponent::GetCookedEnvelopeData`) | Puppet-like, but reads fine for short shouted barks at a distance | Very low: one code path, one checkbox per sound | Yes, setting curves on the head | Independent of the body | Yes, a few µs per speaker |
| **E. Procedural blinks, eye darts, look-at** (random blink every 2–6 s, a ~150 ms close, small eye-look jitter, eye curves toward the speaker or target) | Big "alive" gain for little effort | Very low | Yes | Independent | Yes, a few µs per head |
| **F. Third-party runtime viseme lip sync** (OVRLipSync-style or a Fab plugin outputting the 15 visemes) | Better than D at runtime | Low to integrate | Yes: the viseme pose asset is the Oculus set | Independent | Yes; CPU cost and plugin risk on Linux/Proton; not recommended |
| **G. Offline viseme tools** (e.g. Rhubarb: WAV → mouth-shape timings, then a small script to curves) | Medium | Low; batchable | Yes, by viseme name | Face slot | No |

**Language note:** the barks already support more than one language
(`UBarkSubsystem::SetLanguage`). Prefer routes that don't depend on English phoneme
recognition: B, C, C′, D and E. Test C with the game's own lines before committing to it.
G's English recognizer wouldn't suit; its phonetic mode might.

**Licence note for C and C′:** check the current MetaHuman / MetaHuman Animator licence
terms for applying their output to non-MetaHuman characters before relying on it.

**Prerequisite for C:** `export_performance.py` exports onto
`/Game/MetaHumans/Common/Face/Face_Archetype_Skeleton`, so the project (or a scratch
project) needs MetaHuman common content. A scratch project is cleaner: bake there and
bring only the remapped CCMH clips over.

### The remap for C

A small editor Python script reads the exported clip's `CTRL_expressions_*` curves (134
controls) and writes ARKit curves onto a new `CCMH_Skeleton` clip. For example:
- `jawOpen` → `JawOpen`;
- `eyeBlinkL` → `EyeBlinkLeft`;
- `mouthCornerPullL` → `MouthSmileLeft`;
- the `mouthFunnel` and `mouthLipsPurse` corners → `MouthFunnel` / `MouthPucker`;
- `mouthStretchL` → `MouthStretchLeft`;
- `mouthUpperLipRaiseL` → `MouthUpperUpLeft`;
- `mouthLowerLipDepressL` → `MouthLowerDownLeft`;
- `mouthPress*` → `MouthPress*`;
- the brow controls → `Brow*`.

Read the exact names from a real export. Expect about 30 useful mappings with per-curve
gains, tuned once by eye. Python under `Tools/` isn't C++, so Claude can write it
directly.

---

## 3b. OVRLipSync (the user's plugin, read 2026-11-29)

### What's on disk
- **Community UE5 port:** `Documents/Unreal Projects/OculusLipsyncPlugin-UE5/OVRLipSync`
  (also in `Downloads/OculusLipsyncPlugin-UE5-main`).
- **A built copy** in the `Compiler` project: UE 5.4, binaries from May 2024.
- **Meta's official zip:** `Downloads/ovr_lipsync_unreal_29.0.0.zip`.
- **Plugin version:** `1.30.0`.
- **The native library is genuine:** the port's `ThirdParty/Lib/Win64/OVRLipSync.dll` is
  **byte-identical to Meta's official 29.0.0** (same SHA-256). It's 40 MB, delay-loaded,
  and staged with the game when the runtime module ships.
- **Platforms:** the runtime module is Win64, Mac and Android. Our Deck builds are
  **Win64 under Proton**, so that's covered.
- **Licence:** the README cites the Oculus SDK licence (Audio SDK 3.3), which it says
  allows commercial use. Read that licence text before shipping.
- **Upstream status:** Meta no longer updates it (29.0.0 dates from 2021, for UE4). The
  community port compiled on 5.4. Expect small API fixes for 5.8 (the editor module's
  Sound Wave decompression and PCM access, and the `WhitelistPlatforms` key).
- **The older-version question (user: "thats for an older UnrealVersion"):** that
  doesn't block us, because the port ships its **full plugin source**. Only the prebuilt
  `Binaries/` (5.4) are version-bound.
  - Copy the plugin into `Plugins/` **without** its `Binaries/` and `Intermediate/`
    folders.
  - The next editor rebuild compiles it for 5.8.
  - Meta's DLL in `ThirdParty/` isn't engine-specific: it's a plain C library behind a
    C API (`OVRLipSync.h`), so it works across engine versions.

### What it gives
- **Visemes:** `sil PP FF TH DD kk CH SS nn RR aa E ih oh ou`, plus a **laughter
  score**. These are exactly the poses in CC2's `Viseme_Mapping_Pose_PoseAsset`, in the
  same order.
- **Offline bake (editor):**
  - right-click Sound Waves (several at once works) → **Generate LipSyncSequence**, or
    **…with Offline Model** (the bundled `ovrlipsync_offline_model.pb`, the better
    one);
  - writes `<Wave>_LipSyncSequence` next to the wave: a `UOVRLipSyncFrameSequence`
    with **100 frames per second** × 15 viseme weights + laughter.
- **Runtime playback:** `UOVRLipSyncPlaybackActorComponent::Start(AudioComponent,
  Sequence)` follows the audio component's playback percent. `GetVisemes()` returns the
  15 weights. `AssignVisemesToMorphTargets` assumes morph targets, which this rig
  doesn't have, so it isn't usable here.
- **Live mode** (`UOVRLipSyncActorComponent`): microphone or fed audio, analysed every
  frame. Not needed: all our lines are recorded.
- **Language:** it's an acoustic model with no transcript, so it should cope with any
  language. Test it with the game's own lines anyway.

### How it fits the CC2 head
- **Best fit, bake everything to curve clips:**
  1. Generate the LipSyncSequence for each line.
  2. A small editor tool converts it into a **curve-only AnimSequence on
     `CCMH_Skeleton`** with curves `sil` … `ou`, optionally with smoothing, a gain,
     laughter → `MouthSmileLeft/Right`, and blinks.
  3. That clip plays through the body's Face slot like any other face clip:
     - **cutscenes:** a Face row in Sequencer, scrubbable;
     - **barks and SayLine:** a Face-slot montage started with the sound, at a play
       rate equal to the voice's pitch (barks vary pitch 0.92–1.08).
- **Tool limits:**
  - `FrameSequence` is a plain `UPROPERTY()`, invisible to Python, so the converter is a
    few lines of C++ in `ProjectBopisEditor` for the user to type.
  - The runtime game then needs **nothing** from the plugin. Its runtime module can be
    kept editor-side, so the 40 MB DLL doesn't ship.
- **Alternative, the plugin's own runtime playback component** for barks:
  - a playback component on the speaker, started with the `UAudioComponent` from
    `UBarkSubsystem::PlayVoice`, its 15 weights copied into the head AnimBP's Modify
    Curve each frame;
  - no converter needed, but the plugin and DLL ship, a sound-to-sequence lookup is
    needed at runtime, and **Sequencer audio tracks don't expose their audio
    component**, so cutscenes would still need the curve clips.
- **Versus MetaHuman Animator (route C):**
  - **Lip sync:** OVRLipSync needs no remap, no MetaHuman content and no licence
    question beyond the Oculus SDK one, and the user already knows it.
  - **Expressions:** it's mouth only. Brows, squints, mood and head motion would come
    from blinks and eyes (route E), hand-keyed brow clips, or route C/B on hero lines.
- **Runtime cost:** baked clips cost what any curve clip costs (section 4). The live
  analysis mode would cost CPU per speaker, but it isn't needed.

---

## 3c. A base expression layered under the lip sync (2026-11-29)

User: "can we do a 'base' expression layered with the lip sync?" Yes; the rig is built for
it.

### Why it works
- **Both pose assets are additive.** Read from the files: `bAdditivePose` = true on
  `ARKit_Mapping_Pose_PoseAsset` and on `Viseme_Mapping_Pose_PoseAsset`. Each pose is a
  delta from the neutral face, so the ARKit node adds the expression and the viseme node
  adds the mouth shape on top.
- **`sil` (silence) carries no delta**, so between words the face rests on the base
  expression, not on neutral.
- **The curves don't collide.** The expression uses ARKit names; the lip sync uses the
  15 viseme names.
- **The wrinkle maps follow the bones,** so a frown or a squint creases the skin whether
  or not the character is talking.

### Where the base expression comes from
A second curve-only slot on the body, **`FaceBase`**, in its own slot group, so a
lip-sync montage on `Face` doesn't stop it.

Expressions are short **looping curve clips** on `CCMH_Skeleton`: a held pose with a
little drift so it doesn't look frozen. Examples: tired, scowl, smirk, worried, angry,
pain. Each is about 6–10 ARKit curves, keyed by hand in about 15 minutes, or captured
with Live Link Face. The set of expressions per character is a design call.

| Where | How |
|---|---|
| Cutscenes | Three rows on the double or cast binding: body (`DefaultSlot`), expression (`FaceBase`), lip sync (`Face`). Overlap two expression sections to crossfade, e.g. calm → angry mid-line. |
| Barks and SayLine | Code plays an expression clip on `FaceBase` with the bark: alert → angry, pain → pain. A SayLine step can name one. |
| Resting faces | A character's default expression loops on `FaceBase` from spawn (e.g. a tired default for the protagonist, a hard look for thugs), within the LOD gate only. |

### Rules that keep the layers from fighting
- **Keep the base expressions off the mouth-shaping curves** that the visemes own:
  `JawOpen`, `MouthClose`, `MouthFunnel`, `MouthPucker`, `MouthRoll*`, `MouthPress*`,
  `MouthLowerDown*`, `MouthUpperUp*`. Otherwise a `PP` or `FF` can't close the lips.
- **Fair game:** brows, eyes and squints, cheeks, nose sneer, and light
  `MouthSmile`/`MouthFrown`/`MouthDimple`/`MouthStretch` (the corners). Those read
  through speech, which is the point.
- **Additive stacking can overshoot.** For example, a squinted base plus a full blink
  pushes the lid past closed. The head instance should therefore apply the procedural
  blink as `max(blink, squint) − squint` rather than adding it outright. Strong
  expressions may also need a lower weight while the `Face` slot is active, as a weight
  on the `FaceBase` blend.
- **Optional:** OVRLipSync's laughter score can push `MouthSmileLeft/Right` up during
  laughs.

### Plan impact
- **Step 4 grows:** a second slot (`FaceBase`, own group) next to `Face` in `ABP_Player`.
- **Step 3:** the blink rule above.
- **A new authoring step** after step 6: a first set of 4–6 expression clips, with design
  input on which.

### Built: the basics (2026-12-01, applied on "apply and run", compiled clean 23:47)
- **The user's calls:** expression per bark in gameplay; per line in cutscenes (its own row, sections
  that can start early, run on and overlap to crossfade); "make sure expression changes are eased out
  and in"; Claude tunes the clips from renders.
- **Clips:** `/Game/Characters/CC/Face/Expressions/AS_Expr_{Tired,Scowl,Worried,Pain,Angry,Smirk}`. Curve-only,
  additive (local space, ref pose) on `SK_Mannequin`, 4 s loops: each curve holds its weight with two seeded
  ±10% drift keys, first and last equal, cubic keys. Weights in `Tools/AnimAuthoring/Expressions/expressions.json`,
  made by `make_expression_clips_ue.py`. None touches the viseme-owned mouth curves.
- **Tuning from renders:** `face_expr_render_ue.py` (headless, `-Render`) poses the CC2 male head without an AnimBP.
  - **The pose maths:** each pose's delta is its frame in the pose asset's source animation (`ARKit_Mapping_Pose`,
    `Viseme_Mapping_Pose`; one frame per pose, base first) against the base. The sum is the PoseBlend node's
    (`BlendFromIdentityAndAccumulate`).
  - **Playing it on the head:** the result goes into a throwaway sequence, played with `override_animation_data`.
    That call only takes a new animation when it switches mode, so `set_animation` comes first. A sequence compresses
    asynchronously, and the next asset created flushes it.
  - **Sheets:** `ContactSheet.ps1` lays each round out on one sheet, in `Saved/AnimAuthoring/Expressions/`.
  - **Rounds:** round 1 was too faint (the rig's ARKit poses are subtle), so round 2 roughly doubled the weights.
    Round 3 brought the mouth into frame and lifted the smirk. The speech check (`EXPR_SPEECH=PP,aa`): the lips
    close on `PP` and open on `aa` over every expression.
- **`ABP_Player`:** body blend → Slot `FaceBase` (new) → Slot `Face` → Output Pose (bridge, compiled, saved).
  **By hand, still open:** in `SK_Mannequin`'s Anim Slot Manager, add the slot `FaceBase` (it isn't registered on the
  skeleton yet) and a group `FaceBaseGroup` holding it. Until then an expression plays in `DefaultGroup` and stops
  body montages.
- **Code:**
  - **The character** (`ABopisCharacterBase`): `DefaultExpression` (kept running by a 0.5 s timer, as the CC body
    is dressed after BeginPlay), `ExpressionBlendTime` 0.4, and `PlayExpression(Expression, Seconds)`. Every change is a
    dynamic montage on `FaceBase` with cubic in-out blend settings. A new one in the group fades the old out with its
    blend-in, so changes crossfade, never dipping through neutral.
  - **Death:** `Die` eases the face out to slack; a death bark's expression still plays and then fades.
  - **Barks:** `FBarkLines::Expression`, played by `TryBark` for the line ÷ pitch + 0.6 s.
  - **The blink rule:** the head reads the body's `EyeBlink*` (the expression's lids) and adds `max(blink, base) −
    base`.
- **Set (bridge, saved):**
  - **Resting faces:** `BP_Player_CC` Tired. `BP_EnemyBase` and `BP_Enemy_CC` Scowl (set on both: the child didn't
    show the base's value).
  - **`Ranz_BarkSet_tl`:** Spotted Angry, LostSight Scowl, Hurt Pain, AllyDown Worried, Grenade Worried, Death Pain;
    Reloading none.
- **Not done:** an Expression on SayLine steps; toning strong expressions down while a line plays; the PIE test.

---

## 4. Cost

### What exists today, per head (measured, trace 6, multithreading still off then)

| Part | Cost | Notes |
|---|---|---|
| Head AnimBP (copy pose + 2 pose blends + wrinkle update) | **0.16 ms game thread at ≈7.3 characters**, about 20 µs per head | Multithreaded update is on now, so the graph part moves to workers. The event graph (8 socket reads + CPD writes) still runs on the game thread. |
| Morph targets | ≈0 | The shape morphs are static. Animation won't add any, because the face is bones. |
| GPU skin cache | Unchanged by face animation | The head is skinned every frame anyway. Moving 37 bones costs the same as not moving them. |

### What facial animation would add

- **Curves arriving** (Face slot, Modify Curve): a few µs per head. The pose-blend nodes
  already evaluate every frame; active poses add bone blends on about 40 bones. That's
  roughly +5–15 µs per animated head on a worker thread (estimate).
- **Blinks and eye darts** (code): under 2 µs per head per update.
- **Jaw flap:** one cooked-envelope read per speaking character per update, a few µs.
- **Wrinkle maps:** already updated every frame. If the CPD write only marks the
  primitive dirty when a value changes (to check in the engine source), a neutral face
  costs nothing on the render thread and an animated face costs one small update per
  frame.
- **Offline routes (A, B, C, G)** cost nothing at runtime beyond playing a curve clip.

### Where faces should stop animating

| Range | What | Gate |
|---|---|---|
| Head LOD0 (≈4 m) | Everything: cutscene clips, jaw flap, blinks, eye darts | — |
| LOD1 (≈4–10.7 m) | Jaw flap for the speaker only; no blinks | Above about 10 m, lips are a few pixels at 800p |
| LOD2+ or not rendered | Nothing: the head at the neutral pose | LOD Threshold **1** on both pose-blend nodes, plus head Visibility Based Anim Tick = Only Tick Pose When Rendered |

- **Avoid LOD Threshold 0:** if the Deck ever gets `r.SkeletalMeshLODBias 1` (finding 6),
  no head would reach LOD0 and every face would freeze.
- **Cutscenes:** the double and its cast are close and on screen, so they get the full
  treatment.

### Deck budget

Fights are game-thread-bound (`UWorld_Tick` about 13.6 ms in the busiest seconds). In a
fight with 6–8 enemies, about 2–3 are within LOD0/1 and maybe one is speaking:

- blinks on nearby heads, plus one jaw flap: **≈0.02–0.05 ms** in total;
- worst case, about 20 heads (civilians) within LOD1, all blinking: ≈0.1 ms on workers.

Both fit.

**What doesn't fit with facial animation:** the paused performance option *"head as a
leader-pose follower (≈0.4–0.5 ms)"*. A follower has no anim instance, so no curves, pose
blends or wrinkle updates. If faces are wanted, keep that option only for far crowd
civilians, if anywhere.

---

## 5. Recommendation (revised 2026-11-29 for OVRLipSync)

**Primary route:**
- **One pipeline:** face curves reach the head through the body's Face slot, plus the
  head's own instance for blinks and eyes.
- **All voiced lines (cutscenes, barks, SayLine):** **OVRLipSync baked offline** (Offline
  Model) → converted to curve-only viseme clips → played in the Face slot. In Sequencer
  that's a Face row; in barks and SayLine, a montage with the sound.
- **Every nearby head:** **route E**, procedural blinks and eye darts.
- **Why:**
  - CC2's viseme pose asset matches OVRLipSync 1:1.
  - The plugin is already on the user's machine with Meta's genuine DLL, and they know
    it.
  - A multi-select bake covers the whole voice folder.
  - Nothing ships to the Deck if the clips are baked.
  - Language-neutral (to test).
  - Same Face slot and pose assets as every other route, so nothing is wasted if the
    route changes.

**Additions:**
- **Hero scenes that need expression** (brows, mood): hand-keyed ARKit brow/eye clips
  layered on top, or route C (MetaHuman Animator) / B (Live Link Face) for those lines
  only.
- **Unbaked lines and placeholders:** route D (amplitude jaw flap).

**Fallback** (if the plugin won't build on 5.8 or the visemes look poor on this rig):
- **Route C** for cutscenes and **D + E** for barks, as first written.

---

## 6. Implementation plan (one step at a time, each approved first)

**Rules that apply:** C++ is presented for the user to type. Editor changes are made by
the user, or through the bridge only when the user approves those calls. Tools and docs
can be written directly.

1. **Decisions (user):**
   - OK to add OVRLipSync to `Plugins/` (a copy of the UE5 port; built by the next
     editor rebuild, with 5.8 fixes if needed)?
   - Bake to curve clips (nothing ships), or the plugin's runtime playback component for
     barks?
   - The dialogue language(s), for the bake test.
   - The Oculus SDK licence read.
   - Optional, for hero scenes later: an iPhone with Face ID (route B), or MetaHuman
     Animator in a scratch project (route C).
2. **Our own head AnimBP** *(editor; no C++)*:
   - Duplicate `CCMH_Head_AnimBP` to `/Game/Characters/CC/ABP_CCHead_Bopis`, so CC's
     asset stays stock.
   - In the copy: a **Modify Curve** node between CopyPose and the pose blends,
     *Blend* mode, fed by AnimBP float variables (`JawOpen`, `EyeBlinkLeft`,
     `EyeBlinkRight`, the eye-look curves);
   - **LOD Threshold 1** on both pose-blend nodes.
   - Point `BuildCCCharacter` (in `BP_Enemy_CC`, `BP_Player_CC` and
     `BP_Player_Cutscene`) at the copy.
   - **Test:** in the AnimBP preview, set `JawOpen` 1, and the mouth opens and the
     wrinkles show.
   - **Done (2026-11-30, through the bridge, confirmed in PIE):** the copy exists, and the
     `SetAnimInstanceClass` node in `BuildCCCharacter` points at `ABP_CCHead_Bopis_C` in all
     three Blueprints (`BP_Enemy_CC` K2Node_CallFunction_87; `BP_Player_CC` and
     `BP_Player_Cutscene` K2Node_CallFunction_39; input pin index 2).
   - **Findings:**
     - `FAnimNode_PoseBlendNode` has **no LOD Threshold in 5.8**, so the LOD gate became a
       Blend Poses by Bool on `bFaceActive` (step 3).
     - The Modify Curve node moved into step 3, so its pins bind to the C++ properties.
     - Bridge quirk: `BlueprintTools.set_pin_value` doesn't mark the package dirty, so
       `save_assets` silently skips it. Nudge the node with `set_node_position` (+1, then
       back) before saving.
     - The copy's nodes: `AnimGraphNode_CopyPoseFromMesh_0`, `AnimGraphNode_PoseBlendNode_1`
       (ARKit), `AnimGraphNode_PoseBlendNode_0` (visemes), `AnimGraphNode_Root_0`.
3. **Head anim instance in C++** *(user types; this one approved as "apply and rebuild")*:
   - `UBopisHeadAnimInstance` (`Source/ProjectBopis/BopisHeadAnimInstance.h/.cpp`) as the
     copy's parent class, with the curve properties (`double`, to match Blueprint Float);
   - blinks (eased, occasional double blink, half-shut lids when dead) and eye darts;
   - **the gate is `bFaceActive`**, set from predicted LOD ≤ `MaxFaceLOD` (1) and
     `WasRecentlyRendered`, always on in the AnimBP preview. In the AnimGraph it drives a
     **Blend Poses by Bool** (blend times 0): true runs the ARKit → viseme pose blends, false
     goes straight from the Modify Curve. Not an LOD threshold (see step 2);
   - editor wiring: reparent the copy, then a Modify Curve (Apply Mode **Add**) between
     CopyPose and the ARKit pose blend, with 11 pins (`EyeBlinkLeft/Right`, the eight
     `EyeLook*`, `JawOpen`) bound to the same-named properties;
   - the `SetSpeaking(UAudioComponent*)` jaw-flap hook (`GetCookedEnvelopeData` into
     `JawOpen`) comes with step 7; `JawOpen` stays 0 until then.
   - **Test** in PIE: faces blink every few seconds, small eye glances, not in sync.
   - **State (2026-11-30):** code **compiled clean** (rebuild 17:53). **Editor wiring done
     through the bridge**, compiled with no errors and saved: `ABP_CCHead_Bopis` reparented to
     `BopisHeadAnimInstance`; `CopyPose → AnimGraphNode_ModifyCurve_0 (Add, 11 pins fed by
     property getters) → ARKit → visemes → AnimGraphNode_BlendListByBool_0 (True) → Output`,
     with the Modify Curve also feeding the Bool node's False pose, and `bFaceActive` on its
     switch (blend times 0). **Confirmed in PIE by the user (2026-11-30): the player's eyes
     blink and glance. Step 3 done.** (The player's `Sunglasses_01` was taken out of
     `BP_Player_CC`'s saved `Look` for the check; `BP_Player_Cutscene` still has them.)
   - **Bridge quirk (Modify Curve pins):** `add_node_pin` refuses this node. Set
     `Node.CurveNames` and `Node.CurveValues` (equal-length arrays; not `CurveMap`) with
     `ObjectTools.set_properties`, then write `ShowPinForProperties` back unchanged: that
     rebuilds the node, giving pins `CurveValues_0…n` in name order. A compile alone doesn't.
4. **The Face slot in `ABP_Player`** *(editor)*:
   - a `Face` slot feeding a Layered Blend Per Bone with no bone branches, blending
     curves, after the main pose;
   - also check that the curves survive the later nodes (IK, warping).
   - **Test:** a curve-only test clip on `CCMH_Skeleton` with `JawOpen` keyed, played
     as a montage on the `Face` slot, and the mouth moves while locomotion is
     unaffected.
   - **As built (2026-11-30, through the bridge; compiled clean, saved):** simpler than the
     Layered Blend above. **One `Slot 'Face'` node (`AnimGraphNode_Slot_5`) between
     `TwoWayBlend_1` and Output Pose**, after all IK, warping and the Death/Additive slots.
     **Face clips must be additive** (Local Space, base = reference pose) and curve-only: an
     additive clip with no bone tracks has a zero bone delta, so the slot adds only its curves.
     That's the same mechanism as the graph's existing `Additive` slot. The step 6 converter must
     set both properties on every clip it writes.
     - Why not the Layered Blend: it needs the final pose twice (a cached pose), and the
       bridge's node menu didn't list a newly made cache, nor could it point a Use Cached Pose
       node at one.
     - **Skeleton:** `ABP_Player` targets **`SK_Mannequin`**, not `CCMH_Skeleton`, so face
       clips and montages are made on `SK_Mannequin`. Curves pass to the CC head by name.
     - **Slot group, by hand (the bridge and Python can't set it):** in `SK_Mannequin`'s Anim
       Slot Manager, a group `Face` holding the slot `Face`. Until then the slot sits in
       `DefaultGroup`, and a face montage would stop body montages (reloads, dodges).
       **Done by the user (2026-12-01) as group `FaceGroup`:** the editor won't name a group
       `Face`, since a slot already has that name. Only the slot name matters to the code.
     - **Test assets:** `/Game/Characters/CC/Face/Test/AS_Face_Test_JawOpen` (2 s, three
       open-close cycles) and `AM_Face_Test_JawOpen` (slot `Face`, 0.1 s blends), made by
       `Tools/AnimAuthoring/FaceTest/make_face_test_ue.py`. A **temporary F9 debug key in
       `BP_Player_CC`'s EventGraph** played the montage.
     - **Confirmed in PIE by the user (2026-11-30): the mouth moves on F9 while the body
       plays as normal. Step 4 done.** The F9 key was removed afterwards (compiled, saved).
       The slot group was set on 2026-12-01 (`FaceGroup`).
5. **OVRLipSync in the project** *(the plugin folder copied in; the user runs the
   rebuild)*:
   - Fix anything 5.8 breaks: compile errors are in the plugin's code, so they're
     presented for the user to type.
   - Bake one line with **Generate LipSyncSequence with Offline Model**.
6. **The converter** *(C++ in `ProjectBopisEditor`, user types)*:
   - a right-click action: LipSyncSequence → curve-only AnimSequence on `CCMH_Skeleton`
     (curves `sil` … `ou` at 100 Hz, optional smoothing/gain, laughter → smile);
   - **As built (2026-11-30, applied on "apply and rebuild", compiled clean 20:26):**
     `Source/ProjectBopisEditor/FaceClipConverter.h/.cpp`, registered in
     `ProjectBopisEditor.cpp`; the module now depends on `OVRLipSync`, `ContentBrowser`,
     `AssetRegistry`. Right-click **Make Face Clip** on LipSyncSequences writes
     `<Wave>_Face` beside them: on `SK_Mannequin` (not `CCMH_Skeleton`, see step 4),
     additive (Local Space, ref pose), 100 fps, 15 viseme curves with a ±2-frame average,
     gain 1, laughter × 0.5 → `MouthSmileLeft/Right`; saved; re-running overwrites.
   - **First bakes (2026-11-30):** `Ranz_Death_01–06` and `Ranz_Spotted_01–06`
     (`/Game/Dialog/Tagalog/`, the live `Ranz_BarkSet_tl`), Offline Model, all non-empty.
   - **Packaging, later:** the plugin's runtime module is still `Type: Runtime`, so a build
     would ship the 40 MB DLL. Nothing at runtime needs it once clips are baked.
   - **test:** the clip on the double in a test sequence, on a Face row;
   - **decision gate:** keep OVRLipSync, or fall back to route C.
   - **Tested (2026-11-30):** the 12 clips checked headless (17 curves, no bone tracks,
     additive, lengths match the waves; `make_voiced_tests_ue.py`). Two test montages in
     `/Game/Characters/CC/Face/Test/` (`AM_Face_Test_Spotted_03`, `AM_Face_Test_Death_01`,
     slot `Face`, the voice from a PlaySound notify at 0 s), on temporary F9/F10 keys in
     `BP_Player_CC`. **The user's verdict in PIE: "Looks good". Gate passed: OVRLipSync
     stays, at gain 1 and ±2-frame smoothing. Step 6 done.**
7. **Barks and scripted lines** *(user types; small)*:
   - each bark/line sound gets its face clip: a field next to `FBarkLines::Sounds` and
     on the SayLine step, filled by name convention;
   - played as a Face-slot montage at the voice's pitch, started with `PlayVoice`'s
     sound;
   - with no clip, the jaw flap (route D: *Enable Amplitude Envelope Analysis* on the
     wave).
   - **As built (2026-11-30, applied on "apply and rebuild", compiled clean 22:48):**
     - `UBarkSet::FaceClips` (sound → clip, one map per set) with a **Fill Face Clips**
       button; it also refills on any edit of the set. `UBarkSet::FindFaceClip` finds
       `<Sound>_Face` beside the sound (editor only; new `Enemies/BarkSet.cpp`).
     - `UBarkSubsystem::PlayVoice` takes an optional face clip and plays it with
       `PlaySlotAnimationAsDynamicMontage` on slot `Face`, at the voice's pitch, blends
       0.05/0.1 s. `TryBark` passes the set's clip.
     - `FEncounterEventStep::Face` and `AEncounterEvent::InterruptFace`, filled by name in
       `OnConstruction` when empty; `Say` passes them on.
     - Hard references, so the clips are cooked; the name lookup is editor only.
     - **Needed first, done 2026-12-01:** the `Face` slot in its own slot group (`FaceGroup`)
       on `SK_Mannequin`.
     - **`Ranz_BarkSet_tl` filled (2026-12-01, through the bridge):** 12 entries (Spotted and
       Death). Setting a property through the bridge doesn't trigger the set's edit hook, so
       the entries were written directly. The other 24 barks have no clips yet (step 8).
     - **Confirmed in PIE by the user (2026-12-01): "Looks good". Step 7 done.**
       In `DefaultGroup`, a face montage stops the body's death/reload montages.
     - **To check in PIE:** the death-scream mouth after ragdoll starts; dead lids during
       the scream.
   - **7b, the jaw flap (2026-12-01, applied on "apply and rebuild", compiled clean 21:35):**
     `PlayVoice` tags a voice with no face clip `FlapVoice`
     (`UBopisHeadAnimInstance::FlapVoiceTag`). The head's `UpdateJaw` finds a playing tagged voice
     on its own character and drives `JawOpen` (already wired in `ABP_CCHead_Bopis`). With the
     wave's *Enable Amplitude Envelope Analysis* on, from `GetCookedEnvelopeData` × `JawGain` 3;
     without it, a talking rhythm (|sin 13t| × a slow 2.3 rad/s swell). Capped at `JawMax` 0.5,
     opens at speed 25 and closes at 12. It runs before the dead check, so a death scream with no
     clip moves the mouth too. Awaiting the user's PIE look.
8. **Batch and author:**
   - bake and convert the whole voice folder (multi-select);
   - a section in the spec on adding a Face row (slot `Face`) to the double and cast
     bindings.
   - **Ranz Tagalog done (2026-12-01):** the user baked and converted the other 24 lines (LostSight,
     Reloading, Hurt, AllyDown, Grenade). All 36 checked headless (`check_face_clips_ue.py`, result
     beside it): lengths match the waves, 17 curves, no bone tracks, additive on `SK_Mannequin`,
     none near-silent. All 36 are in `Ranz_BarkSet_tl` (bridge, saved, read back).
     - **Bridge note:** `set_properties` on a map compares keys as
       `/Script/Engine.SoundWave'<path>'`. Plain object paths read as swapped keys and are refused
       ("changes are ambiguous"). Clearing the map through the bridge seemed to run the set's edit
       hook this time (it came back with 36 by name), unlike on 2026-11-30. Read back either way.
   - **Spec section written (2026-12-01):** `TechnicalDesignSpec.md`, *Cutscene utility* →
     *Authoring* → *Faces*. On the double (Force Custom Mode) the face clip goes on its own row,
     also in custom mode: the sequencer instance blends additive clips additively. On an enemy, it
     goes in with Slot Name `Face`. Not yet tried in a sequence. **Step 8 done.**
9. **Deck trace (fight done 2026-12-02):** busy fights 55 fps, world tick 12.2 ms (trace 26: 13-14); head AnimBP 0.17 ms
   a frame, head components 0.34 (spec, *Facial animation Deck trace*). Cutscene still to trace.
   Original: a fight, and a cutscene with two talking characters. Compare the head
   AnimBP and `UWorld_Tick` against trace 23.

### Editor-bridge calls that would help (none run; ask first)

- **Before step 2:** read the two pose-blend nodes' settings (blend option, LOD
  threshold), and confirm the pose asset holds `MouthClose`.
  - **Why:** the `.uasset` read leaves those two uncertain.
  - **Calls:** about 2–3 AnimBP / pose-asset reads.
- **Before step 4:** list `ABP_Player`'s slot nodes and where a curve-only blend would
  sit.
  - **Why:** to plan the Face slot without guessing the graph.
  - **Calls:** about 1–2 graph reads.

The user could check both in the editor instead.

---

## Side findings

- `CC_Character_Performance.md` finding 3 calls the head AnimBP's event graph "empty".
  It isn't: it drives the skin's expression wrinkle maps (section 1). Turning on
  multithreaded update was still safe, since the event graph runs on the game thread
  either way.
- A head attached to the body follows the body's LOD (`bSyncAttachParentLOD`), so heads
  are effectively 3-LOD now too. The head's LOD3/4, where the face bones are removed,
  aren't reached while attached.
