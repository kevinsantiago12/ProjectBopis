#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/Interactable.h"
#include "Gameplay/CutscenePlayerComponent.h"
#include "Gameplay/CheckpointState.h"
#include "InspectPoint.generated.h"

class USphereComponent;
class UArrowComponent;
class ULevelSequence;
class UCutscenePlayerComponent;

/**
 *  A story beat the player can inspect (lore: Inspects): a mini cutscene, played by its
 *  CutscenePlayer (the player hidden and out of play, his double in the sequence, Interact skips).
 *  After it the player is back where the double finished, and OnInspected fires.
 */
UCLASS()
class PROJECTBOPIS_API AInspectPoint : public AActor, public IInteractable, public ICheckpointState
{
	GENERATED_BODY()

public:
	// ICheckpointState: 1 once inspected.
	virtual int32 SaveCheckpointState() const override { return bDone ? (bAfterDue ? 2 : 1) : 0; }
	virtual void RestoreCheckpointState(int32 State) override;

	AInspectPoint();

	// IInteractable
	virtual FVector GetInteractLocation() const override { return GetActorLocation(); }
	virtual float GetInteractRange() const override;
	virtual bool CanInteract() const override { return !bDone; }
	virtual FText GetInteractPrompt() const override { return Prompt; }
	virtual void Interact(AProjectBopisCharacter* Player) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Inspected: the cutscene is over (or skipped) and the player has control again. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Inspect")
	void OnInspected(AProjectBopisCharacter* Player);

	/** Centred on what's looked at; its radius is how near the player has to be. Editor only. */
	UPROPERTY(VisibleAnywhere, Category = "Inspect")
	TObjectPtr<USphereComponent> Area;

	/** Where the double starts, facing the arrow's way, for authoring; and where the player comes
	    back if the cutscene has no double. */
	UPROPERTY(VisibleAnywhere, Category = "Inspect")
	TObjectPtr<UArrowComponent> Mark;

	/** Plays the Cutscene. */
	UPROPERTY(VisibleAnywhere, Category = "Inspect")
	TObjectPtr<UCutscenePlayerComponent> CutscenePlayer;

	UPROPERTY(EditAnywhere, Category = "Inspect")
	FText Prompt = NSLOCTEXT("Inspect", "Prompt", "Inspect");

	/** The mini cutscene. None: no cutscene, the press just counts. */
	UPROPERTY(EditAnywhere, Category = "Inspect|Cutscene")
	TObjectPtr<ULevelSequence> Cutscene;

	/** The tag on the cutscene's double of the player. Where it finishes, the player comes back. */
	UPROPERTY(EditAnywhere, Category = "Inspect|Cutscene")
	FName PlayerTag = TEXT("Player");

	/** The player's cutscene double. Built when the level starts and kept hidden, then put in the
	    cutscene in place of its own (the binding tagged PlayerTag), so it's there on the first frame:
	    a double the sequence spawns itself shows up late (building it takes a moment, and a new mesh
	    isn't drawn until its shaders are ready). None: the sequence spawns its own. A soft reference,
	    loaded at BeginPlay: a hard one loads the Character Customizer when the game module starts,
	    before the IK Rig plugin, which breaks its AnimBP and fails the cook. */
	UPROPERTY(EditAnywhere, Category = "Inspect|Cutscene")
	TSoftClassPtr<AActor> DoubleClass;

	/** What it sets going once inspected (as its cutscene ends; without one, at the press): doors
	    to unlock, encounter triggers to switch on or set off, scripted events. Then OnInspected. */
	UPROPERTY(EditInstanceOnly, Category = "Inspect|After", meta = (ShowOnlyInnerProperties))
	FCutsceneAftermath After;

private:
	/** The cutscene is over (or there was none): After, then OnInspected. */
	void HandleCutsceneFinished(AProjectBopisCharacter* Player);

	/** The After list, then the Blueprint's OnInspected: once inspected, or after a reload at its checkpoint. */
	void RunAfter(AProjectBopisCharacter* Player);

	bool bDone = false;

	/** Its After list hasn't run yet: true only while the checkpoint it saves is being taken. */
	bool bAfterDue = false;
};
