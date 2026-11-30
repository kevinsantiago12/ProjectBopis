#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/CheckpointState.h"
#include "CheckpointTrigger.generated.h"

class UBoxComponent;
class UArrowComponent;
class UTextRenderComponent;
class UBillboardComponent;

/**
 *  A checkpoint: the player walking in saves it, once. While a fight is running or a cutscene
 *  has him out of play, it waits and saves as soon as that's over. A death after it comes back
 *  at RespawnPoint, facing the arrow.
 */
UCLASS()
class PROJECTBOPIS_API ACheckpointTrigger : public AActor, public ICheckpointState
{
	GENERATED_BODY()

public:
	ACheckpointTrigger();

	// ICheckpointState: 1 once taken.
	virtual int32 SaveCheckpointState() const override { return bTaken ? 1 : 0; }
	virtual void RestoreCheckpointState(int32 State) override { bTaken = State != 0; }

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Saves this checkpoint from a level script or event, as the box does (waiting out a fight). */
	UFUNCTION(BlueprintCallable, Category = "Checkpoint")
	void TakeCheckpoint();

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void OnBoxBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UPROPERTY(VisibleAnywhere, Category = "Checkpoint")
	TObjectPtr<UBoxComponent> Box;

	/** Where the player comes back, facing the arrow. */
	UPROPERTY(VisibleAnywhere, Category = "Checkpoint")
	TObjectPtr<UArrowComponent> RespawnPoint;

	/** Editor-only text over the box. */
	UPROPERTY(VisibleAnywhere, Category = "Checkpoint")
	TObjectPtr<UTextRenderComponent> Label;

#if WITH_EDITORONLY_DATA
	UPROPERTY()
	TObjectPtr<UBillboardComponent> Icon;
#endif

	/** Seconds between looks while it waits on a fight or a cutscene. */
	UPROPERTY(EditAnywhere, Category = "Checkpoint", meta = (ClampMin = "0.05"))
	float RetryInterval = 0.25f;

private:
	/** Saves it, unless a fight or a cutscene is in the way (then later) or the player's dead. */
	void TrySave();

	bool bTaken = false;
	FTimerHandle RetryTimer;
};
