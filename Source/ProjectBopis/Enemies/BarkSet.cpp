#include "Enemies/BarkSet.h"
#include "Animation/AnimSequenceBase.h"
#include "Misc/PackageName.h"
#include "Sound/SoundBase.h"

void UBarkSet::FillFaceClips()
{
#if WITH_EDITOR
	Modify();
	FaceClips.Reset();
	for (const TPair<EBarkType, FBarkLines>& Pair : Lines)
	{
		for (USoundBase* Sound : Pair.Value.Sounds)
		{
			if (UAnimSequenceBase* Face = FindFaceClip(Sound))
			{
				FaceClips.Add(Sound, Face);
			}
		}
	}
#endif
}

UAnimSequenceBase* UBarkSet::FindFaceClip(const USoundBase* Sound)
{
#if WITH_EDITOR
	if (!Sound)
	{
		return nullptr;
	}
	// /Game/Dialog/Tagalog/Spotted/Ranz_Spotted_03 → .../Ranz_Spotted_03_Face.Ranz_Spotted_03_Face
	const FString Package = Sound->GetPackage()->GetName() + TEXT("_Face");
	if (!FPackageName::DoesPackageExist(Package))
	{
		return nullptr;
	}
	return LoadObject<UAnimSequenceBase>(nullptr, *(Package + TEXT(".") + FPackageName::GetShortName(Package)));
#else
	return nullptr;
#endif
}

#if WITH_EDITOR
void UBarkSet::PostEditChangeProperty(FPropertyChangedEvent& Event)
{
	Super::PostEditChangeProperty(Event);
	FillFaceClips();
}
#endif
