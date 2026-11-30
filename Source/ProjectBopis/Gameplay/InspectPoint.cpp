#include "Gameplay/InspectPoint.h"
#include "Gameplay/CheckpointSubsystem.h"
#include "Gameplay/InteractSubsystem.h"
#include "Gameplay/CutscenePlayerComponent.h"
#include "ProjectBopisCharacter.h"
#include "ProjectBopis.h"
#include "Components/SphereComponent.h"
#include "Components/ArrowComponent.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

AInspectPoint::AInspectPoint()
{
	// Only a marker: nothing collides with it, traces pass through it, and it isn't drawn in game.
	Area = CreateDefaultSubobject<USphereComponent>(TEXT("Area"));
	Area->InitSphereRadius(200.0f);
	Area->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Area->SetGenerateOverlapEvents(false);
	Area->SetCanEverAffectNavigation(false);
	Area->SetHiddenInGame(true);
	Area->ShapeColor = FColor(255, 200, 60);
	RootComponent = Area;

	// To start with, 1.2 m short of the thing, facing it.
	Mark = CreateDefaultSubobject<UArrowComponent>(TEXT("Mark"));
	Mark->SetupAttachment(Area);
	Mark->SetRelativeLocation(FVector(-120.0f, 0.0f, 0.0f));
	Mark->ArrowColor = FColor(255, 200, 60);
	Mark->SetHiddenInGame(true);

	CutscenePlayer = CreateDefaultSubobject<UCutscenePlayerComponent>(TEXT("CutscenePlayer"));

	// The player's double, by default. Only its path: nothing loads until BeginPlay.
	DoubleClass = TSoftClassPtr<AActor>(FSoftObjectPath(TEXT("/Game/ThirdPerson/Blueprints/CC/BP_Player_Cutscene.BP_Player_Cutscene_C")));
}

float AInspectPoint::GetInteractRange() const
{
	return Area->GetScaledSphereRadius();
}

void AInspectPoint::BeginPlay()
{
	Super::BeginPlay();
	UCheckpointSubsystem::RegisterPlaced(this);
	if (UInteractSubsystem* Interactables = GetWorld()->GetSubsystem<UInteractSubsystem>())
	{
		Interactables->Register(this);
	}
	CutscenePlayer->OnFinished.AddUObject(this, &AInspectPoint::HandleCutsceneFinished);
	if (Cutscene && !DoubleClass.IsNull() && !bDone)
	{
		CutscenePlayer->PrepareDouble(DoubleClass, Mark->GetComponentTransform());
	}
}

void AInspectPoint::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UInteractSubsystem* Interactables = GetWorld()->GetSubsystem<UInteractSubsystem>())
	{
		Interactables->Unregister(this);
	}
	Super::EndPlay(EndPlayReason);
}

void AInspectPoint::Interact(AProjectBopisCharacter* Player)
{
	if (!Player)
	{
		return;
	}
	bDone = true;
	UE_LOG(LogProjectBopis, Log, TEXT("%s inspected"), *GetName());

	// No cutscene to play: inspected at once. Otherwise when it's over.
	if (!CutscenePlayer->Play(Cutscene, Player, PlayerTag, Mark->GetComponentTransform(), After.TriggersToSetOff))
	{
		HandleCutsceneFinished(Player);
	}
}

void AInspectPoint::RestoreCheckpointState(int32 State)
{
	bDone = State != 0;
	// Saved as it ended: no cutscene this time, but its After list runs again, once everyone's begun play.
	if (State == 2)
	{
		GetWorldTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(this, [this]()
		{
			RunAfter(Cast<AProjectBopisCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)));
		}));
	}
}

void AInspectPoint::HandleCutsceneFinished(AProjectBopisCharacter* Player)
{
	if (After.bCheckpoint)
	{
		bAfterDue = true;
		UCheckpointSubsystem::SaveAtPlayer(this);
		bAfterDue = false;
	}
	RunAfter(Player);
}

void AInspectPoint::RunAfter(AProjectBopisCharacter* Player)
{
	After.Apply();
	OnInspected(Player);
}
