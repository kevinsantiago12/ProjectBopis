#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "BarkSet.generated.h"

class USoundBase;
class UAnimSequenceBase;

/** The moments an enemy calls out. */
UENUM(BlueprintType)
enum class EBarkType : uint8
{
	/** First sight of the player. */
	Spotted,
	/** Searching, after losing the player. */
	LostSight,
	/** Starting a reload. */
	Reloading,
	/** Hit and still standing. */
	Hurt,
	/** Saw an ally die. */
	AllyDown,
	/** A grenade landed close. */
	Grenade,
	/** Killed. */
	Death
};

/** One type's lines, and how often they come. */
USTRUCT(BlueprintType)
struct FBarkLines
{
	GENERATED_BODY()

	/** Picked at random, never the same one twice running. */
	UPROPERTY(EditAnywhere, Category = "Bark")
	TArray<TObjectPtr<USoundBase>> Sounds;

	/** Chance (0-1) it's said when its moment comes. */
	UPROPERTY(EditAnywhere, Category = "Bark", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float Chance = 1.0f;

	/** Seconds before anyone in the level says this type again: one "there he is", not five. */
	UPROPERTY(EditAnywhere, Category = "Bark", meta = (ClampMin = "0.0"))
	float Cooldown = 3.0f;

	/** The face held while saying it (an expression from /Game/Characters/CC/Face/Expressions), on
	    the FaceBase slot, then back to the speaker's resting face. None: the resting face stays. */
	UPROPERTY(EditAnywhere, Category = "Bark")
	TObjectPtr<UAnimSequenceBase> Expression;
};

/** One voice's barks in one language. */
UCLASS(BlueprintType)
class PROJECTBOPIS_API UBarkSet : public UDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = "Bark")
	TMap<EBarkType, FBarkLines> Lines;

	/** Each sound's face clip (the `<Sound>_Face` that Make Face Clip writes beside it), played
	    on the speaker's Face slot with the line. Filled by name, by the button below or on any
	    edit of the set. A sound without one plays with a still mouth. */
	UPROPERTY(EditAnywhere, Category = "Bark|Face")
	TMap<TObjectPtr<USoundBase>, TObjectPtr<UAnimSequenceBase>> FaceClips;

	/** Rebuilds FaceClips from every line's `<Sound>_Face`. Editor only. */
	UFUNCTION(CallInEditor, Category = "Bark|Face")
	void FillFaceClips();

	/** The face clip Make Face Clip wrote for Sound, beside it, or none. Editor only (none in a game). */
	static UAnimSequenceBase* FindFaceClip(const USoundBase* Sound);

#if WITH_EDITOR
	virtual void PostEditChangeProperty(FPropertyChangedEvent& Event) override;
#endif
};

/** One voice (a thug, a boss) in every language it has. An enemy points at this. */
UCLASS(BlueprintType)
class PROJECTBOPIS_API UBarkVoice : public UDataAsset
{
	GENERATED_BODY()

public:
	/** By language code: "en", "tl"... */
	UPROPERTY(EditAnywhere, Category = "Bark")
	TMap<FName, TObjectPtr<UBarkSet>> Languages;

	/** Each speaker gets its own pitch from this range when it gets the voice, and keeps it for
	    every line it says — one set of clips sounds like several people. The bark subsystem
	    hands them out spread apart, away from the pitches the voice's other living speakers
	    have. 0.92–1.08 is a clear spread without chipmunks or giants. */
	UPROPERTY(EditAnywhere, Category = "Bark|Variation", meta = (ClampMin = "0.5", ClampMax = "1.5"))
	float PitchMin = 0.92f;

	UPROPERTY(EditAnywhere, Category = "Bark|Variation", meta = (ClampMin = "0.5", ClampMax = "1.5"))
	float PitchMax = 1.08f;

	/** How far a new speaker's pitch may stray from the emptiest spot in the range, as a share
	    of its distance to the nearest pitch already taken: 0 spaces them perfectly evenly. */
	UPROPERTY(EditAnywhere, Category = "Bark|Variation", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float PitchSpreadJitter = 0.3f;

	/** On top, each bark varies by up to ± this in pitch... */
	UPROPERTY(EditAnywhere, Category = "Bark|Variation", meta = (ClampMin = "0.0", ClampMax = "0.2"))
	float PitchJitter = 0.03f;

	/** ...and down to (1 − this) in volume, so a repeated line never lands identically. */
	UPROPERTY(EditAnywhere, Category = "Bark|Variation", meta = (ClampMin = "0.0", ClampMax = "0.5"))
	float VolumeJitter = 0.15f;

	/** The set in this language, else English, else none. */
	const UBarkSet* GetSet(FName Language) const
	{
		if (const TObjectPtr<UBarkSet>* Found = Languages.Find(Language))
		{
			return *Found;
		}
		const TObjectPtr<UBarkSet>* English = Languages.Find(TEXT("en"));
		return English ? English->Get() : nullptr;
	}
};
