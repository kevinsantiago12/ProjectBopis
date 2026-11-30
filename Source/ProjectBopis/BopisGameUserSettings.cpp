#include "BopisGameUserSettings.h"
#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"

UBopisGameUserSettings* UBopisGameUserSettings::Get()
{
	return GEngine ? Cast<UBopisGameUserSettings>(GEngine->GetGameUserSettings()) : nullptr;
}

void UBopisGameUserSettings::LoadSettings(bool bForceReload)
{
	Super::LoadSettings(bForceReload);

	// Files saved before the 60 fps cap and V-sync were the defaults get them once; after that,
	// whatever the player picks stands. (A new file gets them from SetToDefaults.)
	if (BopisSettingsVersion < 1)
	{
		SetFrameRateLimit(DefaultFrameRateLimit);
		SetVSyncEnabled(true);
		BopisSettingsVersion = 1;
	}

	// A hand-edited file can't leave the view frozen or spinning.
	SetMouseSensitivity(MouseSensitivity);
	SetControllerSensitivity(ControllerSensitivity);
	SetMouseAimSensitivity(MouseAimSensitivity);
}

void UBopisGameUserSettings::SetToDefaults()
{
	Super::SetToDefaults();
	SetFrameRateLimit(DefaultFrameRateLimit);
	SetVSyncEnabled(true);
}

void UBopisGameUserSettings::ApplyFrameRateSettings()
{
	// The same two the engine sets from these settings at start-up.
	if (GEngine)
	{
		GEngine->SetMaxFPS(FMath::Max(GetFrameRateLimit(), 0.0f));
	}
	if (IConsoleVariable* VSync = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync")))
	{
		VSync->Set(IsVSyncEnabled() ? 1 : 0, ECVF_SetByGameSetting);
	}
}

void UBopisGameUserSettings::SetMouseSensitivity(float Value)
{
	MouseSensitivity = FMath::Clamp(Value, MinSensitivity, MaxSensitivity);
}

void UBopisGameUserSettings::SetControllerSensitivity(float Value)
{
	ControllerSensitivity = FMath::Clamp(Value, MinSensitivity, MaxSensitivity);
}

void UBopisGameUserSettings::SetMouseAimSensitivity(float Value)
{
	MouseAimSensitivity = FMath::Clamp(Value, MinSensitivity, MaxSensitivity);
}
