#include "SteppingAction.hh"
#include "Output.hh"
#include "G4Event.hh"
#include "G4RunManager.hh"
#include "G4Step.hh"
#include "G4StepPoint.hh"
#include "G4SystemOfUnits.hh"
#include "G4TouchableHandle.hh"
#include "G4Track.hh"
#include "G4VPhysicalVolume.hh"
#include "Randomize.hh"
#include <array>
#include <cmath>
#include <iomanip>

void SteppingAction::UserSteppingAction(const G4Step* step) {
  if (!gGyroidOutput || !gGyroidOutput->good()) return;
  const auto* track = step->GetTrack();
  if (track->GetTrackID() != 1) return; // primary electron only
  const auto* pre = step->GetPreStepPoint();
  const auto* post = step->GetPostStepPoint();
  const auto* volume = pre->GetTouchableHandle()->GetVolume();
  if (!volume || volume->GetName() != "TrackerPlane") return;
  if (post->GetStepStatus() != fGeomBoundary) return;

  const G4int planeId = volume->GetCopyNo();
  const std::array<G4double,6> zCenters = {
    -75.*mm, -50.*mm, -25.*mm, 25.*mm, 50.*mm, 75.*mm
  };
  if (planeId < 0 || planeId >= static_cast<G4int>(zCenters.size())) return;
  const G4double zCenter = zCenters.at(static_cast<std::size_t>(planeId));
  const auto postPosition = post->GetPosition();
  const auto direction = post->GetMomentumDirection();

  // Keep forward crossings through a sensor's +/-z face. A track leaving a
  // lateral edge is not a valid telescope-plane measurement.
  constexpr G4double planeHalfThickness = 25.*um;
  if (direction.z() <= 0.0) return;
  if (std::abs(postPosition.z() - zCenter) < 0.90*planeHalfThickness) return;

  // Extrapolate the exit point back to the sensor mid-plane and apply the
  // assumed point-resolution smearing. These are simulated readout hits.
  const G4double xMid = postPosition.x() + (zCenter-postPosition.z())*direction.x()/direction.z();
  const G4double yMid = postPosition.y() + (zCenter-postPosition.z())*direction.y()/direction.z();
  constexpr G4double hitSigma = 3.0*um; // assumed, not a confirmed DESY resolution
  const G4double x = xMid + G4RandGauss::shoot(0.0, hitSigma);
  const G4double y = yMid + G4RandGauss::shoot(0.0, hitSigma);

  // Truth-level direction and energy are diagnostics only. Reconstruction
  // must use x_mm/y_mm hits from all planes, not these truth columns.
  const G4double truthTx = direction.x()/direction.z()*1000.0;
  const G4double truthTy = direction.y()/direction.z()*1000.0;
  const G4double truthKineticGeV = track->GetKineticEnergy()/GeV;
  const auto* event = G4RunManager::GetRunManager()->GetCurrentEvent();
  const G4int eventId = event ? event->GetEventID() : -1;

  (*gGyroidOutput) << eventId << ',' << planeId << ','
                   << std::setprecision(10) << x/mm << ',' << y/mm << ','
                   << truthTx << ',' << truthTy << ',' << truthKineticGeV << '\n';
}
