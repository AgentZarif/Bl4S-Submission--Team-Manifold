#include "ActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "GyroidPhysicsList.hh"
#include "Output.hh"

#include "G4Material.hh"
#include "G4RunManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4Version.hh"
#include "Randomize.hh"
#include "G4ios.hh"

#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <memory>
#include <string>
#include <unordered_map>

std::ofstream* gGyroidOutput = nullptr;
std::unordered_map<G4int,G4double> gGyroidTargetPath;

int main(int argc, char** argv) {
  G4int events = 1000;
  std::string geometry = "slab";
  long seed = 20261130;
  double momentumGeV = 2.5;
  std::string stlPath;
  std::string materialMode = "pla";
  if (argc >= 2) events = std::max(1, std::atoi(argv[1]));
  if (argc >= 3) geometry = argv[2];
  if (argc >= 4) seed = std::strtol(argv[3], nullptr, 10);
  if (argc >= 5) momentumGeV = std::strtod(argv[4], nullptr);

  const bool isEmpty = geometry == "empty";
  const bool isSlab = geometry == "slab";
  const bool isMesh = geometry == "network4" || geometry == "network8" ||
                      geometry == "sheet4" || geometry == "sheet8";
  if (isMesh) {
    if (argc >= 6) stlPath = argv[5];
    if (argc >= 7) materialMode = argv[6];
  } else if (argc >= 6) {
    // For empty/slab material-property checks, argv[5] is the material mode.
    materialMode = argv[5];
  }

  const bool isValidMaterial = materialMode == "pla" || materialMode == "alumina";
  if ((!isEmpty && !isSlab && !isMesh) || seed <= 0 || momentumGeV <= 0.0 ||
      !isValidMaterial || (isMesh && stlPath.empty()) || (!isMesh && !stlPath.empty())) {
    std::cerr << "Usage: gyroid_g4 [events] [empty|slab|network4|network8|sheet4|sheet8] "
                 "[seed] [momentum_GeV_c] [stl_path_for_mesh] [material: pla|alumina]\n"
                 "For empty/slab material metadata runs, provide material as argument 5.\n";
    return 2;
  }

  const std::string outputName = isEmpty ? "hits_empty.csv" : "hits_target.csv";
  std::ofstream output(outputName);
  if (!output) {
    std::cerr << "Cannot open output file: " << outputName << "\n";
    return 3;
  }
  output << "event,plane,x_mm,y_mm,target_path_mm,truth_tx_mrad,truth_ty_mrad,truth_kinetic_GeV\n";
  gGyroidOutput = &output;
  gGyroidTargetPath.clear();
  G4Random::setTheSeed(seed);

  G4cout << "RUN_CONFIG geant4_version=" << G4VERSION_NUMBER
         << " em_option=" << GYROID_EM_OPTION
         << " geometry=" << geometry
         << " events=" << events
         << " seed=" << seed
         << " momentum_GeV_c=" << momentumGeV
         << " material=" << materialMode
         << " stl_path=" << (stlPath.empty() ? "none" : stlPath)
         << G4endl;

  auto runManager = std::make_unique<G4RunManager>();
  runManager->SetUserInitialization(new DetectorConstruction(geometry, stlPath, materialMode));
  runManager->SetUserInitialization(new GyroidPhysicsList());
  runManager->SetUserInitialization(new ActionInitialization(momentumGeV));
  runManager->Initialize();

  const std::string geantMaterialName =
      materialMode == "pla" ? "PLA_RepeatUnit_Estimate" : "Al2O3_DLP_Sintered_Approx";
  G4Material* sampleMaterial = nullptr;
  auto* materialTable = G4Material::GetMaterialTable();
  if (materialTable) {
    for (auto* material : *materialTable) {
      if (material && material->GetName() == geantMaterialName) {
        sampleMaterial = material;
        break;
      }
    }
  }
  if (!sampleMaterial) {
    std::cerr << "Could not find material in Geant4 table: " << geantMaterialName << "\n";
    return 4;
  }

  const double materialDensity = sampleMaterial->GetDensity()/(g/cm3);
  const double materialRadlen = sampleMaterial->GetRadlen()/mm;
  const double materialRadlenMass = (sampleMaterial->GetRadlen()/cm)*materialDensity;
  {
    std::ofstream meta("run_metadata.json");
    meta << "{\n"
         << "  \"geant4_version_number\": " << G4VERSION_NUMBER << ",\n"
         << "  \"em_option\": " << GYROID_EM_OPTION << ",\n"
         << "  \"geometry\": \"" << geometry << "\",\n"
         << "  \"generated_events_requested\": " << events << ",\n"
         << "  \"seed\": " << seed << ",\n"
         << "  \"momentum_GeV_c\": " << momentumGeV << ",\n"
         << "  \"stl_path\": \"" << (stlPath.empty() ? "none" : stlPath) << "\",\n"
         << "  \"material_mode\": \"" << materialMode << "\",\n"
         << "  \"material_model\": \"" << geantMaterialName << "\",\n"
         << "  \"material_density_g_cm3\": " << materialDensity << ",\n"
         << "  \"material_radiation_length_mm\": " << materialRadlen << ",\n"
         << "  \"material_radiation_length_g_cm2\": " << materialRadlenMass;
  if (materialMode == "pla") {
    meta << ",\n  \"pla_model\": \"C3H4O2 repeat unit\""
         << ",\n  \"pla_density_g_cm3\": " << materialDensity
         << ",\n  \"pla_radiation_length_mm\": " << materialRadlen;
  }
  meta << "\n}\n";
  }

  G4cout << "MATERIAL_METADATA mode=" << materialMode
         << " model=" << geantMaterialName
         << " density_g_cm3=" << materialDensity
         << " radiation_length_mm=" << materialRadlen
         << " radiation_length_g_cm2=" << materialRadlenMass
         << G4endl;

  runManager->BeamOn(events);
  runManager.reset();
  output.flush();
  output.close();
  gGyroidOutput = nullptr;
  std::cout << "Wrote " << outputName << " for " << events
            << " requested primary events; seed=" << seed
            << ", momentum=" << momentumGeV << " GeV/c.\n";
  return 0;
}
