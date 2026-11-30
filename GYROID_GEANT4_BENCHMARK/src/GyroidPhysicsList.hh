#pragma once
#include "G4VModularPhysicsList.hh"
class GyroidPhysicsList final : public G4VModularPhysicsList {
public:
  GyroidPhysicsList();
  void SetCuts() override;
};
