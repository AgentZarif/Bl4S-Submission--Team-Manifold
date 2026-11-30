#include "PrimaryGeneratorAction.hh"
#include "G4Electron.hh"
#include "G4Event.hh"
#include "G4ParticleGun.hh"
#include "G4PhysicalConstants.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "Randomize.hh"
#include <cmath>

PrimaryGeneratorAction::PrimaryGeneratorAction(double momentumGeV) : gun_(new G4ParticleGun(1)) {
  auto* electron = G4Electron::Definition();
  gun_->SetParticleDefinition(electron);
  const G4double momentum = momentumGeV*GeV; // illustrative DESY starting scenario
  const G4double mass = electron->GetPDGMass();
  const G4double totalEnergy = std::sqrt(momentum*momentum + mass*mass);
  gun_->SetParticleEnergy(totalEnergy - mass); // G4ParticleGun expects kinetic energy
  gun_->SetParticlePosition(G4ThreeVector(0,0,-100.*mm));
}

PrimaryGeneratorAction::~PrimaryGeneratorAction() { delete gun_; }

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event) {
  // Uniform-disk beam at the upstream source plane; 1 mrad RMS angular divergence.
  // The exact BL4S sample-plane distribution must be obtained from DESY.
  const G4double radius = 10.*mm*std::sqrt(G4UniformRand());
  const G4double phi = twopi*G4UniformRand();
  const G4double x = radius*std::cos(phi);
  const G4double y = radius*std::sin(phi);
  const G4double tx = G4RandGauss::shoot(0.0, 1.0e-3);
  const G4double ty = G4RandGauss::shoot(0.0, 1.0e-3);
  gun_->SetParticlePosition(G4ThreeVector(x,y,-100.*mm));
  gun_->SetParticleMomentumDirection(G4ThreeVector(tx,ty,1.0).unit());
  gun_->GeneratePrimaryVertex(event);
}
