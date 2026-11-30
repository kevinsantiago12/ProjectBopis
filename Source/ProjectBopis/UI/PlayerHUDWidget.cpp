#include "UI/PlayerHUDWidget.h"
#include "UI/SubtitleWidget.h"
#include "UI/InteractPromptWidget.h"
#include "UI/GameMessageWidget.h"
#include "Blueprint/WidgetTree.h"
#include "Components/PanelWidget.h"

void UPlayerHUDWidget::NativeConstruct()
{
	Super::NativeConstruct();

	Combat = FFadeGroup();
	Combat.Reasons = 0xFF;
	Prompts = FFadeGroup();
	Prompts.Reasons = static_cast<uint8>(EHUDHideReason::Cutscene) | static_cast<uint8>(EHUDHideReason::KillCam);

	UPanelWidget* Root = Cast<UPanelWidget>(GetRootWidget());
	if (!Root)
	{
		return;
	}
	for (UWidget* Element : Root->GetAllChildren())
	{
		bool bHoldsSubtitles = false;
		bool bHoldsPrompt = false;
		UWidgetTree::ForWidgetAndChildren(Element, [&bHoldsSubtitles, &bHoldsPrompt](UWidget* Each)
		{
			bHoldsSubtitles |= Each->IsA<USubtitleWidget>();
			bHoldsPrompt |= Each->IsA<UInteractPromptWidget>() || Each->IsA<UGameMessageWidget>();
		});
		// The subtitles stay up: a cutscene's lines still need them.
		if (!bHoldsSubtitles)
		{
			(bHoldsPrompt ? Prompts : Combat).Elements.Add(Element);
		}
	}
}

void UPlayerHUDWidget::SetHiddenFor(EHUDHideReason Reason, bool bHidden, bool bInstant)
{
	const uint8 Bit = static_cast<uint8>(Reason);
	HiddenFor = bHidden ? (HiddenFor | Bit) : (HiddenFor & ~Bit);
	UpdateGroup(Combat, bInstant);
	UpdateGroup(Prompts, bInstant);
}

void UPlayerHUDWidget::UpdateGroup(FFadeGroup& Group, bool bInstant)
{
	Group.TargetOpacity = (HiddenFor & Group.Reasons) ? 0.0f : 1.0f;
	const float Seconds = Group.TargetOpacity > Group.Opacity ? FadeInSeconds : FadeOutSeconds;
	if (bInstant || Seconds <= 0.0f)
	{
		Group.Opacity = Group.TargetOpacity;
		ApplyOpacity(Group);
	}
}

void UPlayerHUDWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	// Real time (Slate's clock), so slow motion never drags a fade out.
	for (FFadeGroup* Group : { &Combat, &Prompts })
	{
		if (Group->Opacity == Group->TargetOpacity)
		{
			continue;
		}
		const float Seconds = Group->TargetOpacity > Group->Opacity ? FadeInSeconds : FadeOutSeconds;
		Group->Opacity = FMath::FInterpConstantTo(Group->Opacity, Group->TargetOpacity, InDeltaTime,
			1.0f / FMath::Max(Seconds, KINDA_SMALL_NUMBER));
		ApplyOpacity(*Group);
	}
}

void UPlayerHUDWidget::ApplyOpacity(const FFadeGroup& Group)
{
	for (const TWeakObjectPtr<UWidget>& Element : Group.Elements)
	{
		if (UWidget* Each = Element.Get())
		{
			Each->SetRenderOpacity(Group.Opacity);
		}
	}
}
