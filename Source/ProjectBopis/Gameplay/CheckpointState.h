#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "CheckpointState.generated.h"

UINTERFACE(MinimalAPI, meta = (CannotImplementInterfaceInBlueprint))
class UCheckpointState : public UInterface
{
	GENERATED_BODY()
};

/**
 *  A placed actor whose progress a checkpoint keeps: a fight cleared, a cutscene played, a pickup
 *  partly taken. It calls UCheckpointSubsystem::RegisterPlaced(this) at the start of BeginPlay; on
 *  a reload at a checkpoint that puts its state back, or destroys it if it was gone by then.
 */
class ICheckpointState
{
	GENERATED_BODY()

public:
	/** Its progress as one number; what the number means is the class's own. */
	virtual int32 SaveCheckpointState() const = 0;

	/** Becomes what State says, quietly: no sounds, events, spawns or cutscenes. */
	virtual void RestoreCheckpointState(int32 State) = 0;
};
