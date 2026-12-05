// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "BopisHeadAnimInstance.generated.h"

/**
 *  Native parent of the CC head's AnimBP (ABP_CCHead_Bopis). The head copies the body's pose and
 *  curves; this adds what the body's clips don't carry: blinks and small eye movements, and the jaw
 *  for lines with no face clip. The AnimGraph adds these curves to the copied ones (Modify Curve,
 *  Add mode) before the ARKit and viseme pose blends. Distant or off-screen heads skip all of it:
 *  bFaceActive switches the pose blends off.
 *  Curve properties are double, not float, to match Blueprint's Float (see UProjectBopisAnimInstance).
 */
UCLASS()
class PROJECTBOPIS_API UBopisHeadAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

public:
	/** On a voice's audio component: a line with no face clip, so the head flaps the jaw to it. */
	static const FName FlapVoiceTag;

protected:

	virtual void NativeInitializeAnimation() override;
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

	// ---- Gate ----

	/** The face is worth animating: the head is at MaxFaceLOD or nearer and was on screen recently.
	    When false, the AnimGraph's Blend Poses by Bool skips both pose blends. */
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face")
	bool bFaceActive = true;

	/** Furthest LOD that still animates the face. */
	UPROPERTY(EditDefaultsOnly, Category = "Face", meta = (ClampMin = "0"))
	int32 MaxFaceLOD = 1;

	/** Seconds off screen before the face stops. */
	UPROPERTY(EditDefaultsOnly, Category = "Face", meta = (ClampMin = "0.0"))
	float OffscreenGraceTime = 0.25f;

	// ---- Curves the Modify Curve node adds (ARKit names) ----

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeBlinkLeft = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeBlinkRight = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookInLeft = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookOutLeft = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookUpLeft = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookDownLeft = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookInRight = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookOutRight = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookUpRight = 0.0;

	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double EyeLookDownRight = 0.0;

	/** The jaw for a spoken line with no face clip (from the voice's loudness). */
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Face|Curves")
	double JawOpen = 0.0;

	// ---- Blinks ----

	/** Seconds between blinks, picked at random in this range each time. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.5"))
	float BlinkIntervalMin = 2.0f;

	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.5"))
	float BlinkIntervalMax = 6.0f;

	/** One blink, shut and open again (seconds). */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.05"))
	float BlinkDuration = 0.18f;

	/** How much of the blink is the lids closing; the rest is them opening, which is slower. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.1", ClampMax = "0.9"))
	float BlinkCloseFraction = 0.35f;

	/** Chance that a second blink follows straight after one. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float DoubleBlinkChance = 0.15f;

	/** Gap before that second blink (seconds). */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.0"))
	float DoubleBlinkGap = 0.1f;

	/** How shut a dead character's lids stay, 0..1. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Blink", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float DeadLidClosure = 0.5f;

	// ---- Eye darts ----

	/** Seconds between glances, picked at random in this range each time. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Eyes", meta = (ClampMin = "0.1"))
	float DartIntervalMin = 0.6f;

	UPROPERTY(EditDefaultsOnly, Category = "Face|Eyes", meta = (ClampMin = "0.1"))
	float DartIntervalMax = 2.5f;

	/** Furthest a glance goes sideways and up/down, as ARKit curve weights (1 is the eye's full turn). */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Eyes", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float DartMaxYaw = 0.25f;

	UPROPERTY(EditDefaultsOnly, Category = "Face|Eyes", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float DartMaxPitch = 0.12f;

	/** Chance a glance goes back to straight ahead rather than somewhere new. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Eyes", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float DartRecentreChance = 0.4f;

	/** How fast the eyes reach a glance (interp speed). Real eye darts are near-instant. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Eyes", meta = (ClampMin = "1.0"))
	float DartSpeed = 25.0f;

	// ---- Jaw flap (lines with no face clip) ----

	/** Loudness to jaw: the wave's baked envelope (speech sits around 0.05-0.3) times this. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Jaw", meta = (ClampMin = "0.0"))
	float JawGain = 3.0f;

	/** Furthest the jaw opens while talking. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Jaw", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float JawMax = 0.5f;

	/** How fast the jaw opens and closes (interp speeds). It closes slower than it opens. */
	UPROPERTY(EditDefaultsOnly, Category = "Face|Jaw", meta = (ClampMin = "1.0"))
	float JawOpenSpeed = 25.0f;

	UPROPERTY(EditDefaultsOnly, Category = "Face|Jaw", meta = (ClampMin = "1.0"))
	float JawCloseSpeed = 12.0f;

private:

	void UpdateBlink();
	void UpdateJaw(float DeltaSeconds);
	void UpdateEyeDarts(float DeltaSeconds);

	/** Sets the eight eye-look curves from one gaze: Yaw positive toward the character's right,
	    Pitch positive up, both in curve weights. */
	void SetEyeLook(double Yaw, double Pitch);

	/** This face's own clock: runs only while the face is active, so a blink pauses rather than
	    being skipped. */
	float FaceTime = 0.0f;

	float NextBlinkTime = 0.0f;

	/** When the current blink started, or -1 between blinks. */
	float BlinkStartTime = -1.0f;

	float NextDartTime = 0.0f;
	FVector2D DartTarget = FVector2D::ZeroVector;
	FVector2D EyeLook = FVector2D::ZeroVector;

	/** Clock for the talking rhythm, for waves without a baked envelope. */
	float JawTime = 0.0f;

	/** How shut the lids already are from the body's curves (the expression underneath), per side.
	    The blink adds only what's left to close. */
	float BaseLidLeft = 0.0f;
	float BaseLidRight = 0.0f;
};
