# Synthetic STL geometry comparison example

Generate two closed binary STL boxes using only the Python standard library:

    python examples/geometry_comparison/generate_geometry.py

Run the optional-VTK CAD ray comparison:

    gyroidmcs compare-geometries examples/geometry_comparison/manifest.json \
      --output examples/geometry_comparison/report.json

The beam has a 0.5 mm uniform-disk radius, so all rays pass well inside the
2 mm by 2 mm faces. The first box is 2 mm thick along z; the second is 3 mm.
For straight rays normal to the faces, the ideal material-path difference is
therefore 1 mm. This is a geometry and ray-tracing software check only.

The example does not model multiple Coulomb scattering, detector response,
energy loss, a physical material or a BL4S beamline. It must not be presented
as a detector or material-identification result.

The generator prints the SHA-256 of each binary STL. The analysis report also
records per-geometry hashes and the comparison manifest hash. It includes a
standard provenance record with labels `manifest` and `geometry:<name>`.
Verify the record against the original files with:

```bash
gyroidmcs verify-provenance examples/geometry_comparison/report.json \
  --input manifest=examples/geometry_comparison/manifest.json \
  --input geometry:thin-box-2mm=examples/geometry_comparison/thin_box.stl \
  --input geometry:thick-box-3mm=examples/geometry_comparison/thick_box.stl \
  --output examples/geometry_comparison/provenance-check.json
```

The example generator writes the two STL files to its output directory; point
the verification arguments to those generated files and use the matching
manifest. The manifest is validated by
`schemas/gyroidmcs-ray-comparison-manifest-1.0.schema.json`.
