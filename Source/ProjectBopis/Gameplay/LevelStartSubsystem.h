// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "LevelStartSubsystem.generated.h"

/** The cutscene hold went on (true) or off (false). */
DECLARE_MULTICAST_DELEGATE_OneParam(FCutsceneHoldSignature, bool);

/**
 *  Holds the enemies at a level's start while the black screen is up (the player controller's
 *  curtain), and while a cutscene plays: no behaviour, no moving or shooting, until it's lifted.
 */
UCLASS()
class PROJECTBOPIS_API ULevelStartSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Enemies wait while this is on: the level start, or a cutscene. */
	bool IsHolding() const { return bHolding || CutsceneHolds > 0; }

	/** On before anything begins play; off once the fade's done, which sets everyone going. */
	void SetHolding(bool bInHolding);

	/** The black screen has begun to fade in (or there's none): a level-start cutscene plays from
	    here, so its first shot is what fades up. Once. */
	void NotifyFadeIn();

	bool HasFadeInStarted() const { return bFadeInStarted; }

	/** The fade-in has begun (see NotifyFadeIn). */
	FSimpleMulticastDelegate OnFadeIn;

	/** A cutscene starts (true) or ends (false). Counted, in case two overlap. Enemies already in
	    play freeze where they are, their AI paused, and take no notice of the player meanwhile. */
	void SetCutsceneHolding(bool bHold);

	bool IsCutsceneHolding() const { return CutsceneHolds > 0; }

	/** The cutscene hold went on or off: for AI already running. */
	FCutsceneHoldSignature OnCutsceneHoldChanged;

	/** The hold's lifted: what was waiting on it starts now. */
	FSimpleMulticastDelegate OnReleased;

private:
	/** Lifted now, after holding before: OnReleased. */
	void BroadcastIfReleased(bool bWasHolding);

	bool bHolding = false;
	bool bFadeInStarted = false;
	int32 CutsceneHolds = 0;
};
