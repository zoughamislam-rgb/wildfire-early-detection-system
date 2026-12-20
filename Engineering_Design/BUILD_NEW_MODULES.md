# Rebuild module packages 04–09

Python 3.11+ with CadQuery, Matplotlib and NumPy. From the repository root:

```sh
python -m pip install cadquery matplotlib numpy
for n in 04 05 06 07 08 09; do
  python Engineering_Design/"$n"_*/build_module"$n".py || exit 1
done
```

Scripts write the isometric PNG and STEP beside themselves. The M09 build uses the original M01–03 STEP files and the already exported M04–08 STEP files. Opening an exported STEP in the build checks solid validity, count and bounds. M09 also checks that the eight module envelopes do not overlap in plan. None of these tests replaces physical fit, pressure, wiring or safety testing.

Decisions and validation are in each module's STUDY.md. The short readme and BOM describe proposed parts, not procurement or a final field installation.
