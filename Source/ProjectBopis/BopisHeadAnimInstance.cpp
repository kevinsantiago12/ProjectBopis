// Copyright Epic Games, Inc. All Rights Reserved.

#include "BopisHeadAnimInstance.h"
#include "BopisCharacterBase.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"

const FName UBopisHeadAnimInstance::FlapVoiceTag(TEXT("FlapVoice"));

void UBopisHeadAnimInstance::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();

	// Start each head at a different point in its cycles, so a room of faces doesn't blink in unison.
	NextBlinkTime = FMath::FRandRange(0.0f, BlinkIntervalMax);
	NextDartTime = FMath::FRandRange(0.0f, DartIntervalMax);
}

void UBopisHeadAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);

	const USkeletalMeshComponent* Head = GetSkelMeshComponent();
	if (!Head)
	{
		return;
	}

	// The AnimBP editor's preview isn't a game world: keep the face on there so it can be checked.
	const UWorld* World = GetWorld();
	const bool bGameWorld = World && World->IsGameWorld();
	bFaceActive = !bGameWorld
		|| (Head->GetPredictedLODLevel() <= MaxFaceLOD && Head->WasRecentlyRendered(OffscreenGraceTime));
	if (!bFaceActive)
	{
		return;
	}

	// The head is its own component; the character is the actor it belongs to.
	UpdateJaw(DeltaSeconds);

	const ABopisCharacterBase* Character = Cast<ABopisCharacterBase>(GetOwningActor());
	if (Character && Character->IsDead())
	{
		EyeBlinkLeft = EyeBlinkRight = DeadLidClosure;
		SetEyeLook(0.0, 0.0);
		return;
	}

	// What the expression already does to the lids (last frame's body curves: one frame late
	// doesn't show on a held expression).
	const USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	const UAnimInstance* BodyAnim = Body ? Body->GetAnimInstance() : nullptr;
	BaseLidLeft = BodyAnim ? BodyAnim->GetCurveValue(TEXT("EyeBlinkLeft")) : 0.0f;
	BaseLidRight = BodyAnim ? BodyAnim->GetCurveValue(TEXT("EyeBlinkRight")) : 0.0f;

	FaceTime += DeltaSeconds;
	UpdateBlink();
	UpdateEyeDarts(DeltaSeconds);
}

void UBopisHeadAnimInstance::UpdateBlink()
{
	if (BlinkStartTime < 0.0f && FaceTime >= NextBlinkTime)
	{
		BlinkStartTime = FaceTime;
	}

	float Closure = 0.0f;
	if (BlinkStartTime >= 0.0f)
	{
		const float T = FaceTime - BlinkStartTime;
		const float CloseTime = BlinkDuration * BlinkCloseFraction;
		if (T < CloseTime)
		{
			Closure = T / CloseTime;
		}
		else if (T < BlinkDuration)
		{
			Closure = 1.0f - (T - CloseTime) / (BlinkDuration - CloseTime);
		}
		else
		{
			// Done. Now and then a second one follows straight away.
			BlinkStartTime = -1.0f;
			const bool bDoubleBlink = FMath::FRand() < DoubleBlinkChance;
			NextBlinkTime = FaceTime
				+ (bDoubleBlink ? DoubleBlinkGap : FMath::FRandRange(BlinkIntervalMin, BlinkIntervalMax));
		}
	}

	// Eased, so the lids slow at either end instead of moving at a constant speed. Ours is added
	// to the expression's, so add only what's left to reach the blink: never past shut, and after
	// it the lids open back to the expression's (tired, pained), not to wide open.
	const float Blink = FMath::InterpEaseInOut(0.0f, 1.0f, Closure, 2.0f);
	EyeBlinkLeft = FMath::Max(Blink, BaseLidLeft) - BaseLidLeft;
	EyeBlinkRight = FMath::Max(Blink, BaseLidRight) - BaseLidRight;
}

void UBopisHeadAnimInstance::UpdateEyeDarts(float DeltaSeconds)
{
	if (FaceTime >= NextDartTime)
	{
		const bool bRecentre = FMath::FRand() < DartRecentreChance;
		DartTarget = bRecentre
			? FVector2D::ZeroVector
			: FVector2D(FMath::FRandRange(-DartMaxYaw, DartMaxYaw), FMath::FRandRange(-DartMaxPitch, DartMaxPitch));
		NextDartTime = FaceTime + FMath::FRandRange(DartIntervalMin, DartIntervalMax);
	}

	EyeLook = FMath::Vector2DInterpTo(EyeLook, DartTarget, DeltaSeconds, DartSpeed);
	SetEyeLook(EyeLook.X, EyeLook.Y);
}

void UBopisHeadAnimInstance::UpdateJaw(float DeltaSeconds)
{
	// A voice from this character that has no face clip (PlayVoice tags those).
	float Target = 0.0f;
	if (const AActor* Owner = GetOwningActor())
	{
		TInlineComponentArray<UAudioComponent*> Voices(Owner);
		for (UAudioComponent* Voice : Voices)
		{
			if (!Voice->ComponentHasTag(FlapVoiceTag) || !Voice->IsPlaying())
			{
				continue;
			}
			float Envelope = 0.0f;
			if (Voice->GetCookedEnvelopeData(Envelope))
			{
				Target = Envelope * JawGain;
			}
			else
			{
				// No envelope baked into the wave: open and close at a talking rate (about four
				// syllables a second), bigger and smaller as a slower wave runs over it.
				JawTime += DeltaSeconds;
				Target = JawMax * FMath::Abs(FMath::Sin(JawTime * 13.0f)) * (0.6f + 0.4f * FMath::Sin(JawTime * 2.3f));
			}
			break;
		}
	}

	Target = FMath::Clamp(Target, 0.0f, JawMax);
	const float Speed = Target > JawOpen ? JawOpenSpeed : JawCloseSpeed;
	JawOpen = FMath::FInterpTo(static_cast<float>(JawOpen), Target, DeltaSeconds, Speed);
}

void UBopisHeadAnimInstance::SetEyeLook(double Yaw, double Pitch)
{
	const double Right = FMath::Max(Yaw, 0.0);
	const double Left = FMath::Max(-Yaw, 0.0);

	// Looking right, the left eye turns in (toward the nose) and the right eye turns out; looking left, the reverse.
	EyeLookInLeft = Right;
	EyeLookOutRight = Right;
	EyeLookOutLeft = Left;
	EyeLookInRight = Left;

	EyeLookUpLeft = EyeLookUpRight = FMath::Max(Pitch, 0.0);
	EyeLookDownLeft = EyeLookDownRight = FMath::Max(-Pitch, 0.0);
}
