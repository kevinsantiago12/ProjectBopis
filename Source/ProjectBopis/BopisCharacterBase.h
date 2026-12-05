// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Weapons/WeaponBase.h"
#include "BopisCharacterBase.generated.h"

class UWeaponHolderComponent;
class UHealthComponent;
class UPhysicalAnimationComponent;
class UAnimMontage;
class UPhysicsAsset;
class UFootstepEffectsData;
class UAnimSequenceBase;
struct FDamageEvent;
struct FPhysicalAnimationData;

/** Animations picked by which side a hit came from. One is chosen at random per side. */
USTRUCT(BlueprintType)
struct FDirectionalAnimSet
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Animation")
	TArray<TObjectPtr<UAnimSequenceBase>> Front;

	UPROPERTY(EditAnywhere, Category = "Animation")
	TArray<TObjectPtr<UAnimSequenceBase>> Back;

	UPROPERTY(EditAnywhere, Category = "Animation")
	TArray<TObjectPtr<UAnimSequenceBase>> Left;

	UPROPERTY(EditAnywhere, Category = "Animation")
	TArray<TObjectPtr<UAnimSequenceBase>> Right;
};

/**
 *  What the player and enemies share: carrying a weapon, its raised/aim/reload state,
 *  and the montages that animate it. The AnimBP reads everything it needs from here,
 *  so one AnimBP drives every humanoid. Who's in control — input, or an AI — lives in
 *  the subclasses.
 */
UCLASS(abstract)
class PROJECTBOPIS_API ABopisCharacterBase : public ACharacter
{
	GENERATED_BODY()

	/** Handles carrying/switching weapons */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	UWeaponHolderComponent* WeaponHolder;

	/** Health — damage arrives through TakeDamage. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UHealthComponent> Health;

	/** Pulls simulated bones back toward the animated pose — the riddled hit-dance. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UPhysicalAnimationComponent> PhysicalAnimation;

	/** Fire montages played on the character mesh, keyed by the equipped weapon's anim type.
	    The character owns these rather than the weapon, since a montage is authored
	    against one specific skeleton — this character's. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> FireMontages;

	/** Fire montages for the off hand of a dual-wield weapon, keyed like FireMontages.
	    Falls back to FireMontages when a type has no entry here. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> OffhandFireMontages;

	/** Fire montages used instead while aiming (ADS), keyed like FireMontages. Types with no
	    entry use FireMontages. Duals use it to keep the original, narrower kick when aimed. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> AimFireMontages;

	/** Off-hand counterpart of AimFireMontages. Falls back to OffhandFireMontages. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> AimOffhandFireMontages;

	/** Reload montages for the off hand of a dual-wield weapon, played alongside the main
	    reload montage. Their slot must sit in a different slot group from the main one,
	    or starting one stops the other. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> OffhandReloadMontages;

	/** Equip montages, keyed by anim type like FireMontages. Played whenever the holder
	    equips a weapon (number keys, pickups). Firing waits until it ends. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> EquipMontages;

	/** Off-hand equip montages for dual weapons, played alongside in OffhandSlot. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> OffhandEquipMontages;

	/** Reload montages played on the character mesh, keyed by the equipped weapon's anim type. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EWeaponAnimType, TObjectPtr<UAnimMontage>> ReloadMontages;

	/** Reloads for guns charged differently from their anim type's (the M4's rear handle), keyed by
	    the weapon's charging style. Leave Standard out: a style with no entry uses ReloadMontages. */
	UPROPERTY(EditAnywhere, Category = "Animation")
	TMap<EChargingStyle, TObjectPtr<UAnimMontage>> ChargingReloadMontages;

	/** The resting face: a looping curve-only clip on the body's FaceBase slot (the expressions
	    in /Game/Characters/CC/Face/Expressions), under the lip sync. It starts once the body's
	    AnimBP is up, comes back after a bark's expression, and fades out at death. None: neutral. */
	UPROPERTY(EditAnywhere, Category = "Face")
	TObjectPtr<UAnimSequenceBase> DefaultExpression;

	/** Seconds an expression takes to come or go, eased at both ends. */
	UPROPERTY(EditAnywhere, Category = "Face", meta = (ClampMin = "0.0"))
	float ExpressionBlendTime = 0.4f;

public:

	ABopisCharacterBase();

	virtual void Tick(float DeltaSeconds) override;

	/**  Returns the weapon holder component **/
	UWeaponHolderComponent* GetWeaponHolder() const { return WeaponHolder; }

	UHealthComponent* GetHealthComponent() const { return Health; }

	/** Routes every hit: bone multiplier, health, and death on the killing blow. Hits on
	    a corpse just shove it. */
	virtual float TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent,
		AController* EventInstigator, AActor* DamageCauser) override;

	UFUNCTION(BlueprintPure, Category = "Health")
	bool IsDead() const { return bIsDead; }

	/** Shows Expression on the FaceBase slot for Seconds, then goes back to the resting face. Every
	    change is a crossfade, eased in and out. Works on the dead too (a death scream's pain), but
	    then fades to a slack face, not the resting one. */
	void PlayExpression(UAnimSequenceBase* Expression, float Seconds);

	/** Thrown by a blast: goes limp now (if not already) and the whole body gets this velocity
	    change (cm/s), on top of whatever the damage did. Dead bodies only. */
	void BlastLaunch(const FVector& Velocity);

	/** Staggered: upper body on physics and rooted to the spot, wide open to more fire. */
	UFUNCTION(BlueprintPure, Category = "Health|Hit Reactions")
	bool IsStaggered() const { return bIsStaggered; }

	/** Whether the aim stance is held. Drives the camera move and zoom. */
	UFUNCTION(BlueprintPure, Category = "Aim")
	bool IsAiming() const { return bIsAiming; }

	/** Holds the aim stance (weapon up) or releases it. The player drives this from input;
	    an AI calls it to raise its gun. */
	UFUNCTION(BlueprintCallable, Category = "Aim")
	void SetAiming(bool bNewAiming) { bIsAiming = bNewAiming; }

	/** Whether the weapon is up — aiming, or recently fired from the hip. The
	    AnimBP blends between lowered and raised poses on this. */
	UFUNCTION(BlueprintPure, Category = "Aim")
	bool IsWeaponRaised() const { return bIsAiming || TimeUntilWeaponLowered > 0.0f; }

	/** The raised gun would be in a wall: it's shown lowered, and it won't fire. */
	bool IsWeaponBlocked() const { return bWeaponBlocked; }

	/** A point the head should turn toward, if any (an enemy searching with its gun down). The
	    AnimBP turns the head within limits; false: it faces where the body does. */
	virtual bool GetHeadLookTarget(FVector& OutLocation) const { return false; }

	/** Whether the free left arm should be on physics right now: a one-handed pistol raised and
	    ready (not reloading or equipping). The player adds its own moves on top. */
	virtual bool WantsFreeArmPhysics() const;

	/** True while a reload montage plays — including its End section, after the weapon
	    has already finished loading. The AnimBP keeps the left-hand IK off for all of it. */
	UFUNCTION(BlueprintPure, Category = "Animation")
	bool IsReloadAnimating() const { return ActiveReloadMontage != nullptr; }

	/** Freezes a running reload where it is: the gun's timer and animation, and the body's
	    reload montage(s). For a move that takes the whole body for a moment (getting up). */
	void PauseReload();

	/** Carries a frozen reload on from exactly where it stopped. A montage stopped meanwhile
	    starts again from there, while the gun is still reloading. */
	void ResumeReload();

	/** Ends the body's reload montage(s) now, blending out over BlendOutTime. The gun's own reload
	    is the holder's (a holstered gun cancels it). */
	void StopReloadAnimation(float BlendOutTime = 0.2f);

	/** Plays the equip montage(s) for a weapon that was just equipped. Called by the holder. */
	void PlayEquipAnimation(const AWeaponBase* Weapon);

	/** True while a move owns the body and a weapon change shouldn't interrupt it (a roll):
	    the new gun goes straight into the hand, no equip montage. */
	virtual bool ShouldSkipEquipAnimation() const { return false; }

	/** Play rate for the equip montage(s) right now: faster mid-move (a dive's flight), so
	    the new gun is ready sooner. 1 = as authored. */
	virtual float GetEquipPlayRate() const { return 1.0f; }

	/** True when a weapon change should swap the gun without its equip montage, but take the
	    montage's time anyway (lying face-down, where the draw would go through the floor). */
	virtual bool ShouldSilentEquip() const { return false; }

	/** A silent swap is under way: the gun is in the hand but not ready yet. Firing waits for
	    it, and the pose eases over from the old gun's in the same time. */
	bool IsSilentEquipping() const { return SilentEquipTimeLeft > 0.0f; }

	/** How long the current (or last) silent swap takes: the equip montage's length. */
	float GetSilentEquipDuration() const { return SilentEquipDuration; }

	/** An equip montage is playing. Firing waits for it. */
	UFUNCTION(BlueprintPure, Category = "Weapon")
	bool IsEquipAnimating() const;

	/** Plays the body's fire montage for a shot the weapon just fired, plus the procedural kick. */
	void PlayFireAnimation(const AWeaponBase* Weapon);

	/** Plays the reload montage(s) for a reload the weapon just started. */
	void PlayReloadAnimation(const AWeaponBase* Weapon, float PlayRate = 1.0f);

	/** Changes the playing reload's speed from this frame on (the off hand's too, for duals). */
	void SetReloadPlayRate(const AWeaponBase* Weapon, float PlayRate);

	/** A foot has just planted (the AnimBP reads plants off the pose): a step on whatever is
	    under that foot. */
	void PlayFootstep(bool bLeft);

	FName GetLeftFootBone() const { return LeftFootBone; }
	FName GetRightFootBone() const { return RightFootBone; }

	/** Heavier ground contacts: the dive's landing and the roll's tumble (the body, with a thud
	    under the surface's step) and a fall onto the feet (by how hard). */
	void PlayDiveLandingThud();
	void PlayRollThud();
	void PlayFallThud(float FallSpeed);

	virtual void Landed(const FHitResult& Hit) override;

	/** Puts the legs (each thigh and below) on physics, motors holding them to the animation
	    in world space — the floor then pushes back on any part of a leg the pose sinks into
	    it. bWithLeftArm adds the left arm (upperarm_l and below) at its own ArmHoldStrength:
	    a free hand (one-handed pistol) in a dive. Used for the shootdodge. */
	void SimulateLegs(float HoldStrength, bool bWithLeftArm = false, float ArmHoldStrength = 0.0f);

	/** Changes how hard the simulating legs (and the left arm, if it's in) are held to the
	    animation without restarting them (a dive easing them loose). Does nothing unless
	    they're simulating and not fading out. */
	void SetLegHoldStrength(float HoldStrength, float ArmHoldStrength);

	/** While the legs simulate, adds the left arm (at ArmHoldStrength) or takes it back to the
	    animation — the gun changed mid-dive (one-handed <-> two-handed). */
	void SetLeftArmSimulating(bool bSimulate, float ArmHoldStrength);

	/** Fades the legs back to the animation over BlendOutTime, then stops simulating them.
	    Does nothing if they aren't simulating or are already fading. */
	void EndSimulatedLegs(float BlendOutTime);
protected:

	/** Drives a looping (per-round) reload montage: crossfades each Loop restart, and
	    sends it to End once the weapon stops loading. */
	void UpdateReloadMontage();

	/** Health has run out: the AI stops, the capsule drops out, and a death animation plays.
	    Subclasses add what dying means for them. */
	virtual void Die(AController* Killer, const FVector& ShotDirection);

	/** Goes limp: physics takes over from the animation, launched by the bullet that did it
	    (none when the death animation simply ran out). */
	void StartRagdoll(const FHitResult& Hit, const FVector& ShotDirection, float BulletDamage);

	/** Throws the ragdoll along a bullet's path, harder for harder-hitting rounds. */
	void LaunchBody(const FHitResult& Hit, const FVector& ShotDirection, float BulletDamage);

	/** Starts a death animation for a hit from this direction. False if none is set. */
	virtual bool PlayDeathAnimation(const FVector& ShotDirection);

	/** Plays one of a set's animations, picked by the side a shot came from, in the full-body
	    DeathSlotName. Null if the set has nothing to play. */
	UAnimMontage* PlayDirectionalAnimation(const FDirectionalAnimSet& Set, const FVector& ShotDirection);

	/** Upper body (RiddledRootBone and below) onto physics, motors holding it to the animation.
	    Shared by hit reactions, stagger and riddled. */
	void SimulateUpperBody(float HoldStrength);

	/** Light hit reaction: the upper body jerks on physics, then settles back over
	    HitReactDuration. Feedback only — movement, aim and fire carry on underneath. */
	void StartHitReaction(const FHitResult& Hit, const FVector& ShotDirection, float BulletDamage);

	/** Heavy hit reaction from StaggerDamage within StaggerWindow: the upper body loosens on
	    motors, a stagger animation plays, and the body can't move for StaggerDuration.
	    Triggering it again restarts it — enemies can be stun-locked. */
	void StartStagger(const FHitResult& Hit, const FVector& ShotDirection, float BulletDamage);

	/** Ends a hit reaction or stagger: bones back to the animation, movement back on unless dead. */
	void EndHitReactions();

	/** One-handed pistol raised: the free left arm on physics, held toward its at-side pose and
	    swing, so it lags, sways and settles with the body. */
	UPROPERTY(EditAnywhere, Category = "Animation|Free Arm")
	bool bFreeArmPhysics = true;

	/** Free arm motor strength. Lower: looser, more lag and sway; higher: closer to the pose. */
	UPROPERTY(EditAnywhere, Category = "Animation|Free Arm", meta = (ClampMin = "0.0", EditCondition = "bFreeArmPhysics"))
	float FreeArmHoldStrength = 600.0f;

	/** Seconds the free arm takes to blend onto physics and off again. */
	UPROPERTY(EditAnywhere, Category = "Animation|Free Arm", meta = (ClampMin = "0.0", EditCondition = "bFreeArmPhysics"))
	float FreeArmBlendTime = 0.2f;

	/** Hit reaction: seconds the upper body stays on physics after a hit, fading back to the
	    animation. 0 turns light hit reactions off. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions", meta = (ClampMin = "0.0"))
	float HitReactDuration = 0.3f;

	/** Hit reaction motor strength. High, so the body snaps back and keeps doing its job. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions", meta = (ClampMin = "0.0"))
	float HitReactHoldStrength = 2000.0f;

	/** Hit reaction kick on the struck bone, as a multiple of the normal launch speed. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions", meta = (ClampMin = "0.0"))
	float HitReactKickScale = 0.6f;

	/** Damage within StaggerWindow that staggers. Each stagger needs a fresh amount. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions|Stagger", meta = (ClampMin = "0.0"))
	float StaggerDamage = 60.0f;

	/** World-time seconds over which hits add up toward StaggerDamage. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions|Stagger", meta = (ClampMin = "0.0"))
	float StaggerWindow = 0.5f;

	/** Seconds a stagger roots the body. 0 turns staggers off (hits stay light reactions). */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions|Stagger", meta = (ClampMin = "0.0"))
	float StaggerDuration = 0.8f;

	/** Stagger motor strength. Lower than a hit reaction's, so the body reels. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions|Stagger", meta = (ClampMin = "0.0"))
	float StaggerHoldStrength = 600.0f;

	/** Kick on the struck bone while staggered, as a multiple of the normal launch speed. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions|Stagger", meta = (ClampMin = "0.0"))
	float StaggerKickScale = 1.2f;

	/** Stagger animations by the side the staggering shot came from. Optional: without them
	    the stagger is physics only. */
	UPROPERTY(EditAnywhere, Category = "Health|Hit Reactions|Stagger")
	FDirectionalAnimSet StaggerAnimations;

	virtual void BeginPlay() override;

	/** CC makes a skeletal mesh component per apparel/hair slot, and each one ticks. Stops the
	    empty ones, once the character is dressed. Parts with a mesh keep ticking: a follower
	    only takes the body's pose on screen through its own tick. */
	void StopIdlePartTicks();

	/** Switches the body to the Ragdoll collision profile, keeping it solid to bullets
	    (the profile as shipped ignores Visibility, so traces would pass straight through). */
	void UseRagdollCollision();

	/** Kicks the hit bone if it's simulating; otherwise (an animated leg while riddled) the
	    riddled root, so every hit still moves the body. */
	void KickBone(FName BoneName, const FVector& ShotDirection, float BulletDamage, float Scale);

	/** Damage beyond lethal, landing within OverkillWindow of the kill, that skips the death
	    animation and riddled phase and goes straight to ragdoll — a full close shotgun blast. */
	UPROPERTY(EditAnywhere, Category = "Health|Death", meta = (ClampMin = "0.0"))
	float InstantRagdollOverkill = 50.0f;

	/** Dying (the death animation, or riddled), the animation knows no walls, slopes or ledges.
	    When none of the hips and feet has ground within this (cm) below it, the body's off a
	    ledge or down a slope, and drops into a ragdoll; going into a wall does the same. */
	UPROPERTY(EditAnywhere, Category = "Health|Death", meta = (ClampMin = "0.0"))
	float DyingGroundReach = 35.0f;

	/** Dying, a limb counts as going into a wall once a wall is this close (cm) to its line, so
	    physics takes the body while it's still this side of it (a thin post included). */
	UPROPERTY(EditAnywhere, Category = "Health|Death", meta = (ClampMin = "0.0"))
	float DyingWallMargin = 12.0f;

	/** World-time seconds after the kill during which hits still count as the killing burst
	    (pellets of one blast). */
	UPROPERTY(EditAnywhere, Category = "Health|Death", meta = (ClampMin = "0.0"))
	float OverkillWindow = 0.1f;

	/** Upper body to physics on motors, legs still animated: the body keeps its feet and
	    jerks with every hit for RiddledDuration, then drops into a full ragdoll. */
	void StartRiddled(const FHitResult& Hit, const FVector& ShotDirection, float BulletDamage);

	/** Riddled: seconds the body stays up before collapsing. 0 skips straight to ragdoll. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled", meta = (ClampMin = "0.0"))
	float RiddledDuration = 1.0f;

	/** Bone from which the upper body simulates — riddled, staggered or reacting to a hit.
	    Everything below stays animated, so the body keeps its feet. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled")
	FName RiddledRootBone = TEXT("spine_01");

	/** Physics asset the corpse ragdolls on, if different from the mesh's own (which keeps
	    serving hits, staggers, the riddled upper body and the dive's limbs). Swapped in as the
	    ragdoll starts. Empty: the mesh keeps its asset. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled")
	TObjectPtr<UPhysicsAsset> RagdollPhysicsAsset;

	/** Footstep sounds by surface. Empty: silent feet. */
	UPROPERTY(EditDefaultsOnly, Category = "Footsteps")
	TObjectPtr<UFootstepEffectsData> FootstepEffects;

	UPROPERTY(EditDefaultsOnly, Category = "Footsteps")
	FName LeftFootBone = TEXT("foot_l");

	UPROPERTY(EditDefaultsOnly, Category = "Footsteps")
	FName RightFootBone = TEXT("foot_r");

	/** How far below the foot bone the ground may be (cm) for a step to count. */
	UPROPERTY(EditDefaultsOnly, Category = "Footsteps", meta = (ClampMin = "1.0"))
	float FootstepTraceDistance = 40.0f;

	/** The previous step's sound, so the next differs. */
	UPROPERTY(Transient)
	TObjectPtr<USoundBase> LastFootstepSound;

	/** Bone the body-thud trace drops from (dive landing, roll). */
	UPROPERTY(EditDefaultsOnly, Category = "Footsteps")
	FName ThudBone = TEXT("pelvis");

	/** A voice on the dive's landing: the impact sells it with the thud. Empty: none. */
	UPROPERTY(EditDefaultsOnly, Category = "Footsteps")
	TObjectPtr<USoundBase> DiveLandingGrunt;

	UPROPERTY(EditDefaultsOnly, Category = "Footsteps", meta = (ClampMin = "0.0"))
	float DiveLandingGruntVolume = 1.0f;

	/** This landing is on the body (the dive), not the feet: Landed leaves the thud to it. */
	virtual bool LandsOnTheBody() const { return false; }

	/** The thud for the ground within TraceDistance below Bone. */
	void PlayGroundThud(FName Bone, float TraceDistance, float Volume, bool bBody);

	/** How hard the motors pull the simulated bones back to the animated pose. Lower is floppier. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled", meta = (ClampMin = "0.0"))
	float RiddledHoldStrength = 800.0f;

	/** Kick on the hit bone while riddled, as a multiple of the normal launch speed. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled", meta = (ClampMin = "0.0"))
	float RiddledKickScale = 1.5f;

	/** Damage landing within OverkillWindow while riddled that cuts the dance short
	    and drops straight into ragdoll — a heavy hit or a burst. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled", meta = (ClampMin = "0.0"))
	float RiddledBreakDamage = 30.0f;

	/** Death animation play rate while riddled: a slow stagger instead of a fall. */
	UPROPERTY(EditAnywhere, Category = "Health|Riddled", meta = (ClampMin = "0.0"))
	float RiddledAnimRate = 0.2f;

	/** Damage multiplier by the bone hit (the physics-asset body's bone). Bones not
	    listed take normal damage. */
	UPROPERTY(EditAnywhere, Category = "Health")
	TMap<FName, float> BoneDamageMultipliers;

	/** Death animations by the side the killing shot came from. */
	UPROPERTY(EditAnywhere, Category = "Health|Death")
	FDirectionalAnimSet DeathAnimations;

	/** Full-body slot, last in the AnimGraph, for death and stagger animations. */
	UPROPERTY(EditAnywhere, Category = "Health|Death")
	FName DeathSlotName = TEXT("DeathSlot");

	/** Damage a dying body takes after the killing blow before it goes ragdoll
	    mid-animation. */
	UPROPERTY(EditAnywhere, Category = "Health|Death", meta = (ClampMin = "0.0"))
	float RagdollDamageThreshold = 30.0f;

	/** Damage a dead body takes after the killing blow, as a share of max health, that drops it
	    into ragdoll from the death animation or riddled alike. */
	UPROPERTY(EditAnywhere, Category = "Health|Death", meta = (ClampMin = "0.0"))
	float PostDeathRagdollFraction = 1.0f;

	/** Launch speed, in cm/s, per point of bullet damage, for every hit on a ragdoll. */
	UPROPERTY(EditAnywhere, Category = "Health|Ragdoll", meta = (ClampMin = "0.0"))
	float LaunchSpeedPerDamage = 24.0f;

	/** Cap on one bullet's launch speed. Pellets each obey it, so a shotgun still adds up. */
	UPROPERTY(EditAnywhere, Category = "Health|Ragdoll", meta = (ClampMin = "0.0"))
	float MaxLaunchSpeedPerHit = 900.0f;

	/** Upward share of the launch, so bodies leave the ground instead of sliding. */
	UPROPERTY(EditAnywhere, Category = "Health|Ragdoll", meta = (ClampMin = "0.0"))
	float LaunchLift = 0.25f;

	/** Extra kick on the bone that was hit, as a multiple of the launch, so the body twists. */
	UPROPERTY(EditAnywhere, Category = "Health|Ragdoll", meta = (ClampMin = "0.0"))
	float BoneKickScale = 1.0f;

	/** Seconds after the last trigger pull before the weapon lowers and the
	    character returns to free-run. Firing from the hip raises the weapon and
	    switches to the strafe stance for this long. */
	UPROPERTY(EditAnywhere, Category = "Combat", meta = (ClampMin = "0.0"))
	float LowerWeaponDelay = 1.5f;

	/** How far ahead of the chest, along the aim, a raised long gun needs clear (cm). */
	UPROPERTY(EditAnywhere, Category = "Combat|Wall", meta = (ClampMin = "0.0"))
	float LongGunWallDistance = 90.0f;

	/** The same for pistols (single, one-handed, duals). */
	UPROPERTY(EditAnywhere, Category = "Combat|Wall", meta = (ClampMin = "0.0"))
	float PistolWallDistance = 55.0f;

	/** Extra room needed before a blocked gun comes back up, so it doesn't flicker at the edge. */
	UPROPERTY(EditAnywhere, Category = "Combat|Wall", meta = (ClampMin = "0.0"))
	float WallClearMargin = 15.0f;

	/** Crossfade time when a reload Loop section restarts (its first and last poses don't match). */
	UPROPERTY(EditAnywhere, Category = "Animation", meta = (ClampMin = "0.0"))
	float ReloadLoopBlendTime = 0.15f;

	/** Fast guns play the fire montage faster, so its kick and return fit between shots
	    (clip length ÷ the weapon's TimeBetweenShots), at most this many times as fast. */
	UPROPERTY(EditAnywhere, Category = "Animation", meta = (ClampMin = "1.0"))
	float MaxFireMontageRate = 4.0f;

	/** The procedural kick is full for guns at least this slow (seconds between shots);
	    faster guns kick in proportion, so a burst doesn't hold the body tilted up. */
	UPROPERTY(EditAnywhere, Category = "Animation", meta = (ClampMin = "0.01"))
	float FullKickInterval = 0.25f;

	bool bIsAiming = false;

	/** Counts down from LowerWeaponDelay after each trigger pull. Above zero, the
	    weapon stays raised even when not aiming. */
	float TimeUntilWeaponLowered = 0.0f;

	/** The reload montage PlayReloadAnimation started, tracked until it finishes or is cut off. */
	UPROPERTY(Transient)
	TObjectPtr<UAnimMontage> ActiveReloadMontage;

	/** The running reload montage's play rate, kept for its Loop restarts. */
	float ActiveReloadPlayRate = 1.0f;

	/** PauseReload is holding the reload, and where its montages stood. */
	bool bReloadPaused = false;
	float PausedReloadPosition = 0.0f;
	float PausedOffhandReloadPosition = 0.0f;

	/** The dual-wield off-hand reload montage PauseReload froze, if any. */
	UPROPERTY(Transient)
	TObjectPtr<UAnimMontage> PausedOffhandReloadMontage;

	/** The equip montage started by the last weapon change, while it plays. */
	UPROPERTY(Transient)
	TObjectPtr<UAnimMontage> ActiveEquipMontage;

	float SilentEquipTimeLeft = 0.0f;
	float SilentEquipDuration = 0.0f;

private:

	/** Starts DefaultExpression if the slot is empty (on ExpressionTimer: the AnimBP may not be up at BeginPlay). */
	void KeepExpression();

	/** Back to DefaultExpression, eased; or, dead or without one, eased out to a neutral face. */
	void RestoreExpression();

	/** Plays Expression looping on FaceBase, crossfading (eased) from whatever was there. */
	void StartExpression(UAnimSequenceBase* Expression);

	FTimerHandle ExpressionTimer;
	FTimerHandle ExpressionHoldTimer;

	/** The expression playing now, to fade it out. */
	TWeakObjectPtr<UAnimMontage> ExpressionMontage;

	/** Legs straight back to the animation: blend 0, physics and motors off. */
	void StopSimulatingLegs();

	/** One limb (Root and below) onto physics at Hold, fully blended in. */
	void StartLimb(FName Root, const FPhysicalAnimationData& Hold);

	/** One limb straight back to the animation: blend 0, physics and motors off. */
	void StopLimb(FName Root);

	/** Waits for this frame's worker-thread animation evaluation of the mesh (if any) to finish
	    before its physics bodies are changed — changing them mid-evaluation crashes the engine
	    (an empty body array read by the worker; see the spec's gotchas). */
	void WaitForAnimEvaluation();

	/** The roots of the limbs SimulateLegs has on physics: both thighs, and upperarm_l when
	    the left arm is in. */
	TArray<FName> SimulatedLimbs;

	/** The left arm's current motor strength, to put it back after a hit reaction. */
	float LeftArmHoldStrength = 0.0f;

	/** Puts the free arm on physics and takes it off, blended. */
	void UpdateFreeArmPhysics(float DeltaSeconds);

	/** The free arm is on physics (UpdateFreeArmPhysics), at this blend weight. */
	bool bFreeArmSimulating = false;

	void UpdateWeaponBlocked();

	/** The dying body has left the world it's animated in: it's going into a wall, or it's off
	    the ground. Physics should have it. */
	bool IsDyingBodyAdrift();

	/** Something solid (walls, floors, props: not people, not trigger boxes) lies between From
	    and To. */
	bool IsWorldBetween(const FVector& From, const FVector& To) const;

	/** A wall (solid, and not facing up as a floor does) within DyingWallMargin of the line
	    From-To, or one the line is already inside. */
	bool IsWallNear(const FVector& From, const FVector& To) const;

	bool bWeaponBlocked = false;
	float FreeArmWeight = 0.0f;

	/** Set once StopIdlePartTicks has run on the dressed character. */
	bool bIdlePartTicksStopped = false;

	/** The legs are on physics (SimulateLegs), and the fade back out once it's begun. */
	bool bLegsSimulating = false;
	float LegsFadeTime = 0.0f;
	float LegsFadeLeft = 0.0f;

	/** The legs' physics blend weight when the fade began (or now, if not fading). */
	float LegsWeight = 0.0f;

	bool bIsDead = false;
	bool bIsRagdoll = false;
	bool bIsRiddled = false;
	float RiddledTimeLeft = 0.0f;

	bool bIsHitReacting = false;
	float HitReactTimeLeft = 0.0f;

	bool bIsStaggered = false;
	float StaggerTimeLeft = 0.0f;

	/** Damage in the current stagger window, and when that window opened. */
	float StaggerWindowDamage = 0.0f;
	float StaggerWindowStart = 0.0f;

	/** Damage in the current riddled burst window, and when that window opened. */
	float RiddledBurstDamage = 0.0f;
	float RiddledBurstStart = 0.0f;

	/** Overkill of the killing burst so far, and when the kill landed. */
	float BurstOverkill = 0.0f;
	float DeathTime = 0.0f;

	/** Bullet damage soaked while riddled, and the last hit — the collapse launches on them. */
	float RiddledDamage = 0.0f;
	FHitResult RiddledLastHit;
	FVector RiddledLastDirection = FVector::ZeroVector;

	/** Damage taken since health ran out (not the killing bullet), toward RagdollDamageThreshold
	    and PostDeathRagdollFraction. */
	float PostDeathDamage = 0.0f;

	/** The death animation playing, while dying and still animated. */
	UPROPERTY(Transient)
	TObjectPtr<UAnimMontage> DeathMontage;
};
