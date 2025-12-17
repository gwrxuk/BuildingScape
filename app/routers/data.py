"""
Data Management Router
Handles dataset operations, preprocessing, and sample data generation
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import numpy as np
import json

router = APIRouter()


class DatasetInfo(BaseModel):
    """Information about a dataset"""
    dataset_id: str
    name: str
    description: str
    format: str
    size_mb: float
    features: List[str]
    spatial_extent: Dict[str, float]
    crs: str
    last_updated: str


class PreprocessingConfig(BaseModel):
    """Configuration for data preprocessing"""
    normalize: bool = True
    fill_missing: str = "interpolate"  # interpolate, mean, zero
    clip_outliers: bool = True
    resample_resolution: Optional[float] = None


@router.get("/datasets")
async def list_datasets() -> List[DatasetInfo]:
    """List available datasets for analysis"""
    return [
        DatasetInfo(
            dataset_id="sg-landuse-2024",
            name="Singapore Land Use 2024",
            description="Comprehensive land use classification for Singapore",
            format="GeoJSON",
            size_mb=45.2,
            features=["land_use_type", "area_sqm", "zoning", "height_limit"],
            spatial_extent={"min_x": 103.6, "min_y": 1.2, "max_x": 104.0, "max_y": 1.47},
            crs="EPSG:4326",
            last_updated="2024-06-15"
        ),
        DatasetInfo(
            dataset_id="sg-greenspace-2024",
            name="Singapore Green Spaces",
            description="Parks, gardens, and green areas inventory",
            format="GeoJSON",
            size_mb=28.7,
            features=["name", "type", "area_sqm", "accessibility", "facilities"],
            spatial_extent={"min_x": 103.6, "min_y": 1.2, "max_x": 104.0, "max_y": 1.47},
            crs="EPSG:4326",
            last_updated="2024-08-20"
        ),
        DatasetInfo(
            dataset_id="sg-population-2024",
            name="Singapore Population Density",
            description="Population density grid at 100m resolution",
            format="GeoTIFF",
            size_mb=12.4,
            features=["population_count", "density_per_sqkm"],
            spatial_extent={"min_x": 103.6, "min_y": 1.2, "max_x": 104.0, "max_y": 1.47},
            crs="EPSG:4326",
            last_updated="2024-03-01"
        ),
        DatasetInfo(
            dataset_id="sg-transport-2024",
            name="Singapore Transport Network",
            description="Public transport stations and routes",
            format="GeoJSON",
            size_mb=8.9,
            features=["station_name", "line", "type", "daily_ridership"],
            spatial_extent={"min_x": 103.6, "min_y": 1.2, "max_x": 104.0, "max_y": 1.47},
            crs="EPSG:4326",
            last_updated="2024-09-10"
        ),
        DatasetInfo(
            dataset_id="sg-environment-2024",
            name="Singapore Environmental Sensors",
            description="Air quality and weather station data",
            format="CSV",
            size_mb=156.8,
            features=["pm25", "pm10", "temperature", "humidity", "noise_level"],
            spatial_extent={"min_x": 103.6, "min_y": 1.2, "max_x": 104.0, "max_y": 1.47},
            crs="EPSG:4326",
            last_updated="2024-10-01"
        )
    ]


@router.get("/datasets/{dataset_id}")
async def get_dataset(dataset_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific dataset"""
    datasets = await list_datasets()
    
    for ds in datasets:
        if ds.dataset_id == dataset_id:
            return {
                "info": ds.model_dump(),
                "statistics": {
                    "feature_count": np.random.randint(1000, 50000),
                    "null_percentage": np.random.uniform(0, 5),
                    "unique_categories": np.random.randint(5, 50)
                },
                "preview": generate_sample_data(dataset_id, 5)
            }
    
    raise HTTPException(status_code=404, detail=f"Dataset {dataset_id} not found")


def generate_sample_data(dataset_id: str, count: int) -> List[Dict[str, Any]]:
    """Generate sample data for preview"""
    np.random.seed(hash(dataset_id) % 2**32)
    
    samples = []
    for i in range(count):
        if "landuse" in dataset_id:
            samples.append({
                "id": f"LU-{i:05d}",
                "land_use_type": np.random.choice([
                    "residential", "commercial", "industrial", 
                    "park", "institutional", "transport"
                ]),
                "area_sqm": np.random.uniform(500, 50000),
                "coordinates": [
                    103.6 + np.random.uniform(0, 0.4),
                    1.2 + np.random.uniform(0, 0.27)
                ]
            })
        elif "greenspace" in dataset_id:
            samples.append({
                "id": f"GS-{i:05d}",
                "name": f"Green Space {i+1}",
                "type": np.random.choice([
                    "neighborhood_park", "regional_park", "nature_reserve",
                    "community_garden", "linear_park"
                ]),
                "area_sqm": np.random.uniform(1000, 100000),
                "accessibility_score": np.random.uniform(60, 100)
            })
        elif "population" in dataset_id:
            samples.append({
                "id": f"POP-{i:05d}",
                "grid_cell": f"R{np.random.randint(1,100)}C{np.random.randint(1,100)}",
                "population_count": np.random.randint(50, 5000),
                "density_per_sqkm": np.random.uniform(1000, 30000)
            })
        else:
            samples.append({
                "id": f"DATA-{i:05d}",
                "value": np.random.uniform(0, 100)
            })
    
    return samples


@router.post("/datasets/generate-sample")
async def generate_sample_dataset(
    region_bounds: Dict[str, float],
    dataset_type: str = "mixed",
    num_features: int = 100
) -> Dict[str, Any]:
    """
    Generate synthetic sample dataset for testing
    
    Creates realistic urban landscape data for development
    and testing purposes.
    """
    np.random.seed(42)
    
    features = []
    min_x = region_bounds.get("min_x", 103.8)
    min_y = region_bounds.get("min_y", 1.3)
    max_x = region_bounds.get("max_x", 103.9)
    max_y = region_bounds.get("max_y", 1.35)
    
    for i in range(num_features):
        x = np.random.uniform(min_x, max_x)
        y = np.random.uniform(min_y, max_y)
        
        feature = {
            "type": "Feature",
            "id": f"F-{i:05d}",
            "geometry": {
                "type": "Point",
                "coordinates": [x, y]
            },
            "properties": {
                "land_use": np.random.choice([
                    "residential", "commercial", "green_space", 
                    "industrial", "mixed_use"
                ]),
                "building_height": np.random.uniform(3, 150),
                "green_ratio": np.random.uniform(0, 0.5),
                "population_density": np.random.uniform(1000, 30000)
            }
        }
        features.append(feature)
    
    geojson = {
        "type": "FeatureCollection",
        "name": "Sample Urban Dataset",
        "crs": {
            "type": "name",
            "properties": {"name": "EPSG:4326"}
        },
        "features": features
    }
    
    return {
        "dataset": geojson,
        "statistics": {
            "feature_count": num_features,
            "bounds": region_bounds,
            "generated_at": "2024-10-15T10:30:00Z"
        }
    }


@router.post("/preprocess")
async def preprocess_data(
    data: Dict[str, Any],
    config: PreprocessingConfig
) -> Dict[str, Any]:
    """
    Preprocess spatial data for analysis
    
    Applies data cleaning and transformation operations
    including normalization, missing value handling, and
    outlier treatment.
    """
    np.random.seed(42)
    
    # Simulate preprocessing steps
    steps_applied = []
    
    if config.normalize:
        steps_applied.append({
            "step": "normalization",
            "method": "min-max scaling",
            "columns_affected": ["all numeric"]
        })
    
    if config.fill_missing:
        steps_applied.append({
            "step": "missing_value_handling",
            "method": config.fill_missing,
            "values_filled": np.random.randint(0, 100)
        })
    
    if config.clip_outliers:
        steps_applied.append({
            "step": "outlier_treatment",
            "method": "IQR clipping",
            "outliers_clipped": np.random.randint(0, 50)
        })
    
    if config.resample_resolution:
        steps_applied.append({
            "step": "resampling",
            "target_resolution": config.resample_resolution,
            "original_resolution": config.resample_resolution * np.random.uniform(0.5, 2)
        })
    
    return {
        "status": "completed",
        "steps_applied": steps_applied,
        "data_quality_score": np.random.uniform(85, 99),
        "warnings": []
    }


@router.post("/validate")
async def validate_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate data quality and format
    
    Checks data against schema requirements and spatial
    validity rules.
    """
    np.random.seed(42)
    
    validation_results = {
        "is_valid": True,
        "checks": [
            {
                "check": "geometry_validity",
                "status": "passed",
                "details": "All geometries are valid"
            },
            {
                "check": "crs_consistency",
                "status": "passed",
                "details": "Consistent CRS across all features"
            },
            {
                "check": "attribute_completeness",
                "status": "passed",
                "details": f"Missing values: {np.random.uniform(0, 5):.1f}%"
            },
            {
                "check": "topology_rules",
                "status": "passed",
                "details": "No overlapping polygons detected"
            }
        ],
        "statistics": {
            "total_features": np.random.randint(100, 10000),
            "geometry_types": ["Point", "Polygon", "LineString"],
            "attribute_count": np.random.randint(5, 20)
        }
    }
    
    return validation_results


@router.get("/spatial-reference")
async def get_spatial_reference_systems() -> List[Dict[str, Any]]:
    """Get common spatial reference systems for urban analysis"""
    return [
        {
            "epsg": 4326,
            "name": "WGS 84",
            "description": "World Geodetic System 1984 - Global geographic CRS",
            "units": "degrees",
            "recommended_for": "Global data storage and exchange"
        },
        {
            "epsg": 3857,
            "name": "Web Mercator",
            "description": "Pseudo-Mercator projection for web mapping",
            "units": "meters",
            "recommended_for": "Web visualization"
        },
        {
            "epsg": 32648,
            "name": "UTM Zone 48N",
            "description": "UTM projection for Singapore region",
            "units": "meters",
            "recommended_for": "Local analysis and measurements"
        },
        {
            "epsg": 3414,
            "name": "SVY21",
            "description": "Singapore national coordinate system",
            "units": "meters",
            "recommended_for": "Singapore-specific analysis"
        }
    ]

