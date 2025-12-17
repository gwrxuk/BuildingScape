"""
Integrations Router for BuildingScape AI

API endpoints for external design tool connectivity:
- Export to various formats (DXF, GeoJSON, KML, etc.)
- Import from external sources
- Real-time tool connections
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from enum import Enum

from app.integrations.exporters import (
    DXFExporter,
    GeoJSONExporter,
    ShapefileExporter,
    KMLExporter,
    IFCExporter,
    OBJExporter,
    ExportConfig
)
from app.integrations.importers import DataImporter
from app.integrations.connectors import (
    GrasshopperConnector,
    QGISConnector,
    GoogleEarthEngineConnector,
    RevitConnector,
    ArcGISConnector,
    ConnectionConfig
)

router = APIRouter()


class ExportFormat(str, Enum):
    """Supported export formats"""
    DXF = "dxf"
    GEOJSON = "geojson"
    SHAPEFILE = "shapefile"
    KML = "kml"
    IFC = "ifc"
    OBJ = "obj"


class ToolType(str, Enum):
    """Supported external tools"""
    GRASSHOPPER = "grasshopper"
    QGIS = "qgis"
    EARTH_ENGINE = "earth_engine"
    REVIT = "revit"
    ARCGIS = "arcgis"


class ExportRequest(BaseModel):
    """Request for design export"""
    design: Dict[str, Any]
    format: ExportFormat
    config: Optional[Dict[str, Any]] = None


class ConnectionRequest(BaseModel):
    """Request to connect to external tool"""
    tool: ToolType
    host: Optional[str] = "localhost"
    port: Optional[int] = None
    api_key: Optional[str] = None


# Store active connections
active_connections: Dict[str, Any] = {}


@router.post("/export")
async def export_design(request: ExportRequest):
    """
    Export design to specified format
    
    Supported formats:
    - **DXF**: AutoCAD drawing exchange format
    - **GeoJSON**: Web GIS standard format
    - **Shapefile**: ESRI shapefile (as ZIP)
    - **KML**: Google Earth format
    - **IFC**: BIM Industry Foundation Classes
    - **OBJ**: 3D model format
    """
    config = ExportConfig(**request.config) if request.config else ExportConfig()
    
    exporters = {
        ExportFormat.DXF: DXFExporter(config),
        ExportFormat.GEOJSON: GeoJSONExporter(config),
        ExportFormat.SHAPEFILE: ShapefileExporter(config),
        ExportFormat.KML: KMLExporter(config),
        ExportFormat.IFC: IFCExporter(config),
        ExportFormat.OBJ: OBJExporter(config)
    }
    
    exporter = exporters.get(request.format)
    if not exporter:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {request.format}")
    
    try:
        content = exporter.export(request.design)
        
        return Response(
            content=content,
            media_type=exporter.mime_type,
            headers={
                "Content-Disposition": f"attachment; filename=design{exporter.file_extension}"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.get("/export/formats")
async def get_export_formats() -> List[Dict[str, Any]]:
    """Get list of supported export formats with details"""
    return [
        {
            "id": "dxf",
            "name": "AutoCAD DXF",
            "extension": ".dxf",
            "description": "Drawing Exchange Format for CAD applications",
            "compatible_with": ["AutoCAD", "Rhino", "SketchUp", "QGIS"],
            "supports_3d": True
        },
        {
            "id": "geojson",
            "name": "GeoJSON",
            "extension": ".geojson",
            "description": "Standard format for web mapping applications",
            "compatible_with": ["Leaflet", "Mapbox", "QGIS", "ArcGIS Online"],
            "supports_3d": False
        },
        {
            "id": "shapefile",
            "name": "ESRI Shapefile",
            "extension": ".zip",
            "description": "Industry standard GIS format",
            "compatible_with": ["ArcGIS", "QGIS", "MapInfo"],
            "supports_3d": False
        },
        {
            "id": "kml",
            "name": "Google Earth KML",
            "extension": ".kml",
            "description": "Format for Google Earth visualization",
            "compatible_with": ["Google Earth", "Google Maps", "QGIS"],
            "supports_3d": True
        },
        {
            "id": "ifc",
            "name": "IFC (BIM)",
            "extension": ".ifc",
            "description": "Industry Foundation Classes for BIM",
            "compatible_with": ["Revit", "ArchiCAD", "Tekla", "BIMcollab"],
            "supports_3d": True
        },
        {
            "id": "obj",
            "name": "Wavefront OBJ",
            "extension": ".obj",
            "description": "3D model format for visualization",
            "compatible_with": ["Blender", "SketchUp", "3ds Max", "Unity", "Unreal"],
            "supports_3d": True
        }
    ]


@router.post("/import")
async def import_file(
    file: UploadFile = File(...),
    crs: Optional[str] = Query(None, description="Coordinate reference system override"),
    type_mapping: Optional[str] = Query(None, description="JSON mapping of source types to BuildingScape types")
):
    """
    Import design data from external file
    
    Supported formats:
    - GeoJSON (.geojson, .json)
    - KML (.kml)
    - DXF (.dxf)
    - CSV with coordinates (.csv)
    - Shapefile (.zip containing .shp, .shx, .dbf)
    """
    content = await file.read()
    
    options = {}
    if crs:
        options["crs"] = crs
    if type_mapping:
        try:
            options["type_mapping"] = __import__("json").loads(type_mapping)
        except:
            pass
    
    importer = DataImporter()
    result = importer.import_file(content, file.filename, options)
    
    if not result.success:
        raise HTTPException(
            status_code=400,
            detail={"message": "Import failed", "warnings": result.warnings}
        )
    
    return {
        "success": True,
        "feature_count": result.feature_count,
        "geometry_types": result.geometry_types,
        "bounds": result.bounds,
        "crs": result.crs,
        "warnings": result.warnings,
        "elements": result.data.get("elements", []) if result.data else []
    }


@router.get("/import/formats")
async def get_import_formats() -> List[Dict[str, Any]]:
    """Get list of supported import formats"""
    return [
        {
            "id": "geojson",
            "name": "GeoJSON",
            "extensions": [".geojson", ".json"],
            "description": "Standard web GIS format"
        },
        {
            "id": "kml",
            "name": "Google Earth KML",
            "extensions": [".kml"],
            "description": "Google Earth format"
        },
        {
            "id": "dxf",
            "name": "AutoCAD DXF",
            "extensions": [".dxf"],
            "description": "CAD drawing exchange format"
        },
        {
            "id": "csv",
            "name": "CSV with Coordinates",
            "extensions": [".csv"],
            "description": "Tabular data with x/y or lat/lon columns"
        },
        {
            "id": "shapefile",
            "name": "ESRI Shapefile",
            "extensions": [".zip"],
            "description": "ZIP containing .shp, .shx, .dbf files"
        }
    ]


@router.post("/connect")
async def connect_tool(request: ConnectionRequest) -> Dict[str, Any]:
    """
    Connect to external design tool
    
    Supported tools:
    - **Grasshopper**: Real-time Rhino/Grasshopper integration via Hops
    - **QGIS**: Layer synchronization and styling
    - **Earth Engine**: Satellite imagery and analysis
    - **Revit**: BIM element creation
    - **ArcGIS**: Feature service and geoprocessing
    """
    config = ConnectionConfig(
        host=request.host or "localhost",
        port=request.port or 8080,
        api_key=request.api_key
    )
    
    connectors = {
        ToolType.GRASSHOPPER: GrasshopperConnector,
        ToolType.QGIS: QGISConnector,
        ToolType.EARTH_ENGINE: GoogleEarthEngineConnector,
        ToolType.REVIT: RevitConnector,
        ToolType.ARCGIS: ArcGISConnector
    }
    
    connector_class = connectors.get(request.tool)
    if not connector_class:
        raise HTTPException(status_code=400, detail=f"Unknown tool: {request.tool}")
    
    connector = connector_class(config)
    success = await connector.connect()
    
    if success:
        active_connections[request.tool.value] = connector
        return {
            "status": "connected",
            "tool": request.tool.value,
            "tool_name": connector.tool_name,
            "message": f"Successfully connected to {connector.tool_name}"
        }
    else:
        return {
            "status": "failed",
            "tool": request.tool.value,
            "message": f"Failed to connect to {connector.tool_name}"
        }


@router.post("/disconnect/{tool}")
async def disconnect_tool(tool: ToolType) -> Dict[str, Any]:
    """Disconnect from external tool"""
    connector = active_connections.get(tool.value)
    
    if not connector:
        return {"status": "not_connected", "message": f"No active connection to {tool.value}"}
    
    await connector.disconnect()
    del active_connections[tool.value]
    
    return {
        "status": "disconnected",
        "tool": tool.value,
        "message": f"Disconnected from {tool.value}"
    }


@router.get("/connections")
async def get_connections() -> List[Dict[str, Any]]:
    """Get list of active tool connections"""
    return [
        {
            "tool": tool,
            "tool_name": connector.tool_name,
            "status": connector.status.value
        }
        for tool, connector in active_connections.items()
    ]


@router.post("/send/{tool}")
async def send_to_tool(tool: ToolType, design: Dict[str, Any]) -> Dict[str, Any]:
    """Send design to connected external tool"""
    connector = active_connections.get(tool.value)
    
    if not connector:
        raise HTTPException(
            status_code=400,
            detail=f"Not connected to {tool.value}. Call /connect first."
        )
    
    result = await connector.send_design(design)
    return result


@router.get("/tools")
async def get_available_tools() -> List[Dict[str, Any]]:
    """Get list of all supported external tools"""
    return [
        {
            "id": "grasshopper",
            "name": "Rhino/Grasshopper",
            "description": "Parametric design and computational geometry",
            "features": ["Real-time geometry streaming", "Parameter sync", "Hops integration"],
            "default_port": 5000
        },
        {
            "id": "qgis",
            "name": "QGIS",
            "description": "Open source GIS platform",
            "features": ["Layer synchronization", "Styling transfer", "Processing algorithms"],
            "default_port": 9876
        },
        {
            "id": "earth_engine",
            "name": "Google Earth Engine",
            "description": "Satellite imagery and geospatial analysis",
            "features": ["Land cover analysis", "NDVI time series", "Surface temperature"],
            "requires_api_key": True
        },
        {
            "id": "revit",
            "name": "Autodesk Revit",
            "description": "BIM modeling platform",
            "features": ["Site elements", "Family placement", "Schedule generation"],
            "default_port": 8888
        },
        {
            "id": "arcgis",
            "name": "ArcGIS Pro/Online",
            "description": "Enterprise GIS platform",
            "features": ["Feature services", "Web maps", "Geoprocessing"],
            "requires_api_key": True
        }
    ]


@router.get("/grasshopper/component")
async def get_grasshopper_component() -> Dict[str, Any]:
    """Get Grasshopper Hops component definition for BuildingScape"""
    connector = GrasshopperConnector()
    return connector.create_hops_component()


@router.post("/earth-engine/land-cover")
async def get_earth_engine_land_cover(
    bounds: Dict[str, float],
    year: int = 2023
) -> Dict[str, Any]:
    """
    Get land cover classification from Google Earth Engine
    
    Requires active Earth Engine connection with API key.
    """
    connector = active_connections.get("earth_engine")
    
    if not connector:
        raise HTTPException(
            status_code=400,
            detail="Not connected to Google Earth Engine. Call /connect first."
        )
    
    return await connector.get_land_cover(bounds, year)


@router.post("/earth-engine/ndvi")
async def get_earth_engine_ndvi(
    bounds: Dict[str, float],
    start_date: str,
    end_date: str
) -> Dict[str, Any]:
    """Get NDVI time series from Google Earth Engine"""
    connector = active_connections.get("earth_engine")
    
    if not connector:
        raise HTTPException(
            status_code=400,
            detail="Not connected to Google Earth Engine"
        )
    
    return await connector.get_ndvi_timeseries(bounds, start_date, end_date)


@router.get("/revit/families")
async def get_revit_family_mapping() -> Dict[str, str]:
    """Get mapping of BuildingScape elements to Revit families"""
    connector = RevitConnector()
    return connector.get_family_mapping()

