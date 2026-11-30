#include "GyroidPhysicsList.hh"
#include "G4EmStandardPhysics_option3.hh"
#include "G4EmStandardPhysics_option4.hh"
#include "G4EmStandardPhysics.hh"
#include "G4SystemOfUnits.hh"

GyroidPhysicsList::GyroidPhysicsList() {
  SetVerboseLevel(1);
  defaultCutValue = 0.01*mm;
#if GYROID_EM_OPTION == 3
  RegisterPhysics(new G4EmStandardPhysics_option3());
#else
  RegisterPhysics(new G4EmStandardPhysics_option4());
#endif
}

void GyroidPhysicsList::SetCuts() { SetCutsWithDefault(); }
