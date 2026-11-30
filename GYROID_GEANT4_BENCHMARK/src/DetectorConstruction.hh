#pragma once
#include "G4VUserDetectorConstruction.hh"
class G4VPhysicalVolume;
class DetectorConstruction final : public G4VUserDetectorConstruction {
public:
  explicit DetectorConstruction(bool includeTarget);
  G4VPhysicalVolume* Construct() override;
private:
  bool includeTarget_;
};
