#include "Gameplay/CutscenePlayerComponent.h"
#include "Gameplay/InteractComponent.h"
#include "Gameplay/FocusComponent.h"
#include "Gameplay/LevelStartSubsystem.h"
#include "Gameplay/SwingDoor.h"
#include "Gameplay/EncounterTrigger.h"
#include "Gameplay/EncounterEvent.h"
#include "Gameplay/WalkAroundVolume.h"
#include "Enemies/EnemyBase.h"
#include "ProjectBopisCharacter.h"
#include "ProjectBopis.h"
#include "Weapons/WeaponHolderComponent.h"
#include "Weapons/WeaponBase.h"
#include "UI/PlayerHUDWidget.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Character.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EnhancedInputComponent.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "Camera/PlayerCameraManager.h"
#include "TimerManager.h"

void FCutsceneAftermath::Apply() const
{
	for (AWalkAroundVolume* WalkAround : WalkAroundsToEnd)
	{
		if (WalkAround)
		{
			WalkAround->EndWalkAround(true);
		}
	}
	for (ASwingDoor* Door : DoorsToUnlock)
	{
		if (Door)
		{
			Door->Unlock();
		}
	}
	for (AEncounterTrigger* Trigger : TriggersToEnable)
	{
		if (Trigger)
		{
			Trigger->Enable();
		}
	}
	for (AEncounterTrigger* Trigger : TriggersToSetOff)
	{
		if (Trigger)
		{
			Trigger->Fire();
		}
	}
	for (AEncounterEvent* Event : EventsToStart)
	{
		if (Event)
		{
			Event->StartEvent();
		}
	}
}

UCutscenePlayerComponent::UCutscenePlayerComponent()
{
	// Ticks only with something to watch: the waiting double, then the double in the cutscene.
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UCutscenePlayerComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	// In the cutscene: following the double and the cast. Before it: keeping the waiting double
	// out of sight.
	if (SequencePlayer)
	{
		RecordDouble();
		RecordCast();

		// The last FadeOutTime seconds fade to black.
		if (!bFadingOut && FadeOutTime > 0.0f && SequencePlayer->IsPlaying())
		{
			const float Left = (SequencePlayer->GetEndTime().AsSeconds() - SequencePlayer->GetCurrentTime().AsSeconds())
				/ FMath::Max(SequencePlayer->GetPlayRate(), KINDA_SMALL_NUMBER);
			if (Left <= FadeOutTime)
			{
				bFadingOut = true;
				Fade(0.0f, 1.0f, Left);
			}
		}
	}
	else
	{
		WatchDouble(DeltaTime);
	}
}

void UCutscenePlayerComponent::PrepareDouble(const TSoftClassPtr<AActor>& DoubleClass, const FTransform& Where)
{
	// Loads here, with the level, not with the game module (see AInspectPoint::DoubleClass).
	UClass* LoadedClass = DoubleClass.LoadSynchronous();
	if (!LoadedClass)
	{
		return;
	}

	FActorSpawnParameters Params;
	Params.Owner = GetOwner();
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Double = GetWorld()->SpawnActor<AActor>(LoadedClass, Where.GetLocation(),
		FRotator(0.0f, Where.Rotator().Yaw, 0.0f), Params);
	if (!Double)
	{
		return;
	}

	// Standing on the floor under Where, as the cutscene's own would.
	const FVector From = Where.GetLocation() + FVector(0.0f, 0.0f, 100.0f);
	FHitResult Floor;
	FCollisionQueryParams Query(SCENE_QUERY_STAT(CutsceneDoubleFloor), false, GetOwner());
	Query.AddIgnoredActor(Double);
	if (GetWorld()->LineTraceSingleByChannel(Floor, From, From - FVector(0.0f, 0.0f, 800.0f), ECC_Visibility, Query))
	{
		const ACharacter* AsCharacter = Cast<ACharacter>(Double);
		const float HalfHeight = AsCharacter ? AsCharacter->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 0.0f;
		Double->SetActorLocation(Floor.ImpactPoint + FVector(0.0f, 0.0f, HalfHeight));
	}
	SetDoubleActive(false);

	// Watch it until the Character Customizer has finished with it (see WatchDouble).
	SetComponentTickEnabled(true);
}

bool UCutscenePlayerComponent::Play(ULevelSequence* Sequence, AProjectBopisCharacter* Player, FName PlayerTag,
	const FTransform& NoDoubleReturn, const TArray<TObjectPtr<AEncounterTrigger>>& Fights)
{
	if (!Sequence || !Player)
	{
		return false;
	}
	const TArray<FMovieSceneObjectBindingID>& Doubles = Sequence->FindBindingsByTag(PlayerTag);
	bHasDouble = Doubles.Num() > 0;
	if (bHasDouble)
	{
		DoubleBinding = Doubles[0];
	}
	else
	{
		UE_LOG(LogProjectBopis, Warning, TEXT("%s: %s has no binding tagged %s, so the player comes back where its owner says."),
			*GetOwner()->GetName(), *Sequence->GetName(), *PlayerTag.ToString());
	}

	ALevelSequenceActor* Actor = nullptr;
	SequencePlayer = ULevelSequencePlayer::CreateLevelSequencePlayer(GetWorld(), Sequence,
		FMovieSceneSequencePlaybackSettings(), Actor);
	SequenceActor = Actor;
	if (!SequencePlayer || !SequenceActor)
	{
		SequencePlayer = nullptr;
		return false;
	}

	// The real player sits it out, hidden and out of play; the cutscene has its own double.
	TakenPlayer = Player;
	ReturnWithoutDouble = NoDoubleReturn;
	bHasDoubleEnd = false;
	bEnded = false;
	bFadingOut = false;
	if (APlayerController* Controller = Cast<APlayerController>(Player->GetController()))
	{
		Player->DisableInput(Controller);

		// Interact skips: the owner takes the button while the player's input is off.
		AActor* Host = GetOwner();
		Host->EnableInput(Controller);
		UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(Host->InputComponent);
		if (Input && Player->GetInteractAction() && !bSkipBound)
		{
			Input->BindAction(Player->GetInteractAction(), ETriggerEvent::Started, this, &UCutscenePlayerComponent::Skip);
			bSkipBound = true;
		}
	}
	if (UFocusComponent* Focus = Player->GetFocus())
	{
		Focus->StopFocus();
	}
	if (UInteractComponent* Interaction = Player->GetInteraction())
	{
		Interaction->SetComponentTickEnabled(false);
	}
	bDamageableBefore = Player->CanBeDamaged();
	Player->SetCanBeDamaged(false);
	if (UPlayerHUDWidget* HUD = Player->GetHUD())
	{
		HUD->SetHiddenFor(EHUDHideReason::Cutscene, true);
	}

	// The level's enemies hold while it plays. Holding already, with no cutscene: the level
	// start's black screen is still up.
	if (ULevelStartSubsystem* Holds = GetWorld()->GetSubsystem<ULevelStartSubsystem>())
	{
		bBehindCurtain = Holds->IsHolding() && !Holds->IsCutsceneHolding();
		Holds->SetCutsceneHolding(true);
		bHoldingEnemies = true;
	}

	// The double built ahead takes the place of the sequence's own, already drawn-ready.
	if (Double)
	{
		TArray<AActor*> Ready;
		Ready.Add(Double);
		SequenceActor->SetBindingByTag(PlayerTag, Ready);
	}

	// The fights' tagged enemies play themselves, in place of the sequence's own (already built:
	// a reserve is built asleep at the level start).
	TakeCast(Sequence, PlayerTag, Fights);
	for (const FCutsceneCastMember& Member : CastMembers)
	{
		TArray<AActor*> Actors;
		Actors.Add(Member.Enemy.Get());
		SequenceActor->SetBindingByTag(Member.Tag, Actors);
	}

	SequencePlayer->OnFinished.AddDynamic(this, &UCutscenePlayerComponent::EndCutscene);
	SequencePlayer->OnStop.AddDynamic(this, &UCutscenePlayerComponent::EndCutscene);

	// Following the double, so the player comes back where it finishes.
	SetComponentTickEnabled(true);

	// Play fades to black, then the cutscene starts. Behind the level start's black screen: at once.
	if (bBehindCurtain || FadeOutTime <= 0.0f)
	{
		StartSequence();
	}
	else
	{
		Fade(0.0f, 1.0f, FadeOutTime);
		GetWorld()->GetTimerManager().SetTimer(FadeTimer, this, &UCutscenePlayerComponent::StartSequence, FadeOutTime, false);
	}
	return true;
}

void UCutscenePlayerComponent::StartSequence()
{
	AProjectBopisCharacter* Player = TakenPlayer.Get();
	if (!SequencePlayer || bEnded || !Player)
	{
		return;
	}
	SetPlayerHidden(Player, true);
	if (Double)
	{
		SetDoubleActive(true);
	}
	SequencePlayer->Play();

	// The level start's black screen fades this first shot up itself.
	if (!bBehindCurtain)
	{
		Fade(1.0f, 0.0f, FadeInTime);
	}
}

void UCutscenePlayerComponent::Fade(float From, float To, float Time) const
{
	const AProjectBopisCharacter* Player = TakenPlayer.Get();
	const APlayerController* Controller = Player ? Cast<APlayerController>(Player->GetController()) : nullptr;
	APlayerCameraManager* Camera = Controller ? Controller->PlayerCameraManager.Get() : nullptr;
	if (!Camera)
	{
		return;
	}
	if (Time > 0.0f)
	{
		Camera->StartCameraFade(From, To, Time, FLinearColor::Black, false, To > 0.0f);
	}
	else if (To > 0.0f)
	{
		Camera->SetManualCameraFade(To, FLinearColor::Black, false);
	}
	else
	{
		Camera->StopCameraFade();
	}
}

void UCutscenePlayerComponent::WatchDouble(float DeltaSeconds)
{
	DoubleWatchTime += DeltaSeconds;
	if (Double && !Double->IsHidden())
	{
		// Its clothes and hair are in: back out of sight, and no more watching.
		SetDoubleActive(false);
		SetComponentTickEnabled(false);
		return;
	}
	if (DoubleWatchTime > 30.0f)
	{
		SetComponentTickEnabled(false);
	}
}

void UCutscenePlayerComponent::RecordDouble()
{
	if (!bHasDouble || !SequencePlayer)
	{
		return;
	}
	for (UObject* Bound : SequencePlayer->GetBoundObjects(DoubleBinding))
	{
		if (const AActor* BoundActor = Cast<AActor>(Bound))
		{
			DoubleEnd = BoundActor->GetActorTransform();
			bHasDoubleEnd = true;
			return;
		}
	}
}

void UCutscenePlayerComponent::Skip()
{
	if (!SequencePlayer || !SequencePlayer->IsPlaying())
	{
		return;
	}
	// To its last frame first, so the double and the cast stand where the cutscene would have
	// left them.
	const FQualifiedFrameTime End = SequencePlayer->GetEndTime();
	SequencePlayer->SetPlaybackPosition(FMovieSceneSequencePlaybackParams(
		FFrameTime(End.Time.FrameNumber - 1), EUpdatePositionMethod::Jump));
	RecordDouble();
	RecordCast();
	SequencePlayer->Stop();
}

void UCutscenePlayerComponent::EndCutscene()
{
	// Finishing and stopping can both report in; once is enough.
	if (bEnded)
	{
		return;
	}
	bEnded = true;
	SetComponentTickEnabled(false);
	GetWorld()->GetTimerManager().ClearTimer(FadeTimer);

	if (SequenceActor)
	{
		// Not destroyed from inside its own player's callback: it goes a moment later.
		SequenceActor->SetLifeSpan(0.5f);
	}

	// Its part is over.
	if (Double)
	{
		SetDoubleActive(false);
		Double->SetLifeSpan(0.5f);
		Double = nullptr;
	}

	AProjectBopisCharacter* Player = TakenPlayer.Get();
	if (Player)
	{
		// Back where the double finished (without one, where the owner said), facing the same way.
		FVector Where = ReturnWithoutDouble.GetLocation();
		Where.Z = Player->GetActorLocation().Z;
		float Yaw = ReturnWithoutDouble.Rotator().Yaw;
		if (bHasDoubleEnd)
		{
			Where = DoubleEnd.GetLocation();
			Yaw = DoubleEnd.Rotator().Yaw;
		}
		Player->SetActorLocationAndRotation(Where, FRotator(0.0f, Yaw, 0.0f), false, nullptr, ETeleportType::TeleportPhysics);

		SetPlayerHidden(Player, false);

		// Back into play from black: the cutscene's own fade-out, or a skip's cut.
		Fade(1.0f, 0.0f, FadeInTime);
		if (UPlayerHUDWidget* HUD = Player->GetHUD())
		{
			HUD->SetHiddenFor(EHUDHideReason::Cutscene, false);
		}
		Player->SetCanBeDamaged(bDamageableBefore);
		if (UInteractComponent* Interaction = Player->GetInteraction())
		{
			Interaction->SetComponentTickEnabled(true);
		}
		if (APlayerController* Controller = Cast<APlayerController>(Player->GetController()))
		{
			GetOwner()->DisableInput(Controller);
			// The camera comes back behind him.
			Controller->SetControlRotation(FRotator(0.0f, Yaw, 0.0f));
			Player->EnableInput(Controller);
		}
	}

	// The cast stands where the cutscene left them, ready for their fights (the owner sets them off).
	ReleaseCast();

	// The enemies carry on.
	if (bHoldingEnemies)
	{
		bHoldingEnemies = false;
		if (ULevelStartSubsystem* Holds = GetWorld()->GetSubsystem<ULevelStartSubsystem>())
		{
			Holds->SetCutsceneHolding(false);
		}
	}
	OnFinished.Broadcast(Player);
}

void UCutscenePlayerComponent::SetDoubleActive(bool bActive) const
{
	Double->SetActorHiddenInGame(!bActive);
	Double->SetActorTickEnabled(bActive);
	TArray<USkeletalMeshComponent*> Meshes;
	Double->GetComponents(Meshes);
	for (USkeletalMeshComponent* Mesh : Meshes)
	{
		Mesh->SetComponentTickEnabled(bActive);
	}
}

void UCutscenePlayerComponent::SetPlayerHidden(AProjectBopisCharacter* Player, bool bHide) const
{
	Player->SetActorHiddenInGame(bHide);
	const UWeaponHolderComponent* Holder = Player->GetWeaponHolder();
	if (AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr)
	{
		Weapon->SetActorHiddenInGame(bHide || Holder->IsHolstered());
	}
}

void UCutscenePlayerComponent::TakeCast(ULevelSequence* Sequence, FName PlayerTag,
	const TArray<TObjectPtr<AEncounterTrigger>>& Fights)
{
	CastMembers.Reset();
	for (AEncounterTrigger* Encounter : Fights)
	{
		if (!Encounter)
		{
			continue;
		}
		TArray<TPair<FName, AEnemyBase*>> Tagged;
		Encounter->GetTaggedEnemies(Tagged);
		for (const TPair<FName, AEnemyBase*>& Each : Tagged)
		{
			// A part for it in the sequence, and one enemy to a part (the first with its tag).
			const bool bTaken = CastMembers.ContainsByPredicate([&Each](const FCutsceneCastMember& Taken)
				{
					return Taken.Tag == Each.Key || Taken.Enemy.Get() == Each.Value;
				});
			if (!Each.Value || Each.Key == PlayerTag || bTaken || Sequence->FindBindingsByTag(Each.Key).Num() == 0)
			{
				continue;
			}
			FCutsceneCastMember& Member = CastMembers.AddDefaulted_GetRef();
			Member.Tag = Each.Key;
			Member.Enemy = Each.Value;
			Member.Encounter = Encounter;
			Each.Value->BeginCutscenePuppet();
		}
	}
}

void UCutscenePlayerComponent::RecordCast()
{
	// The enemy is what the sequence moves, so where it stands is where the cutscene has it.
	for (FCutsceneCastMember& Member : CastMembers)
	{
		if (const AEnemyBase* Enemy = Member.Enemy.Get())
		{
			Member.End = Enemy->GetActorTransform();
			Member.bHasEnd = true;
		}
	}
}

void UCutscenePlayerComponent::ReleaseCast()
{
	for (const FCutsceneCastMember& Member : CastMembers)
	{
		AEnemyBase* Enemy = Member.Enemy.Get();
		if (!Enemy)
		{
			continue;
		}
		// Upright, facing the way it last faced (the sequence may have put it back where it was).
		const FTransform Last = Member.bHasEnd ? Member.End : Enemy->GetActorTransform();
		const FTransform Where(FRotator(0.0f, Last.Rotator().Yaw, 0.0f), Last.GetLocation());
		Enemy->EndCutscenePuppet(Where);
		if (AEncounterTrigger* Encounter = Member.Encounter.Get())
		{
			Encounter->HandOver(Enemy, Where);
		}
	}
	CastMembers.Reset();
}
