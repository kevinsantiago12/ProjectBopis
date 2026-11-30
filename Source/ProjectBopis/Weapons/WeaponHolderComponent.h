// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Weapons/WeaponBase.h"
#include "WeaponHolderComponent.generated.h"

class AWeaponBase;

/** One carried gun and its magazine, as a checkpoint keeps it. */
USTRUCT()
struct FCarriedWeaponRecord
{
	GENERATED_BODY()

	UPROPERTY()
	TSubclassOf<AWeaponBase> WeaponClass;

	UPROPERTY()
	int32 RoundsInMagazine = 0;
};

UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class PROJECTBOPIS_API UWeaponHolderComponent : public UActorComponent
{
	GENERATED_BODY()

public:	
	// Sets default values for this component's properties
	UWeaponHolderComponent();

	/** Sets the weapon in hand at spawn. Only meaningful before BeginPlay — for a spawner
	    handing a fresh enemy its gun (SpawnActorDeferred). */
	void SetStartingWeaponClass(TSubclassOf<AWeaponBase> InClass) { StartingWeaponClass = InClass; }

	/** Adds a weapon to the carried list; auto-equips it if nothing is currently equipped.
	    No carry limit (magic backpack). bAddStartingReserve puts the weapon's
	    StartingReserveAmmo into the pool (pickups pass false: they bring their own rounds).
	    Returns false if it's null or already carried. */
	UFUNCTION(BlueprintCallable, Category = "Weapon Holder")
	bool AddWeapon(AWeaponBase* NewWeapon, bool bAddStartingReserve = true);

	/** Equips an already-carried weapon. */
	UFUNCTION(BlueprintCallable, Category = "Weapon Holder")
	void EquipWeapon(AWeaponBase* WeaponToEquip);

	/** Equips the next carried weapon in Slot: the first one if another slot is equipped,
	    otherwise the one after the equipped weapon, wrapping round. Returns false if
	    nothing is carried in that slot. */
	UFUNCTION(BlueprintCallable, Category = "Weapon Holder")
	bool SelectSlot(int32 Slot);

	/** The carried weapon of exactly this class, or null. */
	UFUNCTION(BlueprintPure, Category = "Weapon Holder")
	AWeaponBase* FindCarriedWeapon(TSubclassOf<AWeaponBase> WeaponClass) const;

	/** Spawns a weapon of this class with RoundsInMagazine loaded, adds it to the backpack,
	    and equips it if bAutoEquipOnPickup is on and it ranks above the weapon in hand. Returns the new weapon. */
	UFUNCTION(BlueprintCallable, Category = "Weapon Holder")
	AWeaponBase* GiveWeapon(TSubclassOf<AWeaponBase> WeaponClass, int32 RoundsInMagazine);

	/** Fires the equipped weapon. See EFireResult for why a shot may not have happened.
	    bFreshPull: a new trigger pull, not a held one (see AWeaponBase::CanFire). */
	UFUNCTION(BlueprintCallable, Category = "WeaponHolder")
	EFireResult FireEquippedWeapon(bool bFreshPull = false);

	/** Reloads the equipped weapon. Returns false if it couldn't start. */
	UFUNCTION(BlueprintCallable, Category = "WeaponHolder")
	bool ReloadEquippedWeapon(float Speed = 1.0f);

	/** Rounds of Type in the shared reserve. Every carried weapon that takes Type reloads
	    from this one pool, so single and dual pistols share their rounds (Max Payne style). */
	UFUNCTION(BlueprintPure, Category = "Weapon Holder|Ammo")
	int32 GetReserveAmmo(EAmmoType Type) const;

	/** Adds up to Amount rounds of Type, capped at that type's maximum. Returns how many
	    were taken, so a pickup can keep the rest. */
	UFUNCTION(BlueprintCallable, Category = "Weapon Holder|Ammo")
	int32 AddAmmo(EAmmoType Type, int32 Amount);

	/** Removes up to Wanted rounds of Type, for a reload. Returns how many it got. */
	int32 TakeAmmo(EAmmoType Type, int32 Wanted);

	/** Return the currently equipped weapon, if any. */
	AWeaponBase* GetEquippedWeapon() const { return EquippedWeapon;  }

	/** Everything carried, by slot, then SlotOrder. */
	const TArray<TObjectPtr<AWeaponBase>>& GetCarriedWeapons() const { return CarriedWeapons; }

	/** Puts the gun in hand away (hidden, still equipped and loaded), or brings it back: with its
	    draw, or with bDraw off already in hand. While holstered, a swap or a pickup stays hidden and
	    plays no draw. Walk-around sections (the player's BlockCombat). */
	void SetHolstered(bool bHolster, bool bDraw = true);

	UFUNCTION(BlueprintPure, Category = "Weapon Holder")
	bool IsHolstered() const { return bHolstered; }

	/** What's carried, for a checkpoint: each gun and its magazine, the class in hand, the reserve. */
	void SaveLoadout(TArray<FCarriedWeaponRecord>& OutWeapons, TSubclassOf<AWeaponBase>& OutEquipped,
		TMap<EAmmoType, int32>& OutReserve) const;

	/** Replaces everything carried with a loadout SaveLoadout made: the guns and their magazines,
	    the one in hand, and the whole reserve (grenades and first aid too). */
	void RestoreLoadout(const TArray<FCarriedWeaponRecord>& Weapons, TSubclassOf<AWeaponBase> Equipped,
		const TMap<EAmmoType, int32>& Reserve);

protected:
	// Called when the game starts
	virtual void BeginPlay() override;

	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Attaches the equipped weapon to the owner's hand socket and applies its grip offsets. */
	void AttachWeaponToHand();

	/** Adds Weapon to CarriedWeapons ahead of the first weapon that ranks above it, so the
	    list stays in selection order and ties keep pickup order. */
	void InsertCarried(AWeaponBase* Weapon);


	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon Holder")
	TArray<TObjectPtr<AWeaponBase>> CarriedWeapons;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon Holder")
	TObjectPtr<AWeaponBase> EquippedWeapon;

	/** The gun is put away (SetHolstered). */
	bool bHolstered = false;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder")
	FName WeaponAttachSocketName = TEXT("hand_r");

	/** Socket the off-hand weapon of a dual-wield pair attaches to. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder")
	FName OffhandAttachSocketName = TEXT("hand_l");

	/** The weapon in hand at spawn. Editable per placed actor too, so each enemy in a level
	    can be given its own gun; the Blueprint's value is the default. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Weapon Holder")
	TSubclassOf<AWeaponBase> StartingWeaponClass;

	/** More weapons to start with, after StartingWeaponClass (which is the one equipped).
	    Weapons already carried — e.g. the single a dual implies — are skipped. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder")
	TArray<TSubclassOf<AWeaponBase>> StartingLoadout;

	/** Fill every carried ammo type to its maximum at start. A testing convenience for now. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder|Ammo")
	bool bStartWithFullAmmo = false;

	/** Switch to a picked-up weapon if it ranks above the one in hand (a higher slot, or later
	    in the same one). A player option; on by default. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon Holder")
	bool bAutoEquipOnPickup = true;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder")
	float CrosshairViewportPositionY = 0.5f;

	/** Shots never converge on anything nearer than this past the muzzle (cm, along the crosshair's
	    ray). Nearer, converging would send the shot sideways or backwards. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder")
	float MinConvergenceDistance = 50.0f;

	/** Blocks the shot when the muzzle has clipped through geometry — stops the player
	    firing through a wall they're pressed against. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder")
	bool bBlockShotWhenMuzzleObstructed = true;

	/** Most rounds carried per ammo type. Types with no entry use DefaultMaxAmmo. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder|Ammo")
	TMap<EAmmoType, int32> MaxAmmoByType;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Weapon Holder|Ammo", meta = (ClampMin = "0"))
	int32 DefaultMaxAmmo = 240;

	/** The shared reserve, per ammo type. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon Holder|Ammo")
	TMap<EAmmoType, int32> ReserveAmmo;

	int32 GetMaxAmmo(EAmmoType Type) const;

public:	
	// Called every frame
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

		
};
