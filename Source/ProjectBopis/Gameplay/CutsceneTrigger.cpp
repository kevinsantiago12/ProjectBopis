#include "Gameplay/CutsceneTrigger.h"
#include "Gameplay/CheckpointSubsystem.h"
#include "Gameplay/CutscenePlayerComponent.h"
#include "Gameplay/LevelStartSubsystem.h"
#include "ProjectBopisCharacter.h"
#include "ProjectBopisGameMode.h"
#include "Components/BoxComponent.h"
#include "Components/ArrowComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/BillboardComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "LevelSequence.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"
#include "Kismet/GameplayStatics.h"

ACutsceneTrigger::ACutsceneTrigger()
{
	PrimaryActorTick.bCanEverTick = false;

	Volume = CreateDefaultSubobject<UBoxComponent>(TEXT("Volume"));
	Volume->InitBoxExtent(FVector(200.0f, 200.0f, 100.0f));
	Volume->SetCollisionProfileName(TEXT("Trigger"));
	Volume->SetGenerateOverlapEvents(true);
	Volume->SetCanEverAffectNavigation(false);
	Volume->ShapeColor = FColor(200, 90, 255);
	RootComponent = Volume;

	Mark = CreateDefaultSubobject<UArrowComponent>(TEXT("Mark"));
	Mark->SetupAttachment(Volume);
	Mark->ArrowColor = FColor(200, 90, 255);
	Mark->SetHiddenInGame(true);

	CutscenePlayer = CreateDefaultSubobject<UCutscenePlayerComponent>(TEXT("CutscenePlayer"));

	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
	Label->SetupAttachment(Volume);
	Label->SetHorizontalAlignment(EHTA_Center);
	Label->SetWorldSize(24.0f);
	Label->SetTextRenderColor(FColor(200, 90, 255));
	Label->SetHiddenInGame(true);
	Label->bIsEditorOnly = true;

#if WITH_EDITORONLY_DATA
	Icon = CreateEditorOnlyDefaultSubobject<UBillboardComponent>(TEXT("Icon"));
	if (Icon)
	{
		static ConstructorHelpers::FObjectFinderOptional<UTexture2D> SequenceSprite(TEXT("/Engine/EditorResources/S_LevelSequence"));
		Icon->Sprite = SequenceSprite.Get();
		Icon->SetupAttachment(Volume);
		Icon->SetRelativeScale3D(FVector(2.0f));
	}
#endif

	// The player's double, by default. Only its path: nothing loads until BeginPlay.
	DoubleClass = TSoftClassPtr<AActor>(FSoftObjectPath(TEXT("/Game/ThirdPerson/Blueprints/CC/BP_Player_Cutscene.BP_Player_Cutscene_C")));
}

void ACutsceneTrigger::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

#if WITH_EDITOR
	// Above the box, whatever its size: what it plays, and when.
	Label->SetRelativeLocation(FVector(0.0f, 0.0f, Volume->GetUnscaledBoxExtent().Z + 40.0f));
	Label->SetText(FText::FromString(FString::Printf(TEXT("CUTSCENE%s\n%s"),
		bPlayAtStart ? TEXT(" (at start)") : TEXT(""), Cutscene ? *Cutscene->GetName() : TEXT("none"))));
#endif
}

void ACutsceneTrigger::BeginPlay()
{
	Super::BeginPlay();

	// Played before the checkpoint: not again. What its After list did comes back with those actors.
	if (!UCheckpointSubsystem::RegisterPlaced(this) || bPlayed)
	{
		return;
	}

	// A test start (StartAt, Play From Here) is past the intro: it counts as played, After list and all left alone.
	if (bPlayAtStart && AProjectBopisGameMode::IsTestStart(this))
	{
		bPlayed = true;
		return;
	}

	CutscenePlayer->OnFinished.AddUObject(this, &ACutsceneTrigger::HandleCutsceneFinished);
	if (Cutscene && !DoubleClass.IsNull())
	{
		CutscenePlayer->PrepareDouble(DoubleClass, Mark->GetComponentTransform());
	}

	if (bPlayAtStart)
	{
		FireWhenFadedIn();
		return;
	}
	Volume->OnComponentBeginOverlap.AddDynamic(this, &ACutsceneTrigger::OnVolumeOverlap);

	// A player who starts inside it was in before it listened. Look next frame.
	GetWorldTimerManager().SetTimerForNextTick(this, &ACutsceneTrigger::FireIfPlayerInside);
}

void ACutsceneTrigger::FireWhenFadedIn()
{
	// Behind the level start's black screen: plays as it fades in. Already faded (or no black
	// screen at all): next frame, once the player's surely in.
	ULevelStartSubsystem* LevelStart = GetWorld()->GetSubsystem<ULevelStartSubsystem>();
	if (LevelStart && !LevelStart->HasFadeInStarted())
	{
		LevelStart->OnFadeIn.AddUObject(this, &ACutsceneTrigger::Fire);
	}
	else
	{
		GetWorldTimerManager().SetTimerForNextTick(this, &ACutsceneTrigger::Fire);
	}
}

void ACutsceneTrigger::FireIfPlayerInside()
{
	APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!bPlayed && Player && Volume->IsOverlappingActor(Player))
	{
		FireWhenFadedIn();
	}
}

void ACutsceneTrigger::OnVolumeOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (OtherActor && OtherActor == UGameplayStatics::GetPlayerPawn(this, 0))
	{
		Fire();
	}
}

void ACutsceneTrigger::Fire()
{
	AProjectBopisCharacter* Player = Cast<AProjectBopisCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (bPlayed || !Player || Player->IsDead())
	{
		return;
	}
	if (bCheckpointBefore && !bReplaying)
	{
		bBeforeDue = true;
		UCheckpointSubsystem::SaveAtPlayer(this);
		bBeforeDue = false;
	}
	bReplaying = false;
	bPlayed = true;

	// Without a double of him in it, he stays where he is. The fights it sets off after lend it
	// their tagged enemies.
	if (!CutscenePlayer->Play(Cutscene, Player, PlayerTag, Player->GetActorTransform(), After.TriggersToSetOff))
	{
		HandleCutsceneFinished(Player);
	}
}

void ACutsceneTrigger::RestoreCheckpointState(int32 State)
{
	bPlayed = State == 1 || State == 2;
	// Saved as it ended: no cutscene this time, but its After list runs again, once everyone's begun play.
	if (State == 2)
	{
		GetWorldTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(this, [this]()
		{
			RunAfter(Cast<AProjectBopisCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)));
		}));
	}
	// Saved as it started: it plays again, from the top, as the level fades in. The checkpoint
	// held is this one, so it isn't saved again.
	else if (State == 3)
	{
		bReplaying = true;
		FireWhenFadedIn();
	}
}

void ACutsceneTrigger::HandleCutsceneFinished(AProjectBopisCharacter* Player)
{
	if (After.bCheckpoint)
	{
		bAfterDue = true;
		UCheckpointSubsystem::SaveAtPlayer(this);
		bAfterDue = false;
	}
	RunAfter(Player);
}

void ACutsceneTrigger::RunAfter(AProjectBopisCharacter* Player)
{
	After.Apply();
	OnCutsceneFinished(Player);
}
