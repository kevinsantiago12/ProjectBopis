// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "HealthComponent.generated.h"

/** Health that damage takes away. The owner decides what dying means. */
UCLASS(ClassGroup = (Custom), meta = (BlueprintSpawnableComponent))
class PROJECTBOPIS_API UHealthComponent : public UActorComponent
{
	GENERATED_BODY()

public:

	UHealthComponent();

	/** Takes Amount off health. Returns true only for the blow that empties it. */
	bool ApplyDamage(float Amount);

	/** Gives Amount back, up to MaxHealth. Nothing once depleted — healing doesn't revive. */
	void Heal(float Amount);

	/** Sets health outright (a checkpoint putting it back), between 1 and MaxHealth. */
	void SetHealth(float NewHealth) { Health = FMath::Clamp(NewHealth, 1.0f, MaxHealth); }

	UFUNCTION(BlueprintPure, Category = "Health")
	float GetHealth() const { return Health; }

	UFUNCTION(BlueprintPure, Category = "Health")
	float GetMaxHealth() const { return MaxHealth; }

	UFUNCTION(BlueprintPure, Category = "Health")
	bool IsDepleted() const { return Health <= 0.0f; }

protected:

	virtual void BeginPlay() override;

	UPROPERTY(EditAnywhere, Category = "Health", meta = (ClampMin = "1.0"))
	float MaxHealth = 100.0f;

	/** Damage takes health down but never empties it — for testing, and the player until
	    player death exists. */
	UPROPERTY(EditAnywhere, Category = "Health")
	bool bUnkillable = false;

private:

	float Health = 0.0f;
};
