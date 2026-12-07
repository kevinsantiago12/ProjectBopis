#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "MovieSceneObjectBindingID.h"
#include "CutscenePlayerComponent.generated.h"

class AProjectBopisCharacter;
class ULevelSequence;
class ULevelSequencePlayer;
class ALevelSequenceActor;
class ASwingDoor;
class AEncounterTrigger;
class AEncounterEvent;
class AEnemyBase;
class AWalkAroundVolume;

/** The cutscene's over (finished or skipped) and the player is back in play. */
DECLARE_MULTICAST_DELEGATE_OneParam(FCutsceneFinishedSignature, AProjectBopisCharacter*);

/** What a cutscene sets going as it ends (an inspect's without one, as it's pressed). */
USTRUCT(BlueprintType)
struct FCutsceneAftermath
{
	GENERATED_BODY()

	/** Saves a checkpoint as it ends, before the rest of this list runs. A death after it comes back
	    where the cutscene left the player, and the list runs again: the fights it sets off start
	    fresh. Not while a fight is already on. */
	UPROPERTY(EditAnywhere, Category = "After")
	bool bCheckpoint = false;

	/** Walk-around sections it ends, first: combat is back with the gun in hand (no draw: the cut
	    hides it), whether or not the player is still in the box, and the box blocks no more. */
	UPROPERTY(EditAnywhere, Category = "After")
	TArray<TObjectPtr<AWalkAroundVolume>> WalkAroundsToEnd;

	/** Locked doors it unlocks (each swings open too, if it's set to). */
	UPROPERTY(EditAnywhere, Category = "After")
	TArray<TObjectPtr<ASwingDoor>> DoorsToUnlock;

	/** Encounter triggers it switches on (those with Start Enabled unticked): walking in sets them
	    off from now. */
	UPROPERTY(EditAnywhere, Category = "After")
	TArray<TObjectPtr<AEncounterTrigger>> TriggersToEnable;

	/** Encounter triggers it sets off at once: the fights it runs straight into. Their tagged
	    enemies (a spawn's Tag, a placed one's actor tag) play themselves in the cutscene wherever
	    it has a binding with the same tag, and start the fight where it leaves them. */
	UPROPERTY(EditAnywhere, Category = "After")
	TArray<TObjectPtr<AEncounterTrigger>> TriggersToSetOff;

	/** Scripted events it starts. */
	UPROPERTY(EditAnywhere, Category = "After")
	TArray<TObjectPtr<AEncounterEvent>> EventsToStart;

	/** All of it, in that order: the walk-arounds, the doors, the triggers switched on, those set
	    off, the events. */
	void Apply() const;
};

/** An enemy playing itself in a cutscene, and the fight it runs into after. */
struct FCutsceneCastMember
{
	/** The binding it plays: the one with this tag. */
	FName Tag;
	TWeakObjectPtr<AEnemyBase> Enemy;
	TWeakObjectPtr<AEncounterTrigger> Encounter;

	/** Where it stood at the cutscene's last frame. */
	FTransform End;
	bool bHasEnd = false;
};

/**
 *  Plays a cutscene in place of the player: the real one is hidden and out of play while the
 *  sequence plays its own double of him (the binding tagged PlayerTag), Interact skips, and at the
 *  end he's back where the double finished. The level's enemies hold while it plays. Shared by
 *  whatever plays cutscenes (an inspect point, a cutscene trigger); the owner keeps the settings
 *  and passes them in.
 */
UCLASS()
class PROJECTBOPIS_API UCutscenePlayerComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UCutscenePlayerComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Builds the player's double ahead, hidden and still, on the floor under Where, so it's there
	    on the cutscene's first frame (see AInspectPoint::DoubleClass). Call at BeginPlay. */
	void PrepareDouble(const TSoftClassPtr<AActor>& DoubleClass, const FTransform& Where);

	/** Takes Player out of play and plays Sequence, its binding tagged PlayerTag played by the
	    double. With no such binding, he comes back at NoDoubleReturn. The Fights' tagged enemies
	    play the bindings with their tags, and are handed back to them where it leaves them (the
	    owner sets the fights off after). False if there's nothing to play: nothing is changed,
	    and OnFinished doesn't fire. */
	bool Play(ULevelSequence* Sequence, AProjectBopisCharacter* Player, FName PlayerTag, const FTransform& NoDoubleReturn,
		const TArray<TObjectPtr<AEncounterTrigger>>& Fights);

	bool IsPlaying() const { return SequencePlayer != nullptr && !bEnded; }

	/** Seconds of each fade up from black: the cutscene's first shot, then play again after it. 0: a cut. */
	UPROPERTY(EditAnywhere, Category = "Cutscene|Fade", meta = (ClampMin = "0"))
	float FadeInTime = 0.5f;

	/** Seconds of each fade down to black: play, before the cutscene (not behind the level start's
	    black screen, already black), and the cutscene's last shot. 0: a cut. */
	UPROPERTY(EditAnywhere, Category = "Cutscene|Fade", meta = (ClampMin = "0"))
	float FadeOutTime = 0.5f;

	FCutsceneFinishedSignature OnFinished;

private:
	/** Finished, stopped or skipped: the player back where the double finished, then OnFinished. */
	UFUNCTION()
	void EndCutscene();

	/** Interact during the cutscene. */
	void Skip();

	/** Black now: the double steps in, the player steps out, and the sequence plays, fading up. */
	void StartSequence();

	/** The screen from From to To black over Time (0: straight to To). Black is held; clear isn't. */
	void Fade(float From, float To, float Time) const;

	/** Play's fade to black, before StartSequence. */
	FTimerHandle FadeTimer;

	/** It began behind the level start's black screen, which fades its first shot up itself. */
	bool bBehindCurtain = false;

	/** Its last FadeOutTime seconds are fading to black. */
	bool bFadingOut = false;

	/** Notes where the double stands now, if the cutscene has one and it's spawned. */
	void RecordDouble();

	/** The player and his gun, hidden or shown. */
	void SetPlayerHidden(AProjectBopisCharacter* Player, bool bHide) const;

	/** The double shown and animating, or hidden and still. */
	void SetDoubleActive(bool bActive) const;

	/** The Character Customizer shows its character once its clothes and hair have loaded
	    (UnhideCharacter): while the double waits, that puts it back out of sight. */
	void WatchDouble(float DeltaSeconds);

	/** The Fights' tagged enemies that Sequence has a binding for (one to a tag), made puppets. */
	void TakeCast(ULevelSequence* Sequence, FName PlayerTag, const TArray<TObjectPtr<AEncounterTrigger>>& Fights);

	/** Notes where each of the cast stands now. */
	void RecordCast();

	/** The cast left standing where the cutscene put them, handed back to their fights. */
	void ReleaseCast();

	/** The enemies playing themselves in this cutscene. */
	TArray<FCutsceneCastMember> CastMembers;

	UPROPERTY()
	TObjectPtr<AActor> Double;

	/** Seconds spent watching the waiting double; it stops after 30. */
	float DoubleWatchTime = 0.0f;

	TWeakObjectPtr<AProjectBopisCharacter> TakenPlayer;

	UPROPERTY()
	TObjectPtr<ULevelSequencePlayer> SequencePlayer;

	UPROPERTY()
	TObjectPtr<ALevelSequenceActor> SequenceActor;

	FMovieSceneObjectBindingID DoubleBinding;
	FTransform DoubleEnd;
	FTransform ReturnWithoutDouble;
	bool bHasDouble = false;
	bool bHasDoubleEnd = false;
	bool bDamageableBefore = true;

	/** Interact is bound to Skip on the owner's input (once). */
	bool bSkipBound = false;

	/** This cutscene holds the level's enemies (see ULevelStartSubsystem::SetCutsceneHolding). */
	bool bHoldingEnemies = false;

	bool bEnded = false;
};
