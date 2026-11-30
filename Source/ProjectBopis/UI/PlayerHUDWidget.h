// Fill out your copyright notice in the Description page of Project Settings.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "PlayerHUDWidget.generated.h"

/** Why the HUD is faded out. It comes back once none of them holds. */
enum class EHUDHideReason : uint8
{
	Cutscene   = 1 << 0,
	KillCam    = 1 << 1,
	WalkAround = 1 << 2
};

/**
 * Container for the player's HUD elements. The layout lives in WBP_PlayerHUD, and each element
 * sources its own state. HUD-wide behaviour lives here: fading out for a cutscene or the kill
 * cam and back.
 */
UCLASS()
class PROJECTBOPIS_API UPlayerHUDWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Fades the HUD out for this reason, or clears it; back in once no reason holds. Subtitles
	    stay up; in a walk-around the interact prompt and game messages do too. bInstant: no fade. */
	void SetHiddenFor(EHUDHideReason Reason, bool bHidden, bool bInstant = false);

protected:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

	/** Seconds to fade out as a cutscene starts. 0: at once. */
	UPROPERTY(EditAnywhere, Category = "HUD|Fade", meta = (ClampMin = "0.0"))
	float FadeOutSeconds = 0.3f;

	/** Seconds to fade back in after it. */
	UPROPERTY(EditAnywhere, Category = "HUD|Fade", meta = (ClampMin = "0.0"))
	float FadeInSeconds = 0.6f;

private:
	/** Elements fading together, and the EHUDHideReason bits that fade them. */
	struct FFadeGroup
	{
		TArray<TWeakObjectPtr<UWidget>> Elements;
		uint8 Reasons = 0;
		float Opacity = 1.0f;
		float TargetOpacity = 1.0f;
	};

	/** Combat: bars, items, reticle, hit markers; out for every reason. Prompts: the interact
	    prompt and game messages; out for cutscenes and the kill cam only. */
	FFadeGroup Combat;
	FFadeGroup Prompts;

	void UpdateGroup(FFadeGroup& Group, bool bInstant);
	static void ApplyOpacity(const FFadeGroup& Group);

	/** The reasons it's out (EHUDHideReason bits). */
	uint8 HiddenFor = 0;
};
