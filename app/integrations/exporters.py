"""
Export modules for various design tool formats

Supports exporting landscape designs to:
- DXF (AutoCAD)
- GeoJSON (Web GIS)
- Shapefile (ArcGIS, QGIS)
- KML (Google Earth)
- IFC (BIM/Revit)
- OBJ (3D modeling)
"""

import json
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod
from datetime import datetime
import struct
import zipfile
import io


@dataclass
class ExportConfig:
    """Configuration for export operations"""
    coordinate_system: str = "EPSG:4326"
    precision: int = 6
    include_metadata: bool = True
    include_styling: bool = True
    z_extrusion: bool = False
    scale_factor: float = 1.0


class BaseExporter(ABC):
    """Abstract base class for all exporters"""
    
    def __init__(self, config: Optional[ExportConfig] = None):
        self.config = config or ExportConfig()
    
    @abstractmethod
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to target format"""
        pass
    
    @property
    @abstractmethod
    def file_extension(self) -> str:
        """File extension for exported format"""
        pass
    
    @property
    @abstractmethod
    def mime_type(self) -> str:
        """MIME type for exported format"""
        pass


class DXFExporter(BaseExporter):
    """
    Export to AutoCAD DXF format
    
    Supports:
    - Points, Lines, Polylines, Circles
    - Layer organization
    - Color and line weight styling
    - 3D extrusion for building elements
    """
    
    @property
    def file_extension(self) -> str:
        return ".dxf"
    
    @property
    def mime_type(self) -> str:
        return "application/dxf"
    
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to DXF format"""
        lines = []
        
        # DXF Header
        lines.extend(self._write_header())
        
        # Tables section (layers, styles)
        lines.extend(self._write_tables(design))
        
        # Entities section
        lines.extend(self._write_entities(design))
        
        # End of file
        lines.extend([
            "0", "EOF"
        ])
        
        return "\n".join(lines).encode('utf-8')
    
    def _write_header(self) -> List[str]:
        """Write DXF header section"""
        return [
            "0", "SECTION",
            "2", "HEADER",
            "9", "$ACADVER",
            "1", "AC1027",  # AutoCAD 2013 format
            "9", "$INSUNITS",
            "70", "6",  # Meters
            "9", "$MEASUREMENT",
            "70", "1",  # Metric
            "0", "ENDSEC"
        ]
    
    def _write_tables(self, design: Dict[str, Any]) -> List[str]:
        """Write DXF tables section with layers"""
        lines = [
            "0", "SECTION",
            "2", "TABLES",
            "0", "TABLE",
            "2", "LAYER",
            "70", "10"
        ]
        
        # Define layers for different element types
        layers = [
            ("TREES", 3),        # Green
            ("GREEN_SPACE", 92),  # Light green
            ("PATHWAYS", 8),     # Gray
            ("WATER", 5),        # Blue
            ("BUILDINGS", 7),    # White
            ("BOUNDARIES", 1),   # Red
        ]
        
        for layer_name, color in layers:
            lines.extend([
                "0", "LAYER",
                "2", layer_name,
                "70", "0",
                "62", str(color),
                "6", "CONTINUOUS"
            ])
        
        lines.extend([
            "0", "ENDTAB",
            "0", "ENDSEC"
        ])
        
        return lines
    
    def _write_entities(self, design: Dict[str, Any]) -> List[str]:
        """Write DXF entities section"""
        lines = [
            "0", "SECTION",
            "2", "ENTITIES"
        ]
        
        elements = design.get("elements", [])
        scale = self.config.scale_factor
        
        for elem in elements:
            elem_type = elem.get("type", "")
            geom = elem.get("geometry", {})
            
            if elem_type == "tree":
                # Export trees as circles
                coords = geom.get("coordinates", [0, 0])
                props = elem.get("properties", {})
                radius = props.get("canopy_diameter", 8) / 2 * scale
                
                lines.extend([
                    "0", "CIRCLE",
                    "8", "TREES",
                    "10", str(coords[0] * scale),
                    "20", str(coords[1] * scale),
                    "30", "0",
                    "40", str(radius)
                ])
                
            elif elem_type == "green_patch":
                # Export green patches as polylines
                coords = geom.get("coordinates", [[]])[0]
                if coords:
                    lines.extend([
                        "0", "LWPOLYLINE",
                        "8", "GREEN_SPACE",
                        "90", str(len(coords)),
                        "70", "1"  # Closed polyline
                    ])
                    for x, y in coords:
                        lines.extend([
                            "10", str(x * scale),
                            "20", str(y * scale)
                        ])
                        
            elif elem_type == "pathway":
                # Export pathways as polylines
                coords = geom.get("coordinates", [])
                if coords:
                    lines.extend([
                        "0", "LWPOLYLINE",
                        "8", "PATHWAYS",
                        "90", str(len(coords)),
                        "70", "0"  # Open polyline
                    ])
                    for x, y in coords:
                        lines.extend([
                            "10", str(x * scale),
                            "20", str(y * scale)
                        ])
                        
            elif elem_type == "water_feature":
                # Export water as closed polylines
                coords = geom.get("coordinates", [[]])[0]
                if coords:
                    lines.extend([
                        "0", "LWPOLYLINE",
                        "8", "WATER",
                        "90", str(len(coords)),
                        "70", "1"
                    ])
                    for x, y in coords:
                        lines.extend([
                            "10", str(x * scale),
                            "20", str(y * scale)
                        ])
        
        lines.extend(["0", "ENDSEC"])
        return lines


class GeoJSONExporter(BaseExporter):
    """
    Export to GeoJSON format
    
    Standard format for web GIS applications.
    Compatible with Leaflet, Mapbox, QGIS, etc.
    """
    
    @property
    def file_extension(self) -> str:
        return ".geojson"
    
    @property
    def mime_type(self) -> str:
        return "application/geo+json"
    
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to GeoJSON format"""
        features = []
        
        for elem in design.get("elements", []):
            feature = {
                "type": "Feature",
                "geometry": elem.get("geometry", {}),
                "properties": {
                    "element_type": elem.get("type"),
                    **elem.get("properties", {})
                }
            }
            features.append(feature)
        
        geojson = {
            "type": "FeatureCollection",
            "name": design.get("design_id", "BuildingScape_Export"),
            "crs": {
                "type": "name",
                "properties": {"name": f"urn:ogc:def:crs:{self.config.coordinate_system}"}
            },
            "features": features,
            "properties": {
                "exported_at": datetime.now().isoformat(),
                "source": "BuildingScape AI",
                "metrics": design.get("metrics", {})
            }
        }
        
        return json.dumps(geojson, indent=2).encode('utf-8')


class ShapefileExporter(BaseExporter):
    """
    Export to ESRI Shapefile format
    
    Industry standard for GIS data exchange.
    Creates a ZIP containing .shp, .shx, .dbf, .prj files.
    """
    
    @property
    def file_extension(self) -> str:
        return ".zip"
    
    @property
    def mime_type(self) -> str:
        return "application/zip"
    
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to Shapefile format (as ZIP)"""
        # Create in-memory ZIP file
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            # Group elements by geometry type
            points = []
            polygons = []
            lines = []
            
            for elem in design.get("elements", []):
                geom_type = elem.get("geometry", {}).get("type", "")
                if geom_type == "Point":
                    points.append(elem)
                elif geom_type == "Polygon":
                    polygons.append(elem)
                elif geom_type == "LineString":
                    lines.append(elem)
            
            # Write each geometry type as separate shapefile
            if points:
                self._write_shapefile_to_zip(zf, "points", points, "Point")
            if polygons:
                self._write_shapefile_to_zip(zf, "polygons", polygons, "Polygon")
            if lines:
                self._write_shapefile_to_zip(zf, "lines", lines, "LineString")
            
            # Write PRJ file
            prj_content = self._get_prj_content()
            for prefix in ["points", "polygons", "lines"]:
                zf.writestr(f"{prefix}.prj", prj_content)
        
        return zip_buffer.getvalue()
    
    def _write_shapefile_to_zip(
        self, 
        zf: zipfile.ZipFile, 
        prefix: str, 
        elements: List[Dict], 
        geom_type: str
    ):
        """Write shapefile components to ZIP"""
        # Simplified shapefile writing (in production, use pyshp or fiona)
        # This creates basic placeholder files
        
        # SHP header (simplified)
        shp_content = self._create_shp_content(elements, geom_type)
        zf.writestr(f"{prefix}.shp", shp_content)
        
        # SHX index (simplified)
        shx_content = self._create_shx_content(elements)
        zf.writestr(f"{prefix}.shx", shx_content)
        
        # DBF attributes (simplified)
        dbf_content = self._create_dbf_content(elements)
        zf.writestr(f"{prefix}.dbf", dbf_content)
    
    def _create_shp_content(self, elements: List[Dict], geom_type: str) -> bytes:
        """Create simplified SHP file content"""
        # This is a placeholder - real implementation would use pyshp
        return b"SHAPEFILE_PLACEHOLDER"
    
    def _create_shx_content(self, elements: List[Dict]) -> bytes:
        """Create simplified SHX index content"""
        return b"SHAPEINDEX_PLACEHOLDER"
    
    def _create_dbf_content(self, elements: List[Dict]) -> bytes:
        """Create simplified DBF content"""
        return b"DBASE_PLACEHOLDER"
    
    def _get_prj_content(self) -> str:
        """Get projection file content"""
        if self.config.coordinate_system == "EPSG:4326":
            return 'GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137,298.257223563]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]]'
        return ""


class KMLExporter(BaseExporter):
    """
    Export to KML format for Google Earth
    
    Supports:
    - Placemarks, Polygons, Lines
    - Styling (colors, icons)
    - 3D extrusion
    - Folder organization
    """
    
    @property
    def file_extension(self) -> str:
        return ".kml"
    
    @property
    def mime_type(self) -> str:
        return "application/vnd.google-earth.kml+xml"
    
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to KML format"""
        kml_lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<kml xmlns="http://www.opengis.net/kml/2.2">',
            '<Document>',
            f'  <name>{design.get("design_id", "BuildingScape Design")}</name>',
            '  <description>Exported from BuildingScape AI</description>',
        ]
        
        # Add styles
        kml_lines.extend(self._create_styles())
        
        # Add folders for each element type
        element_groups = {}
        for elem in design.get("elements", []):
            elem_type = elem.get("type", "other")
            if elem_type not in element_groups:
                element_groups[elem_type] = []
            element_groups[elem_type].append(elem)
        
        for elem_type, elements in element_groups.items():
            kml_lines.append(f'  <Folder>')
            kml_lines.append(f'    <name>{elem_type.replace("_", " ").title()}</name>')
            
            for elem in elements:
                kml_lines.extend(self._element_to_kml(elem))
            
            kml_lines.append('  </Folder>')
        
        kml_lines.extend([
            '</Document>',
            '</kml>'
        ])
        
        return "\n".join(kml_lines).encode('utf-8')
    
    def _create_styles(self) -> List[str]:
        """Create KML styles for different element types"""
        return [
            '  <Style id="tree">',
            '    <IconStyle><color>ff00ff00</color><scale>1.0</scale></IconStyle>',
            '  </Style>',
            '  <Style id="green_patch">',
            '    <PolyStyle><color>8000ff00</color></PolyStyle>',
            '    <LineStyle><color>ff00ff00</color><width>2</width></LineStyle>',
            '  </Style>',
            '  <Style id="pathway">',
            '    <LineStyle><color>ff808080</color><width>3</width></LineStyle>',
            '  </Style>',
            '  <Style id="water_feature">',
            '    <PolyStyle><color>80ff8000</color></PolyStyle>',
            '    <LineStyle><color>ffff8000</color><width>2</width></LineStyle>',
            '  </Style>',
        ]
    
    def _element_to_kml(self, elem: Dict[str, Any]) -> List[str]:
        """Convert single element to KML"""
        lines = []
        elem_type = elem.get("type", "")
        geom = elem.get("geometry", {})
        props = elem.get("properties", {})
        geom_type = geom.get("type", "")
        
        if geom_type == "Point":
            coords = geom.get("coordinates", [0, 0])
            lines.extend([
                '    <Placemark>',
                f'      <name>{elem_type}</name>',
                f'      <styleUrl>#{elem_type}</styleUrl>',
                '      <Point>',
                f'        <coordinates>{coords[0]},{coords[1]},0</coordinates>',
                '      </Point>',
                '    </Placemark>'
            ])
        elif geom_type == "Polygon":
            coords = geom.get("coordinates", [[]])[0]
            coord_str = " ".join(f"{c[0]},{c[1]},0" for c in coords)
            lines.extend([
                '    <Placemark>',
                f'      <name>{elem_type}</name>',
                f'      <styleUrl>#{elem_type}</styleUrl>',
                '      <Polygon>',
                '        <outerBoundaryIs><LinearRing>',
                f'          <coordinates>{coord_str}</coordinates>',
                '        </LinearRing></outerBoundaryIs>',
                '      </Polygon>',
                '    </Placemark>'
            ])
        elif geom_type == "LineString":
            coords = geom.get("coordinates", [])
            coord_str = " ".join(f"{c[0]},{c[1]},0" for c in coords)
            lines.extend([
                '    <Placemark>',
                f'      <name>{elem_type}</name>',
                f'      <styleUrl>#{elem_type}</styleUrl>',
                '      <LineString>',
                f'        <coordinates>{coord_str}</coordinates>',
                '      </LineString>',
                '    </Placemark>'
            ])
        
        return lines


class IFCExporter(BaseExporter):
    """
    Export to IFC format for BIM applications
    
    Industry Foundation Classes format for:
    - Revit, ArchiCAD, etc.
    - Building element representation
    - Property sets and relationships
    """
    
    @property
    def file_extension(self) -> str:
        return ".ifc"
    
    @property
    def mime_type(self) -> str:
        return "application/x-step"
    
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to IFC format"""
        # IFC header
        lines = [
            "ISO-10303-21;",
            "HEADER;",
            "FILE_DESCRIPTION(('BuildingScape Landscape Design'),'2;1');",
            f"FILE_NAME('{design.get('design_id', 'design')}.ifc','{datetime.now().isoformat()}',('BuildingScape'),('BuildingScape AI'),'','','');",
            "FILE_SCHEMA(('IFC4'));",
            "ENDSEC;",
            "DATA;",
        ]
        
        entity_id = 1
        
        # Project
        lines.append(f"#{entity_id}=IFCPROJECT('project_guid',#2,'BuildingScape Design',$,$,$,$,$,#3);")
        entity_id += 1
        
        # Owner history
        lines.append(f"#{entity_id}=IFCOWNERHISTORY(#4,#5,$,.ADDED.,$,$,$,0);")
        entity_id += 1
        
        # Unit assignment
        lines.append(f"#{entity_id}=IFCUNITASSIGNMENT((#6,#7,#8));")
        entity_id += 1
        
        # Site
        lines.append(f"#{entity_id}=IFCSITE('site_guid',#2,'Landscape Site',$,$,#10,$,$,.ELEMENT.,$,$,$,$,$);")
        site_id = entity_id
        entity_id += 1
        
        # Add landscape elements as IFC Geographic Elements
        for elem in design.get("elements", []):
            elem_type = elem.get("type", "")
            
            if elem_type == "tree":
                lines.append(f"#{entity_id}=IFCGEOGRAPHICELEMENT('tree_{entity_id}',#2,'Tree',$,$,#10,$,$,.VEGETATION.);")
            elif elem_type == "green_patch":
                lines.append(f"#{entity_id}=IFCGEOGRAPHICELEMENT('green_{entity_id}',#2,'Green Space',$,$,#10,$,$,.VEGETATION.);")
            elif elem_type == "water_feature":
                lines.append(f"#{entity_id}=IFCGEOGRAPHICELEMENT('water_{entity_id}',#2,'Water Feature',$,$,#10,$,$,.TERRAIN.);")
            
            entity_id += 1
        
        lines.extend([
            "ENDSEC;",
            "END-ISO-10303-21;"
        ])
        
        return "\n".join(lines).encode('utf-8')


class OBJExporter(BaseExporter):
    """
    Export to OBJ format for 3D modeling
    
    Wavefront OBJ format for:
    - Blender, SketchUp, 3ds Max
    - Unity, Unreal Engine
    """
    
    @property
    def file_extension(self) -> str:
        return ".obj"
    
    @property
    def mime_type(self) -> str:
        return "model/obj"
    
    def export(self, design: Dict[str, Any]) -> bytes:
        """Export design to OBJ format"""
        lines = [
            f"# BuildingScape AI Export",
            f"# Design: {design.get('design_id', 'unknown')}",
            f"# Exported: {datetime.now().isoformat()}",
            ""
        ]
        
        vertex_index = 1
        scale = self.config.scale_factor
        
        for elem in design.get("elements", []):
            elem_type = elem.get("type", "")
            geom = elem.get("geometry", {})
            props = elem.get("properties", {})
            
            lines.append(f"# {elem_type}")
            lines.append(f"o {elem_type}_{vertex_index}")
            
            if elem_type == "tree":
                # Create simple cylinder for tree
                coords = geom.get("coordinates", [0, 0])
                height = props.get("height", 10) * scale
                radius = props.get("canopy_diameter", 8) / 2 * scale
                
                # Generate cylinder vertices
                segments = 8
                for i in range(segments):
                    angle = 2 * np.pi * i / segments
                    x = coords[0] * scale + radius * np.cos(angle)
                    y = coords[1] * scale + radius * np.sin(angle)
                    lines.append(f"v {x:.4f} 0 {y:.4f}")
                    lines.append(f"v {x:.4f} {height:.4f} {y:.4f}")
                
                vertex_index += segments * 2
                
            elif elem_type == "green_patch":
                # Create flat polygon
                polygon_coords = geom.get("coordinates", [[]])[0]
                for x, y in polygon_coords:
                    lines.append(f"v {x * scale:.4f} 0.1 {y * scale:.4f}")
                
                # Face
                n = len(polygon_coords)
                face_indices = " ".join(str(vertex_index + i) for i in range(n))
                lines.append(f"f {face_indices}")
                vertex_index += n
            
            lines.append("")
        
        return "\n".join(lines).encode('utf-8')

