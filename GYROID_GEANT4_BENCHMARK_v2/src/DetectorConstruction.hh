#pragma once
#include "G4VUserDetectorConstruction.hh"
#include <string>

class G4VPhysicalVolume;

class DetectorConstruction final : public G4VUserDetectorConstruction {
public:
  DetectorConstruction(std::string geometryMode, std::string stlPath,
                       std::string materialMode = "pla",
                       double trackerHalfYmm = 10.0);
  G4VPhysicalVolume* Construct() override;
private:
  std::string geometryMode_;
  std::string stlPath_;
  std::string materialMode_;
  double trackerHalfYmm_;
};
