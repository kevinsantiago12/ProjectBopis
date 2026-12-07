// Fill out your copyright notice in the Description page of Project Settings.


#include "Weapons/WeaponBase.h"
#include "Kismet/GameplayStatics.h"
#include "Perception/AISense_Hearing.h"
#include "Components/DecalComponent.h"
#include "Weapons/ProjectileBase.h"
#include "Weapons/WeaponHolderComponent.h"
#include "Weapons/ImpactEffectsData.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Particles/ParticleSystemComponent.h"
#include "Particles/ParticleSystem.h"
#include "Particles/ParticleEmitter.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Camera/PlayerCameraManager.h"
#include "TimerManager.h"
#include "Gameplay/FocusComponent.h"
#include "Gameplay/ShootdodgeComponent.h"
#include "Weapons/ShellCasing.h"
#include "Weapons/AnimNotify_WeaponSound.h"
#include "Weapons/WeaponAudioSettings.h"
#include "Enemies/EnemyBase.h"
#include "EngineUtils.h"


static TAutoConsoleVariable<bool> CVarShowWeaponTrace(TEXT("Weapon.ShowTrace"),
	true,TEXT("Draw debug trace lines for weapon fire."),ECVF_Cheat);

namespace
{
	/** Shows one frame of an animation on a gun without playing it, so its notifies don't fire. */
	void HoldFrame(USkeletalMeshComponent* Mesh, UAnimSequence* Animation, float Time)
	{
		if (Mesh)
		{
			Mesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);
			Mesh->SetAnimation(Animation);
			Mesh->SetPosition(Time, false);
		}
	}
}

// Sets default values
AWeaponBase::AWeaponBase()
{
	WeaponMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("WeaponMesh"));
	RootComponent = WeaponMesh;

	// Exists on every weapon so Blueprints can opt in with a checkbox; without a mesh
	// assigned it renders nothing and costs next to nothing.
	OffhandMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("OffhandMesh"));
	OffhandMesh->SetupAttachment(WeaponMesh);

	// One small, brief, shadowless light per gun for the shot's flash (FlashMuzzleLight). It doesn't
	// light translucency, so smoke and blood never pay for it.
	MuzzleLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("MuzzleLight"));
	MuzzleLight->SetupAttachment(WeaponMesh);
	MuzzleLight->SetMobility(EComponentMobility::Movable);
	MuzzleLight->SetVisibility(false);
	MuzzleLight->CastShadows = false;
	MuzzleLight->bAffectTranslucentLighting = false;
	MuzzleLight->AttenuationRadius = 62.5f;
	MuzzleLight->IntensityUnits = ELightUnits::Candelas;
	MuzzleLight->Intensity = 15.0f;
	MuzzleLight->LightColor = FColor(255, 184, 107);

	// The flash mesh at each muzzle, idle until a Blueprint sets FlashMesh (BeginPlay puts them on the sockets).
	FlashComponent = CreateDefaultSubobject<UMuzzleFlashComponent>(TEXT("FlashComponent"));
	FlashComponent->SetupAttachment(WeaponMesh);
	OffhandFlashComponent = CreateDefaultSubobject<UMuzzleFlashComponent>(TEXT("OffhandFlashComponent"));
	OffhandFlashComponent->SetupAttachment(OffhandMesh);
	FlashEmitterNames = { TEXT("Flash Core"), TEXT("FlashCore Smoke"), TEXT("FlashCore Diagonals"), TEXT("Pop"), TEXT("Core") };

 	// Set this actor to call Tick() every frame.  You can turn this off to improve performance if you don't need it.
	PrimaryActorTick.bCanEverTick = true;

}

bool AWeaponBase::CanFire(bool bFreshPull) const
{
	// A fresh pull on a semi-auto may beat the held rate, never the other way round.
	const float Interval = bFreshPull && TapTimeBetweenShots > 0.0f
		? FMath::Min(TapTimeBetweenShots, TimeBetweenShots)
		: TimeBetweenShots;
	return TimeSinceLastShot >= Interval;
}

float AWeaponBase::GetDamageAtDistance(float Distance) const
{
	if (FalloffEndRange <= FalloffStartRange)
	{
		return BaseDamage;
	}

	const float Alpha = FMath::GetMappedRangeValueClamped(
		FVector2D(FalloffStartRange, FalloffEndRange), FVector2D(0.0f, 1.0f), Distance);
	return BaseDamage * FMath::Lerp(1.0f, MinDamageMultiplier, Alpha);
}

bool AWeaponBase::CanReload() const
{
	return !bIsReloading && CanAcceptRound();
}

bool AWeaponBase::CanAcceptRound() const
{
	return CurrentAmmoInMagazine < MagazineSize
		&& (bInfiniteReserve || GetReserveAmmo() > 0);
}

void AWeaponBase::SetAmmoInMagazine(int32 Rounds)
{
	CurrentAmmoInMagazine = FMath::Clamp(Rounds, 0, MagazineSize);
	UpdateRestPoses();
}

bool AWeaponBase::Reload(float Speed)
{
	if (!CanReload())
	{
		return false;
	}

	bIsReloading = true;
	bReloadPaused = false;
	bReloadStartedEmpty = CurrentAmmoInMagazine == 0;
	ReloadSpeed = FMath::Max(Speed, 0.01f);
	ReloadCycleStart = 0.0f;

	if (ReloadStyle == EReloadStyle::PerRound)
	{
		// First round lands after the wind-up; LoadRound re-arms itself for the rest.
		GetWorldTimerManager().SetTimer(ReloadTimerHandle, this,
			&AWeaponBase::LoadRound, (ReloadStartDelay + TimePerRound) / ReloadSpeed, false);
	}
	else
	{
		GetWorldTimerManager().SetTimer(ReloadTimerHandle, this,
			&AWeaponBase::FinishReload, ReloadDuration / ReloadSpeed, false);
	}

	// The gun's own part (a charging handle's travel), in step with the holder's montage.
	if (ReloadAnimation)
	{
		WakeMeshes();
		WeaponMesh->PlayAnimation(ReloadAnimation, false);
		WeaponMesh->SetPlayRate(ReloadSpeed);
	}

	// Parts only the reload uses (the revolver's speedloader), visible while it runs.
	ShowReloadMaterials(true);

	return true;
}

void AWeaponBase::LoadRound()
{
	// One cycle loads a batch, but stops short if the magazine fills or the
	// reserve runs dry partway through.
	for (int32 Loaded = 0; Loaded < RoundsPerLoad && CanAcceptRound(); ++Loaded)
	{
		CurrentAmmoInMagazine += TakeReserve(1);
	}

	if (CanAcceptRound())
	{
		ReloadCycleStart = 0.0f;
		GetWorldTimerManager().SetTimer(ReloadTimerHandle, this,
			&AWeaponBase::LoadRound, TimePerRound / ReloadSpeed, false);
	}
	else
	{
		bIsReloading = false;
		UpdateRestPoses();
	}
}

void AWeaponBase::FinishReload()
{
	// Top up only what's missing and leave the remainder in reserve — a partial
	// magazine is pooled, not discarded.
	const int32 Needed = MagazineSize - CurrentAmmoInMagazine;
	CurrentAmmoInMagazine += TakeReserve(Needed);

	bIsReloading = false;
	SetMagazineHidden(WeaponMesh, false);
	SetMagazineHidden(OffhandMesh, false);
	ShowReloadMaterials(false);

	// Cut short (a quick reload in the air, a cancel), the handle goes home rather than stopping
	// mid-pull. On a normal finish it's home already.
	if (ReloadAnimation)
	{
		HoldFrame(WeaponMesh, ReloadAnimation, ReloadAnimation->GetPlayLength());
	}

	// The slide goes forward as the reload ends.
	UpdateRestPoses();
}

void AWeaponBase::CancelReload()
{
	if (!bIsReloading)
	{
		return;
	}

	GetWorldTimerManager().ClearTimer(ReloadTimerHandle);
	bIsReloading = false;
	bReloadPaused = false;
	SetMagazineHidden(WeaponMesh, false);
	SetMagazineHidden(OffhandMesh, false);
	ShowReloadMaterials(false);

	// Cut short (a quick reload in the air, a cancel), the handle goes home rather than stopping
	// mid-pull. On a normal finish it's home already.
	if (ReloadAnimation)
	{
		HoldFrame(WeaponMesh, ReloadAnimation, ReloadAnimation->GetPlayLength());
	}

	// A shell reload broken off with rounds in closes the bolt; an empty gun stays locked.
	UpdateRestPoses();
}

void AWeaponBase::UpdateRestPoses()
{
	auto Rest = [this](USkeletalMeshComponent* Mesh, bool bEmpty)
	{
		if (bEmpty && LastShotAnimation)
		{
			HoldFrame(Mesh, LastShotAnimation, LastShotAnimation->GetPlayLength());
		}
		else if (ReadyPose)
		{
			HoldFrame(Mesh, ReadyPose, 0.0f);
		}
	};

	// Duals take turns, so the gun that isn't next runs dry a round sooner.
	const bool bOffhandNext = IsOffhandNext();
	Rest(WeaponMesh, CurrentAmmoInMagazine <= (bOffhandNext ? 1 : 0));
	if (bDualWield)
	{
		Rest(OffhandMesh, CurrentAmmoInMagazine <= (bOffhandNext ? 0 : 1));
	}
	WakeMeshes();
}

void AWeaponBase::WakeMeshes()
{
	// An offhand slot with no gun in it never needs to tick (BeginPlay switched it off).
	for (USkeletalMeshComponent* Mesh : { WeaponMesh.Get(), OffhandMesh.Get() })
	{
		if (Mesh && Mesh->GetSkeletalMeshAsset())
		{
			// Setting the interval alone leaves a resting mesh to sit out what's left of its
			// cooldown (up to RestMeshTickInterval): the shot's animation and its Fire notify (the
			// sound) lag, and a quick second tap restarts the animation before the first notify
			// fires. Off and on again drops the cooldown and the time stored for it, so the mesh
			// ticks next frame with that frame's delta instead of the whole rest at once.
			const bool bResting = Mesh->IsComponentTickEnabled() && Mesh->GetComponentTickInterval() > 0.0f;
			Mesh->SetComponentTickInterval(0.0f);
			if (bResting)
			{
				Mesh->SetComponentTickEnabled(false);
				Mesh->SetComponentTickEnabled(true);
			}
		}
	}
	MeshWakeFrames = 2;
}

float AWeaponBase::GetReloadProgress() const
{
	if (!bIsReloading)
	{
		return 0.0f;
	}
	const FTimerManager& Timers = GetWorldTimerManager();
	const float Rate = Timers.GetTimerRate(ReloadTimerHandle);
	const float Cycle = Rate > 0.0f ? FMath::Clamp(Timers.GetTimerElapsed(ReloadTimerHandle) / Rate, 0.0f, 1.0f) : 0.0f;
	// After a speed change the timer restarted partway through; the cycle carries on from there.
	return ReloadCycleStart + (1.0f - ReloadCycleStart) * Cycle;
}

void AWeaponBase::SetReloadSpeed(float Speed)
{
	Speed = FMath::Max(Speed, 0.01f);
	if (!bIsReloading || FMath::IsNearlyEqual(Speed, ReloadSpeed))
	{
		return;
	}

	// A timer can't change pace, so it restarts with what's left of this cycle at the new speed:
	// the time remaining, scaled by old speed over new. Later cycles (the next shells) run at the
	// new speed from the start. (A zero rate would clear the timer, hence the floor.)
	FTimerManager& Timers = GetWorldTimerManager();
	const float Remaining = FMath::Max(Timers.GetTimerRemaining(ReloadTimerHandle) * ReloadSpeed / Speed, 0.001f);
	ReloadCycleStart = GetReloadProgress();
	ReloadSpeed = Speed;
	if (ReloadAnimation && !bReloadPaused)
	{
		WeaponMesh->SetPlayRate(Speed);
	}
	if (ReloadStyle == EReloadStyle::PerRound)
	{
		Timers.SetTimer(ReloadTimerHandle, this, &AWeaponBase::LoadRound, Remaining, false);
	}
	else
	{
		Timers.SetTimer(ReloadTimerHandle, this, &AWeaponBase::FinishReload, Remaining, false);
	}

	// SetTimer starts it running; a frozen reload stays frozen.
	if (bReloadPaused)
	{
		Timers.PauseTimer(ReloadTimerHandle);
	}
}

void AWeaponBase::PauseReload()
{
	if (!bIsReloading || bReloadPaused)
	{
		return;
	}
	bReloadPaused = true;
	GetWorldTimerManager().PauseTimer(ReloadTimerHandle);
	if (ReloadAnimation)
	{
		WeaponMesh->SetPlayRate(0.0f);
	}
}

void AWeaponBase::ResumeReload()
{
	if (!bReloadPaused)
	{
		return;
	}
	bReloadPaused = false;
	if (!bIsReloading)
	{
		return;
	}
	GetWorldTimerManager().UnPauseTimer(ReloadTimerHandle);
	if (ReloadAnimation)
	{
		WeaponMesh->SetPlayRate(ReloadSpeed);
	}
}

void AWeaponBase::CompleteReloadNow()
{
	if (!bIsReloading)
	{
		return;
	}
	GetWorldTimerManager().ClearTimer(ReloadTimerHandle);
	if (ReloadStyle == EReloadStyle::Magazine)
	{
		FinishReload();
	}
	else
	{
		// The cycle under way when it was cut off goes in (a shell carried through a roll),
		// then loading stops.
		for (int32 Loaded = 0; Loaded < RoundsPerLoad && CanAcceptRound(); ++Loaded)
		{
			CurrentAmmoInMagazine += TakeReserve(1);
		}
		bIsReloading = false;
		UpdateRestPoses();
	}
}

float AWeaponBase::GetProjectileSpeed() const
{
	// Read off the projectile class's defaults — the speed is the same for every round.
	const AProjectileBase* Round = (bIsProjectileWeapon && ProjectileClass)
		? ProjectileClass->GetDefaultObject<AProjectileBase>()
		: nullptr;
	return Round ? Round->GetInitialSpeed() : 0.0f;
}

EFireResult AWeaponBase::Fire(const FVector& TraceStart, const FVector& TraceDirection, bool bExact, bool bFreshPull)
{
	if (!CanFire(bFreshPull))
	{
		return EFireResult::RateLimited;
	}

	// After the rate check, so a shot that's both too soon and mid-reload reports
	// the more specific reason.
	if (bIsReloading)
	{
		// A tube-fed weapon fires whatever is already loaded. Rounds are committed
		// as they go in, so breaking off costs only the one in the shooter's hand.
		if (ReloadStyle == EReloadStyle::PerRound && CurrentAmmoInMagazine > 0)
		{
			CancelReload();
		}
		else
		{
			return EFireResult::Reloading;
		}
	}

	if (CurrentAmmoInMagazine <= 0)
	{
		PlayWeaponSound(EWeaponSound::DryFire, IsOffhandNext());

		// Reset the cadence clock so the click obeys TimeBetweenShots. Without this
		// CanFire() stays true every frame and a held trigger machine-guns the click.
		TimeSinceLastShot = 0.0f;
		return EFireResult::Empty;
	}

	--CurrentAmmoInMagazine;

	// The shot carries: enemies within NoiseRange hear it, and who fired it.
	if (NoiseRange > 0.0f)
	{
		UAISense_Hearing::ReportNoiseEvent(GetWorld(), GetActorLocation(), 1.0f, GetOwner(), NoiseRange);
	}

	USkeletalMeshComponent* FiringMesh = GetFiringMesh();

	// A gun's last round leaves it locked back. Duals take turns, so with fewer rounds left than
	// guns, the one firing now won't fire again before a reload.
	const int32 Guns = bDualWield ? 2 : 1;
	UAnimSequence* ShotAnimation = (LastShotAnimation && CurrentAmmoInMagazine < Guns)
		? LastShotAnimation : FireAnimation;

	// The gun's own animation (if it has one) moves its parts, and its Weapon Sound notifies make
	// its sounds — the shot is a Fire notify on it, played through PlayWeaponSound so the cues'
	// attenuation and per-shooter voice limit still apply. Without one, the shot sounds from here.
	// The flash is always ours, at the muzzle socket.
	if (ShotAnimation)
	{
		WakeMeshes();
		FiringMesh->PlayAnimation(ShotAnimation, false);
	}
	else
	{
		PlayWeaponSound(EWeaponSound::Fire, FiringMesh == OffhandMesh);
	}
	PlayMuzzleFlash(FiringMesh);
	FlashMuzzleLight(FiringMesh);

	const float SpreadAngle = GetCurrentSpread();
	const FVector SpreadDirection = bExact
		? TraceDirection
		: FMath::VRandCone(TraceDirection, FMath::DegreesToRadians(SpreadAngle));

	// This shot went out at the bloom so far; now it opens the cone for the next one.
	BloomAtLastShot = FMath::Min(GetCurrentBloom() + BloomPerShot, 1.0f);
	LastShotWorldTime = GetWorld()->GetTimeSeconds();

	// The spread moves the pattern's centre; the pellets fan out around it. One pellet
	// at zero pellet spread skips the second random draw entirely, so every existing
	// weapon behaves exactly as before.
	for (int32 Pellet = 0; Pellet < PelletsPerShot; ++Pellet)
	{
		const FVector PelletDirection = PelletSpreadAngle > 0.0f
			? FMath::VRandCone(SpreadDirection, FMath::DegreesToRadians(PelletSpreadAngle))
			: SpreadDirection;

		if (bIsProjectileWeapon && ProjectileClass)
		{
			FireProjectile(TraceStart, PelletDirection);
		}
		else
		{
			FireHitscan(TraceStart, PelletDirection);
		}
	}

	TimeSinceLastShot = 0.0f;

	// The spent casing: out with the shot, or after a delay (a pump-action racks first).
	if (CasingMesh && !bFireAnimationEjects)
	{
		const bool bOffhand = IsOffhandNext();
		if (CasingEjectDelay > 0.0f)
		{
			FTimerHandle CasingTimer;
			GetWorldTimerManager().SetTimer(CasingTimer,
				FTimerDelegate::CreateUObject(this, &AWeaponBase::EjectCasing, bOffhand), CasingEjectDelay, false);
		}
		else
		{
			EjectCasing(bOffhand);
		}
	}

	// Record which hand this was before flipping, so the holder can animate the right arm.
	bLastShotWasOffhand = IsOffhandNext();
	if (bDualWield)
	{
		bOffhandFiresNext = !bOffhandFiresNext;
	}

	return EFireResult::Fired;
}

float AWeaponBase::GetCurrentBloom() const
{
	const float Rested = GetWorld()->GetTimeSeconds() - LastShotWorldTime - BloomDecayDelay;
	return FMath::Max(BloomAtLastShot - FMath::Max(Rested, 0.0f) * BloomDecayRate, 0.0f);
}

float AWeaponBase::GetCurrentSpread() const
{
	float Bloom = GetCurrentBloom();
	float FocusMultiplier = 1.0f;

	if (const AActor* Holder = GetOwner())
	{
		// On the move the bloom counts for more — but a shootdodge flies as true as standing still.
		const UShootdodgeComponent* Dodge = Holder->FindComponentByClass<UShootdodgeComponent>();
		if (!(Dodge && Dodge->IsDodging()))
		{
			const float MoveAlpha = FMath::Clamp(Holder->GetVelocity().Size2D() / MovingSpreadFullSpeed, 0.0f, 1.0f);
			Bloom *= FMath::Lerp(1.0f, MovingSpreadMultiplier, MoveAlpha);
		}

		// Focus steadies the hand.
		if (const UFocusComponent* Focus = Holder->FindComponentByClass<UFocusComponent>())
		{
			FocusMultiplier = Focus->GetSpreadMultiplier();
		}
	}

	// Never wider than Spread: Max Payne's number is the cap.
	return Spread * FMath::Min(Bloom, 1.0f) * FocusMultiplier;
}

void AWeaponBase::FireHitscan(const FVector& TraceStart, const FVector& SpreadDirection)
{
	const FVector TraceEnd = TraceStart + (SpreadDirection * MaxRange);

	FCollisionQueryParams QueryParams;
	QueryParams.AddIgnoredActor(this);
	QueryParams.AddIgnoredActor(GetOwner());
	QueryParams.bReturnPhysicalMaterial = true;

	TArray<AActor*> Friends;
	GetFriendlyActors(Friends);
	QueryParams.AddIgnoredActors(Friends);

	FHitResult HitResult;
	const bool bHit = GetWorld()->LineTraceSingleByChannel(HitResult, TraceStart, TraceEnd, ECC_Visibility, QueryParams);

	// A round that went past the player: the crack of it going by.
	if (ImpactEffects)
	{
		ImpactEffects->PlayNearMiss(this, TraceStart, bHit ? HitResult.Location : TraceEnd, GetOwner(),
			HitResult.GetActor());
	}

	const FVector DebugLineStart = TraceStart + (SpreadDirection * 150.0f);

	if (CVarShowWeaponTrace.GetValueOnGameThread())
	{
		DrawDebugLine(GetWorld(), DebugLineStart, bHit ? HitResult.Location : TraceEnd, bHit ?
			FColor::Green : FColor::Red, false, 2.0f, 0, 1.0f);
	}

	if (bHit)
	{
		if (ImpactEffects)
		{
			ImpactEffects->SpawnImpact(this, HitResult);
		}
		else if (HitDecalMaterial)
		{
			if (UDecalComponent* SpawnedDecal = UGameplayStatics::SpawnDecalAtLocation(this, HitDecalMaterial, DecalSize,
				HitResult.ImpactPoint, HitResult.ImpactNormal.Rotation(), DecalLifeSpan))
			{
				SpawnedDecal->SetFadeScreenSize(0.0f);
			}
		}

		if (HitResult.GetActor())
		{
			UGameplayStatics::ApplyPointDamage(HitResult.GetActor(), GetDamageAtDistance(HitResult.Distance),
				SpreadDirection, HitResult, GetInstigatorController(), this, nullptr);
		}
	}
}

void AWeaponBase::FireProjectile(const FVector& TraceStart, const FVector& SpreadDirection)
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	// Spawn dead centre on the crosshair and fly straight down it — same origin the
	// hitscan trace uses, so projectile and hitscan weapons agree on where shots go.
	// The firer is ignored in AProjectileBase so this can't detonate on spawn.
	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.Instigator = GetInstigator();

	if (AProjectileBase* Projectile = World->SpawnActor<AProjectileBase>(ProjectileClass, TraceStart,
		SpreadDirection.Rotation(), SpawnParams))
	{
		Projectile->SetDamage(BaseDamage);
		Projectile->SetSourceWeapon(this);

		// Explicit, so the round can't hit whoever fired it even if Instigator is unset.
		Projectile->AddIgnoredActor(GetInstigator());
		Projectile->AddIgnoredActor(GetOwner());
		Projectile->AddIgnoredActor(this);

		// An enemy's rounds pass through the other enemies.
		TArray<AActor*> Friends;
		GetFriendlyActors(Friends);
		for (AActor* Friend : Friends)
		{
			Projectile->AddIgnoredActor(Friend);
		}

		// The player's rounds fly faster in Focus.
		const APawn* Shooter = GetInstigator();
		const UFocusComponent* Focus = Shooter ? Shooter->FindComponentByClass<UFocusComponent>() : nullptr;
		if (Shooter && Shooter->IsPlayerControlled() && Focus && Focus->IsFocusActive())
		{
			Projectile->ApplyFocusSpeed();
		}
	}
}

// Called when the game starts or when spawned
void AWeaponBase::BeginPlay()
{
	Super::BeginPlay();

	// Not in the constructor — MagazineSize is a per-Blueprint default and isn't
	// applied yet at construction time.
	CurrentAmmoInMagazine = MagazineSize;

	// Most guns aren't duals: their offhand mesh is empty, yet would still tick every frame.
	if (OffhandMesh && !OffhandMesh->GetSkeletalMeshAsset())
	{
		OffhandMesh->SetComponentTickEnabled(false);
	}
	UpdateRestPoses();

	// The flash meshes go on the muzzle sockets, whose name is a per-Blueprint default.
	if (FlashMesh)
	{
		FlashComponent->SetStaticMesh(FlashMesh);
		FlashComponent->AttachToComponent(WeaponMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, MuzzleSocketName);
		if (bDualWield)
		{
			OffhandFlashComponent->SetStaticMesh(FlashMesh);
			OffhandFlashComponent->AttachToComponent(OffhandMesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, MuzzleSocketName);
		}
	}
	MuzzleLightIntensity = MuzzleLight->Intensity;

	// A fire animation with an Eject notify times the casing itself.
	if (FireAnimation)
	{
		for (const FAnimNotifyEvent& Event : FireAnimation->Notifies)
		{
			const UAnimNotify_WeaponSound* WeaponNotify = Cast<UAnimNotify_WeaponSound>(Event.Notify);
			if (WeaponNotify && WeaponNotify->Sound == EWeaponSound::Eject)
			{
				bFireAnimationEjects = true;
				break;
			}
		}
	}

	if (bShowMagazineMesh)
	{
		FittedMagazine = FitMagazine(WeaponMesh);
		if (bDualWield)
		{
			OffhandFittedMagazine = FitMagazine(OffhandMesh);
		}
	}
}

int32 AWeaponBase::GetReserveAmmo() const
{
	return ReserveSource ? ReserveSource->GetReserveAmmo(AmmoType) : 0;
}

int32 AWeaponBase::TakeReserve(int32 Wanted)
{
	if (bInfiniteReserve)
	{
		return Wanted;
	}

	return ReserveSource ? ReserveSource->TakeAmmo(AmmoType, Wanted) : 0;
}

// Called every frame
void AWeaponBase::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	TimeSinceLastShot += DeltaTime;

	// The muzzle light dies down with the flame, then goes out.
	if (MuzzleLightTimeLeft > 0.0f && MuzzleLight)
	{
		MuzzleLightTimeLeft -= DeltaTime;
		if (MuzzleLightTimeLeft <= 0.0f)
		{
			MuzzleLight->SetVisibility(false);
		}
		else
		{
			MuzzleLight->SetIntensity(MuzzleLightIntensity * FMath::Square(MuzzleLightTimeLeft / MuzzleLightDuration));
		}
	}

	// Once neither gun is playing and the rest pose has had its frames, drop to the rest rate.
	if (MeshWakeFrames > 0)
	{
		const bool bPlaying = (WeaponMesh && WeaponMesh->IsPlaying())
			|| (OffhandMesh && OffhandMesh->IsPlaying());
		if (!bPlaying && --MeshWakeFrames == 0)
		{
			WeaponMesh->SetComponentTickInterval(RestMeshTickInterval);
			OffhandMesh->SetComponentTickInterval(RestMeshTickInterval);
		}
	}
}

void AWeaponBase::PlayMuzzleFlash(USkeletalMeshComponent* FiringMesh)
{
	// Smoke at most every MuzzleSmokeInterval: a puff per burst, not one per shot.
	const float Now = GetWorld()->GetTimeSeconds();
	const bool bSmoke = Now - LastMuzzleSmokeTime >= MuzzleSmokeInterval;
	if (bSmoke)
	{
		LastMuzzleSmokeTime = Now;
	}

	// The flame: the flash mesh at the muzzle that fired.
	if (FlashMesh)
	{
		UMuzzleFlashComponent* Flash = (FiringMesh == OffhandMesh) ? OffhandFlashComponent.Get() : FlashComponent.Get();
		Flash->Fire(FlashSettings);
	}

	if (!MuzzleFlash)
	{
		return;
	}
	UParticleSystemComponent* Particles = UGameplayStatics::SpawnEmitterAttached(MuzzleFlash, FiringMesh, MuzzleSocketName,
		FVector::ZeroVector, FRotator::ZeroRotator, EAttachLocation::KeepRelativeOffset, true, EPSCPoolMethod::AutoRelease);
	if (!Particles)
	{
		return;
	}

	// Every emitter is set on every shot, since a pooled effect keeps whatever its last user left switched (and
	// guns share them): off if the flash mesh replaces it, smoke only when a puff is due.
	for (const UParticleEmitter* Emitter : MuzzleFlash->Emitters)
	{
		if (!Emitter)
		{
			continue;
		}
		const bool bReplaced = FlashMesh && FlashEmitterNames.Contains(Emitter->EmitterName);
		const bool bIsSmoke = Emitter->EmitterName.ToString().Contains(MuzzleSmokeEmitterMatch);
		Particles->SetEmitterEnable(Emitter->EmitterName, !bReplaced && (bSmoke || !bIsSmoke));
	}
}

void AWeaponBase::FlashMuzzleLight(USkeletalMeshComponent* FiringMesh)
{
	if (!MuzzleLight || !FiringMesh || MuzzleLightDuration <= 0.0f)
	{
		return;
	}

	// An enemy's shot lights the scene only near the camera.
	const APawn* Shooter = GetInstigator();
	if (Shooter && !Shooter->IsPlayerControlled())
	{
		const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
		if (EnemyMuzzleLightDistance <= 0.0f || !Camera
			|| FVector::DistSquared(Camera->GetCameraLocation(), GetActorLocation()) > FMath::Square(EnemyMuzzleLightDistance))
		{
			return;
		}
	}

	// At the muzzle that fired (duals alternate hands); re-lit, never a second light.
	MuzzleLight->SetWorldLocation(FiringMesh->GetSocketLocation(MuzzleSocketName));
	MuzzleLight->SetIntensity(MuzzleLightIntensity);
	MuzzleLight->SetVisibility(true);
	MuzzleLightTimeLeft = MuzzleLightDuration;
}


void AWeaponBase::EjectCasing(bool bOffhand)
{
	USkeletalMeshComponent* Mesh = (bOffhand && OffhandMesh) ? OffhandMesh.Get() : WeaponMesh.Get();
	if (!CasingMesh || !Mesh || !Mesh->DoesSocketExist(CasingSocketName))
	{
		return;
	}

	// Out to the gun's right, a little up and back: the barrel from the muzzle socket (the
	// mesh's own axes aren't reliably the barrel), its right from the world's up.
	const FVector Port = Mesh->GetSocketLocation(CasingSocketName);
	const FVector Barrel = GetMuzzleTransform(bOffhand).GetUnitAxis(EAxis::X);
	const FVector Right = FVector::CrossProduct(FVector::UpVector, Barrel).GetSafeNormal();
	const FVector Up = FVector::CrossProduct(Barrel, Right).GetSafeNormal();
	const FVector Throw = (Right + Up * CasingEjectUp - Barrel * CasingEjectBack).GetSafeNormal();

	// No two alike: a little off in direction, speed and spin.
	const FVector Direction = FMath::VRandCone(Throw, FMath::DegreesToRadians(CasingEjectSpread));
	const float Speed = CasingEjectSpeed * FMath::FRandRange(1.0f - CasingSpeedVariation, 1.0f + CasingSpeedVariation);
	FVector Velocity = Direction * Speed;
	if (const AActor* Holder = GetOwner())
	{
		Velocity += Holder->GetVelocity();
	}
	const FVector Spin = FMath::VRand() * CasingSpin * FMath::FRandRange(0.5f, 1.0f);

	FActorSpawnParameters Params;
	Params.Owner = this;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	if (AShellCasing* Casing = GetWorld()->SpawnActor<AShellCasing>(AShellCasing::StaticClass(), Port, Barrel.Rotation(), Params))
	{
		Casing->Launch(CasingMesh, CasingScale, CasingImpactSound, Velocity, Spin, CasingLifeSpan);
	}
}

void AWeaponBase::DropReloadCasings(bool bOffhand)
{
	USkeletalMeshComponent* Mesh = (bOffhand && OffhandMesh) ? OffhandMesh.Get() : WeaponMesh.Get();
	if (!ReloadCasingMesh || !Mesh)
	{
		return;
	}

	// Each leaves its chamber lying along the barrel (the mesh's X; the round is modelled along its
	// Z), slides on out of the cylinder's back (+X, down with the muzzle up) and falls, carried
	// along with the shooter.
	const FQuat Lying = Mesh->GetComponentQuat() * FRotator(-90.0f, 0.0f, 0.0f).Quaternion();
	const FVector Back = Mesh->GetComponentTransform().GetUnitAxis(EAxis::X);
	const FVector Carry = GetOwner() ? GetOwner()->GetVelocity() : FVector::ZeroVector;

	FActorSpawnParameters Params;
	Params.Owner = this;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	for (const FName Bone : ReloadCasingBones)
	{
		if (!Mesh->DoesSocketExist(Bone))
		{
			continue;
		}
		const FVector Velocity = Carry + FMath::VRandCone(Back, FMath::DegreesToRadians(25.0f))
			* FMath::FRandRange(60.0f, 120.0f);
		const FVector Spin = FMath::VRand() * CasingSpin * FMath::FRandRange(0.25f, 0.5f);
		if (AShellCasing* Casing = GetWorld()->SpawnActor<AShellCasing>(AShellCasing::StaticClass(),
			Mesh->GetSocketLocation(Bone), Lying.Rotator(), Params))
		{
			Casing->Launch(ReloadCasingMesh, CasingScale, CasingImpactSound, Velocity, Spin, CasingLifeSpan);
		}
	}
}

void AWeaponBase::ShowReloadMaterials(bool bShow)
{
	for (const TPair<FName, TObjectPtr<UMaterialInterface>>& Slot : ReloadMaterials)
	{
		const int32 Index = WeaponMesh->GetMaterialIndex(Slot.Key);
		if (Index != INDEX_NONE)
		{
			// No override puts back the mesh's own material.
			WeaponMesh->SetMaterial(Index, bShow ? Slot.Value.Get() : nullptr);
		}
	}
}

void AWeaponBase::PlayWeaponEvent(EWeaponSound Event, bool bOffhand)
{
	PlayWeaponSound(Event, bOffhand);

	if (Event == EWeaponSound::MagOut)
	{
		DropMagazine(bOffhand);
	}
	else if (Event == EWeaponSound::MagIn)
	{
		SetMagazineHidden((bOffhand && OffhandMesh) ? OffhandMesh.Get() : WeaponMesh.Get(), false);
	}
	else if (Event == EWeaponSound::Eject)
	{
		// During a reload, a cylinder's worth of empties; otherwise the shot's one casing.
		if (IsReloading() && ReloadCasingMesh)
		{
			DropReloadCasings(bOffhand);
		}
		else
		{
			EjectCasing(bOffhand);
		}
	}
	else if (Event == EWeaponSound::Rack && RackAnimation)
	{
		// The pump worked by hand: the gun's own stroke, which the left hand follows on its grip socket.
		WakeMeshes();
		WeaponMesh->PlayAnimation(RackAnimation, false);
		WeaponMesh->SetPlayRate(ReloadSpeed);
	}
}

void AWeaponBase::DropMagazine(bool bOffhand)
{
	USkeletalMeshComponent* Mesh = (bOffhand && OffhandMesh) ? OffhandMesh.Get() : WeaponMesh.Get();
	if (!MagazineMesh || !Mesh || !Mesh->DoesSocketExist(MagazineSocketName))
	{
		return;
	}

	// Out of the well as it sat in the gun, at the gun's scale, carried along with the shooter,
	// with a slow tumble as it falls.
	const FTransform Socket = Mesh->GetSocketTransform(MagazineSocketName);
	const FVector Velocity = GetOwner() ? GetOwner()->GetVelocity() : FVector::ZeroVector;
	const FVector Spin = FMath::VRand() * 120.0f;

	FActorSpawnParameters Params;
	Params.Owner = this;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	if (AShellCasing* Magazine = GetWorld()->SpawnActor<AShellCasing>(AShellCasing::StaticClass(),
		Socket.GetLocation(), Socket.Rotator(), Params))
	{
		Magazine->Launch(MagazineMesh, Socket.GetScale3D().X, MagazineImpactSound, Velocity, Spin,
			MagazineLifeSpan, true);
	}

	SetMagazineHidden(Mesh, true);
}

void AWeaponBase::SetMagazineHidden(USkeletalMeshComponent* Mesh, bool bHide)
{
	if (!Mesh || !MagazineMesh || !Mesh->DoesSocketExist(MagazineSocketName))
	{
		return;
	}

	// A fitted magazine (bShowMagazineMesh) comes and goes with its gun's.
	UStaticMeshComponent* Fitted = (Mesh == OffhandMesh) ? OffhandFittedMagazine.Get() : FittedMagazine.Get();
	if (Fitted)
	{
		Fitted->SetHiddenInGame(bHide);
	}

	// The gun's own magazine is the bone the socket sits on — never the root, the whole gun.
	const FName Bone = Mesh->GetSocketBoneName(MagazineSocketName);
	if (Mesh->GetBoneIndex(Bone) <= 0)
	{
		return;
	}

	if (bHide)
	{
		Mesh->HideBoneByName(Bone, PBO_None);
	}
	else
	{
		Mesh->UnHideBoneByName(Bone);
	}
}

UStaticMeshComponent* AWeaponBase::FitMagazine(USkeletalMeshComponent* Mesh)
{
	if (!MagazineMesh || !Mesh || !Mesh->DoesSocketExist(MagazineSocketName))
	{
		return nullptr;
	}

	// Seated on the socket, so the loose one DropMagazine lets go starts exactly where this sat.
	UStaticMeshComponent* Magazine = NewObject<UStaticMeshComponent>(this);
	// First: setting the mesh already adds it to the navmesh, before it's attached anywhere.
	Magazine->SetCanEverAffectNavigation(false);
	Magazine->SetStaticMesh(MagazineMesh);
	Magazine->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Magazine->SetupAttachment(Mesh, MagazineSocketName);
	Magazine->RegisterComponent();
	return Magazine;
}

USkeletalMeshComponent* AWeaponBase::GetFiringMesh() const
{
	return IsOffhandNext() ? OffhandMesh.Get() : WeaponMesh.Get();
}

void AWeaponBase::PlayWeaponSound(EWeaponSound Sound, bool bOffhand)
{
	USoundBase* Cue = GetSound(Sound);
	USkeletalMeshComponent* Mesh = bOffhand && OffhandMesh ? OffhandMesh.Get() : WeaponMesh.Get();
	if (!Cue || !Mesh)
	{
		return;
	}

	// Shots and clicks come from the muzzle; handling sounds from the gun itself.
	const bool bAtMuzzle = Sound == EWeaponSound::Fire || Sound == EWeaponSound::DryFire;
	// Gunshots take the player's or the enemies' loudness from Project Settings > Weapon Audio.
	float Volume = 1.0f;
	if (Sound == EWeaponSound::Fire)
	{
		const UWeaponAudioSettings* Settings = GetDefault<UWeaponAudioSettings>();
		const APawn* Holder = Cast<APawn>(GetOwner());
		Volume = Holder && Holder->IsPlayerControlled() ? Settings->PlayerShotVolume : Settings->EnemyShotVolume;
	}
	UGameplayStatics::SpawnSoundAttached(Cue, Mesh, bAtMuzzle ? MuzzleSocketName : NAME_None,
		FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, Volume);
}

USoundBase* AWeaponBase::GetSound(EWeaponSound Sound) const
{
	switch (Sound)
	{
	case EWeaponSound::Fire:    return FireSound;
	case EWeaponSound::DryFire: return DryFireSound;
	case EWeaponSound::MagOut:  return MagOutSound;
	case EWeaponSound::MagIn:   return MagInSound;
	case EWeaponSound::Chamber: return ChamberSound;
	case EWeaponSound::RoundIn: return RoundInSound;
	case EWeaponSound::Pump:    return PumpSound;
	case EWeaponSound::Equip:   return EquipSound;
	case EWeaponSound::Eject:   return nullptr; // no sound of its own — the action's is Pump/Chamber
	case EWeaponSound::Rack:    return nullptr; // the rack clip carries its own Pump
	}
	return nullptr;
}

FTransform AWeaponBase::GetMuzzleTransform(bool bOffhand) const
{
	const USkeletalMeshComponent* Mesh = (bOffhand && OffhandMesh) ? OffhandMesh.Get() : WeaponMesh.Get();
	if (Mesh && Mesh->DoesSocketExist(MuzzleSocketName))
	{
		return Mesh->GetSocketTransform(MuzzleSocketName);
	}
	return GetActorTransform();
}

bool AWeaponBase::GetTriggerFingerLocation(bool bOffhand, FVector& OutLocation) const
{
	const USkeletalMeshComponent* Mesh = bOffhand ? OffhandMesh.Get() : WeaponMesh.Get();
	if (!Mesh || !Mesh->DoesSocketExist(TriggerFingerSocketName))
	{
		return false;
	}
	OutLocation = Mesh->GetSocketLocation(TriggerFingerSocketName);
	return true;
}

FVector AWeaponBase::GetMuzzleLocation() const
{
	const USkeletalMeshComponent* FiringMesh = GetFiringMesh();
	if (FiringMesh && FiringMesh->DoesSocketExist(MuzzleSocketName))
	{
		return FiringMesh->GetSocketLocation(MuzzleSocketName);
	}

	// Fall back to the actor origin. Returning zero would put every shot at world
	// origin if the socket were ever renamed — a spectacular and confusing bug.
	return GetActorLocation();
}

void AWeaponBase::GetFriendlyActors(TArray<AActor*>& OutFriends) const
{
	// Only enemies spare each other, and only those with friendly fire off; the player's
	// rounds hit everyone.
	const AEnemyBase* Shooter = Cast<AEnemyBase>(GetOwner());
	if (!Shooter || Shooter->HasFriendlyFire())
	{
		return;
	}
	for (TActorIterator<AEnemyBase> It(GetWorld()); It; ++It)
	{
		OutFriends.Add(*It);
	}
}
