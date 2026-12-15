#pragma once
#include "G4VUserPrimaryGeneratorAction.hh"
#include <string>

class G4ParticleGun;
class G4Event;

class PrimaryGeneratorAction final : public G4VUserPrimaryGeneratorAction {
public:
  explicit PrimaryGeneratorAction(double momentumGeV = 2.5,
                                  std::string beamProfile = "uniform_disk",
                                  double sigmaXmm = 4.0,
                                  double sigmaYmm = 2.0,
                                  double divergenceXMrad = 1.0,
                                  double divergenceYMrad = 1.0,
                                  double momentumSigmaGeV = 0.0);
  ~PrimaryGeneratorAction() override;
  void GeneratePrimaries(G4Event*) override;
private:
  G4ParticleGun* gun_;
  std::string beamProfile_;
  double sigmaXmm_;
  double sigmaYmm_;
  double divergenceXMrad_;
  double divergenceYMrad_;
  double momentumGeV_;
  double momentumSigmaGeV_;
};
