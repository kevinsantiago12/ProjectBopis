#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Gameplay/CutscenePlayerComponent.h"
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
class PROJECTBOPIS_API ACutsceneTrigger : public AActor
{
	GENERATED_BODY()

public:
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

	bool bPlayed = false;
};
