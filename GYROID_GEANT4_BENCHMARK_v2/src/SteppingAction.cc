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
  const auto* event = G4RunManager::GetRunManager()->GetCurrentEvent();
  if (!event) return;
  const G4int eventId = event->GetEventID();
  const auto* pre = step->GetPreStepPoint();
  const auto* post = step->GetPostStepPoint();
  const auto* volume = pre->GetTouchableHandle()->GetVolume();
  if (!volume) return;

  // GetVolume() returns the physical placement, whose name is TargetPV.
  // TargetLV is the logical-volume name and must not be compared here.
  // Accumulate the primary's actual path length through the target material.
  if (volume->GetName() == "TargetPV") {
    gGyroidTargetPath[eventId] += step->GetStepLength();
    return;
  }
  if (volume->GetName() != "TrackerPlane" || post->GetStepStatus() != fGeomBoundary) return;

  const G4int planeId = volume->GetCopyNo();
  const std::array<G4double,6> zCenters = {
    -75.*mm, -50.*mm, -25.*mm, 25.*mm, 50.*mm, 75.*mm
  };
  if (planeId < 0 || planeId >= static_cast<G4int>(zCenters.size())) return;
  const G4double zCenter = zCenters.at(static_cast<std::size_t>(planeId));
  const auto postPosition = post->GetPosition();
  const auto direction = post->GetMomentumDirection();
  if (direction.z() <= 0.0) return;
  constexpr G4double planeHalfThickness = 25.*um;
  if (std::abs(postPosition.z() - zCenter) < 0.90*planeHalfThickness) return;

  // Extrapolate the exit point to the sensor mid-plane and apply assumed hit smearing.
  const G4double xMid = postPosition.x() + (zCenter-postPosition.z())*direction.x()/direction.z();
  const G4double yMid = postPosition.y() + (zCenter-postPosition.z())*direction.y()/direction.z();
  constexpr G4double hitSigma = 3.0*um; // provisional hit resolution
  const G4double x = xMid + G4RandGauss::shoot(0.0, hitSigma);
  const G4double y = yMid + G4RandGauss::shoot(0.0, hitSigma);
  const G4double truthTx = direction.x()/direction.z()*1000.0;
  const G4double truthTy = direction.y()/direction.z()*1000.0;
  const G4double truthKineticGeV = track->GetKineticEnergy()/GeV;
  const G4double primaryVertexKineticGeV = track->GetVertexKineticEnergy()/GeV;
  const G4double primaryMassGeV = track->GetDefinition()->GetPDGMass()/GeV;
  const G4double primaryMomentumGeV =
      std::sqrt(primaryVertexKineticGeV *
                (primaryVertexKineticGeV + 2.0*primaryMassGeV));
  const G4double targetPathMm = (planeId >= 3) ? gGyroidTargetPath[eventId]/mm : 0.0;

  (*gGyroidOutput) << eventId << ',' << planeId << ','
                   << std::setprecision(10) << x/mm << ',' << y/mm << ','
                   << targetPathMm << ',' << truthTx << ',' << truthTy << ','
                   << truthKineticGeV << ',' << primaryMomentumGeV << '\n';
  if (planeId == 5) gGyroidTargetPath.erase(eventId);
}
