#include "Enemies/BarkSubsystem.h"
#include "Enemies/EnemyBase.h"
#include "BopisHeadAnimInstance.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

namespace
{
	/** Keeps one face montage in step with its voice (see PlayVoice). */
	struct FFaceSync
	{
		/** How much each report eases the voice's measured speed (reports come unevenly). */
		static constexpr float SpeedEase = 0.3f;
		/** Audio seconds the mouth takes to close a gap to its voice. */
		static constexpr float CatchUpTime = 0.1f;

		TWeakObjectPtr<UAnimInstance> Anim;
		TWeakObjectPtr<UAnimMontage> Montage;
		TWeakObjectPtr<const AActor> Speaker;
		/** Clip seconds the voice gets through per audio second; starts at its pitch. */
		float VoiceSpeed = 1.0f;
		float LastVoiceTime = -1.0f;
		double LastAudioTime = 0.0;

		void Update(float Percent)
		{
			UAnimInstance* Owner = Anim.Get();
			UAnimMontage* Clip = Montage.Get();
			const AActor* Who = Speaker.Get();
			UWorld* World = Who ? Who->GetWorld() : nullptr;
			if (!Owner || !Clip || !World || !Owner->Montage_IsPlaying(Clip))
			{
				return;
			}
			const float VoiceTime = Percent * Clip->GetPlayLength();
			const double Now = World->GetAudioTimeSeconds();
			if (LastVoiceTime >= 0.0f && Now - LastAudioTime > 0.001)
			{
				const float Measured = (VoiceTime - LastVoiceTime) / static_cast<float>(Now - LastAudioTime);
				VoiceSpeed = FMath::Lerp(VoiceSpeed, FMath::Max(Measured, 0.0f), SpeedEase);
			}
			LastVoiceTime = VoiceTime;
			LastAudioTime = Now;

			// A montage runs on world time, scaled by dilation; the voice doesn't. So the rate that
			// keeps pace is the voice's speed over the dilation, plus enough to close the gap.
			const float Gap = VoiceTime - Owner->Montage_GetPosition(Clip);
			const float Wanted = FMath::Clamp(VoiceSpeed + Gap / CatchUpTime, 0.0f, 3.0f);
			Owner->Montage_SetPlayRate(Clip, Wanted / FMath::Max(Who->GetActorTimeDilation(), 0.01f));
		}
	};
}

bool UBarkSubsystem::TryBark(AActor* Speaker, const UBarkVoice* Voice, EBarkType Type)
{
	UWorld* World = GetWorld();
	const UBarkSet* Set = Voice ? Voice->GetSet(Language) : nullptr;
	const FBarkLines* Lines = Set ? Set->Lines.Find(Type) : nullptr;
	if (!World || !Speaker || !Lines || Lines->Sounds.IsEmpty())
	{
		return false;
	}

	// Out of earshot: nobody to hear it, so it doesn't use up the cooldown either.
	const APawn* Player = UGameplayStatics::GetPlayerPawn(World, 0);
	if (!Player || FVector::Dist(Player->GetActorLocation(), Speaker->GetActorLocation()) > HearingRange)
	{
		return false;
	}

	const double Now = World->GetTimeSeconds();
	const double* Next = NextAllowed.Find(Type);
	if ((Next && Now < *Next) || FMath::FRand() > Lines->Chance)
	{
		return false;
	}

	// One line per speaker; dying cuts off whatever he was saying.
	const bool bDeath = Type == EBarkType::Death;
	auto Finished = [](const UAudioComponent* Comp) { return !IsValid(Comp) || !Comp->IsPlaying(); };
	Playing.RemoveAll(Finished);
	for (UAudioComponent* Comp : Playing)
	{
		if (Comp->GetOwner() == Speaker)
		{
			if (!bDeath)
			{
				return false;
			}
			Comp->Stop();
		}
	}
	Playing.RemoveAll(Finished);

	// The cap, so a room doesn't talk over itself. A death grunt always gets through.
	if (!bDeath && Playing.Num() >= MaxConcurrent)
	{
		return false;
	}

	// A different line from last time, when there's a choice.
	const TWeakObjectPtr<USoundBase>* Last = LastPlayed.Find(Type);
	TArray<USoundBase*> Choices;
	for (USoundBase* Sound : Lines->Sounds)
	{
		if (Sound && (Lines->Sounds.Num() == 1 || !Last || Last->Get() != Sound))
		{
			Choices.Add(Sound);
		}
	}
	if (Choices.IsEmpty())
	{
		return false;
	}
	USoundBase* Sound = Choices[FMath::RandRange(0, Choices.Num() - 1)];

	// The speaker's own voice, varied a little each time, so the same clip never lands identically.
	const AEnemyBase* Enemy = Cast<AEnemyBase>(Speaker);
	const float Pitch = (Enemy ? Enemy->GetVoicePitch() : 1.0f)
		* FMath::FRandRange(1.0f - Voice->PitchJitter, 1.0f + Voice->PitchJitter);
	const float Volume = FMath::FRandRange(1.0f - Voice->VolumeJitter, 1.0f);
	Playing.Add(PlayVoice(Speaker, Sound, VoiceFullRange, VoiceFalloff, Pitch, Volume, Set->FaceClips.FindRef(Sound)));

	// The bark's face: held for the line and a moment more while it settles.
	if (ABopisCharacterBase* Character = Cast<ABopisCharacterBase>(Speaker))
	{
		Character->PlayExpression(Lines->Expression, Sound->GetDuration() / Pitch + 0.6f);
	}
	NextAllowed.Add(Type, Now + Lines->Cooldown);
	LastPlayed.Add(Type, Sound);
	return true;
}

UAudioComponent* UBarkSubsystem::PlayVoice(AActor* Speaker, USoundBase* Sound, float FullRange, float Falloff,
	float Pitch, float Volume, UAnimSequenceBase* Face)
{
	UAudioComponent* Voice = NewObject<UAudioComponent>(Speaker);
	Voice->SetSound(Sound);
	Voice->bAutoDestroy = true;
	Voice->bOverrideAttenuation = true;
	Voice->AttenuationOverrides.bAttenuate = true;
	Voice->AttenuationOverrides.bSpatialize = true;
	Voice->AttenuationOverrides.AttenuationShape = EAttenuationShape::Sphere;
	Voice->AttenuationOverrides.AttenuationShapeExtents = FVector(FullRange, 0.0f, 0.0f);
	Voice->AttenuationOverrides.FalloffDistance = Falloff;

	const ACharacter* Character = Cast<ACharacter>(Speaker);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (Body && Body->DoesSocketExist(TEXT("head")))
	{
		Voice->SetupAttachment(Body, TEXT("head"));
	}
	else
	{
		Voice->SetupAttachment(Speaker->GetRootComponent());
	}
	Voice->RegisterComponent();
	Voice->SetPitchMultiplier(Pitch);
	Voice->SetVolumeMultiplier(Volume);

	UAnimInstance* Anim = Body ? Body->GetAnimInstance() : nullptr;
	if (Face && Anim)
	{
		// The mouth follows the voice, not the clock: slow motion slows sounds by the audio pitch
		// but montages by time dilation (Focus: 0.6 against 0.3), so a montage left alone drifts
		// off its line. Bound before Play, since a voice only reports its progress if it is.
		const TSharedRef<FFaceSync> Sync = MakeShared<FFaceSync>();
		Sync->Anim = Anim;
		Sync->Speaker = Speaker;
		Sync->VoiceSpeed = Pitch;
		Voice->OnAudioPlaybackPercentNative.AddWeakLambda(Anim,
			[Sync](const UAudioComponent*, const USoundWave*, const float Percent) { Sync->Update(Percent); });
		Voice->OnAudioFinishedNative.AddWeakLambda(Anim, [Sync](UAudioComponent*)
		{
			// Done or cut short: the mouth stops with the voice. (Montage_Stop with no montage
			// would stop every montage, rolls included, hence the check.)
			UAnimInstance* Owner = Sync->Anim.Get();
			if (Owner && Sync->Montage.IsValid())
			{
				Owner->Montage_Stop(0.1f, Sync->Montage.Get());
			}
		});
		Voice->Play();

		// A new line on the slot replaces the last, so a death scream cuts off whatever he was
		// mid-way through (the old line's sync then stops, as its montage isn't playing).
		Sync->Montage = Anim->PlaySlotAnimationAsDynamicMontage(Face, TEXT("Face"), 0.05f, 0.1f, Pitch);
	}
	else
	{
		// No clip: the head flaps the jaw to this voice's loudness instead.
		Voice->ComponentTags.Add(UBopisHeadAnimInstance::FlapVoiceTag);
		Voice->Play();
	}
	return Voice;
}

float UBarkSubsystem::AssignPitch(const AActor* Speaker, const UBarkVoice* Voice)
{
	ReleasePitch(Speaker);
	if (!Voice)
	{
		return 1.0f;
	}
	const float Min = FMath::Min(Voice->PitchMin, Voice->PitchMax);
	const float Max = FMath::Max(Voice->PitchMin, Voice->PitchMax);

	// What the voice's other speakers already have, low to high.
	TArray<float> Taken;
	for (const FAssignedPitch& Assigned : AssignedPitches)
	{
		if (Assigned.Voice.Get() == Voice)
		{
			Taken.Add(Assigned.Pitch);
		}
	}
	Taken.Sort();

	float Pitch = FMath::FRandRange(Min, Max);
	if (!Taken.IsEmpty())
	{
		// The emptiest spot: an end of the range, or the middle of the widest gap between two
		// taken pitches; then a little jitter so the spacing doesn't sound mechanical.
		float Clearance = Taken[0] - Min;
		Pitch = Min;
		if (Max - Taken.Last() > Clearance)
		{
			Clearance = Max - Taken.Last();
			Pitch = Max;
		}
		for (int32 Index = 1; Index < Taken.Num(); ++Index)
		{
			const float HalfGap = (Taken[Index] - Taken[Index - 1]) * 0.5f;
			if (HalfGap > Clearance)
			{
				Clearance = HalfGap;
				Pitch = Taken[Index - 1] + HalfGap;
			}
		}
		const float Jitter = Clearance * Voice->PitchSpreadJitter;
		Pitch = FMath::Clamp(Pitch + FMath::FRandRange(-Jitter, Jitter), Min, Max);
	}

	AssignedPitches.Add({ Speaker, Voice, Pitch });
	return Pitch;
}

void UBarkSubsystem::ReleasePitch(const AActor* Speaker)
{
	// Also drops speakers that went away without dying (level unload, a destroyed actor).
	AssignedPitches.RemoveAll([Speaker](const FAssignedPitch& Assigned)
	{
		return !Assigned.Speaker.IsValid() || Assigned.Speaker.Get() == Speaker;
	});
}
