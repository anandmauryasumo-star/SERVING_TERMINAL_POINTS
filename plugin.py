from qgis.core import QgsProject, QgsFeature, QgsGeometry, QgsSpatialIndex, QgsVectorLayer, QgsField, QgsWkbTypes
from qgis.PyQt.QtCore import QVariant, Qt
from qgis.PyQt.QtWidgets import QAction, QDialog, QVBoxLayout, QLabel, QComboBox, QSpinBox, QPushButton, QMessageBox, QFormLayout, QHBoxLayout

class ServingTerminalPoints:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        self.action = QAction('SERVING TERMINAL POINTS', self.iface.mainWindow())
        self.action.triggered.connect(self.show_dialog)
        self.iface.addPluginToMenu('SERVING TERMINAL POINTS', self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        self.iface.removePluginMenu('SERVING TERMINAL POINTS', self.action)
        self.iface.removeToolBarIcon(self.action)

    def show_dialog(self):
        dlg = QDialog(self.iface.mainWindow())
        dlg.setWindowTitle('SERVING TERMINAL POINTS')
        dlg.resize(440, 260)
        layout = QVBoxLayout(dlg)
        form = QFormLayout()
        combos = []
        layers = [l for l in QgsProject.instance().mapLayers().values() if isinstance(l, QgsVectorLayer) and l.isValid()]
        for label, geom_type, default in [('Parcel layer', QgsWkbTypes.PolygonGeometry, 'Building Parcel'), ('Wirelimit layer', QgsWkbTypes.PolygonGeometry, 'Wirelimit'), ('Address point layer', QgsWkbTypes.PointGeometry, 'Address Point')]:
            combo = QComboBox()
            for layer in layers:
                if layer.geometryType() == geom_type:
                    combo.addItem(layer.name(), layer.id())
            idx = combo.findText(default)
            if idx >= 0:
                combo.setCurrentIndex(idx)
            form.addRow(label, combo)
            combos.append(combo)
        count = QSpinBox()
        count.setRange(0, 1000000)
        count.setValue(2)
        form.addRow('Expected address count', count)
        layout.addLayout(form)
        watermark = QLabel('Sumo Meri')
        watermark.setStyleSheet('color: #777; font-weight: bold;')
        watermark.setAlignment(Qt.AlignLeft)
        run = QPushButton('Run QC')
        layout.addWidget(run)
        layout.addStretch()
        layout.addWidget(watermark)
        def execute():
            try:
                selected = [QgsProject.instance().mapLayer(c.currentData()) for c in combos]
                if any(layer is None for layer in selected):
                    raise ValueError('Please select all three layers.')
                result = self.run_qc(*selected, count.value())
                QMessageBox.information(dlg, 'WIRELIMIT QC RESULT', 'Hi Sumo Meri Passed Your Checked\n\n' + result)
                dlg.accept()
            except Exception as exc:
                QMessageBox.critical(dlg, 'QC failed', str(exc))
        run.clicked.connect(execute)
        (dlg.exec() if hasattr(dlg, "exec") else dlg.exec_())

    def run_qc(self, parcel, wire, address, expected):
        if len({parcel.crs().authid(), wire.crs().authid(), address.crs().authid()}) != 1:
            raise ValueError('All three layers must use the same CRS.')
        if any(l.crs().authid() == '' for l in (parcel, wire, address)):
            raise ValueError('All layers need a valid CRS.')
        project = QgsProject.instance()
        def output(name, fields, crs):
            layer = QgsVectorLayer('MultiPolygon?crs=' + crs.authid(), name, 'memory')
            if not layer.isValid():
                raise RuntimeError('Could not create output layer: ' + name)
            layer.dataProvider().addAttributes([QgsField(n, t) for n, t in fields])
            layer.updateFields()
            return layer
        errors = output('QC_Wirelimit_Errors', [('WIRE_FID', QVariant.LongLong), ('RAW_COUNT', QVariant.Int), ('QC_COUNT', QVariant.Int), ('STATUS', QVariant.String)], wire.crs())
        marks = output('QC_Multiple_Address_Parcels', [('PARCEL_FID', QVariant.LongLong), ('POINT_COUNT', QVariant.Int), ('STATUS', QVariant.String)], parcel.crs())
        addresses = {f.id(): f for f in address.getFeatures() if f.hasGeometry() and not f.geometry().isEmpty()}
        # QGIS 3 versions do not accept a Python list in QgsSpatialIndex constructor.
        # Build an empty index and insert each feature explicitly.
        index = QgsSpatialIndex()
        for address_feature in addresses.values():
            index.addFeature(address_feature)
        parcels = sorted((f for f in parcel.getFeatures() if f.hasGeometry() and not f.geometry().isEmpty()), key=lambda f: f.id())
        assignment = {}
        multi_count = 0
        def multi_geometry(geom):
            copy = QgsGeometry(geom)
            if not copy.isMultipart():
                copy.convertToMultiType()
            return copy
        for pf in parcels:
            geom = pf.geometry()
            hits = [aid for aid in index.intersects(geom.boundingBox()) if geom.intersects(addresses[aid].geometry())]
            for aid in hits:
                assignment.setdefault(aid, pf.id())
            if len(hits) > 1:
                multi_count += 1
                feature = QgsFeature(marks.fields())
                feature.setGeometry(multi_geometry(geom))
                feature.setAttributes([pf.id(), len(hits), 'MULTIPLE ADDRESS POINTS'])
                marks.dataProvider().addFeatures([feature])
        error_ids = []
        total = 0
        for wf in wire.getFeatures():
            total += 1
            geom = wf.geometry()
            if not wf.hasGeometry() or geom.isEmpty():
                hits = []
            else:
                hits = [aid for aid in index.intersects(geom.boundingBox()) if geom.intersects(addresses[aid].geometry())]
            unique = {('PARCEL', assignment[aid]) if aid in assignment else ('POINT', aid) for aid in hits}
            if len(unique) != expected:
                error_ids.append(wf.id())
                if wf.hasGeometry() and not geom.isEmpty():
                    feature = QgsFeature(errors.fields())
                    feature.setGeometry(multi_geometry(geom))
                    feature.setAttributes([wf.id(), len(hits), len(unique), 'WIRELIMIT ADDRESS COUNT ERROR'])
                    errors.dataProvider().addFeatures([feature])
        errors.updateExtents()
        marks.updateExtents()
        project.addMapLayer(errors)
        project.addMapLayer(marks)
        wire.selectByIds(error_ids)
        return ('Total Wirelimits: {}\nWirelimit Errors: {}\nParcels With Multiple Points: {}\nExpected Address Count: {}\nError Wirelimits Selected Automatically.').format(total, len(error_ids), multi_count, expected)
