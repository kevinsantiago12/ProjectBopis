// Copyright Epic Games, Inc. All Rights Reserved.

#include "Gameplay/LevelStartSubsystem.h"

void ULevelStartSubsystem::SetHolding(bool bInHolding)
{
	const bool bWasHolding = IsHolding();
	bHolding = bInHolding;

	// No black screen left (there was none, or it's faded): a level-start cutscene goes now.
	if (!bHolding)
	{
		NotifyFadeIn();
	}
	BroadcastIfReleased(bWasHolding);
}

void ULevelStartSubsystem::NotifyFadeIn()
{
	if (bFadeInStarted)
	{
		return;
	}
	bFadeInStarted = true;
	OnFadeIn.Broadcast();
	OnFadeIn.Clear();
}

void ULevelStartSubsystem::SetCutsceneHolding(bool bHold)
{
	const bool bWasHolding = IsHolding();
	const bool bWasCutscene = IsCutsceneHolding();
	CutsceneHolds = FMath::Max(0, CutsceneHolds + (bHold ? 1 : -1));
	if (bWasCutscene != IsCutsceneHolding())
	{
		OnCutsceneHoldChanged.Broadcast(IsCutsceneHolding());
	}
	BroadcastIfReleased(bWasHolding);
}

void ULevelStartSubsystem::BroadcastIfReleased(bool bWasHolding)
{
	if (bWasHolding && !IsHolding())
	{
		OnReleased.Broadcast();
		OnReleased.Clear();
	}
}
