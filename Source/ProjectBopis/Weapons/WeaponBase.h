// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Weapons/MuzzleFlashComponent.h"
#include "WeaponBase.generated.h"

class USoundBase;
class UParticleSystem;
class UPointLightComponent;
class UMaterialInterface;
class UAnimSequence;
class AProjectileBase;
class UWeaponHolderComponent;
class UImpactEffectsData;
class UStaticMesh;
class UStaticMeshComponent;
class UTexture2D;

/** How enemies fire a weapon: a burst of shots at a set spacing, then a pause. */
USTRUCT(BlueprintType)
struct FAIFiringPattern
{
	GENERATED_BODY()

	/** Shots per burst (random in range). 1–1: single shots. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "AI Firing", meta = (ClampMin = "1"))
	int32 BurstShotsMin = 3;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "AI Firing", meta = (ClampMin = "1"))
	int32 BurstShotsMax = 5;

	/** Seconds between shots within a burst. 0: as fast as the weapon fires (TimeBetweenShots). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "AI Firing", meta = (ClampMin = "0.0"))
	float ShotInterval = 0.0f;

	/** Pause after each burst (after each shot, for single shots), in seconds (random in range). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "AI Firing", meta = (ClampMin = "0.0"))
	float BurstPauseMin = 0.5f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "AI Firing", meta = (ClampMin = "0.0"))
	float BurstPauseMax = 1.5f;
};

/** How a weapon refills. */
UENUM(BlueprintType)
enum class EReloadStyle : uint8
{
	/** Whole magazine at once, after ReloadDuration. */
	Magazine,
	/** One round at a time — tube-fed shotguns. Each round is committed as it goes
	    in, and firing with anything loaded interrupts the reload. */
	PerRound
};

/** How a weapon is held/animated. The weapon states only which it is — each animator
    (player, and later each enemy archetype) owns its own clips for that type. */
UENUM(BlueprintType)
enum class EWeaponAnimType : uint8
{
	Pistol,
	Rifle,
	/** Two-handed long gun. Poses come from Lyra (the Shotgun Locomotion Pack was
	    rejected 2026-10-04); the montages are Lyra's shotgun clips. */
	Shotgun,
	/** Pump-action shotgun (added 2026-10-06). Same poses and reload as Shotgun, but
	    its own fire montage with a pump at the end. Map the same reload montage for both. */
	PumpShotgun,
	/** Single pistol held one-handed — free left hand at the side (2026-10-07). Pistol is
	    the two-handed hold, used by the hi-power pistol. */
	PistolOneHanded,
	/** Dual wield, one gun in each hand: dual pistols and dual SMGs (2026-10-07).
	    Pistol-style poses with the arms spread apart, so the mirrored left gun clears
	    the head from the right-shoulder camera. Its own raised idle and fire montages. */
	Dual
};

/** How a gun is charged or loaded, where that differs from its anim type's reload (the rifle
    reload works an AK's side handle, the pistol reload swaps a magazine). The weapon states only
    which; each animator owns the clips. */
UENUM(BlueprintType)
enum class EChargingStyle : uint8
{
	/** Whatever the anim type's reload does. */
	Standard,
	/** A T-handle at the back of the receiver, pulled straight back (M4). */
	RearHandle,
	/** A cocking lever up front, locked back and slapped down (MP5). */
	HKSlap,
	/** A swing-out cylinder, flicked open, emptied and refilled from a speedloader (.357). */
	SwingOutCylinder
};

/** Pistol-style hold (one-handed, two-handed or dual, including dual SMGs), for code that
    means "pistol poses vs long-gun poses". */
inline bool IsPistolAnimType(EWeaponAnimType Type)
{
	return Type == EWeaponAnimType::Pistol
		|| Type == EWeaponAnimType::PistolOneHanded
		|| Type == EWeaponAnimType::Dual;
}

/** Which ammo a weapon takes. The holder keeps one shared reserve per type: every carried gun
    of a type draws on it, and a pickup of that type tops it up. */
UENUM(BlueprintType)
enum class EAmmoType : uint8
{
	/** .45: the 1911s. */
	Pistol45,
	/** 9mm: the Berettas. */
	Pistol9mm,
	/** .357: the revolver. */
	HighPowerPistol,
	/** The Uzis. */
	MachinePistol,
	/** The MP5 (to come). */
	SubmachineGun,
	/** 5.56: the M4. */
	Rifle,
	/** 5.45: the AK-74u. */
	Carbine,
	/** The SVD (BP_SniperRifle). */
	Sniper,
	AutoShotgun,
	PumpShotgun,
	Grenade,
	LauncherGrenade,
	/** First-aid kits: not ammo, but carried, capped and picked up the same way (as grenades). */
	FirstAid
};

/** How the gun's stock meets the shooting hand: a pistol grip, or a straight stock whose wrist
    the hand wraps around (the Mossberg). The holder's AnimBP picks the finger pose for it. */
UENUM(BlueprintType)
enum class EWeaponGripStyle : uint8
{
	PistolGrip,
	StraightStock
};

/** Outcome of a fire attempt. Callers branch on this for feedback — a rate-limited
    click must be silent, an empty one must not be. */
UENUM(BlueprintType)
enum class EFireResult : uint8
{
	Fired,
	RateLimited,
	Empty,
	Reloading,
	NoWeapon,
	/** The muzzle is inside or behind geometry — the shot would originate on the
	    far side of whatever the character is pressed against. */
	Blocked
};

/** Moments in a weapon's handling that make a sound. Animations mark when (the
    AN_WeaponSound notify), each weapon says which sound, and the weapon plays it. */
UENUM(BlueprintType)
enum class EWeaponSound : uint8
{
	Fire,
	DryFire,
	MagOut,
	MagIn,
	/** Slide release or bolt. */
	Chamber,
	/** One shell, round or speedloader going in. */
	RoundIn,
	Pump,
	Equip,
	/** No sound: throws the spent casing. On a gun's fire animation it times the casing to
	    the action (and replaces the ejection from code — see bFireAnimationEjects). */
	Eject,
	/** No sound of its own: the gun plays RackAnimation, its pump worked by hand after a reload
	    from empty (the clip carries its own Pump sound). */
	Rack
};

UCLASS()
class PROJECTBOPIS_API AWeaponBase : public AActor
{
	GENERATED_BODY()
	
public:	
	// Sets default values for this actor's properties
	AWeaponBase();

	/** Returns the weapon's mesh component **/
	USkeletalMeshComponent* GetWeaponMesh() const { return WeaponMesh; };

	/** World location of the muzzle socket — where shots actually leave from. */
	FVector GetMuzzleLocation() const;

	/** World transform of a muzzle socket — its X axis runs down the barrel. The main-hand
	    mesh's, or the off-hand's for duals. (Not "the firing mesh": aim correction wants a
	    steady gun, not the alternating one.) */
	FTransform GetMuzzleTransform(bool bOffhand = false) const;

	/** Dual-wield weapons carry a second mesh in the other hand and alternate shots between them. */
	bool IsDualWield() const { return bDualWield; }

	/** Whether the next shot leaves from the off-hand weapon. GetMuzzleLocation follows this. */
	bool IsOffhandNext() const { return bDualWield && bOffhandFiresNext; }

	/** Which hand fired the most recent shot — the holder picks the matching arm animation. */
	bool WasLastShotOffhand() const { return bLastShotWasOffhand; }

	USkeletalMeshComponent* GetOffhandMesh() const { return OffhandMesh; }
	FVector GetOffhandGripLocationOffset() const { return OffhandGripLocationOffset; }
	FRotator GetOffhandGripRotationOffset() const { return OffhandGripRotationOffset; }

	float GetMaxRange() const { return MaxRange; }

	/** How fast this weapon's rounds travel (cm/s); 0 for hitscan, which arrives instantly. */
	float GetProjectileSpeed() const;

	const FAIFiringPattern& GetAIFiring() const { return AIFiring; }

	float GetDamageAtDistance(float Distance) const;

	float GetTimeBetweenShots() const { return TimeBetweenShots; }

	/** Which animation set the holder should use for this weapon. */
	UFUNCTION(BlueprintPure, Category = "Weapon")
	EWeaponAnimType GetAnimType() const { return AnimType; }

	EChargingStyle GetChargingStyle() const { return ChargingStyle; }

	UFUNCTION(BlueprintPure, Category = "Weapon")
	int32 GetWeaponSlot() const { return WeaponSlot; }

	int32 GetSlotOrder() const { return SlotOrder; }

	/** Further along the weapon selection than Other: a higher slot, or later in the same one. */
	bool RanksAbove(const AWeaponBase& Other) const
	{
		return WeaponSlot != Other.WeaponSlot ? WeaponSlot > Other.WeaponSlot : SlotOrder > Other.SlotOrder;
	}

	/** For the HUD and the weapon wheel. */
	UFUNCTION(BlueprintPure, Category = "Weapon|UI")
	const FText& GetDisplayName() const { return DisplayName; }

	UFUNCTION(BlueprintPure, Category = "Weapon|UI")
	UTexture2D* GetIcon() const { return Icon; }

	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	EAmmoType GetAmmoType() const { return AmmoType; }

	bool HasZoom() const { return bHasZoom; }
	float GetZoomedFOV() const { return ZoomedFOV; }

	/** Plays one of this weapon's sounds on the gun: the main-hand mesh, or the off-hand
	    one for duals. Owned by the weapon, so a cue's per-shooter voice limit counts per gun.
	    Silent if the weapon has no sound for it. */
	UFUNCTION(BlueprintCallable, Category = "Weapon|Sounds")
	void PlayWeaponSound(EWeaponSound Sound, bool bOffhand = false);

	/** A notify's moment in the weapon's handling (the Weapon Sound notify): plays its sound;
	    Mag Out also drops the magazine, Mag In puts the gun's own back. */
	void PlayWeaponEvent(EWeaponSound Event, bool bOffhand = false);
	FVector GetGripLocationOffset() const { return GripLocationOffset; }
	FRotator GetGripRotationOffset() const { return GripRotationOffset; }
	bool LocksLeftHandRotation() const { return bLockLeftHandRotation; }
	EWeaponGripStyle GetGripStyle() const { return GripStyle; }

	/** World location of the trigger finger's spot on this gun (TriggerFingerSocketName), on the
	    main-hand mesh or the off-hand's. False if the mesh has no such socket. */
	bool GetTriggerFingerLocation(bool bOffhand, FVector& OutLocation) const;

	/** Seconds since this gun last fired (counts up every tick). */
	float GetTimeSinceLastShot() const { return TimeSinceLastShot; }

	/** Pump guns: where the slide is now, in its parent bone's space — back along -X by
	    PumpTravel × the pump amount. Zero for guns without a pump. */
	FVector GetPumpOffset() const
	{
		return PumpBoneName.IsNone() ? FVector::ZeroVector : FVector(-PumpTravel * PumpAmount, 0.0, 0.0);
	}

	/** The slide's bone; GetPumpOffset is in its parent's space. */
	FName GetPumpBoneName() const { return PumpBoneName; }

	/** How far through a pump the slide is, 0 (forward) to 1 (fully back). Set each frame by the
	    holder's AnimInstance from the Pump curve on its animations. */
	void SetPumpAmount(float Amount) { PumpAmount = Amount; }

	/** Whether enough time has passed since the last shot for this weapon to fire again.
	    bFreshPull: this shot is a new trigger pull, so TapTimeBetweenShots applies. */
	UFUNCTION(BlueprintCallable, Category = "Weapon")
	bool CanFire(bool bFreshPull = false) const;

	/** Fires the weapon. See EFireResult for why a shot may not have happened.
	    bExact: the round flies exactly down TraceDirection — no bloom scatter. For shooters
	    that place their own shots (enemies); pellets still fan out.
	    bFreshPull: a new trigger pull (see CanFire). */
	UFUNCTION(BlueprintCallable, Category = "Weapon")
	EFireResult Fire(const FVector& TraceStart, const FVector& TraceDirection, bool bExact = false, bool bFreshPull = false);

	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	int32 GetAmmoInMagazine() const { return CurrentAmmoInMagazine; }

	/** Rounds left in the holder's shared pool for this weapon's ammo type. 0 when not
	    carried (no pool to draw from). */
	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	int32 GetReserveAmmo() const;

	/** Rounds this weapon brings into the pool when it's picked up. */
	int32 GetStartingReserveAmmo() const { return StartingReserveAmmo; }

	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	int32 GetMagazineSize() const { return MagazineSize; }

	/** Loads the magazine directly (clamped to its size) — for a weapon picked up with a
	    given number of rounds rather than a full magazine. Sets the guns' resting poses to match. */
	void SetAmmoInMagazine(int32 Rounds);

	/** The dual-wield version of this weapon, if it has one. */
	TSubclassOf<AWeaponBase> GetDualWieldClass() const { return DualWieldClass; }

	/** The class a dropped copy of this weapon should be: DropAsClass, or its own. */
	TSubclassOf<AWeaponBase> GetDropClass() const { return DropAsClass ? DropAsClass : TSubclassOf<AWeaponBase>(GetClass()); }

	const UImpactEffectsData* GetImpactEffects() const { return ImpactEffects; }

	/** For a dual-wield weapon, its single version, if it has one. */
	TSubclassOf<AWeaponBase> GetSingleWieldClass() const { return SingleWieldClass; }

	/** The pool this weapon reloads from. Set by the holder when the weapon is added. */
	void SetReserveSource(UWeaponHolderComponent* Source) { ReserveSource = Source; }

	/** Starts a reload, Speed times as fast (timers divided by it; 1 = as tuned). Returns
	    false if one is already running, the magazine is full, or there's nothing in reserve. */
	UFUNCTION(BlueprintCallable, Category = "Weapon|Ammo")
	bool Reload(float Speed = 1.0f);

	/** Aborts an in-progress reload without transferring ammo. */
	UFUNCTION(BlueprintCallable, Category = "Weapon|Ammo")
	void CancelReload();

	/** How far through the current reload, 0..1 (0 if none). Per-round reloads count the
	    wind-up and each round as they come; it's only used for magazine reloads. */
	float GetReloadProgress() const;

	/** Changes a running reload's speed from here on: the rest of it, from where it is, runs
	    Speed times as fast (as Reload). Nothing if no reload is running. */
	void SetReloadSpeed(float Speed);

	/** Freezes a running reload where it is: its timer and the gun's own animation. A speed
	    change while frozen still applies, from the resume on. */
	void PauseReload();

	/** Carries a frozen reload on from where it stopped. */
	void ResumeReload();

	float GetReloadSpeed() const { return ReloadSpeed; }

	/** Finishes a reload on the spot: a magazine fills now; a per-round weapon gets the cycle
	    that was under way. (A roll that carried the reload through.) */
	void CompleteReloadNow();

	bool IsMagazineReload() const { return ReloadStyle == EReloadStyle::Magazine; }

	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	bool CanReload() const;

	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	bool IsReloading() const { return bIsReloading; }

	/** Whether the reload just done needs the pump racked to chamber a shell (it began empty). */
	bool NeedsRackAfterReload() const { return bRackAfterEmptyReload && bReloadStartedEmpty; }

	UFUNCTION(BlueprintPure, Category = "Weapon|Ammo")
	bool ShouldAutoReloadWhenEmpty() const { return bAutoReloadWhenEmpty; }

	void FireHitscan(const FVector& TraceStart, const FVector& SpreadDirection);
	void FireProjectile(const FVector& TraceStart, const FVector& SpreadDirection);

	/** Actors this weapon's rounds pass straight through: when an enemy with friendly fire off
	    fires, every other enemy — pellets and rounds in flight included. */
	void GetFriendlyActors(TArray<AActor*>& OutFriends) const;

	/** How open the cone is right now, 0 (dead on) to 1 (Spread): the last shot's bloom, closing
	    since. Before moving and Focus. */
	float GetCurrentBloom() const;

	/** The cone a shot goes out in right now, in degrees: Spread × the bloom (counting for more on
	    the move, never past Spread), tightened by Focus. */
	float GetCurrentSpread() const;

protected:
	// Called when the game starts or when spawned
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon")
	TObjectPtr<USkeletalMeshComponent> WeaponMesh;

	/** The second weapon of a dual-wield pair. Unused unless bDualWield is set; the holder
	    attaches it to the off hand. Shares this weapon's ammo, bloom and fire rate. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|Dual Wield")
	TObjectPtr<USkeletalMeshComponent> OffhandMesh;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Dual Wield")
	bool bDualWield = false;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Dual Wield",
		meta = (EditCondition = "bDualWield"))
	FVector OffhandGripLocationOffset = FVector::ZeroVector;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Dual Wield",
		meta = (EditCondition = "bDualWield"))
	FRotator OffhandGripRotationOffset = FRotator::ZeroRotator;

	/** The mesh the next (or, after firing, the current) shot belongs to. */
	USkeletalMeshComponent* GetFiringMesh() const;

	USoundBase* GetSound(EWeaponSound Sound) const;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	EWeaponAnimType AnimType = EWeaponAnimType::Pistol;

	/** How the gun is charged, if not the way its anim type's reload does it: the holder plays a
	    reload made for that (ChargingReloadMontages). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	EChargingStyle ChargingStyle = EChargingStyle::Standard;

	/** Number key that selects this weapon (Max Payne style categories). Weapons that share
	    a slot are cycled by pressing the key again, in SlotOrder. 2 pistols, 3 shotguns,
	    4 SMGs, 5 rifles, 6 snipers (and the launcher, out of the game for now); 1 is kept
	    free for melee. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon", meta = (ClampMin = "1", ClampMax = "9"))
	int32 WeaponSlot = 2;

	/** Place within the slot, lowest first: the wheel and the slot key run through the carried
	    weapons in this order, and a picked-up weapon is only switched to if it ranks above the
	    one in hand. Weapons with the same number stay in pickup order. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon", meta = (ClampMin = "0"))
	int32 SlotOrder = 0;

	/** Name shown on the HUD and in the weapon wheel. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|UI")
	FText DisplayName;

	/** Icon for the weapon wheel — any texture, drawn square inside the segment. Swap it per
	    Blueprint whenever a better image turns up. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|UI")
	TObjectPtr<UTexture2D> Icon;

	/** The dual-wield version of this weapon (e.g. BP_Pistol → BP_DualPistols). Picking up
	    this weapon again while carrying it unlocks the dual version as a separate selection.
	    Leave empty for weapons that can't be dual-wielded. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	TSubclassOf<AWeaponBase> DualWieldClass;

	/** What this weapon turns into when an enemy drops it. Empty: itself. For enemy-only
	    variants (e.g. a pistol with an enemy animation type) that should drop as the
	    ordinary weapon the player picks up. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Drop")
	TSubclassOf<AWeaponBase> DropAsClass;

	/** For a dual-wield weapon: its single version (e.g. BP_DualPistols → BP_Pistol).
	    Carrying the pair always includes one, so adding this weapon also adds the single
	    if it's missing. Leave empty on single weapons. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	TSubclassOf<AWeaponBase> SingleWieldClass;

	/** Seconds between shots: the weapon's rate of fire while the trigger is held. A fresh pull
	    can go faster on weapons with a TapTimeBetweenShots. 0: no limit. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon", meta = (ClampMin = "0.0"))
	float TimeBetweenShots = 0.125f;

	/** Seconds between shots when each is its own trigger pull: a semi-auto fires this fast for a
	    player tapping quickly, while a held trigger keeps TimeBetweenShots. 0: no difference. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon", meta = (ClampMin = "0.0"))
	float TapTimeBetweenShots = 0.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	float BaseDamage = 10.0f;

	/** Distance from the muzzle at which damage starts to drop. Falloff is off
	    unless FalloffEndRange is greater than this. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Damage", meta = (ClampMin = "0.0"))
	float FalloffStartRange = 0.0f;

	/** Distance at which damage bottoms out at MinDamageMultiplier. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Damage", meta = (ClampMin = "0.0"))
	float FalloffEndRange = 0.0f;

	/** Fraction of BaseDamage dealt at and beyond FalloffEndRange. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Damage", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float MinDamageMultiplier = 1.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	float MaxRange = 5000.0f;

	/** How far the shot is heard (cm) — enemies within it are alerted. 0: silent. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|AI", meta = (ClampMin = "0.0"))
	float NoiseRange = 3000.0f;

	/** How enemies fire this weapon. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|AI")
	FAIFiringPattern AIFiring;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	bool bHasZoom = false;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	float ZoomedFOV = 40.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	bool bIsProjectileWeapon = false;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	TSubclassOf<AProjectileBase> ProjectileClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	FVector GripLocationOffset = FVector::ZeroVector;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	FRotator GripRotationOffset = FRotator::ZeroRotator;

	/** Two-handed guns: the left hand takes its angle on the gun from the LeftHandGrip
	    socket's rotation, so it grips the same way in every pose and clip. Off: the angle
	    comes from the animation's wrist. Set the socket's rotation first — in PIE,
	    Bopis.LeftHandGripCalibrate 1 shows it from the hand as it is now. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	bool bLockLeftHandRotation = false;

	/** The shooting hand's grip on this gun — identity only; the holder decides the finger pose. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	EWeaponGripStyle GripStyle = EWeaponGripStyle::PistolGrip;

	/** Socket on the gun mesh, on its trigger, where the trigger finger's pad sits. A mesh without
	    one keeps the fixed trigger finger poses. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon")
	FName TriggerFingerSocketName = TEXT("TriggerFinger");

	/** Each shot, from the muzzle. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> FireSound;

	/** Handling sounds, played when animations call for them (AN_WeaponSound). Empty: silent. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> MagOutSound;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> MagInSound;

	/** Slide release or bolt. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> ChamberSound;

	/** One shell, round or speedloader going in. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> RoundInSound;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> PumpSound;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> EquipSound;

	/** Spawned at MuzzleSocketName on every shot, from a pool: every gun's flash comes from here,
	    not from its animation. Its smoke emitters (MuzzleSmokeEmitterMatch) only run when a puff
	    is due; its own particle lights are switched off in the assets, since MuzzleLight lights
	    the shot. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UParticleSystem> MuzzleFlash;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	FName MuzzleSocketName = TEXT("Muzzle");

	/** The flash's emitters with this in their name are its smoke. They run at most once every
	    MuzzleSmokeInterval, so rapid fire and strafing leave a puff now and then, not a trail. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	FString MuzzleSmokeEmitterMatch = TEXT("Smoke");

	/** Least seconds between muzzle smoke puffs. 0: smoke every shot. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback", meta = (ClampMin = "0.0"))
	float MuzzleSmokeInterval = 0.35f;

	/** The flash mesh (/Game/ThirdPerson/FX/MuzzleFlash/SM_MuzzleFlash). Set: the flame is this mesh at the
	    muzzle, and MuzzleFlash only adds what FlashEmitterNames leaves on (its smoke, streaks and sparks).
	    Empty: MuzzleFlash plays whole, as before. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UStaticMesh> FlashMesh;

	/** This gun's flash: size, length of life, brightness. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	FMuzzleFlashSettings FlashSettings;

	/** MuzzleFlash's own flame emitters (names as in the particle system), switched off while FlashMesh is set. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TArray<FName> FlashEmitterNames;

	/** The flash mesh at the gun's muzzle, and at the off-hand gun's for a pair. Idle without FlashMesh. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UMuzzleFlashComponent> FlashComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UMuzzleFlashComponent> OffhandFlashComponent;

	/** The shot's flash of light (Max Payne 3: a split second, no shadow): one small light per
	    gun, re-lit by each shot rather than stacked. Radius, colour and brightness are set on the
	    component in each Blueprint. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UPointLightComponent> MuzzleLight;

	/** Seconds the muzzle light stays on after a shot. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback", meta = (ClampMin = "0.0"))
	float MuzzleLightDuration = 0.05f;

	/** Enemies' shots light the scene only within this distance of the camera (cm); 0: never.
	    The player's always do. In a fight, most flashes are theirs. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback", meta = (ClampMin = "0.0"))
	float EnemyMuzzleLightDistance = 1500.0f;

	/** Played on the weapon's own mesh every shot: it moves the gun's parts, and its Weapon
	    Sound notifies make the sounds — the shot is a Fire notify on it. None: no animation,
	    and the shot sounds from code. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UAnimSequence> FireAnimation;

	/** Held on the weapon's own mesh while it's loaded and not firing: the gun as it's carried
	    (the pistols' hammer back). A one-frame pose. None: the mesh keeps what it's set to. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UAnimSequence> ReadyPose;

	/** Played instead of FireAnimation on a gun's last round: it ends with the slide or bolt
	    locked back, and the gun holds that until it's loaded. Needs FireAnimation's Weapon Sound
	    notifies too (Fire, and Eject if it has one). None: the gun doesn't lock back. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UAnimSequence> LastShotAnimation;

	/** Played on the weapon's own mesh as a reload starts, at the reload's speed: the parts the
	    hands work (the M4's charging handle). Timed with the holder's reload. None: nothing on the gun moves. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UAnimSequence> ReloadAnimation;

	/** Material slots the reload shows, by slot name, with the material each wears meanwhile (the
	    revolver's speedloader, see-through the rest of the time). Put back to the mesh's own as the
	    reload ends. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TMap<FName, TObjectPtr<UMaterialInterface>> ReloadMaterials;

	/** The pump worked by hand rather than by a shot (racked after a reload from empty): played on
	    the weapon's own mesh at the holder's Rack notify, at the reload's speed. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UAnimSequence> RackAnimation;

	/** Pump guns: the slide's bone. The mesh's post-process AnimBP moves it, and the holder's
	    left hand follows it. None: no pump. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Pump")
	FName PumpBoneName;

	/** How far (cm) the slide travels back at a full pump (the Pump curve at 1). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Pump", meta = (ClampMin = "0.0"))
	float PumpTravel = 0.0f;

	float PumpAmount = 0.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	TObjectPtr<UMaterialInterface> HitDecalMaterial;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	FVector DecalSize = FVector(5.0f, 5.0, 5.0f);

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Feedback")
	float DecalLifeSpan = 10.0f;

	/** Per-surface impact bursts and decals. When set, replaces HitDecalMaterial for this
	    weapon's hits — hitscan and projectiles alike. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Impact")
	TObjectPtr<UImpactEffectsData> ImpactEffects;

	/** The spent casing this weapon throws from CasingSocketName (AmmoSet: the calibre's
	    _Cartridge, cal12Gauge_Used for shotguns). Empty: no casings. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	TObjectPtr<UStaticMesh> CasingMesh;

	/** Size of the thrown casing: 1 is the mesh as authored. Its physics body scales with it. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.01"))
	float CasingScale = 1.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	FName CasingSocketName = TEXT("AmmoEject");

	/** Seconds after the shot the casing comes out. 0: with the shot. A pump-action: as it racks. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.0"))
	float CasingEjectDelay = 0.0f;

	/** Throw speed, cm/s, out to the gun's right (plus the shooter's own velocity). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.0"))
	float CasingEjectSpeed = 250.0f;

	/** How much of the throw goes up, and back over the shoulder, against the sideways part. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	float CasingEjectUp = 0.6f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	float CasingEjectBack = 0.2f;

	/** Variety: the throw's direction within this cone (degrees), its speed ± this fraction. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.0"))
	float CasingEjectSpread = 15.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float CasingSpeedVariation = 0.25f;

	/** Tumble: up to this many degrees per second, about a random axis. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.0"))
	float CasingSpin = 1080.0f;

	/** Seconds a casing stays in the world. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings", meta = (ClampMin = "0.1"))
	float CasingLifeSpan = 10.0f;

	/** Played on a casing's first few bounces. Empty: silent. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	TObjectPtr<USoundBase> CasingImpactSound;

	/** A revolver's empties: the reload's Eject notify drops one at each of ReloadCasingBones (its
	    chambers) at once, lying along the barrel. Shots never throw these. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	TObjectPtr<UStaticMesh> ReloadCasingMesh;

	/** Where ReloadCasingMesh drops from: the bones of the rounds in the cylinder, which the reload
	    animation hides from the Eject notify on. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Casings")
	TArray<FName> ReloadCasingBones;

	/** Dropped at the reload's Mag Out from MagazineSocketName, and the bone that socket sits on
	    (the gun's own magazine) is hidden until Mag In. None: nothing drops (tube-fed guns, the
	    revolver, the launcher). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Magazine")
	TObjectPtr<UStaticMesh> MagazineMesh;

	/** On the gun's magazine bone, placed so MagazineMesh lines up with the gun's magazine. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Magazine")
	FName MagazineSocketName = TEXT("Magazine");

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Magazine")
	TObjectPtr<USoundBase> MagazineImpactSound;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Magazine", meta = (ClampMin = "0.1"))
	float MagazineLifeSpan = 30.0f;

	/** For a gun whose mesh has no magazine of its own (the black 1911): MagazineMesh is fitted into
	    the gun at MagazineSocketName, and hidden and shown with the reload like a magazine bone. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Magazine")
	bool bShowMagazineMesh = false;

	/** The widest cone a shot goes out in, in degrees: where the bloom tops out (Max Payne 2's
	    numbers). A rested gun fires dead on; each shot opens it by BloomPerShot. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Accuracy", meta = (ClampMin = "0.0"))
	float Spread = 0.5f;

	/** How far each shot opens the cone, as a share of Spread: 0.25 is wide open from the fifth quick shot. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Accuracy", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float BloomPerShot = 0.25f;

	/** Seconds after a shot before the cone starts closing again. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Accuracy", meta = (ClampMin = "0.0"))
	float BloomDecayDelay = 0.15f;

	/** How fast it closes after that, in shares of Spread per second: 1.5 shuts a wide-open cone in 2/3 s. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Accuracy", meta = (ClampMin = "0.0"))
	float BloomDecayRate = 1.5f;

	/** The bloom counts this much more with the holder moving at MovingSpreadFullSpeed and up (×1
	    standing still, in between at lower speeds), never past Spread. Not mid-dive: a shootdodge
	    is as true as standing. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Accuracy", meta = (ClampMin = "1.0"))
	float MovingSpreadMultiplier = 1.5f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Accuracy", meta = (ClampMin = "1.0"))
	float MovingSpreadFullSpeed = 400.0f;

	/** Traces fired per shot. 1 for every single-shot weapon; a shotgun's pellet
	    count. BaseDamage applies per pellet. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Pellets", meta = (ClampMin = "1"))
	int32 PelletsPerShot = 1;

	/** Fixed cone, in degrees, the pellets spread across around the shot's aim point.
	    Independent of bloom: bloom moves where the pattern lands, this sets how wide it is. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Pellets", meta = (ClampMin = "0.0"))
	float PelletSpreadAngle = 0.0f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo")
	int32 MagazineSize = 12;

	/** The ammo this weapon takes. Pickups of this type refill its reserve. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo")
	EAmmoType AmmoType = EAmmoType::Pistol45;

	/** Rounds added to the holder's shared pool when this weapon is picked up. The cap
	    lives on the holder, per ammo type. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo")
	int32 StartingReserveAmmo = 60;

	/** Reserve never depletes — for AI and debugging. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo")
	bool bInfiniteReserve = false;

	/** Played when the trigger is pulled on an empty magazine. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Sounds")
	TObjectPtr<USoundBase> DryFireSound;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo")
	EReloadStyle ReloadStyle = EReloadStyle::Magazine;

	/** Seconds a reload takes. Tune to match the holder's reload montage; the timer
	    is authoritative, not the animation. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo",
		meta = (EditCondition = "ReloadStyle == EReloadStyle::Magazine", EditConditionHides))
	float ReloadDuration = 2.0f;

	/** Seconds from starting the reload to the first round going in — bringing the
	    weapon into the loading position. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo",
		meta = (EditCondition = "ReloadStyle == EReloadStyle::PerRound", EditConditionHides, ClampMin = "0.0"))
	float ReloadStartDelay = 0.4f;

	/** Seconds per round loaded. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo",
		meta = (EditCondition = "ReloadStyle == EReloadStyle::PerRound", EditConditionHides, ClampMin = "0.05"))
	float TimePerRound = 0.5f;

	/** Rounds loaded per load cycle — one TimePerRound tick, and one pass of the
	    reload montage's Loop section. A cycle stops short if the magazine fills or
	    the reserve runs out partway through. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo",
		meta = (EditCondition = "ReloadStyle == EReloadStyle::PerRound", EditConditionHides, ClampMin = "1"))
	int32 RoundsPerLoad = 1;

	/** A pump action: loading the tube from empty leaves the chamber empty, so the holder's reload
	    ends with a rack (its montage's End section). Off, or with a shell still chambered, the reload
	    ends with the last shell. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo",
		meta = (EditCondition = "ReloadStyle == EReloadStyle::PerRound", EditConditionHides))
	bool bRackAfterEmptyReload = false;

	/** Whether firing on an empty magazine should start a reload by itself. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon|Ammo")
	bool bAutoReloadWhenEmpty = false;

	/** Throws one spent casing from the ejection port of the main or off-hand gun. */
	void EjectCasing(bool bOffhand);

	/** Drops ReloadCasingMesh from every one of ReloadCasingBones at once (a cylinder emptied). */
	void DropReloadCasings(bool bOffhand);

	/** Swaps ReloadMaterials onto the gun's mesh, or puts its own back. */
	void ShowReloadMaterials(bool bShow);

	void DropMagazine(bool bOffhand);
	/** Shows or hides a mesh's own magazine: the bone MagazineSocketName sits on (never the root),
	    and its fitted MagazineMesh if bShowMagazineMesh. */
	void SetMagazineHidden(USkeletalMeshComponent* Mesh, bool bHide);

	/** MagazineMesh seated in a mesh at MagazineSocketName (bShowMagazineMesh); null if it can't be. */
	UStaticMeshComponent* FitMagazine(USkeletalMeshComponent* Mesh);

	/** The magazines bShowMagazineMesh fits into the main and off-hand guns. */
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> FittedMagazine;

	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> OffhandFittedMagazine;

	/** The fire animation carries an Eject notify, so the casing comes from it, not from Fire().
	    Found once at BeginPlay. */
	bool bFireAnimationEjects = false;

	/** The magazine was empty when the current or last reload began. */
	bool bReloadStartedEmpty = false;

	void FinishReload();

	/** Rests each gun to match the rounds left: locked back (LastShotAnimation's last frame) if
	    it won't fire again before a reload, otherwise ReadyPose. */
	void UpdateRestPoses();

	/** PerRound reloads: moves up to RoundsPerLoad rounds in, then re-arms itself until full or dry. */
	void LoadRound();

	/** Room in the magazine and something to fill it with. */
	bool CanAcceptRound() const;

	int32 CurrentAmmoInMagazine = 0;

	UPROPERTY(Transient)
	TObjectPtr<UWeaponHolderComponent> ReserveSource;

	/** Takes up to Wanted rounds from the pool (all of them with an infinite reserve). */
	int32 TakeReserve(int32 Wanted);

	bool bIsReloading = false;

	/** PauseReload is holding the reload. */
	bool bReloadPaused = false;
	FTimerHandle ReloadTimerHandle;

	/** The running reload's speed (see Reload). */
	float ReloadSpeed = 1.0f;

	/** How far through the current timer's cycle the reload was when a speed change restarted
	    the timer (0 for a cycle that started fresh). GetReloadProgress counts on from there. */
	float ReloadCycleStart = 0.0f;

	bool bOffhandFiresNext = false;
	bool bLastShotWasOffhand = false;

	/** The bloom as the last shot left it (0–1), and when that was (world seconds). */
	float BloomAtLastShot = 0.0f;
	float LastShotWorldTime = -1000.0f;
	float TimeSinceLastShot = 0.0f;

	/** The flash effect for this shot, from the pool, with its smoke on only if a puff is due. */
	void PlayMuzzleFlash(USkeletalMeshComponent* FiringMesh);

	/** Lights MuzzleLight at the firing muzzle for MuzzleLightDuration. */
	void FlashMuzzleLight(USkeletalMeshComponent* FiringMesh);

	float LastMuzzleSmokeTime = -1000.0f;
	float MuzzleLightTimeLeft = 0.0f;
	float MuzzleLightIntensity = 0.0f;	// the Blueprint's brightness, which the light fades down from

	/** A gun's meshes only animate for a shot or a new rest pose. Between those they tick this
	    often (seconds), just enough to keep their LOD current: a held or holstered gun otherwise
	    re-evaluates the same frame every frame. */
	UPROPERTY(EditDefaultsOnly, Category = "Weapon|Performance", meta = (ClampMin = "0.0"))
	float RestMeshTickInterval = 0.25f;

	/** Puts the gun's meshes back to full-rate ticking, for a shot or a new rest pose. */
	void WakeMeshes();

	/** Full-rate frames left once the meshes stop playing, so a new rest pose gets evaluated. */
	int32 MeshWakeFrames = 0;


public:	
	// Called every frame
	virtual void Tick(float DeltaTime) override;

};
