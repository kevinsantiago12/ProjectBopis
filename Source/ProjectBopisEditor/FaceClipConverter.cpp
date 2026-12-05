// Copyright Epic Games, Inc. All Rights Reserved.

#include "FaceClipConverter.h"
#include "OVRLipSyncFrame.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimData/CurveIdentifier.h"
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "ContentBrowserModule.h"
#include "FileHelpers.h"
#include "Framework/MultiBox/MultiBoxBuilder.h"
#include "Misc/PackageName.h"
#include "Sound/SoundWave.h"

#define LOCTEXT_NAMESPACE "FaceClipConverter"

namespace FaceClipConverter
{
namespace
{
	/** The skeleton ABP_Player runs on: face clips play in its Face slot. */
	const TCHAR* BodySkeletonPath = TEXT("/Game/Characters/Mannequins/Meshes/SK_Mannequin.SK_Mannequin");

	/** OVRLipSync's 15 visemes in its own order, named as the poses in CC2's Viseme_Mapping_Pose_PoseAsset. */
	const TCHAR* VisemeCurves[] = { TEXT("sil"), TEXT("PP"), TEXT("FF"), TEXT("TH"), TEXT("DD"), TEXT("kk"), TEXT("CH"),
		TEXT("SS"), TEXT("nn"), TEXT("RR"), TEXT("aa"), TEXT("E"), TEXT("ih"), TEXT("oh"), TEXT("ou") };

	/** OVRLipSync bakes 100 frames a second. */
	constexpr int32 FramesPerSecond = 100;

	/** Frames averaged on either side of each one (1 = a 30 ms window), to take the jitter out of the scores. */
	constexpr int32 SmoothRadius = 1;

	/** Unsharp mask: each value is pushed away from its 90 ms average, so the mouth closes between syllables. */
	constexpr float SharpenAmount = 1.2f;
	constexpr int32 SharpenRadius = 4;

	/** The lips form just before you hear them: frames the mouth leads the voice by, after alignment. */
	constexpr int32 LeadFrames = 3;

	/** Longest lag the voice alignment looks for (30 frames = 300 ms). */
	constexpr int32 MaxLagFrames = 30;

	/** The lag used when a clip's own match isn't clear (screams, weak bakes): about the typical lag on clearly matched lines. */
	constexpr int32 DefaultLagFrames = 4;

	/** How open each viseme leaves the mouth, in VisemeCurves' order. Only used to line a clip up with its voice. */
	constexpr float VisemeOpenness[] = { 0.0f, 0.0f, 0.1f, 0.3f, 0.3f, 0.4f, 0.3f, 0.2f, 0.2f, 0.4f, 1.0f, 0.7f, 0.5f, 0.8f, 0.5f };

	/** Scales every viseme weight, then clamped to 1. Raise it if mouths look timid. */
	constexpr float VisemeGain = 1.0f;

	/** How far laughter pushes the mouth corners up (MouthSmileLeft/Right). */
	constexpr float LaughterToSmile = 0.5f;

	FDelegateHandle MenuHandle;

	/** Each value averaged with Radius frames either side. */
	TArray<float> BoxAverage(const TArray<float>& Values, int32 Radius)
	{
		TArray<float> Out;
		Out.SetNumUninitialized(Values.Num());
		for (int32 Frame = 0; Frame < Values.Num(); ++Frame)
		{
			const int32 First = FMath::Max(0, Frame - Radius);
			const int32 Last = FMath::Min(Values.Num() - 1, Frame + Radius);
			float Sum = 0.0f;
			for (int32 Other = First; Other <= Last; ++Other)
			{
				Sum += Values[Other];
			}
			Out[Frame] = Sum / (Last - First + 1);
		}
		return Out;
	}

	/** One key per frame: de-jittered, sharpened, moved Shift frames earlier, gained, clamped to 0..1. */
	TArray<FRichCurveKey> MakeKeys(const TArray<float>& Values, float Gain, int32 Shift)
	{
		const TArray<float> Smooth = BoxAverage(Values, SmoothRadius);
		const TArray<float> Wide = BoxAverage(Smooth, SharpenRadius);
		TArray<FRichCurveKey> Keys;
		Keys.Reserve(Values.Num());
		for (int32 Frame = 0; Frame < Values.Num(); ++Frame)
		{
			const int32 From = FMath::Min(Frame + Shift, Values.Num() - 1);
			const float Sharp = Smooth[From] + SharpenAmount * (Smooth[From] - Wide[From]);
			Keys.Emplace(static_cast<float>(Frame) / FramesPerSecond, FMath::Clamp(Sharp * Gain, 0.0f, 1.0f));
		}
		return Keys;
	}

	/** The voice's loudness, one value per frame (RMS over 10 ms of the first channel). Empty without imported audio. */
	TArray<float> VoiceEnvelope(const FString& WavePath, int32 NumFrames)
	{
		TArray<float> Envelope;
		const USoundWave* Wave = LoadObject<USoundWave>(nullptr, *WavePath);
		TArray<uint8> PCM;
		uint32 SampleRate = 0;
		uint16 NumChannels = 0;
		if (!Wave || !Wave->GetImportedSoundWaveData(PCM, SampleRate, NumChannels) || SampleRate == 0 || NumChannels == 0)
		{
			return Envelope;
		}
		const int16* Samples = reinterpret_cast<const int16*>(PCM.GetData());
		const int32 NumSamples = PCM.Num() / static_cast<int32>(sizeof(int16)) / NumChannels;
		const int32 Hop = static_cast<int32>(SampleRate) / FramesPerSecond;
		Envelope.SetNumZeroed(NumFrames);
		for (int32 Frame = 0; Frame < NumFrames; ++Frame)
		{
			double Sum = 0.0;
			int32 Count = 0;
			for (int32 Sample = Frame * Hop; Sample < FMath::Min((Frame + 1) * Hop, NumSamples); ++Sample, ++Count)
			{
				const double Value = Samples[Sample * NumChannels] / 32768.0;
				Sum += Value * Value;
			}
			Envelope[Frame] = Count > 0 ? static_cast<float>(FMath::Sqrt(Sum / Count)) : 0.0f;
		}
		return Envelope;
	}

	/** Frames the mouth trails the voice by. The best-matching lag (cosine of the two shapes) only when it is clearly
	 *  right: a good match, not at the search's limit, and clearly better than the default. Else the default. */
	int32 FindLag(const TArray<float>& Voice, const TArray<float>& Mouth)
	{
		const auto Centred = [](const TArray<float>& In)
		{
			double Mean = 0.0;
			for (const float Value : In)
			{
				Mean += Value;
			}
			Mean /= FMath::Max(In.Num(), 1);
			TArray<double> Out;
			for (const float Value : In)
			{
				Out.Add(Value - Mean);
			}
			return Out;
		};
		const TArray<double> V = Centred(Voice);
		const TArray<double> M = Centred(Mouth);
		const auto Match = [&V, &M](int32 Lag)
		{
			double Dot = 0.0, VV = 0.0, MM = 0.0;
			for (int32 Frame = 0; Frame < V.Num() && Frame + Lag < M.Num(); ++Frame)
			{
				Dot += V[Frame] * M[Frame + Lag];
				VV += V[Frame] * V[Frame];
				MM += M[Frame + Lag] * M[Frame + Lag];
			}
			return VV > 0.0 && MM > 0.0 ? Dot / FMath::Sqrt(VV * MM) : 0.0;
		};

		int32 BestLag = 0;
		double BestMatch = -1.0;
		for (int32 Lag = 0; Lag <= MaxLagFrames; ++Lag)
		{
			const double Score = Match(Lag);
			if (Score > BestMatch)
			{
				BestMatch = Score;
				BestLag = Lag;
			}
		}
		const bool bClear = BestMatch >= 0.4 && BestLag < MaxLagFrames && BestMatch - Match(DefaultLagFrames) >= 0.1;
		return bClear ? BestLag : DefaultLagFrames;
	}

	/** Writes (or rewrites) one sequence's face clip. Adds its package to OutPackages for saving. */
	bool ConvertSequence(const FAssetData& SequenceAsset, TArray<UPackage*>& OutPackages)
	{
		const UOVRLipSyncFrameSequence* LipSync = Cast<UOVRLipSyncFrameSequence>(SequenceAsset.GetAsset());
		USkeleton* Skeleton = LoadObject<USkeleton>(nullptr, BodySkeletonPath);
		if (!LipSync || LipSync->FrameSequence.Num() == 0 || !Skeleton)
		{
			UE_LOG(LogTemp, Error, TEXT("Make Face Clip: can't convert %s (empty, or no body skeleton)"),
				*SequenceAsset.AssetName.ToString());
			return false;
		}

		// "Ranz_Spotted_01_LipSyncSequence" becomes "Ranz_Spotted_01_Face", in the same folder.
		FString ClipName = SequenceAsset.AssetName.ToString();
		ClipName.RemoveFromEnd(TEXT("_LipSyncSequence"));
		ClipName += TEXT("_Face");
		const FString PackagePath = FPackageName::GetLongPackagePath(SequenceAsset.PackageName.ToString()) / ClipName;

		// Reuse the clip if it exists, so re-running after a re-bake overwrites it.
		UAnimSequence* Clip = FPackageName::DoesPackageExist(PackagePath)
			? LoadObject<UAnimSequence>(nullptr, *(PackagePath + TEXT(".") + ClipName))
			: nullptr;
		const bool bNew = Clip == nullptr;
		if (bNew)
		{
			Clip = NewObject<UAnimSequence>(CreatePackage(*PackagePath), *ClipName, RF_Public | RF_Standalone);
			Clip->SetSkeleton(Skeleton);
			Clip->GetController().InitializeModel();
		}

		const TArray<FOVRLipSyncFrame>& Frames = LipSync->FrameSequence;
		const int32 NumFrames = Frames.Num();

		// Line the clip up with its own voice: the bake's delay correction leaves some lines up to 230 ms late.
		TArray<float> Mouth;
		Mouth.SetNumZeroed(NumFrames);
		for (int32 Frame = 0; Frame < NumFrames; ++Frame)
		{
			const TArray<float>& Scores = Frames[Frame].VisemeScores;
			for (int32 Viseme = 0; Viseme < Scores.Num() && Viseme < UE_ARRAY_COUNT(VisemeOpenness); ++Viseme)
			{
				Mouth[Frame] += VisemeOpenness[Viseme] * Scores[Viseme];
			}
		}
		FString WaveName = SequenceAsset.AssetName.ToString();
		WaveName.RemoveFromEnd(TEXT("_LipSyncSequence"));
		const FString WavePath = FPackageName::GetLongPackagePath(SequenceAsset.PackageName.ToString()) / WaveName
			+ TEXT(".") + WaveName;
		const TArray<float> Voice = VoiceEnvelope(WavePath, NumFrames);
		const int32 Lag = Voice.Num() > 0 ? FindLag(Voice, Mouth) : 0;
		const int32 Shift = Lag + LeadFrames;
		UE_LOG(LogTemp, Display, TEXT("Make Face Clip: %s lagged its voice by %d ms"), *ClipName, Lag * 1000 / FramesPerSecond);

		IAnimationDataController& Controller = Clip->GetController();
		Controller.OpenBracket(LOCTEXT("MakeFaceClipBracket", "Make face clip"), false);
		Controller.RemoveAllCurvesOfType(ERawCurveTrackTypes::RCT_Float, false);
		Controller.SetFrameRate(FFrameRate(FramesPerSecond, 1), false);
		Controller.SetNumberOfFrames(FFrameNumber(FMath::Max(NumFrames - 1, 1)), false);

		TArray<float> Values;
		Values.SetNumZeroed(NumFrames);
		for (int32 Viseme = 0; Viseme < UE_ARRAY_COUNT(VisemeCurves); ++Viseme)
		{
			for (int32 Frame = 0; Frame < NumFrames; ++Frame)
			{
				const TArray<float>& Scores = Frames[Frame].VisemeScores;
				Values[Frame] = Scores.IsValidIndex(Viseme) ? Scores[Viseme] : 0.0f;
			}
			const FAnimationCurveIdentifier CurveId(VisemeCurves[Viseme], ERawCurveTrackTypes::RCT_Float);
			Controller.AddCurve(CurveId, AACF_Editable, false);
			Controller.SetCurveKeys(CurveId, MakeKeys(Values, VisemeGain, Shift), false);
		}

		// Laughter lifts both mouth corners.
		for (int32 Frame = 0; Frame < NumFrames; ++Frame)
		{
			Values[Frame] = Frames[Frame].LaughterScore;
		}
		const TArray<FRichCurveKey> SmileKeys = MakeKeys(Values, LaughterToSmile, Shift);
		for (const TCHAR* Smile : { TEXT("MouthSmileLeft"), TEXT("MouthSmileRight") })
		{
			const FAnimationCurveIdentifier CurveId(Smile, ERawCurveTrackTypes::RCT_Float);
			Controller.AddCurve(CurveId, AACF_Editable, false);
			Controller.SetCurveKeys(CurveId, SmileKeys, false);
		}

		if (bNew)
		{
			Controller.NotifyPopulated();
		}
		Controller.CloseBracket(false);

		// Additive from the reference pose: no bone tracks means a zero bone delta, so only the curves reach the
		// body, added on top of whatever it's playing.
		Clip->AdditiveAnimType = AAT_LocalSpaceBase;
		Clip->RefPoseType = ABPT_RefPose;
		Clip->PostEditChange();
		Clip->MarkPackageDirty();
		if (bNew)
		{
			FAssetRegistryModule::AssetCreated(Clip);
		}

		OutPackages.Add(Clip->GetPackage());
		return true;
	}

	void MakeFaceClips(const TArray<FAssetData> Sequences)
	{
		TArray<UPackage*> Packages;
		for (const FAssetData& Sequence : Sequences)
		{
			ConvertSequence(Sequence, Packages);
		}
		UEditorLoadingAndSavingUtils::SavePackages(Packages, false);
		UE_LOG(LogTemp, Display, TEXT("Make Face Clip: %d of %d made"), Packages.Num(), Sequences.Num());
	}

	TSharedRef<FExtender> ExtendAssetMenu(const TArray<FAssetData>& SelectedAssets)
	{
		TSharedRef<FExtender> Extender = MakeShared<FExtender>();

		TArray<FAssetData> Sequences;
		for (const FAssetData& Asset : SelectedAssets)
		{
			if (Asset.AssetClassPath == UOVRLipSyncFrameSequence::StaticClass()->GetClassPathName())
			{
				Sequences.Add(Asset);
			}
		}

		if (Sequences.Num() > 0)
		{
			Extender->AddMenuExtension(TEXT("GetAssetActions"), EExtensionHook::After, nullptr,
				FMenuExtensionDelegate::CreateLambda([Sequences](FMenuBuilder& Menu)
				{
					Menu.AddMenuEntry(
						LOCTEXT("MakeFaceClip", "Make Face Clip"),
						LOCTEXT("MakeFaceClipTooltip", "Writes <Wave>_Face: an additive, curve-only clip of the visemes, for ABP_Player's Face slot"),
						FSlateIcon(),
						FUIAction(FExecuteAction::CreateLambda([Sequences]() { MakeFaceClips(Sequences); })));
				}));
		}
		return Extender;
	}
}

void Register()
{
	FContentBrowserModule& ContentBrowser = FModuleManager::LoadModuleChecked<FContentBrowserModule>(TEXT("ContentBrowser"));
	TArray<FContentBrowserMenuExtender_SelectedAssets>& Extenders = ContentBrowser.GetAllAssetViewContextMenuExtenders();
	Extenders.Add(FContentBrowserMenuExtender_SelectedAssets::CreateStatic(&ExtendAssetMenu));
	MenuHandle = Extenders.Last().GetHandle();
}

void Unregister()
{
	if (FContentBrowserModule* ContentBrowser = FModuleManager::GetModulePtr<FContentBrowserModule>(TEXT("ContentBrowser")))
	{
		ContentBrowser->GetAllAssetViewContextMenuExtenders().RemoveAll(
			[](const FContentBrowserMenuExtender_SelectedAssets& Extender) { return Extender.GetHandle() == MenuHandle; });
	}
}
}

#undef LOCTEXT_NAMESPACE
