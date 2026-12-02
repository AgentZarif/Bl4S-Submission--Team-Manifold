#pragma once
#include "G4VUserDetectorConstruction.hh"
#include <string>

class DetectorConstruction : public G4VUserDetectorConstruction {
public:
  DetectorConstruction(std::string geometryMode, std::string stlPath, std::string materialMode = "pla");
  G4VPhysicalVolume* Construct() override;
private:
  std::string geometryMode_;
  std::string stlPath_;
  std::string materialMode_;
};
