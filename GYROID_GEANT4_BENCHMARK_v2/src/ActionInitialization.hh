#pragma once
#include "G4VUserActionInitialization.hh"
#include <string>
#include <utility>

class ActionInitialization final : public G4VUserActionInitialization {
public:
  explicit ActionInitialization(double momentumGeV = 2.5,
                                std::string beamProfile = "uniform_disk",
                                double sigmaXmm = 4.0,
                                double sigmaYmm = 2.0,
                                double divergenceXMrad = 1.0,
                                double divergenceYMrad = 1.0,
                                double momentumSigmaGeV = 0.0)
    : momentumGeV_(momentumGeV),
      beamProfile_(std::move(beamProfile)),
      sigmaXmm_(sigmaXmm),
      sigmaYmm_(sigmaYmm),
      divergenceXMrad_(divergenceXMrad),
      divergenceYMrad_(divergenceYMrad),
      momentumSigmaGeV_(momentumSigmaGeV) {}
  void Build() const override;
private:
  double momentumGeV_;
  std::string beamProfile_;
  double sigmaXmm_;
  double sigmaYmm_;
  double divergenceXMrad_;
  double divergenceYMrad_;
  double momentumSigmaGeV_;
};
