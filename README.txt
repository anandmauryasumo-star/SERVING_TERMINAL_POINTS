SERVING TERMINAL POINTS - QGIS 3 plugin
Author: ANAND MAURYA SUMO
Email: MAURYAANAND2015@GMAIL.COM

Install: QGIS > Plugins > Manage and Install Plugins > Install from ZIP > select SERVING_TERMINAL_POINTS.zip.
Enable plugin and choose Plugins > SERVING TERMINAL POINTS > SERVING TERMINAL POINTS.
Choose parcel polygons, wirelimit polygons, and address points. Default expected logical address count: 2.
The three input layers must have the same CRS. Results are temporary memory layers; export them to save permanently.
Wirelimit errors are automatically selected in the chosen input layer.
The bottom-left 'Sumo Meri' watermark appears in the plugin dialog.
Overlapping parcels use the lowest parcel feature ID as deterministic assignment.
Success popup appears after completion, including if QC errors were found (completion is not a clean QC pass).

Version 1.0.1: Fixed QgsSpatialIndex list constructor TypeError on QGIS 3.

Version 1.0.2: Replaced unsupported QgsGeometry.covers() with intersects() for point-in-polygon checks. Boundary points are included.

Version 1.0.3: Added required repository, tracker and homepage metadata fields. IMPORTANT: Replace REPLACE_WITH_YOUR_USERNAME and publish the repository before submitting to QGIS plugin portal.

Version 1.0.4: Declared QGIS 3.22 through 4.22 compatibility in metadata; updated dialog execution for Qt variants. This range is a target, NOT verified against QGIS 4.22.
PIP: no pip dependencies; requirements.txt is intentionally empty. Optional: python install_dependencies.py prints installation guidance. Install plugin ZIP using QGIS Plugin Manager.
IMPORTANT: repository/tracker/homepage links are still placeholders and must be replaced with real public links before portal upload.

Version 1.0.5: Repository, homepage and tracker URLs updated to the user-provided GitHub repository. Publish identical plugin source files to the repository before submitting.
