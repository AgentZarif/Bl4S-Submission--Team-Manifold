#include "ActionInitialization.hh"
#include "PrimaryGeneratorAction.hh"
#include "SteppingAction.hh"

void ActionInitialization::Build() const {
  SetUserAction(new PrimaryGeneratorAction(momentumGeV_, beamProfile_, sigmaXmm_,
                                           sigmaYmm_, divergenceXMrad_, divergenceYMrad_,
                                           momentumSigmaGeV_));
  SetUserAction(new SteppingAction());
}
