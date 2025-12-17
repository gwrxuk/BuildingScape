"""
Data Importers for BuildingScape AI

Import data from various sources and formats:
- GeoJSON, Shapefile, KML
- CAD formats (DXF, DWG)
- Raster data (GeoTIFF)
- Point clouds (LAS/LAZ)
"""

import json
from typing import Dict, Any, List, Optional, BinaryIO
from dataclasses import dataclass
from abc import ABC, abstractmethod
import io


@dataclass
class ImportResult:
    """Result of an import operation"""
    success: bool
    feature_count: int
    geometry_types: List[str]
    bounds: Optional[Dict[str, float]]
    crs: Optional[str]
    warnings: List[str]
    data: Optional[Dict[str, Any]]


class DataImporter:
    """
    Universal data importer for BuildingScape AI
    
    Automatically detects format and imports data from:
    - Vector formats: GeoJSON, Shapefile, KML, GML, DXF
    - Raster formats: GeoTIFF, PNG with worldfile
    - Point clouds: LAS, LAZ
    - Tabular: CSV with coordinates
    """
    
    SUPPORTED_FORMATS = {
        ".geojson": "geojson",
        ".json": "geojson",
        ".shp": "shapefile",
        ".kml": "kml",
        ".kmz": "kmz",
        ".dxf": "dxf",
        ".gml": "gml",
        ".gpx": "gpx",
        ".csv": "csv",
        ".tif": "geotiff",
        ".tiff": "geotiff",
        ".las": "pointcloud",
        ".laz": "pointcloud"
    }
    
    def __init__(self):
        self.importers = {
            "geojson": self._import_geojson,
            "kml": self._import_kml,
            "dxf": self._import_dxf,
            "csv": self._import_csv,
            "shapefile": self._import_shapefile,
        }
    
    def import_file(
        self, 
        file_content: bytes, 
        filename: str,
        options: Optional[Dict[str, Any]] = None
    ) -> ImportResult:
        """
        Import file and convert to BuildingScape format
        
        Args:
            file_content: Raw file bytes
            filename: Original filename (used for format detection)
            options: Import options (CRS override, field mapping, etc.)
        
        Returns:
            ImportResult with converted data
        """
        options = options or {}
        
        # Detect format from extension
        ext = "." + filename.lower().split(".")[-1] if "." in filename else ""
        format_type = self.SUPPORTED_FORMATS.get(ext)
        
        if not format_type:
            return ImportResult(
                success=False,
                feature_count=0,
                geometry_types=[],
                bounds=None,
                crs=None,
                warnings=[f"Unsupported format: {ext}"],
                data=None
            )
        
        importer = self.importers.get(format_type)
        if not importer:
            return ImportResult(
                success=False,
                feature_count=0,
                geometry_types=[],
                bounds=None,
                crs=None,
                warnings=[f"No importer available for format: {format_type}"],
                data=None
            )
        
        try:
            return importer(file_content, options)
        except Exception as e:
            return ImportResult(
                success=False,
                feature_count=0,
                geometry_types=[],
                bounds=None,
                crs=None,
                warnings=[f"Import error: {str(e)}"],
                data=None
            )
    
    def _import_geojson(
        self, 
        content: bytes, 
        options: Dict[str, Any]
    ) -> ImportResult:
        """Import GeoJSON format"""
        try:
            data = json.loads(content.decode('utf-8'))
        except json.JSONDecodeError as e:
            return ImportResult(
                success=False,
                feature_count=0,
                geometry_types=[],
                bounds=None,
                crs=None,
                warnings=[f"Invalid JSON: {str(e)}"],
                data=None
            )
        
        features = data.get("features", [])
        if not features and data.get("type") == "Feature":
            features = [data]
        
        # Extract geometry types
        geom_types = list(set(
            f.get("geometry", {}).get("type", "Unknown") 
            for f in features
        ))
        
        # Calculate bounds
        bounds = self._calculate_bounds(features)
        
        # Detect CRS
        crs = data.get("crs", {}).get("properties", {}).get("name", "EPSG:4326")
        
        # Convert to BuildingScape elements
        elements = self._geojson_to_elements(features, options)
        
        return ImportResult(
            success=True,
            feature_count=len(features),
            geometry_types=geom_types,
            bounds=bounds,
            crs=crs,
            warnings=[],
            data={
                "elements": elements,
                "source_format": "geojson",
                "original_features": features
            }
        )
    
    def _import_kml(
        self, 
        content: bytes, 
        options: Dict[str, Any]
    ) -> ImportResult:
        """Import KML format"""
        # Simple KML parsing (in production, use pykml or fastkml)
        kml_str = content.decode('utf-8')
        
        features = []
        warnings = []
        
        # Extract placemarks (simplified parsing)
        import re
        
        # Find all placemarks
        placemark_pattern = r'<Placemark>(.*?)</Placemark>'
        placemarks = re.findall(placemark_pattern, kml_str, re.DOTALL)
        
        for pm in placemarks:
            # Extract name
            name_match = re.search(r'<name>(.*?)</name>', pm)
            name = name_match.group(1) if name_match else "Unnamed"
            
            # Extract coordinates
            coord_match = re.search(r'<coordinates>(.*?)</coordinates>', pm, re.DOTALL)
            if coord_match:
                coord_str = coord_match.group(1).strip()
                coords = []
                for coord in coord_str.split():
                    parts = coord.split(',')
                    if len(parts) >= 2:
                        coords.append([float(parts[0]), float(parts[1])])
                
                if coords:
                    if len(coords) == 1:
                        geom_type = "Point"
                        geometry = {"type": "Point", "coordinates": coords[0]}
                    elif '<Polygon>' in pm:
                        geom_type = "Polygon"
                        geometry = {"type": "Polygon", "coordinates": [coords]}
                    else:
                        geom_type = "LineString"
                        geometry = {"type": "LineString", "coordinates": coords}
                    
                    features.append({
                        "type": "Feature",
                        "geometry": geometry,
                        "properties": {"name": name}
                    })
        
        if not features:
            warnings.append("No placemarks found in KML")
        
        elements = self._geojson_to_elements(features, options)
        bounds = self._calculate_bounds(features)
        
        return ImportResult(
            success=len(features) > 0,
            feature_count=len(features),
            geometry_types=list(set(f["geometry"]["type"] for f in features)),
            bounds=bounds,
            crs="EPSG:4326",  # KML is always WGS84
            warnings=warnings,
            data={
                "elements": elements,
                "source_format": "kml",
                "original_features": features
            }
        )
    
    def _import_dxf(
        self, 
        content: bytes, 
        options: Dict[str, Any]
    ) -> ImportResult:
        """Import DXF format"""
        dxf_str = content.decode('utf-8', errors='ignore')
        
        features = []
        warnings = []
        current_entity = None
        entity_data = {}
        
        lines = dxf_str.split('\n')
        i = 0
        
        while i < len(lines) - 1:
            code = lines[i].strip()
            value = lines[i + 1].strip() if i + 1 < len(lines) else ""
            
            if code == "0":
                # New entity
                if current_entity and entity_data:
                    feature = self._dxf_entity_to_feature(current_entity, entity_data)
                    if feature:
                        features.append(feature)
                
                current_entity = value
                entity_data = {}
            else:
                entity_data[code] = value
            
            i += 2
        
        # Process last entity
        if current_entity and entity_data:
            feature = self._dxf_entity_to_feature(current_entity, entity_data)
            if feature:
                features.append(feature)
        
        elements = self._geojson_to_elements(features, options)
        bounds = self._calculate_bounds(features)
        
        return ImportResult(
            success=len(features) > 0,
            feature_count=len(features),
            geometry_types=list(set(f["geometry"]["type"] for f in features if f.get("geometry"))),
            bounds=bounds,
            crs=options.get("crs", "LOCAL"),
            warnings=warnings,
            data={
                "elements": elements,
                "source_format": "dxf",
                "original_features": features
            }
        )
    
    def _import_csv(
        self, 
        content: bytes, 
        options: Dict[str, Any]
    ) -> ImportResult:
        """Import CSV with coordinates"""
        csv_str = content.decode('utf-8')
        lines = csv_str.strip().split('\n')
        
        if len(lines) < 2:
            return ImportResult(
                success=False,
                feature_count=0,
                geometry_types=[],
                bounds=None,
                crs=None,
                warnings=["CSV file is empty or has no data rows"],
                data=None
            )
        
        # Parse header
        header = [h.strip().lower() for h in lines[0].split(',')]
        
        # Find coordinate columns
        x_col = None
        y_col = None
        for i, col in enumerate(header):
            if col in ['x', 'lon', 'longitude', 'lng', 'long']:
                x_col = i
            elif col in ['y', 'lat', 'latitude']:
                y_col = i
        
        if x_col is None or y_col is None:
            return ImportResult(
                success=False,
                feature_count=0,
                geometry_types=[],
                bounds=None,
                crs=None,
                warnings=["Could not find coordinate columns (x/lon, y/lat)"],
                data=None
            )
        
        features = []
        warnings = []
        
        for line_num, line in enumerate(lines[1:], start=2):
            values = line.split(',')
            if len(values) <= max(x_col, y_col):
                warnings.append(f"Line {line_num}: insufficient columns")
                continue
            
            try:
                x = float(values[x_col].strip())
                y = float(values[y_col].strip())
                
                properties = {
                    header[i]: values[i].strip() 
                    for i in range(len(header)) 
                    if i < len(values) and i not in [x_col, y_col]
                }
                
                features.append({
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [x, y]},
                    "properties": properties
                })
            except ValueError:
                warnings.append(f"Line {line_num}: invalid coordinates")
        
        elements = self._geojson_to_elements(features, options)
        bounds = self._calculate_bounds(features)
        
        return ImportResult(
            success=len(features) > 0,
            feature_count=len(features),
            geometry_types=["Point"],
            bounds=bounds,
            crs=options.get("crs", "EPSG:4326"),
            warnings=warnings,
            data={
                "elements": elements,
                "source_format": "csv",
                "original_features": features
            }
        )
    
    def _import_shapefile(
        self, 
        content: bytes, 
        options: Dict[str, Any]
    ) -> ImportResult:
        """Import Shapefile (requires full ZIP with .shp, .shx, .dbf)"""
        # Placeholder - in production would use pyshp or fiona
        return ImportResult(
            success=False,
            feature_count=0,
            geometry_types=[],
            bounds=None,
            crs=None,
            warnings=["Shapefile import requires pyshp library. Please upload as GeoJSON instead."],
            data=None
        )
    
    def _dxf_entity_to_feature(
        self, 
        entity_type: str, 
        data: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        """Convert DXF entity to GeoJSON feature"""
        try:
            if entity_type == "POINT":
                x = float(data.get("10", 0))
                y = float(data.get("20", 0))
                return {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [x, y]},
                    "properties": {"layer": data.get("8", "0")}
                }
            elif entity_type == "CIRCLE":
                x = float(data.get("10", 0))
                y = float(data.get("20", 0))
                r = float(data.get("40", 1))
                # Approximate circle as polygon
                import math
                coords = [
                    [x + r * math.cos(a), y + r * math.sin(a)]
                    for a in [i * math.pi / 8 for i in range(17)]
                ]
                return {
                    "type": "Feature",
                    "geometry": {"type": "Polygon", "coordinates": [coords]},
                    "properties": {"layer": data.get("8", "0"), "radius": r}
                }
            elif entity_type == "LINE":
                x1 = float(data.get("10", 0))
                y1 = float(data.get("20", 0))
                x2 = float(data.get("11", 0))
                y2 = float(data.get("21", 0))
                return {
                    "type": "Feature",
                    "geometry": {"type": "LineString", "coordinates": [[x1, y1], [x2, y2]]},
                    "properties": {"layer": data.get("8", "0")}
                }
        except (ValueError, KeyError):
            pass
        
        return None
    
    def _calculate_bounds(self, features: List[Dict]) -> Optional[Dict[str, float]]:
        """Calculate bounding box of features"""
        if not features:
            return None
        
        min_x = min_y = float('inf')
        max_x = max_y = float('-inf')
        
        for feature in features:
            geom = feature.get("geometry", {})
            coords = self._extract_coords(geom)
            
            for x, y in coords:
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)
        
        if min_x == float('inf'):
            return None
        
        return {
            "min_x": min_x,
            "min_y": min_y,
            "max_x": max_x,
            "max_y": max_y
        }
    
    def _extract_coords(self, geometry: Dict) -> List[List[float]]:
        """Extract all coordinates from geometry"""
        coords = []
        geom_type = geometry.get("type", "")
        geom_coords = geometry.get("coordinates", [])
        
        if geom_type == "Point":
            coords.append(geom_coords[:2])
        elif geom_type == "LineString":
            coords.extend([c[:2] for c in geom_coords])
        elif geom_type == "Polygon":
            for ring in geom_coords:
                coords.extend([c[:2] for c in ring])
        elif geom_type == "MultiPolygon":
            for polygon in geom_coords:
                for ring in polygon:
                    coords.extend([c[:2] for c in ring])
        
        return coords
    
    def _geojson_to_elements(
        self, 
        features: List[Dict], 
        options: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Convert GeoJSON features to BuildingScape elements"""
        elements = []
        type_mapping = options.get("type_mapping", {})
        
        for feature in features:
            geom = feature.get("geometry", {})
            props = feature.get("properties", {})
            
            # Determine element type
            elem_type = type_mapping.get(
                props.get("type"),
                self._infer_element_type(geom, props)
            )
            
            elements.append({
                "type": elem_type,
                "geometry": geom,
                "properties": props
            })
        
        return elements
    
    def _infer_element_type(
        self, 
        geometry: Dict, 
        properties: Dict
    ) -> str:
        """Infer BuildingScape element type from geometry and properties"""
        geom_type = geometry.get("type", "")
        
        # Check property hints
        name = str(properties.get("name", "")).lower()
        layer = str(properties.get("layer", "")).lower()
        
        if any(hint in name or hint in layer for hint in ["tree", "plant", "veg"]):
            return "tree"
        if any(hint in name or hint in layer for hint in ["water", "pond", "lake"]):
            return "water_feature"
        if any(hint in name or hint in layer for hint in ["path", "road", "walk"]):
            return "pathway"
        if any(hint in name or hint in layer for hint in ["green", "grass", "lawn", "park"]):
            return "green_patch"
        
        # Default based on geometry
        if geom_type == "Point":
            return "tree"
        elif geom_type == "LineString":
            return "pathway"
        elif geom_type == "Polygon":
            return "green_patch"
        
        return "unknown"

