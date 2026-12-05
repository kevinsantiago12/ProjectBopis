// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

/**
 *  "Make Face Clip" on OVRLipSync sequences (right-click in the Content Browser). Each one becomes a curve-only,
 *  additive AnimSequence on the body skeleton, named <Wave>_Face, holding the 15 viseme curves. Played in
 *  ABP_Player's Face slot, the curves reach the CC head (Copy Curves) and its viseme pose asset shapes the mouth.
 */
namespace FaceClipConverter
{
	void Register();
	void Unregister();
}
