#pragma once

#include "CoreMinimal.h"
#include "UI/MenuItemWidget.h"
#include "SettingChoiceWidget.generated.h"

class UBorder;
class UTextBlock;

/** Which of the player's settings a choice row changes. */
UENUM(BlueprintType)
enum class EPlayerChoice : uint8
{
	FrameRateLimit,
	VSync
};

/** A player setting picked from a short list, for the Options page: "Frame Rate Cap  < 60 >". The
    Blueprint child (WBP_SettingChoice) holds the look: optional Text Blocks "Label", "ValueText",
    "PrevArrow" and "NextArrow", a Border "Background" and the FocusFrame. Each copy sets its Text
    and Setting in the designer. Left and right step through the list (up and down move on), Accept
    steps on, a click on PrevArrow steps back and anywhere else on. A change takes effect and is
    saved at once. */
UCLASS(Abstract)
class PROJECTBOPIS_API USettingChoiceWidget : public UMenuItemWidget
{
	GENERATED_BODY()

protected:
	virtual void NativePreConstruct() override;
	virtual void NativeOnInitialized() override;
	virtual FNavigationReply NativeOnNavigation(const FGeometry& MyGeometry, const FNavigationEvent& InNavigationEvent,
		const FNavigationReply& InDefaultReply) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual void ApplyLook() override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Menu")
	EPlayerChoice Setting = EPlayerChoice::FrameRateLimit;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> ValueText;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> PrevArrow;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UTextBlock> NextArrow;

	UPROPERTY(meta = (BindWidgetOptional))
	TObjectPtr<UBorder> Background;

private:
	/** Moves one choice along (-1 back, +1 on), wrapping round, and applies it. */
	void Step(int32 Direction);

	int32 NumChoices() const;

	/** Where the current setting is in the list. A cap not on it (a hand-edited file) counts as the default. */
	int32 CurrentIndex() const;

	/** Puts choice Index into effect and saves it. */
	void ApplyChoice(int32 Index);

	/** The current setting, as the row shows it. */
	void ShowValue();
};
