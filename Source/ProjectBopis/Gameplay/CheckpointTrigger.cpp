#include "Gameplay/CheckpointTrigger.h"
#include "Gameplay/CheckpointSubsystem.h"
#include "UI/GameMessageSubsystem.h"
#include "ProjectBopisCharacter.h"
#include "Components/BoxComponent.h"
#include "Components/ArrowComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/BillboardComponent.h"
#include "Engine/Texture2D.h"
#include "UObject/ConstructorHelpers.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

ACheckpointTrigger::ACheckpointTrigger()
{
	PrimaryActorTick.bCanEverTick = false;

	Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Box"));
	Box->InitBoxExtent(FVector(200.0f, 200.0f, 150.0f));
	Box->SetCollisionProfileName(TEXT("Trigger"));
	Box->SetGenerateOverlapEvents(true);
	Box->ShapeColor = FColor(80, 180, 255);
	RootComponent = Box;

	// Near the floor of the box: the capsule's centre sits about its half height up.
	RespawnPoint = CreateDefaultSubobject<UArrowComponent>(TEXT("RespawnPoint"));
	RespawnPoint->SetupAttachment(Box);
	RespawnPoint->SetRelativeLocation(FVector(0.0f, 0.0f, -54.0f));
	RespawnPoint->ArrowColor = FColor(80, 180, 255);

	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
	Label->SetupAttachment(Box);
	Label->SetHorizontalAlignment(EHTA_Center);
	Label->SetWorldSize(24.0f);
	Label->SetTextRenderColor(FColor(80, 180, 255));
	Label->SetHiddenInGame(true);
	Label->bIsEditorOnly = true;

#if WITH_EDITORONLY_DATA
	Icon = CreateEditorOnlyDefaultSubobject<UBillboardComponent>(TEXT("Icon"));
	if (Icon)
	{
		static ConstructorHelpers::FObjectFinderOptional<UTexture2D> Sprite(TEXT("/Engine/EditorResources/S_Trigger"));
		Icon->Sprite = Sprite.Get();
		Icon->SetupAttachment(Box);
		Icon->SetRelativeScale3D(FVector(2.0f));
	}
#endif
}

void ACheckpointTrigger::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

#if WITH_EDITOR
	Label->SetRelativeLocation(FVector(0.0f, 0.0f, Box->GetUnscaledBoxExtent().Z + 40.0f));
	Label->SetText(FText::FromString(TEXT("CHECKPOINT")));
#endif
}

void ACheckpointTrigger::BeginPlay()
{
	Super::BeginPlay();

	// Taken before the death this run came back from: not taken again.
	UCheckpointSubsystem::RegisterPlaced(this);

	Box->OnComponentBeginOverlap.AddDynamic(this, &ACheckpointTrigger::OnBoxBeginOverlap);
}

void ACheckpointTrigger::OnBoxBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	// The player himself, not a cutscene's double of him.
	const AProjectBopisCharacter* Player = Cast<AProjectBopisCharacter>(OtherActor);
	if (Player && Player->IsPlayerControlled())
	{
		TakeCheckpoint();
	}
}

void ACheckpointTrigger::TakeCheckpoint()
{
	if (!bTaken && !GetWorldTimerManager().IsTimerActive(RetryTimer))
	{
		TrySave();
	}
}

void ACheckpointTrigger::TrySave()
{
	const AProjectBopisCharacter* Player = Cast<AProjectBopisCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	UGameInstance* Game = GetGameInstance();
	UCheckpointSubsystem* Checkpoints = Game ? Game->GetSubsystem<UCheckpointSubsystem>() : nullptr;
	if (bTaken || !Player || !Checkpoints || Player->IsDead())
	{
		return;
	}

	// Not mid-fight, and not while a cutscene has him out of play: look again shortly.
	if (Player->IsHidden() || UCheckpointSubsystem::IsFightOn(GetWorld()))
	{
		GetWorldTimerManager().SetTimer(RetryTimer, this, &ACheckpointTrigger::TrySave, RetryInterval, false);
		return;
	}

	// Yaw only: a scaled or tilted box mustn't scale or tilt him.
	const FTransform RespawnAt(FRotator(0.0f, RespawnPoint->GetComponentRotation().Yaw, 0.0f),
		RespawnPoint->GetComponentLocation());
	bTaken = true;
	Checkpoints->SaveCheckpoint(Player, RespawnAt);
	UGameMessageSubsystem::ShowGameMessage(this, NSLOCTEXT("Checkpoint", "Reached", "Checkpoint"));
}
