#include "Gameplay/InspectPoint.h"
#include "Gameplay/InteractSubsystem.h"
#include "Gameplay/CutscenePlayerComponent.h"
#include "ProjectBopisCharacter.h"
#include "ProjectBopis.h"
#include "Components/SphereComponent.h"
#include "Components/ArrowComponent.h"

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
	if (UInteractSubsystem* Interactables = GetWorld()->GetSubsystem<UInteractSubsystem>())
	{
		Interactables->Register(this);
	}
	CutscenePlayer->OnFinished.AddUObject(this, &AInspectPoint::HandleCutsceneFinished);
	if (Cutscene && !DoubleClass.IsNull())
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

void AInspectPoint::HandleCutsceneFinished(AProjectBopisCharacter* Player)
{
	After.Apply();
	OnInspected(Player);
}
