#include "PrimaryGeneratorAction.hh"
#include "G4Electron.hh"
#include "G4Event.hh"
#include "G4ParticleGun.hh"
#include "G4PhysicalConstants.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "Randomize.hh"
#include <cmath>
#include <stdexcept>
#include <utility>

PrimaryGeneratorAction::PrimaryGeneratorAction(double momentumGeV,
                                               std::string beamProfile,
                                               double sigmaXmm,
                                               double sigmaYmm,
                                               double divergenceXMrad,
                                               double divergenceYMrad,
                                               double momentumSigmaGeV)
  : gun_(new G4ParticleGun(1)),
    beamProfile_(std::move(beamProfile)),
    sigmaXmm_(sigmaXmm),
    sigmaYmm_(sigmaYmm),
    divergenceXMrad_(divergenceXMrad),
    divergenceYMrad_(divergenceYMrad),
    momentumGeV_(momentumGeV),
    momentumSigmaGeV_(momentumSigmaGeV) {
  if (!std::isfinite(momentumGeV_) || momentumGeV_ <= 0.0) {
    throw std::invalid_argument("Beam momentum must be finite and positive");
  }
  if (!std::isfinite(momentumSigmaGeV_) || momentumSigmaGeV_ < 0.0 ||
      momentumSigmaGeV_ >= momentumGeV_ / 5.0) {
    throw std::invalid_argument(
        "Beam momentum sigma must be finite, non-negative and less than mean/5");
  }
  if (beamProfile_ != "uniform_disk" && beamProfile_ != "elsa_gaussian") {
    throw std::invalid_argument("Unsupported beam profile: " + beamProfile_);
  }
  if (beamProfile_ == "elsa_gaussian" && (sigmaXmm_ <= 0.0 || sigmaYmm_ <= 0.0)) {
    throw std::invalid_argument("Gaussian beam sigmas must be positive");
  }
  if (divergenceXMrad_ < 0.0 || divergenceYMrad_ < 0.0) {
    throw std::invalid_argument("Beam divergences cannot be negative");
  }

  auto* electron = G4Electron::Definition();
  gun_->SetParticleDefinition(electron);
  const G4double momentum = momentumGeV_*GeV;
  const G4double mass = electron->GetPDGMass();
  const G4double totalEnergy = std::sqrt(momentum*momentum + mass*mass);
  gun_->SetParticleEnergy(totalEnergy - mass);
  gun_->SetParticlePosition(G4ThreeVector(0,0,-100.*mm));
}

PrimaryGeneratorAction::~PrimaryGeneratorAction() { delete gun_; }

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event) {
  G4double x = 0.0;
  G4double y = 0.0;
  if (beamProfile_ == "uniform_disk") {
    // Existing DESY-like scenario: uniform 20 mm diameter disk.
    const G4double radius = 10.*mm*std::sqrt(G4UniformRand());
    const G4double phi = twopi*G4UniformRand();
    x = radius*std::cos(phi);
    y = radius*std::sin(phi);
  } else {
    // ELSA scenario: independent Gaussian transverse coordinates.
    // Widths are scenario inputs and must be confirmed with the facility.
    x = G4RandGauss::shoot(0.0, sigmaXmm_*mm);
    y = G4RandGauss::shoot(0.0, sigmaYmm_*mm);
  }

  const G4double tx = G4RandGauss::shoot(0.0, divergenceXMrad_*1.0e-3);
  const G4double ty = G4RandGauss::shoot(0.0, divergenceYMrad_*1.0e-3);

  // Optional Gaussian RMS momentum spread. A zero sigma preserves the exact
  // fixed-momentum behavior used by the original benchmark. The sigma is an
  // explicit scenario input; it must not be inferred from a facility's
  // published "spread" until that quantity's statistical convention is known.
  G4double sampledMomentumGeV = momentumGeV_;
  if (momentumSigmaGeV_ > 0.0) {
    do {
      sampledMomentumGeV =
          G4RandGauss::shoot(momentumGeV_, momentumSigmaGeV_);
    } while (sampledMomentumGeV <= 0.0);
  }
  const G4double sampledMomentum = sampledMomentumGeV*GeV;
  const G4double mass = gun_->GetParticleDefinition()->GetPDGMass();
  const G4double totalEnergy =
      std::sqrt(sampledMomentum*sampledMomentum + mass*mass);
  gun_->SetParticleEnergy(totalEnergy - mass);

  gun_->SetParticlePosition(G4ThreeVector(x,y,-100.*mm));
  gun_->SetParticleMomentumDirection(G4ThreeVector(tx,ty,1.0).unit());
  gun_->GeneratePrimaryVertex(event);
}
