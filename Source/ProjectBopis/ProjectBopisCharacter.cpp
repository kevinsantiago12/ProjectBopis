// Copyright Epic Games, Inc. All Rights Reserved.

#include "ProjectBopisCharacter.h"
#include "Gameplay/FocusComponent.h"
#include "Gameplay/ShootdodgeComponent.h"
#include "Gameplay/RollComponent.h"
#include "Gameplay/GamepadAimComponent.h"
#include "Gameplay/KillCamComponent.h"
#include "Gameplay/InteractComponent.h"
#include "Components/PostProcessComponent.h"
#include "Weapons/WeaponHolderComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EnhancedInputComponent.h"
#include "InputActionValue.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProjectBopis.h"
#include "Blueprint/UserWidget.h"
#include "UI/PlayerHUDWidget.h"
#include "UI/WeaponWheelWidget.h"
#include "Weapons/WeaponBase.h"
#include "Weapons/Grenade.h"
#include "Gameplay/HealthComponent.h"
#include "Gameplay/LevelTravelSubsystem.h"
#include "Gameplay/CheckpointSubsystem.h"
#include "Gameplay/MeleeDamageType.h"
#include "Engine/DamageEvents.h"
#include "Engine/OverlapResult.h"
#include "Engine/Engine.h"
#include "BopisGameUserSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Camera/CameraShakeBase.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Materials/MaterialInstanceDynamic.h"

AProjectBopisCharacter::AProjectBopisCharacter()
{
	// Capsule, weapon holder and tick come from ABopisCharacterBase.
	Focus =CreateDefaultSubobject<UFocusComponent>(TEXT("Focus"));
	WeaponWheelClass = UWeaponWheelWidget::StaticClass();
	Shootdodge = CreateDefaultSubobject<UShootdodgeComponent>(TEXT("Shootdodge"));
	Roll = CreateDefaultSubobject<URollComponent>(TEXT("Roll"));
	GamepadAim = CreateDefaultSubobject<UGamepadAimComponent>(TEXT("GamepadAim"));
	KillCam = CreateDefaultSubobject<UKillCamComponent>(TEXT("KillCam"));
	Interaction = CreateDefaultSubobject<UInteractComponent>(TEXT("Interaction"));

	// The player never staggers: being rooted mid-fight (or mid-dive) is no fun. Hits stay
	// light reactions.
	StaggerDuration = 0.0f;

	// Enemies' hits can land on the head (rarely — see AEnemyBase::HitBoneWeights), but the
	// player takes it at normal damage: a stray round shouldn't be an instant death.
	BoneDamageMultipliers.Remove(TEXT("head"));

	FocusPostProcess = CreateDefaultSubobject<UPostProcessComponent>(TEXT("FocusPostProcess"));
	FocusPostProcess->SetupAttachment(RootComponent);
	FocusPostProcess->bUnbound = true;
	FocusPostProcess->BlendWeight = 0.0f;

	// Default look — tweak on the Blueprint.
	FPostProcessSettings& Look = FocusPostProcess->Settings;
	Look.bOverride_ColorSaturation = true;
	Look.ColorSaturation = FVector4(0.5f, 0.5f, 0.5f, 1.0f);
	Look.bOverride_VignetteIntensity = true;
	Look.VignetteIntensity = 0.8f;
	Look.bOverride_SceneFringeIntensity = true;
	Look.SceneFringeIntensity = 1.5f;

	// Rotation model, set explicitly rather than inherited — Step 2 of the third-person
	// conversion toggles this pair at runtime. For now the character faces control
	// rotation, which keeps actor-forward and camera-forward identical so the existing
	// DoMove stays correct.
	bUseControllerRotationYaw = true;
	bUseControllerRotationPitch = false;
	bUseControllerRotationRoll = false;
	GetCharacterMovement()->bOrientRotationToMovement = false;

	// The boom owns the control rotation; the camera just rides its far end. Setting
	// bUsePawnControlRotation on both would apply the rotation twice.
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Camera Boom"));
	CameraBoom->SetupAttachment(GetCapsuleComponent());
	CameraBoom->SetRelativeLocation(FVector(0.0f, 0.0f, 70.0f));
	CameraBoom->TargetArmLength = 300.0f;
	CameraBoom->SocketOffset = FVector(0.0f, 50.0f, 0.0f);
	CameraBoom->bUsePawnControlRotation = true;
	CameraBoom->bDoCollisionTest = true;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("Follow Camera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	// The body is now the only mesh, and everyone sees it.
	GetMesh()->SetOwnerNoSee(false);

	// Configure character movement
	GetCharacterMovement()->BrakingDecelerationFalling = 1500.0f;
	GetCharacterMovement()->AirControl = 0.5f;
	GetCharacterMovement()->MaxWalkSpeedCrouched = CrouchedSpeed;

	// Walking into a loose prop pushes it along at about walking pace, no faster
	// (user 2026-11-07: "the chairs go flying when you walk to them. cap their velocity").
	// The engine default pushes with 750000 whatever the mass: a 2.5 kg chair gained ~50 m/s a frame.
	// Scaled to mass, these become speeds: 150 cm/s at first touch, then +1200 cm/s² while you keep
	// walking into it, until it outruns you and the contact ends.
	GetCharacterMovement()->bPushForceScaledToMass = true;
	GetCharacterMovement()->InitialPushForceFactor = 150.0f;
	GetCharacterMovement()->PushForceFactor = 1200.0f;
}

void AProjectBopisCharacter::BeginPlay()
{
	Super::BeginPlay();

	CampAnchor = GetActorLocation();

	DefaultFOV = FollowCamera->FieldOfView;

	// The hit pulse rides on the camera's own post-process: FocusComponent finds the character's
	// post-process component by class, so a second one would confuse it.
	if (HitPulseMaterial)
	{
		HitPulseInstance = UMaterialInstanceDynamic::Create(HitPulseMaterial, this);
		HitPulseInstance->SetScalarParameterValue(TEXT("Intensity"), 0.0f);
		HitPulseInstance->SetVectorParameterValue(TEXT("PulseColor"), FLinearColor(DamageFlashRed, 0.0f, 0.0f));
		FollowCamera->PostProcessSettings.AddBlendable(HitPulseInstance, 0.0f);
	}

	BoomBaseHeight = CameraBoom->GetRelativeLocation().Z;
	CurrentCameraOffset = HipSocketOffset;
	DefaultCapsuleHalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();

	// Explicit rather than relying on constructor defaults, so the runtime path
	// is exercised from frame one instead of only after the first aim.
	ApplyMovementStance(EMovementStance::FreeRun);

	if (IsLocallyControlled() && HUDWidgetClass)
	{
		HUD = CreateWidget<UPlayerHUDWidget>(GetWorld(), HUDWidgetClass);
		if (HUD)
		{
			HUD->AddToViewport();

			// A walk-around that held the player before the HUD existed: out from the first frame.
			if (IsCombatBlocked())
			{
				HUD->SetHiddenFor(EHUDHideReason::WalkAround, true, true);
			}
		}
	}

	// Grenades share the ammo pool, capped by the holder's MaxAmmoByType.
	if (UWeaponHolderComponent* Holder = GetWeaponHolder(); Holder && StartingGrenades > 0)
	{
		Holder->AddAmmo(EAmmoType::Grenade, StartingGrenades);
	}

	// First aid shares the pool too.
	if (UWeaponHolderComponent* Holder = GetWeaponHolder(); Holder && StartingFirstAidKits > 0)
	{
		Holder->AddAmmo(EAmmoType::FirstAid, StartingFirstAidKits);
	}

	// Back from a death at a checkpoint: what he had there, in place of the starting loadout.
	if (IsLocallyControlled())
	{
		UGameInstance* Game = GetGameInstance();
		UCheckpointSubsystem* Checkpoints = Game ? Game->GetSubsystem<UCheckpointSubsystem>() : nullptr;
		if (const FPlayerCheckpoint* Saved = Checkpoints ? Checkpoints->GetRestore(GetWorld()) : nullptr)
		{
			ApplyCheckpoint(*Saved);
		}
	}
}

void AProjectBopisCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{	
	// Set up action bindings
	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// Jumping
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Started, this, &AProjectBopisCharacter::DoJumpStart);
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Completed, this, &AProjectBopisCharacter::DoJumpEnd);

		//Firing
		EnhancedInputComponent->BindAction(FireAction, ETriggerEvent::Started, this,
			&AProjectBopisCharacter::DoFire);

		EnhancedInputComponent->BindAction(FireAction, ETriggerEvent::Triggered, this,
			&AProjectBopisCharacter::DoFireHeld);

		EnhancedInputComponent->BindAction(FireAction, ETriggerEvent::Completed, this,
			&AProjectBopisCharacter::DoFireReleased);

		// Moving
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AProjectBopisCharacter::MoveInput);

		// Looking/Aiming
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &AProjectBopisCharacter::StickLookInput);
		EnhancedInputComponent->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &AProjectBopisCharacter::LookInput);

		EnhancedInputComponent->BindAction(AimAction, ETriggerEvent::Started, this, &AProjectBopisCharacter::DoAimStart);
		EnhancedInputComponent->BindAction(AimAction, ETriggerEvent::Completed, this, &AProjectBopisCharacter::DoAimEnd);

		// Reloading
		EnhancedInputComponent->BindAction(ReloadAction, ETriggerEvent::Started, this,
			&AProjectBopisCharacter::DoReload);

		// Crouching — both edges bound; bCrouchIsToggle decides what they mean.
		EnhancedInputComponent->BindAction(CrouchAction, ETriggerEvent::Started, this,
			&AProjectBopisCharacter::DoCrouchStart);

		EnhancedInputComponent->BindAction(CrouchAction, ETriggerEvent::Completed, this,
			&AProjectBopisCharacter::DoCrouchEnd);

		// Weapon slots — each key passes its own slot number along with the event.
		for (int32 Index = 0; Index < WeaponSlotActions.Num(); ++Index)
		{
			if (WeaponSlotActions[Index])
			{
				EnhancedInputComponent->BindAction(WeaponSlotActions[Index], ETriggerEvent::Started, this,
					&AProjectBopisCharacter::DoSelectWeaponSlot, Index + 1);
			}
		}

		// Bullet time
		EnhancedInputComponent->BindAction(FocusAction, ETriggerEvent::Started, this,
			&AProjectBopisCharacter::DoToggleFocus);

		EnhancedInputComponent->BindAction(ShootdodgeAction, ETriggerEvent::Started, this,
			&AProjectBopisCharacter::DoShootdodge);

		EnhancedInputComponent->BindAction(RollAction, ETriggerEvent::Started, this,
			&AProjectBopisCharacter::DoRoll);

		if (GrenadeAction)
		{
			EnhancedInputComponent->BindAction(GrenadeAction, ETriggerEvent::Started, this,
				&AProjectBopisCharacter::DoQuickAction);
		}

		if (HealAction)
		{
			EnhancedInputComponent->BindAction(HealAction, ETriggerEvent::Started, this,
				&AProjectBopisCharacter::DoHeal);
		}

		if (InteractAction)
		{
			EnhancedInputComponent->BindAction(InteractAction, ETriggerEvent::Started, this,
				&AProjectBopisCharacter::DoInteract);
		}

		if (ShoulderSwapAction)
		{
			EnhancedInputComponent->BindAction(ShoulderSwapAction, ETriggerEvent::Started, this,
				&AProjectBopisCharacter::DoShoulderSwap);
		}

		if (WeaponWheelAction)
		{
			EnhancedInputComponent->BindAction(WeaponWheelAction, ETriggerEvent::Started, this,
				&AProjectBopisCharacter::DoWeaponWheelStart);
			EnhancedInputComponent->BindAction(WeaponWheelAction, ETriggerEvent::Completed, this,
				&AProjectBopisCharacter::DoWeaponWheelEnd);
			EnhancedInputComponent->BindAction(WeaponWheelAction, ETriggerEvent::Canceled, this,
				&AProjectBopisCharacter::DoWeaponWheelEnd);
		}

		if (WeaponWheelCycleAction)
		{
			EnhancedInputComponent->BindAction(WeaponWheelCycleAction, ETriggerEvent::Triggered, this,
				&AProjectBopisCharacter::WeaponWheelCycleInput);
		}

	}
	else
	{
		UE_LOG(LogProjectBopis, Error, TEXT("'%s' Failed to find an Enhanced Input Component! This template is built to use the Enhanced Input system. If you intend to use the legacy system, then you will need to update this C++ file."), *GetNameSafe(this));
	}
}


void AProjectBopisCharacter::MoveInput(const FInputActionValue& Value)
{
	// get the Vector2D move axis
	FVector2D MovementVector = Value.Get<FVector2D>();

	// pass the axis values to the move input
	DoMove(MovementVector.X, MovementVector.Y);

}

void AProjectBopisCharacter::LookInput(const FInputActionValue& Value)
{
	GamepadAim->SetUsingGamepad(false);

	// get the Vector2D look axis
	FVector2D LookAxisVector = Value.Get<FVector2D>();

	// The kill cam aims for the player.
	if (IsInKillCam())
	{
		return;
	}

	// While the wheel is up the camera holds still — its slow motion isn't for lining up
	// shots. The held (pad) wheel takes the look input to point round it instead.
	if (IsWeaponWheelOpen())
	{
		if (!WeaponWheel->IsKeyMode())
		{
			WeaponWheel->AddPointerDelta(LookAxisVector);
		}
		return;
	}

	// The player's mouse sensitivity, from Options, and aiming their aim sensitivity on top. Not
	// for the wheel above: it points, it doesn't turn.
	const UBopisGameUserSettings* Settings = UBopisGameUserSettings::Get();
	if (Settings)
	{
		LookAxisVector *= Settings->GetMouseSensitivity();
	}

	// Aiming, the mouse turns slower, as the stick does. Through a zoom slower still, by how much
	// narrower the view is, so the crosshair crosses the view at the same speed.
	if (bIsAiming)
	{
		const float AimSensitivity = Settings ? Settings->GetMouseAimSensitivity() : 1.0f;
		LookAxisVector *= AimSensitivity * MouseAimSpeedScale
			* (DefaultFOV > 0.0f ? FollowCamera->FieldOfView / DefaultFOV : 1.0f);
	}

	// pass the axis values to the aim input
	DoAim(LookAxisVector.X, LookAxisVector.Y);

}

void AProjectBopisCharacter::StickLookInput(const FInputActionValue& Value)
{
	if (IsInKillCam())
	{
		return;
	}

	// A stick reports a direction, not movement: the held wheel takes it as where to point.
	if (IsWeaponWheelOpen())
	{
		if (!WeaponWheel->IsKeyMode())
		{
			WeaponWheel->SetPointerFromStick(Value.Get<FVector2D>());
		}
		return;
	}
	GamepadAim->SetUsingGamepad(true);
	GamepadAim->ApplyStick(Value.Get<FVector2D>(), bIsAiming);
}

void AProjectBopisCharacter::DoAim(float Yaw, float Pitch)
{
	if (GetController())
	{
		// pass the rotation inputs
		AddControllerYawInput(Yaw);
		AddControllerPitchInput(Pitch);
	}
}

void AProjectBopisCharacter::DoMove(float Right, float Forward)
{
	// The kill cam's view is somewhere else: no walking off blind.
	if (!GetController() || IsInKillCam())
	{
		return;
	}

	// Mid-dive the dive owns movement; lying prone, any movement means "get up".
	if (Shootdodge && Shootdodge->IsDodging())
	{
		Shootdodge->NotifyMoveInput();
		return;
	}

	// Knelt after a roll: the slide carries on, input doesn't steer it. Once it's settled, a
	// push past RollInputThreshold stands up and moves off.
	if (bPostRollCrouching)
	{
		const bool bSliding = GetVelocity().Size2D() > PostRollStandSpeed;
		if ((bPostRollCrouchHoldsPosition && bSliding) || !IsPushingStick())
		{
			return;
		}
		bPostRollCrouching = false;
	}

	// Camera-relative in BOTH stances — this is the whole camera-relative model.
	// Only pitch and roll are discarded; yaw defines the movement frame. The
	// stance decides whether the character rotates to face the result, not
	// which direction the input means.
	const FRotator YawRotation(0.0f, GetControlRotation().Yaw, 0.0f);
	const FRotationMatrix RotationMatrix(YawRotation);

	AddMovementInput(RotationMatrix.GetUnitAxis(EAxis::Y), Right);
	AddMovementInput(RotationMatrix.GetUnitAxis(EAxis::X), Forward);
}

void AProjectBopisCharacter::Tick(float DeltaSeconds)
{
	// The base counts down the lowering timer and drives the reload montage.
	Super::Tick(DeltaSeconds);

	SubtitleTimeLeft = FMath::Max(0.0f, SubtitleTimeLeft - DeltaSeconds);

	// Faded markers go, in real time: Focus doesn't make them linger.
	const float RealNow = GetWorld()->GetRealTimeSeconds();
	HitIndicators.RemoveAll([RealNow](const FHitIndicator& Marker) { return RealNow - Marker.StartTime >= Marker.Duration; });

	// The hit pulse fades in real time, so slow motion doesn't hold it.
	if (HitPulseInstance && HitPulse > 0.0f)
	{
		HitPulse = FMath::Max(0.0f, HitPulse - FApp::GetDeltaTime() / HitPulseFadeTime);
		HitPulseInstance->SetScalarParameterValue(TEXT("Intensity"), HitPulse);
	}

	UpdateLowHealth(FApp::GetDeltaTime());

	// On the camera only while there's something to show: at zero it would still cost a
	// full-screen pass every frame. AddBlendable on an existing entry just sets its weight.
	const bool bShowHitPulse = HitPulse > 0.0f || LowHealthLevel > 0.0f;
	if (HitPulseInstance && bShowHitPulse != bHitPulseBlended)
	{
		bHitPulseBlended = bShowHitPulse;
		FollowCamera->PostProcessSettings.AddBlendable(HitPulseInstance, bShowHitPulse ? 1.0f : 0.0f);
	}

	UpdateRecovery(DeltaSeconds);

	// Dead: no stances, crouch or framing any more — just keep the body in view.
	if (IsDead())
	{
		// Counted in real seconds: FApp's delta is the frame's, before any time dilation.
		TimeSinceDeath += FApp::GetDeltaTime();
		if (bDeathSlowMo && TimeSinceDeath >= DeathSlowMoDuration)
		{
			bDeathSlowMo = false;
			Focus->EndFreeFocus();
		}
		if (TimeSinceDeath >= DeathRestartDelay)
		{
			RestartLevel();
			return;
		}

		FollowBodyWithCamera(DeltaSeconds);
		return;
	}

	UpdateCampingHeat(DeltaSeconds);
	if (IsEvadingNow())
	{
		LastEvadingTime = GetWorld()->GetTimeSeconds();
	}
	// A roll carrying a reload: once it's over, the gun is reloaded — if it's still the gun in
	// hand (one picked up mid-roll drops the carried reload).
	if (RollHeldReloadWeapon.IsValid() && !(Roll && Roll->IsRolling()))
	{
		UWeaponHolderComponent* Holder = GetWeaponHolder();
		if (Holder && Holder->GetEquippedWeapon() == RollHeldReloadWeapon.Get() && RollHeldReloadWeapon->Reload())
		{
			RollHeldReloadWeapon->CompleteReloadNow();
		}
		RollHeldReloadWeapon = nullptr;
	}
	UpdateAutoReload(DeltaSeconds);
	UpdateReloadSpeed();
	UpdatePendingThrow(DeltaSeconds);
	UpdateMeleeTurn(DeltaSeconds);
	UpdateCrouch();

	// Crouched in the combat stance, the gun comes up and stays up: facing the camera, ready
	// to fire, without the aim's zoom. On standing it lowers after the usual delay.
	if (bCrouchCombatStance && bIsCrouched && !IsDead())
	{
		TimeUntilWeaponLowered = FMath::Max(TimeUntilWeaponLowered, LowerWeaponDelay);
	}

	UpdateMovementStance();
	UpdateAimTurn(DeltaSeconds);
	UpdateCameraTransition(DeltaSeconds);
}

void AProjectBopisCharacter::AddHitIndicator(const FVector& Source, bool bHit)
{
	if (IsDead() || !(bHit ? bShowHitIndicators : bShowNearMissIndicators))
	{
		return;
	}
	const FVector ToSource = (Source - GetActorLocation()).GetSafeNormal2D();
	if (ToSource.IsNearlyZero())
	{
		return;
	}

	// A near miss from a shooter on screen says nothing new: you can see him.
	const APlayerController* PlayerController = Cast<APlayerController>(GetController());
	if (!bHit && bNearMissOnlyOffScreen && PlayerController && PlayerController->PlayerCameraManager)
	{
		const APlayerCameraManager* Camera = PlayerController->PlayerCameraManager;
		const FVector View = Camera->GetCameraRotation().Vector().GetSafeNormal2D();
		if (FVector::DotProduct(View, ToSource) > FMath::Cos(FMath::DegreesToRadians(Camera->GetFOVAngle() * 0.5f)))
		{
			return;
		}
	}

	// The direction's sector: one marker of each kind per sector.
	const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(ToSource.Y, ToSource.X)) + 180.0f;
	const int32 Sector = FMath::Clamp(FMath::FloorToInt(Yaw / (360.0f / HitIndicatorSectors)), 0, HitIndicatorSectors - 1);
	const float Now = GetWorld()->GetRealTimeSeconds();

	if (bHit)
	{
		// A hit supersedes the grey marker there.
		HitIndicators.RemoveAll([Sector](const FHitIndicator& Marker) { return !Marker.bHit && Marker.Sector == Sector; });
	}
	else
	{
		// Near misses stay quiet: not where a hit shows, not too often, not too many.
		int32 NearMisses = 0;
		for (const FHitIndicator& Marker : HitIndicators)
		{
			if (Marker.Sector == Sector && (Marker.bHit || Now - Marker.StartTime < NearMissIndicatorCooldown))
			{
				return;
			}
			NearMisses += Marker.bHit ? 0 : 1;
		}
		const bool bSectorShown = HitIndicators.ContainsByPredicate(
			[Sector](const FHitIndicator& Marker) { return !Marker.bHit && Marker.Sector == Sector; });
		if (!bSectorShown && NearMisses >= MaxNearMissIndicators)
		{
			return;
		}
	}

	// Refresh the sector's marker, or start one.
	FHitIndicator* Marker = HitIndicators.FindByPredicate(
		[Sector, bHit](const FHitIndicator& Existing) { return Existing.bHit == bHit && Existing.Sector == Sector; });
	if (!Marker)
	{
		Marker = &HitIndicators.AddDefaulted_GetRef();
		Marker->Sector = Sector;
		Marker->bHit = bHit;
	}
	Marker->Source = Source;
	Marker->StartTime = Now;
	Marker->Duration = bHit ? HitIndicatorDuration : NearMissIndicatorDuration;
}

void AProjectBopisCharacter::UpdateAimTurn(float DeltaSeconds)
{
	if (!bTurningToAim)
	{
		return;
	}

	// Turning at a fixed rate the short way round; once there, the camera takes over.
	const float TargetYaw = GetControlRotation().Yaw;
	const float NewYaw = FMath::FixedTurn(GetActorRotation().Yaw, TargetYaw, AimTurnRate * DeltaSeconds);
	SetActorRotation(FRotator(0.0f, NewYaw, 0.0f));
	if (FMath::Abs(FRotator::NormalizeAxis(TargetYaw - NewYaw)) < 0.5f)
	{
		bTurningToAim = false;
		bUseControllerRotationYaw = true;
	}
}

void AProjectBopisCharacter::UpdateCameraTransition(float DeltaSeconds)
{
	if (!CameraBoom || !FollowCamera)
	{
		return;
	}

	// Diving, landing and lying prone get their own framing; getting up eases back to normal.
	const EShootdodgePhase DodgePhase = Shootdodge ? Shootdodge->GetPhase() : EShootdodgePhase::None;
	const bool bDodgeCamera = DodgePhase != EShootdodgePhase::None && DodgePhase != EShootdodgePhase::GettingUp
		&& DodgePhase != EShootdodgePhase::WindUp;

	// Derived from state every frame rather than pushed on aim start/end. A weapon
	// swap mid-aim can't strand the camera, because there's nothing to strand.
	const float TargetArmLength = bDodgeCamera ? ShootdodgeArmLength : (bIsAiming ? AimArmLength : HipArmLength);
	FVector TargetSocketOffset = bDodgeCamera ? ShootdodgeSocketOffset : (bIsAiming ? AimSocketOffset : HipSocketOffset);

	// Over the left shoulder every framing is mirrored sideways; the eased move below carries the
	// camera across. The gun stays in the right hand.
	if (bLeftShoulder)
	{
		TargetSocketOffset.Y = -TargetSocketOffset.Y;
	}

	float TargetFOV = DefaultFOV;
	if (bIsAiming && GetWeaponHolder())
	{
		if (const AWeaponBase* EquippedWeapon = GetWeaponHolder()->GetEquippedWeapon())
		{
			// Magnification stays weapon-specific; the stance and shoulder-in don't.
			if (EquippedWeapon->HasZoom())
			{
				TargetFOV = EquippedWeapon->GetZoomedFOV();
			}
		}
	}

	CameraBoom->TargetArmLength = FMath::FInterpTo(
		CameraBoom->TargetArmLength, TargetArmLength, DeltaSeconds, CameraTransitionSpeed);

	CurrentCameraOffset = FMath::VInterpTo(CurrentCameraOffset, TargetSocketOffset, DeltaSeconds, CameraTransitionSpeed);

	FollowCamera->SetFieldOfView(FMath::FInterpTo(
		FollowCamera->FieldOfView, TargetFOV, DeltaSeconds, CameraTransitionSpeed));

	// Eased part: the optional crouch offset, moving at the same speed as the hip/aim move.
	const float TargetCrouchOffset = (bCrouchCombatStance && bIsCrouched) ? CrouchCameraOffset : 0.0f;
	CurrentCrouchCameraOffset = FMath::FInterpTo(
		CurrentCrouchCameraOffset, TargetCrouchOffset, DeltaSeconds, CameraTransitionSpeed);

	CurrentShootdodgeCameraHeight = FMath::FInterpTo(CurrentShootdodgeCameraHeight,
		bDodgeCamera ? ShootdodgeCameraHeight : 0.0f, DeltaSeconds, CameraTransitionSpeed);

	ApplyCameraHeight();
	ApplyCameraPivot();
}

void AProjectBopisCharacter::ApplyCameraHeight()
{
	// Instant part: crouching shrinks the capsule and lowers its centre by the lost
	// half-height in a single frame, and the boom rides on the capsule — so lift it by
	// the same amount, also in a single frame, or the camera dips and floats back.
	// Derived from the capsule's actual size rather than from crouch callbacks, whose
	// reported adjustments don't always pair up (accumulating them drifted the camera).
	const float CapsuleDrop = DefaultCapsuleHalfHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();

	FVector BoomLocation = CameraBoom->GetRelativeLocation();
	BoomLocation.Z = BoomBaseHeight + CapsuleDrop + CurrentCrouchCameraOffset + CurrentShootdodgeCameraHeight;
	CameraBoom->SetRelativeLocation(BoomLocation);
}

void AProjectBopisCharacter::ApplyCameraPivot()
{
	// The boom tests for walls along the line from its pivot to the camera, and a wall behind
	// pulls the camera in along it. With the sideways offset at the camera's end (SocketOffset)
	// that line starts in the middle of the head, so that's where the camera ended up. Here the
	// offset moves the pivot itself out over the shoulder: in the open the camera sits where it
	// always did, and against a wall it closes in to a tight shot past the head.
	const FVector Pivot = CameraBoom->GetComponentLocation();
	const FVector Offset = FRotationMatrix(GetControlRotation()).TransformVector(CurrentCameraOffset);

	// The shoulder point mustn't be inside a wall itself (a shoulder to a wall, a narrow alley):
	// stop short of whatever's in the way, as the boom does.
	FHitResult Hit;
	const FCollisionQueryParams Params(SCENE_QUERY_STAT(CameraPivot), false, this);
	const float Reach = GetWorld()->SweepSingleByChannel(Hit, Pivot, Pivot + Offset, FQuat::Identity,
		CameraBoom->ProbeChannel, FCollisionShape::MakeSphere(CameraBoom->ProbeSize), Params)
		? Hit.Time : 1.0f;

	CameraBoom->SocketOffset = FVector::ZeroVector;
	CameraBoom->TargetOffset = Offset * Reach;
}

void AProjectBopisCharacter::UpdateBodyHiding(const FVector& CameraLocation)
{
	// The body's collision (the bodies bullets hit) stands in for the body; hair and glasses
	// stick out a little past it, which CameraHideDistance covers. Inside it reads 0.
	FVector Closest;
	const float Gap = GetMesh()->GetClosestPointOnCollision(CameraLocation, Closest);
	const bool bHide = !IsHidden() && Gap >= 0.0f && Gap < CameraHideDistance;
	if (!bHide && !bBodyHiddenFromCamera)
	{
		return;
	}
	bBodyHiddenFromCamera = bHide;

	// Our own meshes (the body and the pieces the Character Customizer adds), and whatever hangs
	// off the body from other actors: the gun in hand, a grenade. Every frame while hidden, so a
	// gun drawn meanwhile hides too. Owner No See hides them from the player's own view only,
	// and nothing else sets it, so no other hiding gets undone.
	TArray<UMeshComponent*> Parts;
	GetComponents(Parts);
	TArray<USceneComponent*> Attached;
	GetMesh()->GetChildrenComponents(true, Attached);
	for (USceneComponent* Part : Attached)
	{
		if (UMeshComponent* Held = Cast<UMeshComponent>(Part); Held && Held->GetOwner() != this)
		{
			Parts.Add(Held);
		}
	}

	for (UMeshComponent* Part : Parts)
	{
		Part->SetOwnerNoSee(bHide);
		// His shadow stays. Not the gun's: a holstered gun is hidden as an actor, and with this
		// set its shadow would show.
		if (Part->GetOwner() == this)
		{
			Part->SetCastHiddenShadow(bHide);
		}
	}
}

void AProjectBopisCharacter::OnStartCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust)
{
	Super::OnStartCrouch(HalfHeightAdjust, ScaledHalfHeightAdjust);
	// The movement component resizes the capsule in its own tick, after ours: follow it now.
	ApplyCameraHeight();
}

void AProjectBopisCharacter::OnEndCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust)
{
	Super::OnEndCrouch(HalfHeightAdjust, ScaledHalfHeightAdjust);
	ApplyCameraHeight();
}

void AProjectBopisCharacter::ApplyMovementStance(EMovementStance NewStance)
{
	CurrentStance = NewStance;

	UCharacterMovementComponent* Movement = GetCharacterMovement();
	if (!Movement)
	{
		return;
	}

	switch (NewStance)
	{
	case EMovementStance::FreeRun:
		// Character turns to face where it's going; camera looks around freely.
		bTurningToAim = false;
		bUseControllerRotationYaw = false;
		Movement->bOrientRotationToMovement = true;
		Movement->RotationRate = FRotator(0.0f, FreeRunRotationRate, 0.0f);
		break;

	case EMovementStance::Aiming:
		// Yaw locked to camera, so movement reads as strafing — after a quick turn to it
		// (UpdateAimTurn) if the body was facing elsewhere.
		Movement->bOrientRotationToMovement = false;
		bTurningToAim = AimTurnRate > 0.0f
			&& FMath::Abs(FRotator::NormalizeAxis(GetControlRotation().Yaw - GetActorRotation().Yaw)) > 1.0f;
		bUseControllerRotationYaw = !bTurningToAim;
		break;

	case EMovementStance::AnimationDriven:
		// Both off: the montage owns rotation. Reachable once the shootdodge lands.
		bTurningToAim = false;
		bUseControllerRotationYaw = false;
		Movement->bOrientRotationToMovement = false;
		break;
	}
}

void AProjectBopisCharacter::UpdateMovementStance()
{
	// Animation-owned rotation is entered and left explicitly; aiming or firing must
	// not pull the character out of a shootdodge mid-dive.
	if (CurrentStance == EMovementStance::AnimationDriven)
	{
		return;
	}

	const EMovementStance DesiredStance = IsWeaponRaised()
		? EMovementStance::Aiming
		: EMovementStance::FreeRun;

	if (DesiredStance != CurrentStance)
	{
		ApplyMovementStance(DesiredStance);
	}

	// Speed follows the aim button, not the stance — hip-fire strafes at full
	// free-run speed. Per frame, since aiming can start while already strafing.
	// In a walk-around he walks.
	if (UCharacterMovementComponent* Movement = GetCharacterMovement())
	{
		Movement->MaxWalkSpeed = IsCombatBlocked() ? WalkAroundSpeed
			: bIsAiming ? AimingSpeed : FreeRunSpeed;
	}
}

void AProjectBopisCharacter::DoJumpStart()
{
	// Winding up for a dive is a commitment: no hopping out of it. Nor out of a roll.
	if (IsWeaponWheelOpen() || IsInKillCam() || (Shootdodge && Shootdodge->IsWindingUp()) || (Roll && Roll->IsRolling()))
	{
		return;
	}

	// pass Jump to the character
	Jump();
}

void AProjectBopisCharacter::DoJumpEnd()
{
	// pass StopJumping to the character
	StopJumping();
}

void AProjectBopisCharacter::DoFire()
{
	PullTrigger(true);
}

void AProjectBopisCharacter::PullTrigger(bool bFreshPull)
{
	if (IsCombatBlocked())
	{
		return;
	}

	// Wheel up from the keyboard: the click is the pick, not a shot.
	if (IsWeaponWheelOpen())
	{
		if (WeaponWheel->IsKeyMode())
		{
			CloseWeaponWheel(true);
			bWheelPickHeld = true;
		}
		return;
	}

	UWeaponHolderComponent* Holder = GetWeaponHolder();
	if (!Holder)
	{
		return;
	}

	// Mid-equip the gun isn't up yet; the trigger waits for the animation (or the silent swap's
	// same time, face-down). Until a strike's blow lands, the gun is being swung, not aimed.
	if (IsEquipAnimating() || IsSilentEquipping() || GetWorldTimerManager().IsTimerActive(MeleeHitTimer))
	{
		return;
	}

	// Once it has landed, a trigger pull cuts the strike's recovery short: the follow-up shot.
	if (ActiveMeleeMontage)
	{
		if (UAnimInstance* AnimInstance = GetMesh()->GetAnimInstance())
		{
			AnimInstance->Montage_Stop(0.1f, ActiveMeleeMontage);
		}
		ActiveMeleeMontage = nullptr;
	}

	// Getting up from a dive leaves you open: the gun stays quiet until you're on your feet.
	// Same while winding up for one — the shooting starts with the leap — and mid-roll or just
	// after (the gun still coming up).
	if ((Shootdodge && (Shootdodge->IsGettingUp() || Shootdodge->IsWindingUp())) || (Roll && Roll->IsBlockingFire()))
	{
		return;
	}

	// A trigger pull from the lowered stance turns the character to the camera (quickly,
	// see AimTurnRate) so it never stays sideways in a free-run pose.
	if (Holder->GetEquippedWeapon())
	{
		TimeUntilWeaponLowered = LowerWeaponDelay;
		UpdateMovementStance();
	}

	// Up against a wall: the gun's down, nothing fires until there's room.
	if (IsWeaponBlocked())
	{
		return;
	}

	// Only a real shot animates. RateLimited and Reloading must stay silent, and
	// Empty is handled by the weapon's own dry-fire sound.
	const EFireResult FireResult = Holder->FireEquippedWeapon(bFreshPull);

	AWeaponBase* EquippedWeapon = Holder->GetEquippedWeapon();
	if (!EquippedWeapon)
	{
		return;
	}

	if (FireResult == EFireResult::Fired)
	{
		PlayFireAnimation(EquippedWeapon);
		NoteCombat();
	}
	else if (FireResult == EFireResult::Empty && EquippedWeapon->ShouldAutoReloadWhenEmpty())
	{
		// Handled here rather than inside the weapon, so the montage and the state
		// change stay together — the weapon has no business knowing about montages.
		DoReload();
	}
}

void AProjectBopisCharacter::DoShootdodge()
{
	if (IsCombatBlocked() || IsWeaponWheelOpen() || IsInKillCam() || (Roll && Roll->IsRolling()) || !Shootdodge)
	{
		return;
	}

	// Mid-dive the key turns the slow motion off instead; the dive carries on at full speed.
	if (Shootdodge->IsDodging())
	{
		Shootdodge->CancelSlowMotion();
		return;
	}
	Shootdodge->TryStart();
}

void AProjectBopisCharacter::DoRoll()
{
	if (!Roll || IsWeaponWheelOpen() || IsInKillCam())
	{
		return;
	}

	// One button for both: pushed past RollInputThreshold, it rolls that way; otherwise it's
	// the crouch key (down, or back up).
	if (!IsPushingStick() || IsCombatBlocked())
	{
		DoCrouchStart();
		return;
	}

	// A roll is the way out of a kneel (or a crouch): up first, then roll.
	bPostRollCrouching = false;
	bCrouchRequested = false;
	if (bIsCrouched)
	{
		UnCrouch();
	}
	if (Roll->TryRoll())
	{
		HoldReloadForRoll();
	}
}

void AProjectBopisCharacter::StartPostRollCrouch()
{
	if (bPostRollCrouch && !IsDead())
	{
		bPostRollCrouching = true;

		// Down now, not on the next UpdateCrouch: the roll is already blending out, and it
		// has to blend into the crouch, not into a standing pose first.
		if (!bIsCrouched)
		{
			Crouch();
		}
	}
}

float AProjectBopisCharacter::GetMovePush() const
{
	const APlayerController* PlayerController = Cast<APlayerController>(GetController());
	const UEnhancedInputLocalPlayerSubsystem* Subsystem = PlayerController
		? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PlayerController->GetLocalPlayer())
		: nullptr;
	const UEnhancedPlayerInput* PlayerInput = Subsystem ? Subsystem->GetPlayerInput() : nullptr;
	return (PlayerInput && MoveAction)
		? FMath::Min(1.0f, PlayerInput->GetActionValue(MoveAction).Get<FVector2D>().Size())
		: 0.0f;
}

float AProjectBopisCharacter::TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent,
	AController* EventInstigator, AActor* DamageCauser)
{
	const float Result = Super::TakeDamage(DamageAmount, DamageEvent, EventInstigator, DamageCauser);

	// Starts the grace in which enemies can't roll another hit.
	if (Result > 0.0f)
	{
		LastHitTakenTime = GetWorld()->GetTimeSeconds();
		NoteCombat();

		// Red marker toward whoever fired it (the shooter's body, else the round itself).
		const APawn* Shooter = EventInstigator ? EventInstigator->GetPawn() : nullptr;
		if (Shooter || DamageCauser)
		{
			AddHitIndicator(Shooter ? Shooter->GetActorLocation() : DamageCauser->GetActorLocation(), true);
		}

		PulseHit(Result);

		// The killing blow has the death's own flash (in Die).
		if (!IsDead())
		{
			UpdateHeavyDamageFlash(Result);
		}
	}

	// The killing blow ragdolled a diving body (in Super): it keeps flying the way it was going.
	if (IsDead() && !DiveDeathVelocity.IsZero())
	{
		GetMesh()->SetAllPhysicsLinearVelocity(DiveDeathVelocity, true);
		DiveDeathVelocity = FVector::ZeroVector;
	}

	return Result;
}

void AProjectBopisCharacter::Die(AController* Killer, const FVector& ShotDirection)
{
	// First, so its hold on the world's speed is gone before the death's slow motion is set.
	if (KillCam)
	{
		KillCam->Stop();
	}

	// Read before Super stops the movement: the dive's state and its speed.
	bDiedMidDive = Shootdodge && Shootdodge->IsBodyDown();
	DiveDeathVelocity = bDiedMidDive ? GetVelocity() : FVector::ZeroVector;
	if (Shootdodge)
	{
		Shootdodge->CancelForDeath();
	}
	if (Roll)
	{
		Roll->Cancel();
	}
	if (IsWeaponWheelOpen())
	{
		// Shut without handing its slow motion back: StopFocus below clears it, and a later
		// click must not end the death's own. Its hold on the world's speed goes now.
		WeaponWheel->Close();
		bWheelOwnsFocus = false;
		if (Focus)
		{
			Focus->ClearTimeDilationOverride();
		}
	}
	if (Focus)
	{
		// Whatever slow motion was running gives way to the death's own.
		Focus->StopFocus();
		if (DeathSlowMoDuration > 0.0f && Focus->BeginFreeFocus())
		{
			UGameplayStatics::SetGlobalTimeDilation(this, DeathTimeDilation);
			bDeathSlowMo = true;
		}
	}
	// After the death's slow motion is set, so the flash's length is judged in it.
	FlashDamage(DeathFlashAlpha, DeathFlashDuration);
	bIsAiming = false;

	Super::Die(Killer, ShotDirection);

	// Look still orbits the camera; nothing else answers, and the body no longer turns with it.
	bUseControllerRotationYaw = false;
	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(InputComponent))
	{
		EnhancedInputComponent->ClearActionEventBindings();
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &AProjectBopisCharacter::LookInput);
		EnhancedInputComponent->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &AProjectBopisCharacter::LookInput);
	}

	TimeSinceDeath = 0.0f;
}

bool AProjectBopisCharacter::PlayDeathAnimation(const FVector& ShotDirection)
{
	return !bDiedMidDive && Super::PlayDeathAnimation(ShotDirection);
}

void AProjectBopisCharacter::UpdateCampingHeat(float DeltaSeconds)
{
	// Moved on from the spot: a new spot starts here, and the time there starts again.
	if (FVector::Dist2D(GetActorLocation(), CampAnchor) > CampRadius)
	{
		CampAnchor = GetActorLocation();
		TimeAtCampAnchor = 0.0f;
	}
	// Evading (a dive or roll, and its linger after): the clock at this spot waits. After
	// that it runs as normal — knelt, crouched or standing.
	if (!IsEvading())
	{
		TimeAtCampAnchor += DeltaSeconds;
	}

	// Heat follows how long they've been here, past the grace; it climbs at that pace and
	// drains at its own once they've gone.
	const float TargetHeat = FMath::Clamp((TimeAtCampAnchor - CampGraceTime) / CampTimeToFullHeat, 0.0f, 1.0f);
	CampingHeat = TargetHeat >= CampingHeat
		? TargetHeat
		: FMath::Max(TargetHeat, CampingHeat - CampHeatDrainPerSecond * DeltaSeconds);
}

bool AProjectBopisCharacter::IsInHitGrace() const
{
	return GetWorld()->GetTimeSeconds() - LastHitTakenTime < HitGraceTime;
}

bool AProjectBopisCharacter::IsEvading() const
{
	// Under way now, or only just over: the effect lingers a while after landing or rolling.
	return IsEvadingNow() || GetWorld()->GetTimeSeconds() - LastEvadingTime < EvadeLingerTime;
}

bool AProjectBopisCharacter::IsEvadingNow() const
{
	// The dive's flight, or a dodge roll.
	return (Shootdodge && Shootdodge->IsAirborne()) || (Roll && Roll->IsRolling());
}

void AProjectBopisCharacter::FollowBodyWithCamera(float DeltaSeconds)
{
	if (!CameraBoom || !GetMesh()->DoesSocketExist(TEXT("pelvis")))
	{
		return;
	}
	const FVector Target = GetMesh()->GetSocketLocation(TEXT("pelvis"));
	CameraBoom->SetWorldLocation(FMath::VInterpTo(CameraBoom->GetComponentLocation(), Target, DeltaSeconds, DeathCameraFollowSpeed));
	ApplyCameraPivot();
}

void AProjectBopisCharacter::RestartLevel()
{
	// A fade to black first. Called every tick once it's time; the subsystem ignores repeats.
	if (UGameInstance* Game = GetGameInstance())
	{
		// A death's reload goes back to the last checkpoint (none yet: from the top, as before).
		if (UCheckpointSubsystem* Checkpoints = Game->GetSubsystem<UCheckpointSubsystem>())
		{
			Checkpoints->RequestRestore();
		}
		if (ULevelTravelSubsystem* Travel = Game->GetSubsystem<ULevelTravelSubsystem>())
		{
			Travel->FadeAndOpenLevel(TSoftObjectPtr<UWorld>(), RestartFadeTime);
		}
	}
}

void AProjectBopisCharacter::FillCheckpoint(FPlayerCheckpoint& Out) const
{
	const UHealthComponent* HealthComp = GetHealthComponent();
	Out.Health = HealthComp ? HealthComp->GetHealth() : 0.0f;
	Out.FocusMeter = Focus ? Focus->GetMeter() : 0.0f;
	if (const UWeaponHolderComponent* Holder = GetWeaponHolder())
	{
		Holder->SaveLoadout(Out.Weapons, Out.EquippedClass, Out.ReserveAmmo);
	}
}

void AProjectBopisCharacter::ApplyCheckpoint(const FPlayerCheckpoint& Saved)
{
	if (UHealthComponent* HealthComp = GetHealthComponent())
	{
		HealthComp->SetHealth(FMath::Max(Saved.Health, HealthComp->GetMaxHealth() * CheckpointMinHealth));
	}
	if (Focus)
	{
		Focus->AddMeter(Saved.FocusMeter - Focus->GetMeter());
	}
	if (UWeaponHolderComponent* Holder = GetWeaponHolder())
	{
		Holder->RestoreLoadout(Saved.Weapons, Saved.EquippedClass, Saved.ReserveAmmo);
	}
}

bool AProjectBopisCharacter::LandsOnTheBody() const
{
	return Shootdodge && Shootdodge->IsAirborne();
}

void AProjectBopisCharacter::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);

	if (Shootdodge)
	{
		Shootdodge->NotifyLanded();
	}
}

void AProjectBopisCharacter::SetAnimationDrivenRotation(bool bAnimationDriven)
{
	ApplyMovementStance(bAnimationDriven ? EMovementStance::AnimationDriven : EMovementStance::FreeRun);
}

void AProjectBopisCharacter::DoToggleFocus()
{
	// The kill cam holds the world's speed itself.
	if (IsCombatBlocked() || IsWeaponWheelOpen() || IsInKillCam())
	{
		return;
	}

	// Mid-dive the key turns the slow motion off (the dive's own, or a Focus it was holding);
	// with none running, it toggles Focus as usual.
	if (Shootdodge && Shootdodge->CancelSlowMotion())
	{
		return;
	}
	if (Focus)
	{
		Focus->Toggle();
	}
}

void AProjectBopisCharacter::DoSelectWeaponSlot(int32 Slot)
{
	// The held (pointer) wheel owns the keys while it's up.
	if (IsCombatBlocked() || (IsWeaponWheelOpen() && !WeaponWheel->IsKeyMode()) || IsInKillCam())
	{
		return;
	}

	// A number key brings the wheel up in key mode and highlights its type; the click equips.
	OpenWeaponWheel(true);
	if (IsWeaponWheelOpen())
	{
		WeaponWheel->SelectType(Slot - 1);
	}
}

void AProjectBopisCharacter::DoSelectWeapon(AWeaponBase* Weapon)
{
	if (IsCombatBlocked() || (Shootdodge && Shootdodge->IsWindingUp()) || (Roll && Roll->IsRolling()))
	{
		return;
	}

	UWeaponHolderComponent* Holder = GetWeaponHolder();
	if (Holder && Weapon && Weapon != Holder->GetEquippedWeapon())
	{
		Holder->EquipWeapon(Weapon);
	}
}

void AProjectBopisCharacter::OpenWeaponWheel(bool bKeyMode)
{
	if (IsCombatBlocked() || IsDead() || IsWeaponWheelOpen() || IsInKillCam())
	{
		return;
	}

	// Made on first use, over the HUD.
	if (!WeaponWheel && WeaponWheelClass)
	{
		WeaponWheel = CreateWidget<UWeaponWheelWidget>(GetWorld(), WeaponWheelClass);
		if (WeaponWheel)
		{
			WeaponWheel->AddToViewport(50);
		}
	}
	if (WeaponWheel)
	{
		WeaponWheel->Open(bKeyMode);

		// Time all but stops while it's open, whatever Focus was doing: a held speed, so the
		// player's own Focus (if on) carries on underneath and its meter waits. The free Focus
		// brings its look and sound with it.
		if (bWeaponWheelSlowMotion && Focus)
		{
			bWheelOwnsFocus = Focus->BeginFreeFocus();
			Focus->SetTimeDilationOverride(WeaponWheelTimeDilation);
		}
	}
}

void AProjectBopisCharacter::CloseWeaponWheel(bool bEquip)
{
	if (!IsWeaponWheelOpen())
	{
		return;
	}

	AWeaponBase* Pick = bEquip ? WeaponWheel->GetHoveredWeapon() : nullptr;

	// Slot 1 picks what G does; the gun in hand stays.
	EQuickAction QuickPick = QuickAction;
	if (bEquip && WeaponWheel->GetHoveredQuickAction(QuickPick))
	{
		QuickAction = QuickPick;
	}

	WeaponWheel->Close();
	if (bWheelOwnsFocus && Focus)
	{
		Focus->EndFreeFocus();
	}
	bWheelOwnsFocus = false;
	// Let go of the world's speed: back to the player's own Focus if it's on, else full speed.
	if (bWeaponWheelSlowMotion && Focus)
	{
		Focus->ClearTimeDilationOverride();
	}
	if (Pick)
	{
		DoSelectWeapon(Pick);
	}
}

void AProjectBopisCharacter::DoWeaponWheelStart()
{
	OpenWeaponWheel(false);
}

void AProjectBopisCharacter::DoWeaponWheelEnd()
{
	// Only the held (pointer) wheel closes on release; the keyboard's waits for the click.
	if (IsWeaponWheelOpen() && !WeaponWheel->IsKeyMode())
	{
		CloseWeaponWheel(true);
	}
}

void AProjectBopisCharacter::WeaponWheelCycleInput(const FInputActionValue& Value)
{
	const float Step = Value.Get<float>();
	if (IsWeaponWheelOpen() && !FMath::IsNearlyZero(Step))
	{
		WeaponWheel->CycleHovered(Step > 0.0f ? 1 : -1);
	}
}

bool AProjectBopisCharacter::IsWeaponWheelOpen() const
{
	return WeaponWheel && WeaponWheel->IsOpen();
}

bool AProjectBopisCharacter::IsInKillCam() const
{
	return KillCam && KillCam->IsPlaying();
}

bool AProjectBopisCharacter::IsSteady() const
{
	return !IsDead() && !IsHidden() && !IsInKillCam()
		&& !(Shootdodge && Shootdodge->IsDodging())
		&& !(Roll && Roll->IsRolling())
		&& GetCharacterMovement()->IsMovingOnGround();
}

void AProjectBopisCharacter::BlockCombat()
{
	++CombatBlocks;
	if (CombatBlocks > 1)
	{
		return;
	}

	// Whatever combat was running ends with the first block: the gun comes down, the wheel
	// closes without picking, and Focus's slow motion stops.
	bIsAiming = false;
	CloseWeaponWheel(false);
	if (Focus)
	{
		Focus->StopFocus();
	}

	// The gun goes away, and a reload in progress with it.
	StopReloadAnimation();
	if (UWeaponHolderComponent* Holder = GetWeaponHolder())
	{
		Holder->SetHolstered(true);
	}
	if (HUD)
	{
		HUD->SetHiddenFor(EHUDHideReason::WalkAround, true);
	}
}

void AProjectBopisCharacter::UnblockCombat(bool bGunInHand)
{
	if (CombatBlocks == 0)
	{
		return; // An unblock with no block to match does nothing.
	}
	--CombatBlocks;

	// The last block let go: the gun's drawn again.
	if (CombatBlocks == 0)
	{
		if (UWeaponHolderComponent* Holder = GetWeaponHolder())
		{
			Holder->SetHolstered(false, !bGunInHand);
		}
		if (HUD)
		{
			HUD->SetHiddenFor(EHUDHideReason::WalkAround, false);
		}
	}
}

void AProjectBopisCharacter::HoldReloadForRoll()
{
	UWeaponHolderComponent* Holder = GetWeaponHolder();
	AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;
	if (!Weapon || !Weapon->IsReloading())
	{
		return;
	}

	// A magazine reload far enough along is done by the time the roll is; a shotgun's shell in
	// progress goes in after it. Both are held and finished at the roll's end; anything else
	// is cancelled.
	const bool bKeep = !Weapon->IsMagazineReload() || Weapon->GetReloadProgress() >= RollReloadKeepFraction;
	Weapon->CancelReload();
	RollHeldReloadWeapon = bKeep ? Weapon : nullptr;
}

void AProjectBopisCharacter::DoReload()
{
	if (IsCombatBlocked() || IsWeaponWheelOpen() || (Roll && Roll->IsRolling()) || IsMeleeing())
	{
		return;
	}

	// Lying prone after a dive, it reloads on the floor; in the air it quick-reloads. The rest
	// of a dive (wind-up, landing, getting up) has no time for it.
	const bool bInAir = Shootdodge && Shootdodge->IsAirborne();
	if (Shootdodge && Shootdodge->IsDodging() && !Shootdodge->IsProne() && !bInAir)
	{
		return;
	}
	const float Speed = GetReloadSpeed();

	// The montage only plays if a reload actually started, so mashing the key on a
	// full magazine does nothing rather than replaying the animation.
	UWeaponHolderComponent* Holder = GetWeaponHolder();
	if (!Holder || !Holder->ReloadEquippedWeapon(Speed))
	{
		return;
	}

	PlayReloadAnimation(Holder->GetEquippedWeapon(), Speed);
}

void AProjectBopisCharacter::DoQuickAction()
{
	if (IsCombatBlocked())
	{
		return;
	}

	if (QuickAction == EQuickAction::Melee)
	{
		DoMelee();
	}
	else
	{
		DoThrowGrenade();
	}
}

void AProjectBopisCharacter::DoThrowGrenade()
{
	if (IsDead() || !GrenadeClass || IsWeaponWheelOpen() || IsInKillCam() || (Roll && Roll->IsRolling()) || IsMeleeing())
	{
		return;
	}

	// Like a reload: standing, prone or in the air, not the dive's wind-up, landing or getting up.
	const bool bInAir = Shootdodge && Shootdodge->IsAirborne();
	if (Shootdodge && Shootdodge->IsDodging() && !Shootdodge->IsProne() && !bInAir)
	{
		return;
	}

	const float Now = GetWorld()->GetTimeSeconds();
	if (Now - LastGrenadeThrowTime < GrenadeThrowCooldown)
	{
		return;
	}

	// Not while the hands are busy with the gun.
	UWeaponHolderComponent* Holder = GetWeaponHolder();
	const AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;
	if (!Holder || IsEquipAnimating() || IsSilentEquipping() || (Weapon && Weapon->IsReloading()))
	{
		return;
	}

	// One from the pool, or there's nothing to throw.
	if (Holder->TakeAmmo(EAmmoType::Grenade, 1) <= 0)
	{
		return;
	}

	LastGrenadeThrowTime = Now;

	// From the lowered stance it turns to the camera first, as a trigger pull does, and the
	// toss waits for it. Already facing (or diving): straight away.
	TimeUntilWeaponLowered = FMath::Max(TimeUntilWeaponLowered, LowerWeaponDelay);
	UpdateMovementStance();
	bThrowPending = true;
	ThrowPendingTime = 0.0f;
	UpdatePendingThrow(0.0f);
}

void AProjectBopisCharacter::DoMelee()
{
	if (IsDead() || IsWeaponWheelOpen() || IsInKillCam() || (Roll && Roll->IsRolling()))
	{
		return;
	}

	// On your feet only: not anywhere in a dive, not in the air.
	if ((Shootdodge && Shootdodge->IsDodging()) || GetCharacterMovement()->IsFalling())
	{
		return;
	}

	const float Now = GetWorld()->GetTimeSeconds();
	if (Now - LastMeleeTime < MeleeCooldown || IsMeleeing() || IsThrowingGrenade())
	{
		return;
	}

	// The gun is what's swung, so not while it's being drawn or reloaded.
	const UWeaponHolderComponent* Holder = GetWeaponHolder();
	const AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;
	UAnimInstance* AnimInstance = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr;
	if (!Weapon || !AnimInstance || IsEquipAnimating() || IsSilentEquipping() || Weapon->IsReloading())
	{
		return;
	}

	LastMeleeTime = Now;
	NoteCombat();

	// The blow that suits the grip.
	const FMeleeStrike* Found = MeleeStrikes.Find(Weapon->GetAnimType());
	const FMeleeStrike& Strike = Found ? *Found : DefaultMeleeStrike;
	ActiveMeleeMontage = Strike.Animation
		? AnimInstance->PlaySlotAnimationAsDynamicMontage(Strike.Animation, MeleeSlotName, 0.1f, 0.15f, MeleePlayRate)
		: nullptr;
	// Your own swing, heard flat like the first-aid sound.
	if (Strike.SwingSound)
	{
		UGameplayStatics::PlaySound2D(this, Strike.SwingSound);
	}

	// The gun comes up and stays up through the strike, so the body squares to the camera...
	const float StrikeLength = ActiveMeleeMontage ? ActiveMeleeMontage->GetPlayLength() / MeleePlayRate : MeleeHitTime;
	TimeUntilWeaponLowered = FMath::Max3(TimeUntilWeaponLowered, LowerWeaponDelay, StrikeLength);
	UpdateMovementStance();

	// ...or, with someone in reach, turns to them instead (UpdateMeleeTurn).
	MeleeTarget = FindMeleeTarget();
	if (MeleeTarget.IsValid() && CurrentStance == EMovementStance::Aiming)
	{
		bTurningToAim = false;
		bUseControllerRotationYaw = false;
		bMeleeTurning = true;
	}

	GetWorldTimerManager().SetTimer(MeleeHitTimer, this, &AProjectBopisCharacter::LandMelee,
		FMath::Max(MeleeHitTime, 0.01f), false);
}

bool AProjectBopisCharacter::IsMeleeing() const
{
	const UAnimInstance* AnimInstance = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr;
	return GetWorldTimerManager().IsTimerActive(MeleeHitTimer)
		|| (ActiveMeleeMontage && AnimInstance && AnimInstance->Montage_IsPlaying(ActiveMeleeMontage));
}

void AProjectBopisCharacter::LandMelee()
{
	if (IsDead())
	{
		return;
	}

	ABopisCharacterBase* Target = MeleeTarget.Get();
	if (!CanStrike(Target))
	{
		Target = FindMeleeTarget();
	}
	if (!Target)
	{
		return;
	}

	// Point damage on MeleeHitBone, so the stagger knocks the chest back, away from us.
	USkeletalMeshComponent* Body = Target->GetMesh();
	const FVector Point = Body->DoesSocketExist(MeleeHitBone) ? Body->GetSocketLocation(MeleeHitBone) : Target->GetActorLocation();
	const FVector Direction = (Point - GetActorLocation()).GetSafeNormal2D();
	FHitResult Hit(Target, Body, Point, -Direction);
	Hit.BoneName = MeleeHitBone;
	UGameplayStatics::ApplyPointDamage(Target, MeleeDamage, Direction, Hit, GetController(), this,
		UMeleeDamageType::StaticClass());

	const UWeaponHolderComponent* Holder = GetWeaponHolder();
	const AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;
	const FMeleeStrike* Found = Weapon ? MeleeStrikes.Find(Weapon->GetAnimType()) : nullptr;
	const FMeleeStrike& Strike = Found ? *Found : DefaultMeleeStrike;
	if (Strike.HitSound)
	{
		UGameplayStatics::PlaySound2D(this, Strike.HitSound);
	}

	if (const APlayerController* PC = Cast<APlayerController>(GetController()); PC && PC->PlayerCameraManager && MeleeHitShake)
	{
		PC->PlayerCameraManager->StartCameraShake(MeleeHitShake);
	}

	// Hit-stop: both bodies all but freeze for a moment, so the blow reads. Per actor, so it
	// doesn't fight Focus's global slow motion.
	if (MeleeHitStopTime > 0.0f)
	{
		CustomTimeDilation = MeleeHitStopDilation;
		Target->CustomTimeDilation = MeleeHitStopDilation;
		HitStopTarget = Target;
		GetWorldTimerManager().SetTimer(HitStopTimer, this, &AProjectBopisCharacter::EndHitStop, MeleeHitStopTime, false);
	}
}

ABopisCharacterBase* AProjectBopisCharacter::FindMeleeTarget() const
{
	TArray<FOverlapResult> Overlaps;
	const FCollisionQueryParams Params(SCENE_QUERY_STAT(MeleeTargets), false, this);
	GetWorld()->OverlapMultiByObjectType(Overlaps, GetActorLocation(), FQuat::Identity,
		FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeSphere(MeleeRange), Params);

	// The one nearest the aim, flat, so an enemy on a step still counts.
	const FVector Aim = GetControlRotation().Vector().GetSafeNormal2D();
	ABopisCharacterBase* Best = nullptr;
	float BestDot = FMath::Cos(FMath::DegreesToRadians(MeleeConeAngle));
	for (const FOverlapResult& Overlap : Overlaps)
	{
		ABopisCharacterBase* Candidate = Cast<ABopisCharacterBase>(Overlap.GetActor());
		if (!CanStrike(Candidate))
		{
			continue;
		}

		const float Dot = FVector::DotProduct(Aim, (Candidate->GetActorLocation() - GetActorLocation()).GetSafeNormal2D());
		if (Dot >= BestDot)
		{
			Best = Candidate;
			BestDot = Dot;
		}
	}
	return Best;
}

bool AProjectBopisCharacter::CanStrike(const ABopisCharacterBase* Target) const
{
	if (!Target || Target == this || Target->IsDead())
	{
		return false;
	}

	const float Reach = MeleeRange + Target->GetCapsuleComponent()->GetScaledCapsuleRadius();
	if (FVector::DistSquared(GetActorLocation(), Target->GetActorLocation()) > FMath::Square(Reach))
	{
		return false;
	}

	// Nothing solid in between. Both guns are left out of it: they'd always be in the way.
	TArray<AActor*> Attached;
	GetAttachedActors(Attached);
	Target->GetAttachedActors(Attached, false);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(MeleeSight), false, this);
	Params.AddIgnoredActor(Target);
	Params.AddIgnoredActors(Attached);
	return !GetWorld()->LineTraceTestByChannel(GetActorLocation(), Target->GetActorLocation(), ECC_Visibility, Params);
}

void AProjectBopisCharacter::UpdateMeleeTurn(float DeltaSeconds)
{
	if (!bMeleeTurning)
	{
		return;
	}

	// The strike's over (or the target's gone): back round to the camera, as after any turn.
	const ABopisCharacterBase* Target = MeleeTarget.Get();
	if (!IsMeleeing() || !Target || CurrentStance != EMovementStance::Aiming)
	{
		bMeleeTurning = false;
		if (CurrentStance == EMovementStance::Aiming)
		{
			bTurningToAim = AimTurnRate > 0.0f;
			bUseControllerRotationYaw = !bTurningToAim;
		}
		return;
	}

	const float TargetYaw = (Target->GetActorLocation() - GetActorLocation()).Rotation().Yaw;
	const float NewYaw = FMath::FixedTurn(GetActorRotation().Yaw, TargetYaw, MeleeTurnRate * DeltaSeconds);
	SetActorRotation(FRotator(0.0f, NewYaw, 0.0f));
}

void AProjectBopisCharacter::EndHitStop()
{
	CustomTimeDilation = 1.0f;
	if (ABopisCharacterBase* Target = HitStopTarget.Get())
	{
		Target->CustomTimeDilation = 1.0f;
	}
	HitStopTarget = nullptr;
}

void AProjectBopisCharacter::DoHeal()
{
	UHealthComponent* HealthComp = GetHealthComponent();
	UWeaponHolderComponent* Holder = GetWeaponHolder();
	if (IsDead() || !HealthComp || !Holder || IsWeaponWheelOpen() || IsInKillCam())
	{
		return;
	}

	// No animation, so it works mid-roll and mid-dive. At full health a kit would be wasted.
	if (HealthComp->GetHealth() >= HealthComp->GetMaxHealth())
	{
		return;
	}

	if (Holder->TakeAmmo(EAmmoType::FirstAid, 1) <= 0)
	{
		return;
	}

	HealthComp->Heal(HealthComp->GetMaxHealth() * FirstAidHealFraction);

	if (FirstAidSound)
	{
		UGameplayStatics::PlaySound2D(this, FirstAidSound);
	}

	// A white flash that clears on its own.
	if (const APlayerController* PC = Cast<APlayerController>(GetController()); PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(FirstAidFlashAlpha, 0.0f, FirstAidFlashDuration, FLinearColor::White);
	}
}

void AProjectBopisCharacter::UpdateHeavyDamageFlash(float Damage)
{
	const UHealthComponent* HealthComp = GetHealthComponent();
	if (!HealthComp || HealthComp->GetMaxHealth() <= 0.0f)
	{
		return;
	}

	const float Now = GetWorld()->GetTimeSeconds();
	RecentDamage.RemoveAll([this, Now](const TPair<float, float>& Hit) { return Now - Hit.Key > HeavyDamageWindow; });
	RecentDamage.Emplace(Now, Damage);

	float Total = 0.0f;
	for (const TPair<float, float>& Hit : RecentDamage)
	{
		Total += Hit.Value;
	}
	if (Total >= HeavyDamageFraction * HealthComp->GetMaxHealth())
	{
		FlashDamage(HeavyDamageFlashAlpha, HeavyDamageFlashDuration);
		RecentDamage.Reset();
	}
}

void AProjectBopisCharacter::FlashDamage(float Alpha, float Duration)
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !PC->PlayerCameraManager || Alpha <= 0.0f)
	{
		return;
	}
	// The fade counts world time, so it's shortened by the slow motion running now to clear in
	// Duration real seconds.
	const float Dilation = UGameplayStatics::GetGlobalTimeDilation(this);
	PC->PlayerCameraManager->StartCameraFade(Alpha, 0.0f, Duration * Dilation, FLinearColor(DamageFlashRed, 0.0f, 0.0f));
}

void AProjectBopisCharacter::PulseHit(float Damage)
{
	// Every hit shows, a graze faintly; a bigger share of full health, stronger. A new hit never
	// weakens a pulse still fading from a bigger one.
	const UHealthComponent* HealthComp = GetHealthComponent();
	const float Share = HealthComp && HealthComp->GetMaxHealth() > 0.0f ? Damage / HealthComp->GetMaxHealth() : 0.0f;
	HitPulse = FMath::Max(HitPulse, FMath::Clamp(HitPulseMin + Share * HitPulsePerHealth, 0.0f, 1.0f));
}

void AProjectBopisCharacter::UpdateLowHealth(float RealDelta)
{
	const UHealthComponent* HealthComp = GetHealthComponent();
	if (!HitPulseInstance || !HealthComp || HealthComp->GetMaxHealth() <= 0.0f)
	{
		return;
	}

	// 0 at the threshold, 1 with no health left; eased, so a heal fades it rather than snapping.
	const float Share = HealthComp->GetHealth() / HealthComp->GetMaxHealth();
	const float Target = LowHealthFraction > 0.0f ? FMath::Clamp(1.0f - Share / LowHealthFraction, 0.0f, 1.0f) : 0.0f;
	LowHealthLevel = FMath::FInterpTo(LowHealthLevel, Target, RealDelta, LowHealthBlendSpeed);
	if (LowHealthLevel < 0.001f)
	{
		// The ease never quite reaches 0; snap it, so the pass can switch off.
		LowHealthLevel = 0.0f;
	}

	// The red edge throbs with a heartbeat that quickens as health drops; dead, it holds still.
	const float BeatRate = FMath::Lerp(LowHealthBeatRateMin, LowHealthBeatRateMax, LowHealthLevel);
	LowHealthBeatPhase = FMath::Fmod(LowHealthBeatPhase + RealDelta * BeatRate, 1.0f);
	const float Beat = IsDead() ? 1.0f
		: 1.0f - LowHealthThrob * 0.5f * (1.0f - FMath::Cos(LowHealthBeatPhase * UE_TWO_PI));
	HitPulseInstance->SetScalarParameterValue(TEXT("LowHealth"), LowHealthLevel);
	HitPulseInstance->SetScalarParameterValue(TEXT("LowHealthBeat"), Beat);
}

void AProjectBopisCharacter::NoteCombat()
{
	LastCombatTime = GetWorld()->GetTimeSeconds();
}

void AProjectBopisCharacter::DoInteract()
{
	if (Interaction)
	{
		Interaction->Interact();
	}
}

void AProjectBopisCharacter::DoShoulderSwap()
{
	// The kill cam's view is somewhere else: a swap now would only show once it's over.
	if (IsInKillCam())
	{
		return;
	}
	bLeftShoulder = !bLeftShoulder;
}

bool AProjectBopisCharacter::IsOutOfCombat() const
{
	return GetWorld()->GetTimeSeconds() - LastCombatTime >= OutOfCombatDelay;
}

bool AProjectBopisCharacter::GetHeadLookTarget(FVector& OutLocation) const
{
	// With the gun up he looks down the sights; otherwise at whatever's worth inspecting nearby.
	return !IsWeaponRaised() && Interaction && Interaction->GetLookTarget(OutLocation);
}

void AProjectBopisCharacter::UpdateRecovery(float DeltaSeconds)
{
	// Below the low-health line and out of combat for OutOfCombatDelay (no shot fired, no hit
	// taken, no near miss), health slowly comes back up to the line, and the low-health look
	// fades with it. Never past it: that's the first-aid kits' job.
	UHealthComponent* HealthComp = GetHealthComponent();
	if (!bRecoverOutOfCombat || IsDead() || !HealthComp || HealthComp->GetMaxHealth() <= 0.0f)
	{
		return;
	}
	const float Line = LowHealthFraction * HealthComp->GetMaxHealth();
	if (HealthComp->GetHealth() >= Line || GetWorld()->GetTimeSeconds() - LastCombatTime < OutOfCombatDelay)
	{
		return;
	}
	HealthComp->Heal(FMath::Min(RecoverRate * HealthComp->GetMaxHealth() * DeltaSeconds, Line - HealthComp->GetHealth()));
}

void AProjectBopisCharacter::UpdatePendingThrow(float DeltaSeconds)
{
	if (!bThrowPending)
	{
		return;
	}
	ThrowPendingTime += DeltaSeconds;

	// Diving or prone, the animation owns the facing: no turn to wait for.
	const bool bTurning = CurrentStance != EMovementStance::AnimationDriven;
	const float OffAim = FMath::Abs(FRotator::NormalizeAxis(GetControlRotation().Yaw - GetActorRotation().Yaw));
	if (bTurning && OffAim > GrenadeFacingTolerance && ThrowPendingTime < GrenadeMaxTurnWait)
	{
		return;
	}

	bThrowPending = false;
	StartToss();
}

void AProjectBopisCharacter::StartToss()
{
	if (IsDead())
	{
		return;
	}

	const float TossLength = GrenadeTossMontage ? PlayAnimMontage(GrenadeTossMontage) : 0.0f;

	// The gun stays up through the toss.
	TimeUntilWeaponLowered = FMath::Max(TimeUntilWeaponLowered, TossLength);

	GetWorldTimerManager().SetTimer(GrenadeReleaseTimer, this, &AProjectBopisCharacter::ReleaseGrenade,
		FMath::Max(GrenadeReleaseTime, 0.01f), false);
}

bool AProjectBopisCharacter::IsThrowingGrenade() const
{
	const UAnimInstance* AnimInstance = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr;
	return bThrowPending
		|| (GrenadeTossMontage && AnimInstance && AnimInstance->Montage_IsPlaying(GrenadeTossMontage));
}

void AProjectBopisCharacter::ReleaseGrenade()
{
	if (IsDead() || !GrenadeClass)
	{
		return;
	}

	const USkeletalMeshComponent* Body = GetMesh();
	const FVector Hand = (Body && Body->DoesSocketExist(GrenadeHandSocket))
		? Body->GetSocketLocation(GrenadeHandSocket)
		: GetActorLocation() + FVector(0.0f, 0.0f, 50.0f);

	const UWeaponHolderComponent* Holder = GetWeaponHolder();
	AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;

	// Max Payne 2: a set throw along the aim, lofted a little; where it lands is up to gravity
	// and how high you look. Some of your own momentum goes with it.
	FRotator ThrowRotation = GetControlRotation();
	ThrowRotation.Pitch = FMath::Clamp(FRotator::NormalizeAxis(ThrowRotation.Pitch) + GrenadeLoftAngle, -89.0f, 89.0f);
	const FVector Velocity = ThrowRotation.Vector() * GrenadeThrowSpeed + GetVelocity() * GrenadeInheritVelocity;

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.Instigator = this;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	if (AGrenade* Grenade = GetWorld()->SpawnActor<AGrenade>(GrenadeClass, Hand, Velocity.Rotation(), SpawnParams))
	{
		Grenade->AddIgnoredActor(Weapon);
		Grenade->Launch(Velocity);
	}
}

void AProjectBopisCharacter::UpdateAutoReload(float DeltaSeconds)
{
	// An empty gun reloads itself once the player is free to — standing, lying prone, or (with
	// bAirAutoReload) mid-flight, not mid-roll — after a beat, so the last shot reads.
	const UWeaponHolderComponent* Holder = GetWeaponHolder();
	const AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;
	const bool bInAir = Shootdodge && Shootdodge->IsAirborne();
	const bool bInDive = Shootdodge && Shootdodge->IsDodging() && !Shootdodge->IsProne()
		&& !(bInAir && bAirAutoReload);
	const bool bFreeToReload = !bInDive && !(Roll && Roll->IsRolling()) && !IsEquipAnimating() && !IsSilentEquipping()
		&& !IsMeleeing();
	if (!bAutoReload || !Weapon || !bFreeToReload || Weapon->GetAmmoInMagazine() > 0 || !Weapon->CanReload())
	{
		EmptyGunTime = 0.0f;
		return;
	}

	EmptyGunTime += DeltaSeconds;
	if (EmptyGunTime >= AutoReloadDelay)
	{
		EmptyGunTime = 0.0f;
		DoReload();
	}
}

float AProjectBopisCharacter::GetReloadSpeed() const
{
	if (Shootdodge && Shootdodge->IsAirborne())
	{
		return AirReloadSpeed;
	}
	return Focus && Focus->IsFocusActive() ? FocusReloadSpeed : 1.0f;
}

void AProjectBopisCharacter::UpdateReloadSpeed()
{
	// A reload runs at the speed that fits now, not the one it started with: Focus coming on
	// mid-reload speeds up the rest of it, and going off slows it back down from where it is.
	UWeaponHolderComponent* Holder = GetWeaponHolder();
	AWeaponBase* Weapon = Holder ? Holder->GetEquippedWeapon() : nullptr;
	if (!Weapon || !Weapon->IsReloading())
	{
		return;
	}
	const float Speed = GetReloadSpeed();
	if (!FMath::IsNearlyEqual(Speed, Weapon->GetReloadSpeed()))
	{
		Weapon->SetReloadSpeed(Speed);
		SetReloadPlayRate(Weapon, Speed);
	}
}

void AProjectBopisCharacter::DoCrouchStart()
{
	if (IsWeaponWheelOpen() || IsInKillCam())
	{
		return;
	}

	// Knelt after a roll: the press stands back up.
	if (bPostRollCrouching)
	{
		bPostRollCrouching = false;
		bCrouchRequested = false;
		return;
	}

	// Only records the request — UpdateCrouch decides whether the character is
	// actually down, since crouch only applies while standing still.
	bCrouchRequested = bCrouchIsToggle ? !bCrouchRequested : true;
}

void AProjectBopisCharacter::DoCrouchEnd()
{
	// In toggle mode the release carries no meaning; the press already did the work.
	if (!bCrouchIsToggle)
	{
		bCrouchRequested = false;
	}
}

void AProjectBopisCharacter::UpdateCrouch()
{
	if ((Shootdodge && Shootdodge->IsDodging()) || (Roll && Roll->IsRolling()))
	{
		return;
	}

	// Knelt after a roll, firing (Vanquish): down until the stick, the crouch key or another
	// roll gets it up (DoMove, DoCrouchStart, DoRoll).
	if (bPostRollCrouching)
	{
		if (!bIsCrouched)
		{
			Crouch();
		}
		return;
	}

	const UCharacterMovementComponent* Movement = GetCharacterMovement();
	if (!Movement)
	{
		return;
	}

	// Acceleration comes from input, not velocity: releasing the stick crouches
	// immediately rather than waiting for braking to finish, and any input stands
	// the character up on the same frame.
	const bool bWantsToMove = !Movement->GetCurrentAcceleration().IsNearlyZero();

	if (bWantsToMove && bMovementCancelsCrouch)
	{
		bCrouchRequested = false;
	}

	const bool bShouldCrouch = bCrouchRequested && !bWantsToMove && Movement->IsMovingOnGround();

	if (bShouldCrouch && !bIsCrouched)
	{
		Crouch();
	}
	else if (!bShouldCrouch && bIsCrouched)
	{
		// Fails quietly under a low ceiling; the movement component keeps retrying.
		UnCrouch();
	}
}

void AProjectBopisCharacter::DoFireHeld()
{
	if (IsWeaponWheelOpen() || bWheelPickHeld)
	{
		return;
	}

	UWeaponHolderComponent* Holder = GetWeaponHolder();
	if (!Holder)
	{
		return;
	}

	AWeaponBase* EquippedWeapon = Holder->GetEquippedWeapon();
	// A held trigger doesn't break into a reload — only a fresh pull does. Otherwise a
	// tube-fed shotgun would fire each shell the moment it went in.
	if (!EquippedWeapon || EquippedWeapon->IsReloading())
	{
		return;
	}

	// Every weapon keeps firing while the trigger's held (Max Payne): Triggered comes every
	// frame, and the weapon's TimeBetweenShots paces it.
	PullTrigger(false);
}

void AProjectBopisCharacter::DoFireReleased()
{
	bWheelPickHeld = false;
}

void AProjectBopisCharacter::DoAimStart()
{
	if (IsCombatBlocked() || IsWeaponWheelOpen())
	{
		return;
	}

	// State only — Tick derives the stance and camera from this every frame.
	bIsAiming = true;
	GamepadAim->SnapToTarget();
}

void AProjectBopisCharacter::DoAimEnd()
{
	bIsAiming = false;
}

bool AProjectBopisCharacter::WantsFreeArmPhysics() const
{
	// Diving, the shootdodge has its own loose arm; rolling, the arm tumbles with the clip.
	return Super::WantsFreeArmPhysics()
		&& !(Shootdodge && Shootdodge->IsDodging())
		&& !(Roll && Roll->IsRolling())
		&& !IsThrowingGrenade()
		&& !IsMeleeing();
}

bool AProjectBopisCharacter::ShouldSkipEquipAnimation() const
{
	// Rolling over a gun picks it up without breaking the roll.
	return Roll && Roll->IsRolling();
}

bool AProjectBopisCharacter::ShouldSilentEquip() const
{
	// Lying face-down, the draw would sweep the arms through the floor.
	return Shootdodge && Shootdodge->IsProne()
		&& FMath::Abs(Shootdodge->GetDirectionAngle()) <= SilentEquipFaceDownAngle;
}

float AProjectBopisCharacter::GetEquipPlayRate() const
{
	// Mid-dive, a swap is a quick draw: the gun's up (and firing) in a fraction of the time.
	return Shootdodge && Shootdodge->IsAirborne() ? AirEquipSpeed : 1.0f;
}
