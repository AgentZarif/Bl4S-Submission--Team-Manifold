#pragma once
#include "G4VUserActionInitialization.hh"
class ActionInitialization final : public G4VUserActionInitialization {
public:
  explicit ActionInitialization(double momentumGeV = 2.5) : momentumGeV_(momentumGeV) {}
  void Build() const override;
private:
  double momentumGeV_;
};
