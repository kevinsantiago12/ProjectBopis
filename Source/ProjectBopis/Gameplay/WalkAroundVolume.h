// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/CheckpointState.h"
#include "WalkAroundVolume.generated.h"

class UBoxComponent;
class UTextRenderComponent;
class UBillboardComponent;
class AProjectBopisCharacter;

/**
 *  A walk-around section: while the player is inside the box, combat is off and his gun is put
 *  away (AProjectBopisCharacter::BlockCombat); leaving it draws the gun again. A player who starts
 *  the level inside it is blocked from the first frame. Block At Start blocks from the level start
 *  wherever he is, until he leaves the box. Boxes may overlap or touch: combat only comes back
 *  when he's out of all of them.
 */
UCLASS()
class PROJECTBOPIS_API AWalkAroundVolume : public AActor, public ICheckpointState
{
	GENERATED_BODY()

public:
	// ICheckpointState: 1 once ended.
	virtual int32 SaveCheckpointState() const override { return bEnded ? 1 : 0; }
	virtual void RestoreCheckpointState(int32 State) override { bEnded = State != 0; }

	AWalkAroundVolume();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Ends this section from a level script or event, wherever the player is: combat comes back
	    (unless another volume or event still blocks it), and this box no longer blocks.
	    bGunInHand: the gun is in his hand at once, with no draw (after a cutscene's cut). */
	UFUNCTION(BlueprintCallable, Category = "Walk Around")
	void EndWalkAround(bool bGunInHand = false);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UFUNCTION()
	void OnVolumeBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnVolumeEndOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex);

	UPROPERTY(VisibleAnywhere, Category = "Walk Around")
	TObjectPtr<UBoxComponent> Volume;

	/** Editor-only text over the box. */
	UPROPERTY(VisibleAnywhere, Category = "Walk Around")
	TObjectPtr<UTextRenderComponent> Label;

#if WITH_EDITORONLY_DATA
	/** Editor-only icon at the centre: something to click instead of the box's edges. */
	UPROPERTY()
	TObjectPtr<UBillboardComponent> Icon;
#endif

	/** Blocks combat from the level start, wherever the player is (the level opens as a
	    walk-around), until he leaves the box. Off: only while he's inside it. */
	UPROPERTY(EditAnywhere, Category = "Walk Around")
	bool bBlockAtStart = false;

private:
	/** Takes this box's one block on the player, if it hasn't already. */
	void Hold(AProjectBopisCharacter* Player);

	/** Lets this box's block go, if it holds one. bGunInHand: no draw if it was the last. */
	void Release(bool bGunInHand = false);

	/** The player this box holds a block on (BlockCombat), or none. */
	TWeakObjectPtr<AProjectBopisCharacter> HeldPlayer;

	/** EndWalkAround was called: the box no longer blocks. */
	bool bEnded = false;
};
