#include "DetectorConstruction.hh"
#include "G4Box.hh"
#include "G4Element.hh"
#include "G4LogicalVolume.hh"
#include "G4Material.hh"
#include "G4NistManager.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "G4Tubs.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"
#include "G4PhysicalConstants.hh"
#include "G4ios.hh"
#include <array>

DetectorConstruction::DetectorConstruction(bool includeTarget)
  : includeTarget_(includeTarget) {}

G4VPhysicalVolume* DetectorConstruction::Construct() {
  auto* nist = G4NistManager::Instance();
  auto* vacuum = nist->FindOrBuildMaterial("G4_Galactic");
  auto* silicon = nist->FindOrBuildMaterial("G4_Si");

  // PLA repeat-unit approximation: C3H4O2 at 1.24 g/cm^3.
  // This is a provisional material model, not a measured filament specification.
  auto* carbon = new G4Element("PLA_Carbon", "C", 6., 12.011*g/mole);
  auto* hydrogen = new G4Element("PLA_Hydrogen", "H", 1., 1.008*g/mole);
  auto* oxygen = new G4Element("PLA_Oxygen", "O", 8., 15.999*g/mole);
  auto* pla = new G4Material("PLA_RepeatUnit_Estimate", 1.24*g/cm3, 3);
  pla->AddElement(carbon, 3);
  pla->AddElement(hydrogen, 4);
  pla->AddElement(oxygen, 2);

  auto* worldSolid = new G4Box("WorldSolid", 100.*mm, 100.*mm, 150.*mm);
  auto* worldLV = new G4LogicalVolume(worldSolid, vacuum, "WorldLV");
  auto* worldPV = new G4PVPlacement(nullptr, G4ThreeVector(), worldLV,
                                    "WorldPV", nullptr, false, 0, true);

  if (includeTarget_) {
    // Homogeneous 16 x 16 x 8 mm PLA slab: calibration control only.
    // This is NOT one of the porous gyroid STL targets.
    auto* targetSolid = new G4Box("PLASlabSolid", 8.*mm, 8.*mm, 4.*mm);
    auto* targetLV = new G4LogicalVolume(targetSolid, pla, "PLASlabLV");
    auto* vis = new G4VisAttributes(G4Colour(0.15, 0.65, 0.30));
    vis->SetForceSolid(true);
    targetLV->SetVisAttributes(vis);
    new G4PVPlacement(nullptr, G4ThreeVector(0,0,0), targetLV,
                      "PLASlabPV", worldLV, false, 0, true);
  }

  // Six provisional silicon tracker planes: three before and three after target.
  // Positions/thickness are hypotheses for a benchmark, not confirmed DESY details.
  constexpr G4double planeHalfX = 10.*mm;
  constexpr G4double planeHalfY = 10.*mm;
  constexpr G4double planeHalfZ = 25.*um;  // 50 um full thickness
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
