#pragma once

#include "G4String.hh"
#include "G4TessellatedSolid.hh"
#include "G4SystemOfUnits.hh"
#include <string>

// Imports the binary STL files supplied with this benchmark. The files use mm
// coordinates and span z=[0,16]; zOffset=-8 mm centres the coupon at z=0.
G4TessellatedSolid* LoadBinaryStl(const std::string& path,
                                  const G4String& solidName,
                                  G4double zOffset = -8.0*mm);
