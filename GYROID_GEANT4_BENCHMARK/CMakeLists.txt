cmake_minimum_required(VERSION 3.16)
project(GyroidGeant4SlabBenchmark LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(GYROID_EM_OPTION "4" CACHE STRING "Geant4 EM option: 3 (Urban) or 4 (WVI/GS)")
set_property(CACHE GYROID_EM_OPTION PROPERTY STRINGS 3 4)
if(NOT GYROID_EM_OPTION STREQUAL "3" AND NOT GYROID_EM_OPTION STREQUAL "4")
  message(FATAL_ERROR "GYROID_EM_OPTION must be 3 or 4")
endif()

find_package(Geant4 11.4 REQUIRED)
include(${Geant4_USE_FILE})

add_executable(gyroid_g4_slab
  src/main.cc
  src/DetectorConstruction.cc
  src/PrimaryGeneratorAction.cc
  src/SteppingAction.cc
  src/ActionInitialization.cc
  src/GyroidPhysicsList.cc
)
target_include_directories(gyroid_g4_slab PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_compile_definitions(gyroid_g4_slab PRIVATE GYROID_EM_OPTION=${GYROID_EM_OPTION})
target_link_libraries(gyroid_g4_slab PRIVATE ${Geant4_LIBRARIES})
