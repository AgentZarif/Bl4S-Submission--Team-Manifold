#include "StlImporter.hh"

#include "G4TriangularFacet.hh"
#include "G4ThreeVector.hh"
#include "G4ios.hh"

#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <string>

namespace {
#pragma pack(push,1)
struct StlTriangleRecord {
  float normal[3];
  float vertices[9];
  std::uint16_t attribute;
};
#pragma pack(pop)
static_assert(sizeof(StlTriangleRecord) == 50,
              "Binary STL triangle records must be packed to 50 bytes");
}

G4TessellatedSolid* LoadBinaryStl(const std::string& path,
                                  const G4String& solidName,
                                  G4double zOffset) {
  std::ifstream input(path, std::ios::binary);
  if (!input) throw std::runtime_error("Cannot open STL file: " + path);

  std::array<char,80> header{};
  std::uint32_t triangleCount = 0;
  input.read(header.data(), static_cast<std::streamsize>(header.size()));
  input.read(reinterpret_cast<char*>(&triangleCount), sizeof(triangleCount));
  if (!input || triangleCount == 0) {
    throw std::runtime_error("Invalid or empty binary STL header: " + path);
  }

  const auto actualBytes = std::filesystem::file_size(path);
  const std::uintmax_t expectedBytes = 84ULL + 50ULL*triangleCount;
  if (actualBytes != expectedBytes) {
    throw std::runtime_error("STL is not a standard binary STL or has a size mismatch: " + path);
  }

  auto* solid = new G4TessellatedSolid(solidName);
  std::uint32_t added = 0;
  for (std::uint32_t i = 0; i < triangleCount; ++i) {
    StlTriangleRecord record{};
    input.read(reinterpret_cast<char*>(&record), sizeof(record));
    if (!input) {
      delete solid;
      throw std::runtime_error("Unexpected end of STL while reading facet " + std::to_string(i));
    }

    const G4ThreeVector p1(record.vertices[0]*mm, record.vertices[1]*mm,
                           record.vertices[2]*mm + zOffset);
    const G4ThreeVector p2(record.vertices[3]*mm, record.vertices[4]*mm,
                           record.vertices[5]*mm + zOffset);
    const G4ThreeVector p3(record.vertices[6]*mm, record.vertices[7]*mm,
                           record.vertices[8]*mm + zOffset);

    const G4ThreeVector geometricNormal = (p2-p1).cross(p3-p1);
    const G4ThreeVector storedNormal(record.normal[0], record.normal[1], record.normal[2]);
    if (geometricNormal.mag2() < 1.0e-18*mm*mm*mm*mm) {
      delete solid;
      throw std::runtime_error("Degenerate triangle in STL at facet " + std::to_string(i));
    }
    if (storedNormal.mag2() > 1.0e-12 && geometricNormal.dot(storedNormal) <= 0.0) {
      delete solid;
      throw std::runtime_error("STL facet normal disagrees with vertex winding at facet " + std::to_string(i));
    }

    auto* facet = new G4TriangularFacet(p1,p2,p3,ABSOLUTE);
    if (!solid->AddFacet(facet)) {
      delete facet;
      delete solid;
      throw std::runtime_error("Geant4 rejected/duplicated STL facet " + std::to_string(i));
    }
    ++added;
  }

  if (added != triangleCount) {
    delete solid;
    throw std::runtime_error("STL facet-count mismatch after import: " + path);
  }

  solid->SetSolidClosed(true);
  const G4int defects = solid->CheckStructure();
  if (defects != 0) {
    G4cerr << "STL structure check failed for " << path
           << "; defect bitmask=" << defects << G4endl;
    delete solid;
    throw std::runtime_error("Geant4 tessellated-solid structure check failed: " + path);
  }

  G4cout << "STL_IMPORT path=" << path
         << " triangles=" << added
         << " volume_mm3=" << solid->GetCubicVolume()/mm3
         << " bounds_mm=[" << solid->GetMinXExtent()/mm << ',' << solid->GetMaxXExtent()/mm
         << ";" << solid->GetMinYExtent()/mm << ',' << solid->GetMaxYExtent()/mm
         << ";" << solid->GetMinZExtent()/mm << ',' << solid->GetMaxZExtent()/mm
         << "] structure_defects=" << defects << G4endl;
  return solid;
}
