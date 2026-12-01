#include "ActionInitialization.hh"
#include "PrimaryGeneratorAction.hh"
#include "SteppingAction.hh"
void ActionInitialization::Build() const {
  SetUserAction(new PrimaryGeneratorAction(momentumGeV_));
  SetUserAction(new SteppingAction());
}
