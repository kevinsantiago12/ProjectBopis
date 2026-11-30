// Copyright Epic Games, Inc. All Rights Reserved.

#include "Gameplay/WalkAroundVolume.h"
#include "Gameplay/CheckpointSubsystem.h"
#include "ProjectBopisCharacter.h"
#include "Components/BoxComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/BillboardComponent.h"
#include "Engine/Texture2D.h"
#include "UObject/ConstructorHelpers.h"
#include "Kismet/GameplayStatics.h"

AWalkAroundVolume::AWalkAroundVolume()
{
	PrimaryActorTick.bCanEverTick = false;

	Volume = CreateDefaultSubobject<UBoxComponent>(TEXT("Volume"));
	Volume->InitBoxExtent(FVector(500.0f, 500.0f, 200.0f));
	Volume->SetCollisionProfileName(TEXT("Trigger"));
	Volume->SetGenerateOverlapEvents(true);
	Volume->ShapeColor = FColor(120, 220, 120);
	RootComponent = Volume;

	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
	Label->SetupAttachment(Volume);
	Label->SetHorizontalAlignment(EHTA_Center);
	Label->SetWorldSize(24.0f);
	Label->SetTextRenderColor(FColor(120, 220, 120));
	Label->SetHiddenInGame(true);
	Label->bIsEditorOnly = true;

#if WITH_EDITORONLY_DATA
	Icon = CreateEditorOnlyDefaultSubobject<UBillboardComponent>(TEXT("Icon"));
	if (Icon)
	{
		static ConstructorHelpers::FObjectFinderOptional<UTexture2D> Sprite(TEXT("/Engine/EditorResources/S_Trigger"));
		Icon->Sprite = Sprite.Get();
		Icon->SetupAttachment(Volume);
		Icon->SetRelativeScale3D(FVector(2.0f));
	}
#endif
}

void AWalkAroundVolume::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

#if WITH_EDITOR
	Label->SetRelativeLocation(FVector(0.0f, 0.0f, Volume->GetUnscaledBoxExtent().Z + 40.0f));
	Label->SetText(FText::FromString(bBlockAtStart ? TEXT("WALK-AROUND (from start)") : TEXT("WALK-AROUND")));
#endif
}

void AWalkAroundVolume::BeginPlay()
{
	Super::BeginPlay();
	UCheckpointSubsystem::RegisterPlaced(this);

	Volume->OnComponentBeginOverlap.AddDynamic(this, &AWalkAroundVolume::OnVolumeBeginOverlap);
	Volume->OnComponentEndOverlap.AddDynamic(this, &AWalkAroundVolume::OnVolumeEndOverlap);

	// Already inside (spawned there), or the level opens as a walk-around: blocked from the first
	// frame. A player spawned after this runs is caught by his first overlap instead.
	// The overlap list may not be filled yet this early, so the box is also checked by hand.
	AProjectBopisCharacter* Player = Cast<AProjectBopisCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (Player)
	{
		const FVector InBox = Volume->GetComponentTransform().InverseTransformPosition(Player->GetActorLocation());
		const FVector Extent = Volume->GetUnscaledBoxExtent();
		const bool bInside = Volume->IsOverlappingActor(Player) || FBox(-Extent, Extent).IsInsideOrOn(InBox);
		if (bBlockAtStart || bInside)
		{
			Hold(Player);
		}
	}
}

void AWalkAroundVolume::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Only a box removed mid-level lets go; at the level's end the player goes with it.
	if (EndPlayReason == EEndPlayReason::Destroyed)
	{
		Release();
	}
	Super::EndPlay(EndPlayReason);
}

void AWalkAroundVolume::OnVolumeBeginOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (OtherActor && OtherActor == UGameplayStatics::GetPlayerPawn(this, 0))
	{
		Hold(Cast<AProjectBopisCharacter>(OtherActor));
	}
}

void AWalkAroundVolume::OnVolumeEndOverlap(UPrimitiveComponent* OverlappedComponent, AActor* OtherActor,
	UPrimitiveComponent* OtherComp, int32 OtherBodyIndex)
{
	if (OtherActor && OtherActor == HeldPlayer.Get())
	{
		Release();
	}
}

void AWalkAroundVolume::EndWalkAround(bool bGunInHand)
{
	bEnded = true;
	Release(bGunInHand);
}

void AWalkAroundVolume::Hold(AProjectBopisCharacter* Player)
{
	// One block per box, however many times he walks in or the start check and his first overlap
	// both see him.
	if (bEnded || !Player || HeldPlayer.IsValid())
	{
		return;
	}
	HeldPlayer = Player;
	Player->BlockCombat();
}

void AWalkAroundVolume::Release(bool bGunInHand)
{
	if (AProjectBopisCharacter* Player = HeldPlayer.Get())
	{
		Player->UnblockCombat(bGunInHand);
	}
	HeldPlayer.Reset();
}
