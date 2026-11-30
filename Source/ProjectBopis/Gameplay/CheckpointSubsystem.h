#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Weapons/WeaponHolderComponent.h"
#include "CheckpointSubsystem.generated.h"

class AProjectBopisCharacter;

/** The player as a checkpoint keeps him. */
USTRUCT()
struct FPlayerCheckpoint
{
	GENERATED_BODY()

	/** Where he comes back, facing which way. */
	UPROPERTY()
	FTransform RespawnAt;

	UPROPERTY()
	float Health = 0.0f;

	UPROPERTY()
	float FocusMeter = 0.0f;

	UPROPERTY()
	TArray<FCarriedWeaponRecord> Weapons;

	UPROPERTY()
	TSubclassOf<AWeaponBase> EquippedClass;

	/** The whole reserve: rounds, grenades, first aid. */
	UPROPERTY()
	TMap<EAmmoType, int32> ReserveAmmo;
};

/**
 *  The last checkpoint in this level. A game instance subsystem, so it outlives the reload a
 *  death makes. Only a death's reload brings it back: any other load (the next level, a restart
 *  from the top, the menu) clears it. In memory only; a save file comes later.
 */
UCLASS()
class PROJECTBOPIS_API UCheckpointSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** Saves a checkpoint: the player's state now, coming back at RespawnAt, and every placed
	    actor's progress (ICheckpointState). */
	void SaveCheckpoint(const AProjectBopisCharacter* Player, const FTransform& RespawnAt);

	/** The player has died: the next load goes back to the last checkpoint, if there is one. */
	void RequestRestore() { bRestoreRequested = true; }

	/** The checkpoint to put back in this world, or null: none saved, or this load wasn't a
	    death's (then it's cleared). The first call in a new world decides; later ones agree. */
	const FPlayerCheckpoint* GetRestore(const UWorld* World);

	/** For a placed ICheckpointState actor, first thing in its BeginPlay. On a reload at a checkpoint
	    it puts the actor's saved state back, or destroys it if it was gone by the checkpoint; then it
	    returns false and the caller stops. Notes it too, so the next checkpoint saves it. Actors
	    spawned in play (gunmen brought in, dropped guns) are left alone. */
	static bool RegisterPlaced(AActor* Actor);

	/** Saves a checkpoint where the player stands now (as a cutscene or an inspect ends), unless he's
	    dead or a fight is on. Shows "Checkpoint". Returns whether it saved. */
	static bool SaveAtPlayer(const UObject* WorldContext);

	/** A fight is on: some encounter trigger set off and not yet cleared. */
	static bool IsFightOn(const UWorld* World);

private:
	void Clear();

	UPROPERTY()
	FPlayerCheckpoint Saved;

	bool bHasCheckpoint = false;

	/** The level it was saved in (its package). */
	FName LevelPackage;

	/** Placed actors' progress at the checkpoint, by name (a reload keeps the names). One that's
	    missing was gone by then. */
	UPROPERTY()
	TMap<FName, int32> LevelState;

	/** This world's placed ICheckpointState actors, as they registered. */
	TArray<TWeakObjectPtr<AActor>> Placed;

	bool bRestoreRequested = false;

	/** The world GetRestore last decided for, and what it decided. */
	TWeakObjectPtr<const UWorld> DecidedWorld;
	bool bRestoringHere = false;
};
