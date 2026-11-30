#include "ActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "GyroidPhysicsList.hh"
#include "G4RunManager.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh"
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <memory>
#include <string>

std::ofstream* gGyroidOutput = nullptr;

int main(int argc, char** argv) {
  G4int events = 10000;
  std::string mode = "target";
  long seed = 20261130;
  double momentumGeV = 2.5;
  if (argc >= 2) events = std::max(1, std::atoi(argv[1]));
  if (argc >= 3) mode = argv[2];
  if (argc >= 4) seed = std::strtol(argv[3], nullptr, 10);
  if (argc >= 5) momentumGeV = std::strtod(argv[4], nullptr);
  if ((mode != "target" && mode != "empty") || seed <= 0 || momentumGeV <= 0.0) {
    std::cerr << "Usage: gyroid_g4_slab [events] [target|empty] [seed] [momentum_GeV]\n";
    return 2;
  }

  const std::string outputName = (mode == "target") ? "hits_target.csv" : "hits_empty.csv";
  std::ofstream output(outputName);
  if (!output) {
    std::cerr << "Cannot open output file: " << outputName << "\n";
    return 3;
  }
  output << "event,plane,x_mm,y_mm,truth_tx_mrad,truth_ty_mrad,truth_kinetic_GeV\n";
  gGyroidOutput = &output;
  G4Random::setTheSeed(seed);

  auto runManager = std::make_unique<G4RunManager>();
  runManager->SetUserInitialization(new DetectorConstruction(mode == "target"));
  runManager->SetUserInitialization(new GyroidPhysicsList());
  runManager->SetUserInitialization(new ActionInitialization(momentumGeV));
  runManager->Initialize();
  runManager->BeamOn(events);
  runManager.reset();
  output.flush();
  output.close();
  gGyroidOutput = nullptr;
  std::cout << "Wrote " << outputName << " for " << events
            << " generated events; seed=" << seed
            << ", momentum=" << momentumGeV << " GeV/c.\n";
  return 0;
}
