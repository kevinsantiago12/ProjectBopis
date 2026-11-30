#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/CutscenePlayerComponent.h"
#include "Gameplay/CheckpointState.h"
#include "CutsceneTrigger.generated.h"

class UBoxComponent;
class UArrowComponent;
class UTextRenderComponent;
class UBillboardComponent;
class ULevelSequence;
class UCutscenePlayerComponent;
class AProjectBopisCharacter;

/**
 *  Plays a cutscene when the player walks into the box, or as the level starts (Play At Start:
 *  it waits behind the level start's black screen and plays as that fades in). Played by its
 *  CutscenePlayer, as an inspect's is: the player hidden and out of play, his double in the
 *  sequence, Interact skips, and he's back where the double finished. Once only. The level's
 *  enemies hold while it plays.
 */
UCLASS()
class PROJECTBOPIS_API ACutsceneTrigger : public AActor, public ICheckpointState
{
	GENERATED_BODY()

public:
	// ICheckpointState: 1 once played.
	// (3: about to play, saved as it started.)
	virtual int32 SaveCheckpointState() const override { return bBeforeDue ? 3 : bPlayed ? (bAfterDue ? 2 : 1) : 0; }
	virtual void RestoreCheckpointState(int32 State) override;

	ACutsceneTrigger();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Plays the cutscene as if the player had walked in (from a level script, say). Once only. */
	UFUNCTION(BlueprintCallable, Category = "Cutscene")
	void Fire();

	UFUNCTION(BlueprintPure, Category = "Cutscene")
	bool HasPlayed() const { return bPlayed; }

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void OnVolumeOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor, UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	/** Plays as the level start's black screen fades in, or next frame if it already has. */
	void FireWhenFadedIn();

	/** The player already in the box when it started listening: plays as if he'd walked in. */
	void FireIfPlayerInside();

	/** The cutscene is over (or there was none to play) and the player has control again. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Cutscene")
	void OnCutsceneFinished(AProjectBopisCharacter* Player);

	UPROPERTY(VisibleAnywhere, Category = "Cutscene")
	TObjectPtr<UBoxComponent> Volume;

	/** Where the player's double waits, facing the arrow's way: where it stands if the sequence
	    doesn't move it. */
	UPROPERTY(VisibleAnywhere, Category = "Cutscene")
	TObjectPtr<UArrowComponent> Mark;

	/** Plays the Cutscene. */
	UPROPERTY(VisibleAnywhere, Category = "Cutscene")
	TObjectPtr<UCutscenePlayerComponent> CutscenePlayer;

	/** Editor-only text: the cutscene it plays. */
	UPROPERTY(VisibleAnywhere, Category = "Cutscene")
	TObjectPtr<UTextRenderComponent> Label;

#if WITH_EDITORONLY_DATA
	/** Editor-only icon at the centre: something to click instead of the box's edges. */
	UPROPERTY()
	TObjectPtr<UBillboardComponent> Icon;
#endif

	UPROPERTY(EditAnywhere, Category = "Cutscene")
	TObjectPtr<ULevelSequence> Cutscene;

	/** Plays as the level starts instead of when the player walks in (the box does nothing then). */
	UPROPERTY(EditAnywhere, Category = "Cutscene")
	bool bPlayAtStart = false;

	/** Saves a checkpoint as it starts, where the player stands: a death after it comes back to this
	    cutscene, which plays again from the top as the level fades in. */
	UPROPERTY(EditAnywhere, Category = "Cutscene")
	bool bCheckpointBefore = false;

	/** The tag on the cutscene's double of the player. Where it finishes, the player comes back;
	    without one, he stays where he was. */
	UPROPERTY(EditAnywhere, Category = "Cutscene")
	FName PlayerTag = TEXT("Player");

	/** The player's cutscene double, built ahead so it's there on the first frame (see
	    AInspectPoint::DoubleClass). */
	UPROPERTY(EditAnywhere, Category = "Cutscene")
	TSoftClassPtr<AActor> DoubleClass;

	/** What it sets going as the cutscene ends: doors to unlock, encounter triggers to switch on
	    or set off, scripted events. Then OnCutsceneFinished. */
	UPROPERTY(EditInstanceOnly, Category = "Cutscene|After", meta = (ShowOnlyInnerProperties))
	FCutsceneAftermath After;

private:
	/** The cutscene is over: After, then OnCutsceneFinished. */
	void HandleCutsceneFinished(AProjectBopisCharacter* Player);

	/** The After list, then the Blueprint's OnCutsceneFinished: once it ends, or after a reload at its checkpoint. */
	void RunAfter(AProjectBopisCharacter* Player);

	bool bPlayed = false;

	/** Its After list hasn't run yet: true only while the checkpoint it saves is being taken. */
	bool bAfterDue = false;

	/** It's about to play: true only while the checkpoint it saves as it starts is being taken. */
	bool bBeforeDue = false;

	/** This play is the replay after a reload at its own before-save: that checkpoint is the one
	    already held, so it isn't saved again. */
	bool bReplaying = false;
};
