#include "Gameplay/CheckpointSubsystem.h"
#include "Gameplay/CheckpointState.h"
#include "Gameplay/EncounterTrigger.h"
#include "UI/GameMessageSubsystem.h"
#include "ProjectBopisCharacter.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"

void UCheckpointSubsystem::SaveCheckpoint(const AProjectBopisCharacter* Player, const FTransform& RespawnAt)
{
	const UWorld* World = Player ? Player->GetWorld() : nullptr;
	if (!World)
	{
		return;
	}
	GetRestore(World);	// settles this world first, so a checkpoint from an earlier run is gone

	Saved = FPlayerCheckpoint();
	Saved.RespawnAt = RespawnAt;
	Player->FillCheckpoint(Saved);
	bHasCheckpoint = true;
	LevelPackage = World->GetPackage()->GetFName();

	// Every placed actor still here, as it is now. A destroyed one drops out of Placed by itself.
	LevelState.Reset();
	for (const TWeakObjectPtr<AActor>& Each : Placed)
	{
		AActor* Actor = Each.Get();
		if (const ICheckpointState* State = Cast<ICheckpointState>(Actor))
		{
			LevelState.Add(Actor->GetFName(), State->SaveCheckpointState());
		}
	}
}

const FPlayerCheckpoint* UCheckpointSubsystem::GetRestore(const UWorld* World)
{
	if (!World)
	{
		return nullptr;
	}
	if (DecidedWorld.Get() != World)
	{
		Placed.Reset();
		DecidedWorld = World;
		bRestoringHere = bRestoreRequested && bHasCheckpoint && LevelPackage == World->GetPackage()->GetFName();
		bRestoreRequested = false;
		if (!bRestoringHere)
		{
			Clear();
		}
	}
	return bRestoringHere ? &Saved : nullptr;
}

bool UCheckpointSubsystem::RegisterPlaced(AActor* Actor)
{
	ICheckpointState* State = Cast<ICheckpointState>(Actor);
	UWorld* World = Actor ? Actor->GetWorld() : nullptr;
	UGameInstance* Game = World ? World->GetGameInstance() : nullptr;
	UCheckpointSubsystem* Self = Game ? Game->GetSubsystem<UCheckpointSubsystem>() : nullptr;
	if (!State || !Self || !Actor->IsNetStartupActor())
	{
		return true;
	}

	const bool bRestoring = Self->GetRestore(World) != nullptr;	// decides this world first
	Self->Placed.Add(Actor);
	if (!bRestoring)
	{
		return true;
	}
	if (const int32* SavedState = Self->LevelState.Find(Actor->GetFName()))
	{
		State->RestoreCheckpointState(*SavedState);
		return true;
	}
	Actor->Destroy();
	return false;
}

bool UCheckpointSubsystem::SaveAtPlayer(const UObject* WorldContext)
{
	UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const AProjectBopisCharacter* Player = World ? Cast<AProjectBopisCharacter>(UGameplayStatics::GetPlayerPawn(World, 0)) : nullptr;
	UGameInstance* Game = World ? World->GetGameInstance() : nullptr;
	UCheckpointSubsystem* Self = Game ? Game->GetSubsystem<UCheckpointSubsystem>() : nullptr;
	if (!Self || !Player || Player->IsDead() || IsFightOn(World))
	{
		return false;
	}

	// Where he stands, facing his way; yaw only.
	Self->SaveCheckpoint(Player, FTransform(FRotator(0.0f, Player->GetActorRotation().Yaw, 0.0f), Player->GetActorLocation()));
	UGameMessageSubsystem::ShowGameMessage(World, NSLOCTEXT("Checkpoint", "Reached", "Checkpoint"));
	return true;
}

bool UCheckpointSubsystem::IsFightOn(const UWorld* World)
{
	for (TActorIterator<AEncounterTrigger> It(World); It; ++It)
	{
		if (It->IsFighting())
		{
			return true;
		}
	}
	return false;
}

void UCheckpointSubsystem::Clear()
{
	Saved = FPlayerCheckpoint();
	bHasCheckpoint = false;
	LevelPackage = NAME_None;
	LevelState.Reset();
}
