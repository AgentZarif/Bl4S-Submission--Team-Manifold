#include "DetectorConstruction.hh"
#include "StlImporter.hh"

#include "G4Box.hh"
#include "G4Element.hh"
#include "G4LogicalVolume.hh"
#include "G4Material.hh"
#include "G4NistManager.hh"
#include "G4PVPlacement.hh"
#include "G4VSolid.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"
#include "G4ios.hh"

#include <array>
#include <stdexcept>
#include <utility>

DetectorConstruction::DetectorConstruction(std::string geometryMode,
                                           std::string stlPath,
                                           std::string materialMode)
  : geometryMode_(std::move(geometryMode)),
    stlPath_(std::move(stlPath)),
    materialMode_(std::move(materialMode)) {}

G4VPhysicalVolume* DetectorConstruction::Construct() {
  auto* nist = G4NistManager::Instance();
  auto* vacuum = nist->FindOrBuildMaterial("G4_Galactic");
  auto* silicon = nist->FindOrBuildMaterial("G4_Si");

  G4Material* targetMaterial = nullptr;
  if (materialMode_ == "pla") {
    // Provisional repeat-unit model. Replace with the exact approved filament
    // formulation and measured printed density before any facility claim.
    auto* carbon = nist->FindOrBuildElement("C");
    auto* hydrogen = nist->FindOrBuildElement("H");
    auto* oxygen = nist->FindOrBuildElement("O");
    auto* pla = new G4Material("PLA_RepeatUnit_Estimate", 1.24*g/cm3, 3);
    pla->AddElement(carbon, 3);
    pla->AddElement(hydrogen, 4);
    pla->AddElement(oxygen, 2);
    targetMaterial = pla;
  } else if (materialMode_ == "alumina") {
    // Candidate fired DLP-alumina model. Density is the published bulk density
    // of one sintered TPMS ceramic process (3.04 g/cm3), not a project measurement.
    auto* aluminium = nist->FindOrBuildElement("Al");
    auto* oxygen = nist->FindOrBuildElement("O");
    auto* alumina = new G4Material("Al2O3_DLP_Sintered_Approx", 3.04*g/cm3, 2);
    alumina->AddElement(aluminium, 2);
    alumina->AddElement(oxygen, 3);
    targetMaterial = alumina;
  } else {
    throw std::runtime_error("Unsupported material mode: " + materialMode_);
  }

  auto* worldSolid = new G4Box("WorldSolid", 100.*mm, 100.*mm, 150.*mm);
  auto* worldLV = new G4LogicalVolume(worldSolid, vacuum, "WorldLV");
  auto* worldPV = new G4PVPlacement(nullptr, G4ThreeVector(), worldLV,
                                    "WorldPV", nullptr, false, 0, true);

  if (geometryMode_ != "empty") {
    G4VSolid* targetSolid = nullptr;
    if (geometryMode_ == "slab") {
      // 16 x 16 x 8 mm homogeneous calibration control.
      targetSolid = new G4Box("MaterialSlabSolid", 8.*mm, 8.*mm, 4.*mm);
    } else if (geometryMode_ == "network4" || geometryMode_ == "network8" ||
               geometryMode_ == "sheet4" || geometryMode_ == "sheet8") {
      if (stlPath_.empty()) throw std::runtime_error("A gyroid geometry requires an STL path");
      targetSolid = LoadBinaryStl(stlPath_, "GyroidSTLSolid", -8.*mm);
    } else {
      throw std::runtime_error("Unknown geometry mode: " + geometryMode_);
    }

    auto* targetLV = new G4LogicalVolume(targetSolid, targetMaterial, "TargetLV");
    auto* vis = new G4VisAttributes(G4Colour(0.15, 0.65, 0.30));
    vis->SetForceSolid(true);
    targetLV->SetVisAttributes(vis);
    new G4PVPlacement(nullptr, G4ThreeVector(), targetLV,
                      "TargetPV", worldLV, false, 0, true);
    G4cout << "TARGET_GEOMETRY mode=" << geometryMode_
           << " material=" << targetMaterial->GetName()
           << " volume_mm3=" << targetSolid->GetCubicVolume()/mm3 << G4endl;
  }

  // Six provisional silicon tracker planes: three before and three after target.
  constexpr G4double planeHalfX = 10.*mm;
  constexpr G4double planeHalfY = 10.*mm;
  constexpr G4double planeHalfZ = 25.*um;
  auto* planeSolid = new G4Box("TrackerPlaneSolid", planeHalfX, planeHalfY, planeHalfZ);
  auto* planeLV = new G4LogicalVolume(planeSolid, silicon, "TrackerPlaneLV");
  auto* planeVis = new G4VisAttributes(G4Colour(0.20, 0.35, 0.90));
  planeVis->SetForceSolid(true);
  planeLV->SetVisAttributes(planeVis);
  const std::array<G4double,6> zPositions = {-75.*mm,-50.*mm,-25.*mm,25.*mm,50.*mm,75.*mm};
  for (G4int i=0; i<6; ++i) {
    new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPositions[static_cast<std::size_t>(i)]),
                      planeLV, "TrackerPlane", worldLV, false, i, true);
  }
  return worldPV;
}
