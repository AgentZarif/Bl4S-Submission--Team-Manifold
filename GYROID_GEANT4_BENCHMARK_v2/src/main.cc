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
#include <cmath>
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
  std::string beamProfile = "uniform_disk";
  double beamSigmaXmm = 4.0, beamSigmaYmm = 2.0;
  double beamDivergenceXMrad = 1.0, beamDivergenceYMrad = 1.0;
  double beamMomentumSigmaGeV = 0.0;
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
    // For empty/slab runs, argv[5] is the material mode.
    materialMode = argv[5];
  }

  const int beamArg = isMesh ? 7 : 6;
  if (argc > beamArg) beamProfile = argv[beamArg];
  if (argc > beamArg+1) beamSigmaXmm = std::strtod(argv[beamArg+1], nullptr);
  if (argc > beamArg+2) beamSigmaYmm = std::strtod(argv[beamArg+2], nullptr);
  if (argc > beamArg+3) beamDivergenceXMrad = std::strtod(argv[beamArg+3], nullptr);
  if (argc > beamArg+4) beamDivergenceYMrad = std::strtod(argv[beamArg+4], nullptr);
  if (argc > beamArg+5) beamMomentumSigmaGeV = std::strtod(argv[beamArg+5], nullptr);

  const bool isValidMaterial = materialMode == "pla" || materialMode == "alumina" || materialMode == "alsi10mg";
  const bool isValidBeam = beamProfile == "uniform_disk" || beamProfile == "elsa_gaussian";
  const bool isValidBeamConfig =
      beamProfile == "uniform_disk" ||
      (std::isfinite(beamSigmaXmm) && std::isfinite(beamSigmaYmm) &&
       beamSigmaXmm > 0.0 && beamSigmaYmm > 0.0);
  const bool isValidMomentumSpread =
      std::isfinite(beamMomentumSigmaGeV) && beamMomentumSigmaGeV >= 0.0 &&
      beamMomentumSigmaGeV < momentumGeV/5.0;
  if ((!isEmpty && !isSlab && !isMesh) || seed <= 0 || momentumGeV <= 0.0 ||
      !isValidMaterial || !isValidBeam || !isValidBeamConfig ||
      !isValidMomentumSpread ||
      !std::isfinite(beamDivergenceXMrad) || !std::isfinite(beamDivergenceYMrad) ||
      beamDivergenceXMrad < 0.0 || beamDivergenceYMrad < 0.0 ||
      (isMesh && stlPath.empty()) || (!isMesh && !stlPath.empty())) {
    std::cerr << "Usage: gyroid_g4 [events] [empty|slab|network4|network8|sheet4|sheet8] "
                 "[seed] [momentum_GeV_c] [stl_path_for_mesh] [material: pla|alumina|alsi10mg] "
                 "[beam: uniform_disk|elsa_gaussian] [sigmaX_mm sigmaY_mm divX_mrad divY_mrad] "
                 "[momentum_sigma_GeV_c]\n"
                 "momentum_sigma_GeV_c is a Gaussian RMS; default is 0 (monoenergetic).\n"
                 "For empty/slab runs, provide material as argument 5 and beam profile as argument 6.\n";
    return 2;
  }

  const std::string outputName = isEmpty ? "hits_empty.csv" : "hits_target.csv";
  std::ofstream output(outputName);
  if (!output) {
    std::cerr << "Cannot open output file: " << outputName << "\n";
    return 3;
  }
  output << "event,plane,x_mm,y_mm,target_path_mm,truth_tx_mrad,truth_ty_mrad,"
            "truth_kinetic_GeV,truth_primary_momentum_GeV_c\n";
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
         << " beam_profile=" << beamProfile
         << " beam_sigma_x_mm=" << beamSigmaXmm
         << " beam_sigma_y_mm=" << beamSigmaYmm
         << " beam_divergence_x_mrad=" << beamDivergenceXMrad
         << " beam_divergence_y_mrad=" << beamDivergenceYMrad
         << " beam_momentum_sigma_GeV_c=" << beamMomentumSigmaGeV
         << " tracker_active_size_x_mm=20"
         << " tracker_active_size_y_mm=" << (beamProfile == "elsa_gaussian" ? 10 : 20)
         << " stl_path=" << (stlPath.empty() ? "none" : stlPath)
         << G4endl;

  const double trackerHalfYmm = (beamProfile == "elsa_gaussian") ? 5.0 : 10.0;
  auto runManager = std::make_unique<G4RunManager>();
  runManager->SetUserInitialization(new DetectorConstruction(geometry, stlPath, materialMode, trackerHalfYmm));
  runManager->SetUserInitialization(new GyroidPhysicsList());
  runManager->SetUserInitialization(new ActionInitialization(
      momentumGeV, beamProfile, beamSigmaXmm, beamSigmaYmm,
      beamDivergenceXMrad, beamDivergenceYMrad, beamMomentumSigmaGeV));
  runManager->Initialize();

  const std::string geantMaterialName =
      materialMode == "pla" ? "PLA_RepeatUnit_Estimate" :
      (materialMode == "alumina" ? "Al2O3_DLP_Sintered_Approx" :
                                  "AlSi10Mg_Nominal");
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
         << "  \"beam_momentum_sigma_GeV_c\": " << beamMomentumSigmaGeV << ",\n"
         << "  \"beam_momentum_distribution\": \"Gaussian RMS sigma; truncated only if a sample is non-positive\",\n"
         << "  \"stl_path\": \"" << (stlPath.empty() ? "none" : stlPath) << "\",\n"
         << "  \"material_mode\": \"" << materialMode << "\",\n"
         << "  \"material_model\": \"" << geantMaterialName << "\",\n"
         << "  \"material_density_g_cm3\": " << materialDensity << ",\n"
         << "  \"material_radiation_length_mm\": " << materialRadlen << ",\n"
         << "  \"material_radiation_length_g_cm2\": " << materialRadlenMass << ",\n"
         << "  \"beam_profile\": \"" << beamProfile << "\",\n"
         << "  \"beam_sigma_x_mm\": " << beamSigmaXmm << ",\n"
         << "  \"beam_sigma_y_mm\": " << beamSigmaYmm << ",\n"
         << "  \"beam_divergence_x_mrad_rms\": " << beamDivergenceXMrad << ",\n"
         << "  \"beam_divergence_y_mrad_rms\": " << beamDivergenceYMrad << ",\n"
         << "  \"tracker_active_size_x_mm\": 20,\n"
         << "  \"tracker_active_size_y_mm\": " << (beamProfile == "elsa_gaussian" ? 10 : 20) << ",\n"
         << "  \"tracker_plane_z_mm\": [-75, -50, -25, 25, 50, 75],\n"
         << "  \"tracker_plane_thickness_um\": 50,\n"
         << "  \"hit_coordinate_smearing_um\": 3";
  if (materialMode == "pla") {
    meta << ",\n  \"pla_model\": \"C3H4O2 repeat unit\""
         << ",\n  \"pla_density_g_cm3\": " << materialDensity
         << ",\n  \"pla_radiation_length_mm\": " << materialRadlen;
  } else if (materialMode == "alsi10mg") {
    meta << ",\n  \"material_model_status\": \"nominal three-element alloy surrogate; not a batch certificate or measured as-built density\""
         << ",\n  \"nominal_composition_mass_fraction\": {"
         << "\"Al\": 0.900, \"Si\": 0.097, \"Mg\": 0.003}"
         << ",\n  \"nominal_density_g_cm3\": 2.67"
         << ",\n  \"composition_reference\": \"representative point within published AlSi10Mg supplier ranges\"";
  } else if (materialMode == "alumina") {
    meta << ",\n  \"material_model_status\": \"effective porous DLP alumina wall approximation; not a measured project coupon\"";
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
