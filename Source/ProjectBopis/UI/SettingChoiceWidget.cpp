#include "UI/SettingChoiceWidget.h"
#include "BopisGameUserSettings.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "Framework/Application/SlateApplication.h"

namespace
{
	/** The frame rate caps on offer; 0 is no cap. */
	constexpr float FrameRateChoices[] = { 30.0f, 60.0f, 120.0f, 144.0f, 0.0f };

	/** Where Limit is in FrameRateChoices, or INDEX_NONE. */
	int32 FindFrameRate(float Limit)
	{
		for (int32 Index = 0; Index < UE_ARRAY_COUNT(FrameRateChoices); ++Index)
		{
			if (FMath::IsNearlyEqual(Limit, FrameRateChoices[Index], 0.5f))
			{
				return Index;
			}
		}
		return INDEX_NONE;
	}
}

void USettingChoiceWidget::NativePreConstruct()
{
	Super::NativePreConstruct();
	ShowValue();   // in the designer too
}

void USettingChoiceWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();

	// The row itself takes the focus: there's no Slate control inside to hand it to.
	SetIsFocusable(true);
}

FNavigationReply USettingChoiceWidget::NativeOnNavigation(const FGeometry& MyGeometry, const FNavigationEvent& InNavigationEvent,
	const FNavigationReply& InDefaultReply)
{
	// Left and right change it; up and down move on through the page as usual.
	switch (InNavigationEvent.GetNavigationType())
	{
	case EUINavigation::Left:
		Step(-1);
		return FNavigationReply::Stop();
	case EUINavigation::Right:
		Step(1);
		return FNavigationReply::Stop();
	default:
		return Super::NativeOnNavigation(MyGeometry, InNavigationEvent, InDefaultReply);
	}
}

FReply USettingChoiceWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	// Accept (Enter, Space, the pad's bottom face button) steps on, like a click.
	if (FSlateApplication::Get().GetNavigationActionFromKey(InKeyEvent) == EUINavigationAction::Accept
		|| InKeyEvent.GetKey() == EKeys::Gamepad_FaceButton_Bottom)
	{
		Step(1);
		return FReply::Handled();
	}
	return Super::NativeOnKeyDown(InGeometry, InKeyEvent);
}

FReply USettingChoiceWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	if (InMouseEvent.GetEffectingButton() != EKeys::LeftMouseButton)
	{
		return Super::NativeOnMouseButtonDown(InGeometry, InMouseEvent);
	}

	// The back arrow steps back; anywhere else on the row steps on.
	const bool bBack = PrevArrow && PrevArrow->GetCachedGeometry().IsUnderLocation(InMouseEvent.GetScreenSpacePosition());
	Step(bBack ? -1 : 1);
	return FReply::Handled();
}

void USettingChoiceWidget::Step(int32 Direction)
{
	const int32 Count = NumChoices();
	ApplyChoice((CurrentIndex() + Direction + Count) % Count);
	ShowValue();
}

int32 USettingChoiceWidget::NumChoices() const
{
	return Setting == EPlayerChoice::VSync ? 2 : UE_ARRAY_COUNT(FrameRateChoices);
}

int32 USettingChoiceWidget::CurrentIndex() const
{
	const UBopisGameUserSettings* Settings = UBopisGameUserSettings::Get();
	if (Setting == EPlayerChoice::VSync)
	{
		return Settings && Settings->IsVSyncEnabled() ? 1 : 0;
	}

	const int32 Found = FindFrameRate(Settings ? Settings->GetFrameRateLimit() : UBopisGameUserSettings::DefaultFrameRateLimit);
	return Found != INDEX_NONE ? Found : FindFrameRate(UBopisGameUserSettings::DefaultFrameRateLimit);
}

void USettingChoiceWidget::ApplyChoice(int32 Index)
{
	UBopisGameUserSettings* Settings = UBopisGameUserSettings::Get();
	if (!Settings)
	{
		return;
	}

	if (Setting == EPlayerChoice::VSync)
	{
		Settings->SetVSyncEnabled(Index == 1);
	}
	else
	{
		Settings->SetFrameRateLimit(FrameRateChoices[Index]);
	}
	Settings->ApplyFrameRateSettings();
	Settings->SaveSettings();
}

void USettingChoiceWidget::ShowValue()
{
	if (!ValueText)
	{
		return;
	}

	const int32 Index = CurrentIndex();
	if (Setting == EPlayerChoice::VSync)
	{
		ValueText->SetText(Index == 1 ? NSLOCTEXT("Options", "On", "On") : NSLOCTEXT("Options", "Off", "Off"));
	}
	else
	{
		const float Limit = FrameRateChoices[Index];
		ValueText->SetText(Limit > 0.0f ? FText::AsNumber(FMath::RoundToInt(Limit)) : NSLOCTEXT("Options", "Unlimited", "Unlimited"));
	}
}

void USettingChoiceWidget::ApplyLook()
{
	Super::ApplyLook();   // the label and the frame

	if (Background)
	{
		Background->SetBrushColor(IsHighlighted() ? HighlightColor : NormalColor);
	}

	// The value and its arrows read like the label, on either background.
	const FSlateColor TextColor(IsHighlighted() ? HighlightTextColor : NormalTextColor);
	for (UTextBlock* Part : { ValueText.Get(), PrevArrow.Get(), NextArrow.Get() })
	{
		if (Part)
		{
			Part->SetColorAndOpacity(TextColor);
		}
	}
}
