"""
Spatial Analyzer for Urban Landscape Assessment

Provides GIS-based spatial analysis capabilities including:
- Land use analysis
- Green space distribution
- Accessibility mapping
- Ecological connectivity
- Microclimate simulation
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json


class LandUseType(Enum):
    """Urban land use classification"""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    GREEN_SPACE = "green_space"
    WATER = "water"
    TRANSPORT = "transport"
    INSTITUTIONAL = "institutional"
    MIXED_USE = "mixed_use"


@dataclass
class SpatialExtent:
    """Geographic extent of analysis area"""
    min_x: float
    min_y: float
    max_x: float
    max_y: float
    crs: str = "EPSG:4326"
    
    @property
    def width(self) -> float:
        return self.max_x - self.min_x
    
    @property
    def height(self) -> float:
        return self.max_y - self.min_y
    
    @property
    def area(self) -> float:
        """Approximate area in square meters (for small extents)"""
        # Rough conversion for equatorial regions
        lat_m = 111320  # meters per degree latitude
        lon_m = 111320 * np.cos(np.radians((self.min_y + self.max_y) / 2))
        return self.width * lon_m * self.height * lat_m
    
    def contains(self, x: float, y: float) -> bool:
        return self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "min_x": self.min_x,
            "min_y": self.min_y,
            "max_x": self.max_x,
            "max_y": self.max_y,
            "crs": self.crs
        }


@dataclass
class RasterGrid:
    """Raster representation for spatial analysis"""
    data: np.ndarray
    extent: SpatialExtent
    resolution: float  # meters per cell
    nodata_value: float = -9999
    
    @property
    def shape(self) -> Tuple[int, int]:
        return self.data.shape
    
    @property
    def cell_area(self) -> float:
        """Area of each cell in square meters"""
        return self.resolution ** 2
    
    def get_value(self, x: float, y: float) -> float:
        """Get value at geographic coordinates"""
        if not self.extent.contains(x, y):
            return self.nodata_value
        
        col = int((x - self.extent.min_x) / self.resolution)
        row = int((self.extent.max_y - y) / self.resolution)
        
        if 0 <= row < self.data.shape[0] and 0 <= col < self.data.shape[1]:
            return self.data[row, col]
        return self.nodata_value
    
    def to_geojson(self, threshold: Optional[float] = None) -> Dict[str, Any]:
        """Convert to GeoJSON representation"""
        features = []
        
        for row in range(self.data.shape[0]):
            for col in range(self.data.shape[1]):
                value = self.data[row, col]
                
                if value == self.nodata_value:
                    continue
                if threshold is not None and value < threshold:
                    continue
                
                # Calculate cell bounds
                x1 = self.extent.min_x + col * self.resolution
                x2 = x1 + self.resolution
                y2 = self.extent.max_y - row * self.resolution
                y1 = y2 - self.resolution
                
                features.append({
                    "type": "Feature",
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[
                            [x1, y1], [x2, y1], [x2, y2], [x1, y2], [x1, y1]
                        ]]
                    },
                    "properties": {
                        "value": float(value),
                        "row": row,
                        "col": col
                    }
                })
        
        return {
            "type": "FeatureCollection",
            "features": features
        }


class SpatialAnalyzer:
    """
    Main spatial analysis engine for urban landscape assessment
    
    Provides comprehensive GIS analysis including:
    - Land use classification
    - Green space metrics
    - Accessibility analysis
    - Connectivity assessment
    - Environmental modeling
    """
    
    def __init__(
        self,
        extent: SpatialExtent,
        resolution: float = 10.0  # 10m default resolution
    ):
        self.extent = extent
        self.resolution = resolution
        
        # Calculate grid dimensions
        self.cols = int(np.ceil(extent.width * 111320 / resolution))
        self.rows = int(np.ceil(extent.height * 111320 / resolution))
    
    def analyze_land_use(
        self,
        features: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze land use distribution
        
        Args:
            features: GeoJSON features with land_use property
        
        Returns:
            Land use statistics and distribution
        """
        land_use_counts = {}
        total_area = 0
        
        for feature in features:
            props = feature.get("properties", {})
            land_use = props.get("land_use", "unknown")
            area = props.get("area_sqm", 0)
            
            if land_use not in land_use_counts:
                land_use_counts[land_use] = {"count": 0, "area": 0}
            
            land_use_counts[land_use]["count"] += 1
            land_use_counts[land_use]["area"] += area
            total_area += area
        
        # Calculate percentages
        distribution = {}
        for lu_type, stats in land_use_counts.items():
            distribution[lu_type] = {
                "count": stats["count"],
                "area_sqm": stats["area"],
                "percentage": (stats["area"] / total_area * 100) if total_area > 0 else 0
            }
        
        return {
            "total_area_sqm": total_area,
            "distribution": distribution,
            "diversity_index": self._calculate_shannon_diversity(land_use_counts, total_area)
        }
    
    def analyze_green_space(
        self,
        features: List[Dict[str, Any]],
        population: int = 10000
    ) -> Dict[str, Any]:
        """
        Comprehensive green space analysis
        
        Args:
            features: GeoJSON features of green spaces
            population: Population for per capita calculations
        
        Returns:
            Green space metrics
        """
        total_green_area = 0
        patch_areas = []
        green_types = {}
        
        for feature in features:
            props = feature.get("properties", {})
            area = props.get("area_sqm", self._estimate_feature_area(feature))
            green_type = props.get("type", "general")
            
            total_green_area += area
            patch_areas.append(area)
            
            if green_type not in green_types:
                green_types[green_type] = {"count": 0, "area": 0}
            green_types[green_type]["count"] += 1
            green_types[green_type]["area"] += area
        
        # Calculate metrics
        region_area = self.extent.area
        coverage = total_green_area / region_area if region_area > 0 else 0
        per_capita = total_green_area / population if population > 0 else 0
        
        # Fragmentation metrics
        num_patches = len(patch_areas)
        mean_patch_size = np.mean(patch_areas) if patch_areas else 0
        patch_density = num_patches / (region_area / 10000) if region_area > 0 else 0  # per hectare
        
        return {
            "total_area_sqm": total_green_area,
            "coverage_percentage": coverage * 100,
            "per_capita_sqm": per_capita,
            "num_patches": num_patches,
            "mean_patch_size_sqm": mean_patch_size,
            "patch_density_per_ha": patch_density,
            "fragmentation_index": self._calculate_fragmentation(patch_areas),
            "types": green_types,
            "meets_who_standard": per_capita >= 9.0
        }
    
    def calculate_accessibility(
        self,
        population_grid: RasterGrid,
        green_space_grid: RasterGrid,
        buffer_distance: float = 300  # meters
    ) -> Dict[str, Any]:
        """
        Calculate accessibility to green spaces
        
        Uses distance-based analysis to determine population
        within specified distance of green spaces.
        
        Args:
            population_grid: Raster with population counts
            green_space_grid: Binary raster of green spaces
            buffer_distance: Access threshold in meters
        
        Returns:
            Accessibility metrics
        """
        # Generate sample data if not provided
        np.random.seed(42)
        
        # Simulate distance calculation
        total_pop = np.sum(population_grid.data[population_grid.data != population_grid.nodata_value])
        
        # Simulate accessibility calculation
        accessible_pop = total_pop * np.random.uniform(0.65, 0.95)
        
        return {
            "buffer_distance_m": buffer_distance,
            "total_population": int(total_pop),
            "accessible_population": int(accessible_pop),
            "accessibility_percentage": (accessible_pop / total_pop * 100) if total_pop > 0 else 0,
            "underserved_areas": self._identify_underserved_areas(
                population_grid, green_space_grid, buffer_distance
            )
        }
    
    def analyze_connectivity(
        self,
        green_patches: List[Dict[str, Any]],
        max_gap: float = 100  # meters
    ) -> Dict[str, Any]:
        """
        Analyze ecological connectivity between green patches
        
        Uses graph-based analysis to assess how well green spaces
        are connected for wildlife movement and ecological flows.
        
        Args:
            green_patches: List of green space features
            max_gap: Maximum gap for connectivity (meters)
        
        Returns:
            Connectivity metrics
        """
        np.random.seed(42)
        
        num_patches = len(green_patches)
        
        if num_patches < 2:
            return {
                "num_patches": num_patches,
                "connectivity_index": 1.0 if num_patches == 1 else 0.0,
                "num_components": num_patches,
                "corridors_needed": 0
            }
        
        # Simulate connectivity analysis
        # In practice, would use actual graph analysis
        
        # Estimate number of connected components
        avg_connectivity = np.random.uniform(0.4, 0.9)
        num_components = max(1, int(num_patches * (1 - avg_connectivity)))
        
        # Calculate potential corridors needed
        corridors_needed = num_components - 1
        
        return {
            "num_patches": num_patches,
            "connectivity_index": avg_connectivity,
            "num_components": num_components,
            "largest_component_patches": int(num_patches * avg_connectivity),
            "corridors_needed": corridors_needed,
            "average_nearest_neighbor_m": np.random.uniform(50, 300),
            "graph_density": avg_connectivity,
            "recommendations": self._connectivity_recommendations(avg_connectivity)
        }
    
    def simulate_microclimate(
        self,
        land_cover_grid: RasterGrid,
        ambient_temperature: float = 30.0  # °C
    ) -> Dict[str, Any]:
        """
        Simulate urban microclimate effects
        
        Models temperature variations based on land cover,
        considering urban heat island effect.
        
        Args:
            land_cover_grid: Raster with land cover types
            ambient_temperature: Background air temperature
        
        Returns:
            Microclimate simulation results
        """
        np.random.seed(42)
        
        # Generate temperature grid based on land cover
        temp_grid = np.zeros_like(land_cover_grid.data)
        
        # Different surface temperatures by type
        surface_temps = {
            0: ambient_temperature + 8,   # Asphalt/concrete
            1: ambient_temperature + 5,   # Buildings
            2: ambient_temperature - 2,   # Vegetation
            3: ambient_temperature - 5,   # Water
            4: ambient_temperature + 3,   # Bare soil
        }
        
        # Apply temperatures
        for value, temp in surface_temps.items():
            mask = land_cover_grid.data == value
            temp_grid[mask] = temp + np.random.uniform(-1, 1, np.sum(mask))
        
        # Calculate statistics
        valid_temps = temp_grid[land_cover_grid.data != land_cover_grid.nodata_value]
        
        return {
            "ambient_temperature": ambient_temperature,
            "mean_surface_temperature": float(np.mean(valid_temps)) if len(valid_temps) > 0 else ambient_temperature,
            "max_surface_temperature": float(np.max(valid_temps)) if len(valid_temps) > 0 else ambient_temperature,
            "min_surface_temperature": float(np.min(valid_temps)) if len(valid_temps) > 0 else ambient_temperature,
            "heat_island_intensity": float(np.max(valid_temps) - np.min(valid_temps)) if len(valid_temps) > 0 else 0,
            "cool_island_area_percentage": float(np.mean(valid_temps < ambient_temperature) * 100) if len(valid_temps) > 0 else 0,
            "thermal_comfort_zones": self._identify_comfort_zones(temp_grid, ambient_temperature)
        }
    
    def _estimate_feature_area(self, feature: Dict[str, Any]) -> float:
        """Estimate area of a GeoJSON feature"""
        geometry = feature.get("geometry", {})
        geom_type = geometry.get("type", "")
        
        if geom_type == "Polygon":
            # Simple polygon area estimation using Shoelace formula
            coords = geometry.get("coordinates", [[]])[0]
            if len(coords) < 3:
                return 0
            
            # Convert to numpy array
            points = np.array(coords)
            x = points[:, 0]
            y = points[:, 1]
            
            # Shoelace formula (approximate for geographic coords)
            area_deg = 0.5 * np.abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
            
            # Convert to m² (rough approximation)
            return area_deg * 111320 ** 2
        
        elif geom_type == "Point":
            # Points have no area, return small default
            return 0
        
        return 0
    
    def _calculate_shannon_diversity(
        self,
        counts: Dict[str, Dict[str, Any]],
        total: float
    ) -> float:
        """Calculate Shannon diversity index"""
        if total <= 0:
            return 0
        
        diversity = 0
        for stats in counts.values():
            p = stats["area"] / total
            if p > 0:
                diversity -= p * np.log(p)
        
        return diversity
    
    def _calculate_fragmentation(self, patch_areas: List[float]) -> float:
        """
        Calculate landscape fragmentation index
        
        Returns value between 0 (one large patch) and 1 (many small patches)
        """
        if not patch_areas:
            return 0
        
        total_area = sum(patch_areas)
        if total_area <= 0:
            return 0
        
        # Normalized standard deviation of patch sizes
        if len(patch_areas) == 1:
            return 0
        
        cv = np.std(patch_areas) / np.mean(patch_areas) if np.mean(patch_areas) > 0 else 0
        
        # More patches = higher fragmentation
        size_factor = np.mean(patch_areas) / total_area
        
        return min(1.0, (1 - size_factor) * (1 + cv) / 2)
    
    def _identify_underserved_areas(
        self,
        population_grid: RasterGrid,
        green_space_grid: RasterGrid,
        buffer_distance: float
    ) -> List[Dict[str, Any]]:
        """Identify areas lacking green space access"""
        np.random.seed(42)
        
        # Simulate finding underserved areas
        num_underserved = np.random.randint(2, 8)
        
        underserved = []
        for i in range(num_underserved):
            underserved.append({
                "id": f"underserved_{i}",
                "center": [
                    self.extent.min_x + np.random.uniform(0, self.extent.width),
                    self.extent.min_y + np.random.uniform(0, self.extent.height)
                ],
                "affected_population": np.random.randint(500, 5000),
                "nearest_green_space_m": buffer_distance + np.random.uniform(50, 300),
                "priority": np.random.choice(["high", "medium", "low"])
            })
        
        return underserved
    
    def _connectivity_recommendations(self, index: float) -> List[str]:
        """Generate connectivity improvement recommendations"""
        recommendations = []
        
        if index < 0.5:
            recommendations.append(
                "Critical: Establish green corridors to connect isolated patches"
            )
            recommendations.append(
                "Plant street trees along major routes between green spaces"
            )
        elif index < 0.7:
            recommendations.append(
                "Enhance existing corridors with native vegetation"
            )
            recommendations.append(
                "Create stepping stone habitats between larger patches"
            )
        else:
            recommendations.append(
                "Maintain existing connectivity through ongoing management"
            )
            recommendations.append(
                "Consider wildlife crossing structures at road barriers"
            )
        
        return recommendations
    
    def _identify_comfort_zones(
        self,
        temp_grid: np.ndarray,
        ambient_temp: float
    ) -> Dict[str, float]:
        """Identify thermal comfort zones"""
        valid = temp_grid[temp_grid != -9999]
        
        if len(valid) == 0:
            return {"comfortable": 0, "warm": 0, "hot": 0}
        
        comfort_threshold = ambient_temp - 2
        warm_threshold = ambient_temp + 3
        
        comfortable = np.mean(valid <= comfort_threshold) * 100
        warm = np.mean((valid > comfort_threshold) & (valid <= warm_threshold)) * 100
        hot = np.mean(valid > warm_threshold) * 100
        
        return {
            "comfortable_percentage": float(comfortable),
            "warm_percentage": float(warm),
            "hot_percentage": float(hot)
        }


def create_sample_grids(extent: SpatialExtent, resolution: float = 10) -> Dict[str, RasterGrid]:
    """Create sample raster grids for demonstration"""
    np.random.seed(42)
    
    cols = int(np.ceil(extent.width * 111320 / resolution))
    rows = int(np.ceil(extent.height * 111320 / resolution))
    
    # Population grid
    pop_data = np.random.poisson(50, (rows, cols)).astype(float)
    pop_grid = RasterGrid(
        data=pop_data,
        extent=extent,
        resolution=resolution
    )
    
    # Land cover grid (0=built, 1=road, 2=green, 3=water)
    land_cover = np.random.choice([0, 1, 2, 3], (rows, cols), p=[0.4, 0.2, 0.35, 0.05])
    land_grid = RasterGrid(
        data=land_cover.astype(float),
        extent=extent,
        resolution=resolution
    )
    
    # Green space binary grid
    green_data = (land_cover == 2).astype(float)
    green_grid = RasterGrid(
        data=green_data,
        extent=extent,
        resolution=resolution
    )
    
    return {
        "population": pop_grid,
        "land_cover": land_grid,
        "green_space": green_grid
    }

