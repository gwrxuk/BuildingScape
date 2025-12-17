"""
Spatial Metrics for Urban Landscape Assessment

Specialized analysis modules for different aspects of
urban landscape performance.
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod


class SpatialMetric(ABC):
    """Abstract base class for spatial metrics"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Metric name"""
        pass
    
    @property
    @abstractmethod
    def category(self) -> str:
        """Metric category"""
        pass
    
    @abstractmethod
    def calculate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate the metric"""
        pass


class GreenSpaceAnalysis(SpatialMetric):
    """
    Comprehensive green space analysis
    
    Calculates metrics related to green space quantity,
    quality, and distribution.
    """
    
    @property
    def name(self) -> str:
        return "green_space_analysis"
    
    @property
    def category(self) -> str:
        return "environmental"
    
    def __init__(
        self,
        region_area_sqm: float = 100000,
        population: int = 10000
    ):
        self.region_area_sqm = region_area_sqm
        self.population = population
        
        # Standards and benchmarks
        self.who_standard = 9.0  # m² per capita
        self.coverage_target = 0.30  # 30% target
    
    def calculate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate green space metrics
        
        Args:
            data: Dictionary containing:
                - green_patches: List of green space features
                - tree_locations: Optional tree point data
        
        Returns:
            Comprehensive green space metrics
        """
        green_patches = data.get("green_patches", [])
        tree_locations = data.get("tree_locations", [])
        
        # Calculate area metrics
        total_area = sum(p.get("area_sqm", 0) for p in green_patches)
        coverage = total_area / self.region_area_sqm if self.region_area_sqm > 0 else 0
        per_capita = total_area / self.population if self.population > 0 else 0
        
        # Patch metrics
        patch_areas = [p.get("area_sqm", 0) for p in green_patches]
        num_patches = len(patch_areas)
        
        # Size distribution
        size_classes = self._classify_patch_sizes(patch_areas)
        
        # Tree canopy
        tree_count = len(tree_locations)
        avg_canopy = np.mean([t.get("canopy_diameter", 8) for t in tree_locations]) if tree_locations else 8
        tree_canopy_area = tree_count * np.pi * (avg_canopy / 2) ** 2
        canopy_coverage = tree_canopy_area / self.region_area_sqm if self.region_area_sqm > 0 else 0
        
        return {
            "total_area_sqm": total_area,
            "coverage_percentage": coverage * 100,
            "per_capita_sqm": per_capita,
            "meets_who_standard": per_capita >= self.who_standard,
            "meets_coverage_target": coverage >= self.coverage_target,
            "patch_metrics": {
                "count": num_patches,
                "mean_size_sqm": np.mean(patch_areas) if patch_areas else 0,
                "median_size_sqm": np.median(patch_areas) if patch_areas else 0,
                "largest_sqm": max(patch_areas) if patch_areas else 0,
                "smallest_sqm": min(patch_areas) if patch_areas else 0,
                "size_distribution": size_classes
            },
            "tree_canopy": {
                "tree_count": tree_count,
                "canopy_area_sqm": tree_canopy_area,
                "canopy_coverage_percentage": canopy_coverage * 100
            },
            "quality_indicators": self._assess_quality(green_patches),
            "recommendations": self._generate_recommendations(coverage, per_capita, num_patches)
        }
    
    def _classify_patch_sizes(self, areas: List[float]) -> Dict[str, int]:
        """Classify patches by size"""
        classes = {
            "pocket_parks_lt_0.4ha": 0,
            "small_parks_0.4_2ha": 0,
            "neighborhood_parks_2_8ha": 0,
            "district_parks_8_40ha": 0,
            "regional_parks_gt_40ha": 0
        }
        
        for area in areas:
            ha = area / 10000  # Convert to hectares
            if ha < 0.4:
                classes["pocket_parks_lt_0.4ha"] += 1
            elif ha < 2:
                classes["small_parks_0.4_2ha"] += 1
            elif ha < 8:
                classes["neighborhood_parks_2_8ha"] += 1
            elif ha < 40:
                classes["district_parks_8_40ha"] += 1
            else:
                classes["regional_parks_gt_40ha"] += 1
        
        return classes
    
    def _assess_quality(self, patches: List[Dict[str, Any]]) -> Dict[str, float]:
        """Assess green space quality indicators"""
        if not patches:
            return {
                "vegetation_diversity": 0,
                "maintenance_score": 0,
                "facility_score": 0,
                "accessibility_score": 0
            }
        
        diversity_scores = [p.get("diversity_score", 0.5) for p in patches]
        maintenance_scores = [p.get("maintenance_score", 0.6) for p in patches]
        facility_scores = [p.get("facility_score", 0.5) for p in patches]
        access_scores = [p.get("accessibility_score", 0.7) for p in patches]
        
        return {
            "vegetation_diversity": np.mean(diversity_scores) * 100,
            "maintenance_score": np.mean(maintenance_scores) * 100,
            "facility_score": np.mean(facility_scores) * 100,
            "accessibility_score": np.mean(access_scores) * 100
        }
    
    def _generate_recommendations(
        self,
        coverage: float,
        per_capita: float,
        num_patches: int
    ) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        if coverage < self.coverage_target:
            deficit = (self.coverage_target - coverage) * self.region_area_sqm
            recommendations.append(
                f"Add {deficit:.0f} m² of green space to meet 30% coverage target"
            )
        
        if per_capita < self.who_standard:
            needed = (self.who_standard - per_capita) * self.population
            recommendations.append(
                f"Add {needed:.0f} m² to meet WHO standard of 9 m²/capita"
            )
        
        if num_patches > 20:
            recommendations.append(
                "Consider consolidating or connecting small patches to reduce fragmentation"
            )
        
        return recommendations


class AccessibilityAnalysis(SpatialMetric):
    """
    Green space accessibility analysis
    
    Calculates metrics related to spatial access to green spaces
    considering distance thresholds and population distribution.
    """
    
    @property
    def name(self) -> str:
        return "accessibility_analysis"
    
    @property
    def category(self) -> str:
        return "social"
    
    def __init__(
        self,
        buffer_distances: List[float] = [300, 500, 1000]  # meters
    ):
        self.buffer_distances = buffer_distances
    
    def calculate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate accessibility metrics
        
        Args:
            data: Dictionary containing:
                - green_spaces: Green space features
                - population_points: Population distribution
                - barriers: Optional barrier features (roads, etc.)
        
        Returns:
            Accessibility metrics for different thresholds
        """
        np.random.seed(42)
        
        green_spaces = data.get("green_spaces", [])
        population_points = data.get("population_points", [])
        total_population = sum(p.get("population", 100) for p in population_points)
        
        if total_population == 0:
            total_population = 10000  # Default population
        
        # Calculate accessibility for each buffer distance
        results_by_distance = {}
        
        for distance in self.buffer_distances:
            # Simulate accessibility calculation
            # In practice, would use actual spatial analysis
            base_accessibility = 0.9 * (1 - np.exp(-distance / 300))
            noise = np.random.uniform(-0.05, 0.05)
            accessibility = min(1.0, max(0, base_accessibility + noise))
            
            accessible_pop = int(total_population * accessibility)
            
            results_by_distance[f"{distance}m"] = {
                "buffer_distance_m": distance,
                "accessible_population": accessible_pop,
                "accessibility_percentage": accessibility * 100,
                "coverage_area_sqm": len(green_spaces) * np.pi * distance ** 2
            }
        
        # Overall assessment
        primary_distance = self.buffer_distances[0]
        primary_result = results_by_distance[f"{primary_distance}m"]
        
        return {
            "results_by_distance": results_by_distance,
            "total_population": total_population,
            "primary_accessibility": primary_result["accessibility_percentage"],
            "equity_analysis": self._analyze_equity(population_points, green_spaces),
            "service_area_gaps": self._identify_gaps(population_points, green_spaces),
            "recommendations": self._generate_recommendations(
                primary_result["accessibility_percentage"]
            )
        }
    
    def _analyze_equity(
        self,
        population: List[Dict[str, Any]],
        green_spaces: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze equity in green space access"""
        np.random.seed(42)
        
        # Simulate equity analysis by demographic groups
        demographic_access = {
            "low_income": np.random.uniform(0.5, 0.8),
            "medium_income": np.random.uniform(0.7, 0.9),
            "high_income": np.random.uniform(0.8, 0.95),
            "elderly": np.random.uniform(0.6, 0.85),
            "children": np.random.uniform(0.65, 0.9)
        }
        
        access_values = list(demographic_access.values())
        gini_coefficient = self._calculate_gini(access_values)
        
        return {
            "demographic_access": {k: v * 100 for k, v in demographic_access.items()},
            "gini_coefficient": gini_coefficient,
            "equity_rating": "good" if gini_coefficient < 0.2 else "fair" if gini_coefficient < 0.3 else "poor"
        }
    
    def _calculate_gini(self, values: List[float]) -> float:
        """Calculate Gini coefficient for equity assessment"""
        sorted_values = sorted(values)
        n = len(sorted_values)
        
        if n == 0 or sum(sorted_values) == 0:
            return 0
        
        cumulative = np.cumsum(sorted_values)
        gini = (n + 1 - 2 * sum(cumulative) / cumulative[-1]) / n
        
        return max(0, min(1, gini))
    
    def _identify_gaps(
        self,
        population: List[Dict[str, Any]],
        green_spaces: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify service area gaps"""
        np.random.seed(42)
        
        # Simulate gap identification
        num_gaps = np.random.randint(2, 6)
        gaps = []
        
        for i in range(num_gaps):
            gaps.append({
                "gap_id": f"GAP_{i+1}",
                "location": {
                    "lat": 1.3 + np.random.uniform(-0.05, 0.05),
                    "lng": 103.85 + np.random.uniform(-0.05, 0.05)
                },
                "affected_population": np.random.randint(500, 3000),
                "distance_to_nearest_m": 300 + np.random.uniform(50, 400),
                "priority": np.random.choice(["high", "medium", "low"])
            })
        
        return gaps
    
    def _generate_recommendations(self, primary_accessibility: float) -> List[str]:
        """Generate accessibility improvement recommendations"""
        recommendations = []
        
        if primary_accessibility < 70:
            recommendations.append(
                "Critical: Many residents lack nearby green space access. "
                "Prioritize new pocket parks in underserved areas."
            )
        elif primary_accessibility < 85:
            recommendations.append(
                "Improve green space distribution to increase access in gap areas"
            )
        
        recommendations.append(
            "Consider linear parks along existing infrastructure corridors"
        )
        
        return recommendations


class ConnectivityAnalysis(SpatialMetric):
    """
    Ecological connectivity analysis
    
    Assesses how well green spaces are connected for
    wildlife movement and ecological processes.
    """
    
    @property
    def name(self) -> str:
        return "connectivity_analysis"
    
    @property
    def category(self) -> str:
        return "ecological"
    
    def __init__(
        self,
        dispersal_distance: float = 100  # meters
    ):
        self.dispersal_distance = dispersal_distance
    
    def calculate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate connectivity metrics
        
        Args:
            data: Dictionary containing:
                - green_patches: Green space polygons
                - corridors: Optional existing corridor features
        
        Returns:
            Connectivity metrics and network analysis
        """
        np.random.seed(42)
        
        green_patches = data.get("green_patches", [])
        corridors = data.get("corridors", [])
        num_patches = len(green_patches)
        
        if num_patches < 2:
            return {
                "num_patches": num_patches,
                "connectivity_index": 1.0 if num_patches == 1 else 0.0,
                "network_metrics": {},
                "corridor_analysis": {},
                "recommendations": ["Add more green patches to create network"]
            }
        
        # Calculate graph-based connectivity metrics
        network_metrics = self._calculate_network_metrics(green_patches)
        
        # Analyze existing corridors
        corridor_analysis = self._analyze_corridors(corridors, green_patches)
        
        # Identify critical connections
        critical_links = self._identify_critical_links(green_patches)
        
        return {
            "num_patches": num_patches,
            "connectivity_index": network_metrics["connectivity_index"],
            "network_metrics": network_metrics,
            "corridor_analysis": corridor_analysis,
            "critical_links": critical_links,
            "recommendations": self._generate_recommendations(network_metrics)
        }
    
    def _calculate_network_metrics(
        self,
        patches: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate network-based connectivity metrics"""
        np.random.seed(42)
        
        n = len(patches)
        max_edges = n * (n - 1) / 2
        
        # Simulate network analysis
        num_edges = int(max_edges * np.random.uniform(0.3, 0.8))
        num_components = max(1, int(n * np.random.uniform(0.1, 0.4)))
        
        connectivity_index = num_edges / max_edges if max_edges > 0 else 0
        
        return {
            "num_nodes": n,
            "num_edges": num_edges,
            "num_components": num_components,
            "connectivity_index": connectivity_index,
            "graph_density": connectivity_index,
            "average_path_length": np.random.uniform(2, 5),
            "clustering_coefficient": np.random.uniform(0.3, 0.7),
            "largest_component_size": n - num_components + 1
        }
    
    def _analyze_corridors(
        self,
        corridors: List[Dict[str, Any]],
        patches: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze existing ecological corridors"""
        np.random.seed(42)
        
        num_corridors = len(corridors)
        
        if num_corridors == 0:
            return {
                "existing_corridors": 0,
                "total_length_m": 0,
                "effectiveness_score": 0,
                "gap_percentage": 100
            }
        
        total_length = sum(c.get("length_m", 100) for c in corridors)
        
        return {
            "existing_corridors": num_corridors,
            "total_length_m": total_length,
            "average_width_m": np.mean([c.get("width_m", 10) for c in corridors]),
            "effectiveness_score": np.random.uniform(50, 85),
            "vegetation_quality": np.random.uniform(40, 80),
            "gap_percentage": np.random.uniform(10, 40)
        }
    
    def _identify_critical_links(
        self,
        patches: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify critical missing connections"""
        np.random.seed(42)
        
        num_links = np.random.randint(2, min(6, len(patches)))
        links = []
        
        for i in range(num_links):
            links.append({
                "link_id": f"LINK_{i+1}",
                "from_patch": f"PATCH_{np.random.randint(1, len(patches)+1)}",
                "to_patch": f"PATCH_{np.random.randint(1, len(patches)+1)}",
                "distance_m": np.random.uniform(50, 300),
                "priority": np.random.choice(["critical", "high", "medium"]),
                "barrier_type": np.random.choice(["road", "building", "water", "none"]),
                "feasibility_score": np.random.uniform(40, 90)
            })
        
        return links
    
    def _generate_recommendations(
        self,
        network_metrics: Dict[str, Any]
    ) -> List[str]:
        """Generate connectivity improvement recommendations"""
        recommendations = []
        
        connectivity = network_metrics.get("connectivity_index", 0)
        components = network_metrics.get("num_components", 1)
        
        if connectivity < 0.3:
            recommendations.append(
                "Critical: Very low connectivity. Establish green corridors "
                "to connect isolated patches."
            )
        elif connectivity < 0.6:
            recommendations.append(
                "Moderate connectivity. Focus on connecting isolated components "
                "to main network."
            )
        
        if components > 3:
            recommendations.append(
                f"Create {components - 1} corridors to merge all {components} "
                f"isolated components into one connected network."
            )
        
        recommendations.append(
            "Plant native vegetation along streets connecting green spaces"
        )
        
        return recommendations


class MicroclimateAnalysis(SpatialMetric):
    """
    Urban microclimate analysis
    
    Analyzes temperature patterns and thermal comfort
    based on urban form and vegetation.
    """
    
    @property
    def name(self) -> str:
        return "microclimate_analysis"
    
    @property
    def category(self) -> str:
        return "environmental"
    
    def __init__(
        self,
        ambient_temperature: float = 30.0,
        relative_humidity: float = 70.0
    ):
        self.ambient_temperature = ambient_temperature
        self.relative_humidity = relative_humidity
    
    def calculate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate microclimate metrics
        
        Args:
            data: Dictionary containing:
                - land_cover: Land cover classification
                - building_heights: Building height data
                - vegetation: Vegetation distribution
        
        Returns:
            Microclimate assessment results
        """
        np.random.seed(42)
        
        land_cover = data.get("land_cover", {})
        green_coverage = land_cover.get("green_percentage", 25) / 100
        water_coverage = land_cover.get("water_percentage", 2) / 100
        built_coverage = land_cover.get("built_percentage", 60) / 100
        
        # Temperature modeling
        temp_results = self._model_temperature(
            green_coverage, water_coverage, built_coverage
        )
        
        # Thermal comfort
        comfort_results = self._assess_thermal_comfort(temp_results)
        
        # Heat island analysis
        heat_island = self._analyze_heat_island(temp_results)
        
        return {
            "ambient_conditions": {
                "temperature_c": self.ambient_temperature,
                "relative_humidity_percent": self.relative_humidity
            },
            "temperature_analysis": temp_results,
            "thermal_comfort": comfort_results,
            "heat_island_analysis": heat_island,
            "cooling_potential": self._calculate_cooling_potential(green_coverage),
            "recommendations": self._generate_recommendations(temp_results, green_coverage)
        }
    
    def _model_temperature(
        self,
        green: float,
        water: float,
        built: float
    ) -> Dict[str, Any]:
        """Model surface temperatures"""
        # Temperature effects
        green_cooling = green * 4  # Up to 4°C cooling from vegetation
        water_cooling = water * 3  # Up to 3°C cooling from water
        built_heating = built * 6  # Up to 6°C heating from built surfaces
        
        mean_temp = self.ambient_temperature - green_cooling - water_cooling + built_heating
        
        # Add spatial variation
        temp_range = 3 + (1 - green) * 5  # More variation with less green
        
        return {
            "mean_surface_temperature_c": mean_temp,
            "min_surface_temperature_c": mean_temp - temp_range / 2,
            "max_surface_temperature_c": mean_temp + temp_range / 2,
            "temperature_range_c": temp_range,
            "cooling_effect_c": green_cooling + water_cooling,
            "heating_effect_c": built_heating
        }
    
    def _assess_thermal_comfort(
        self,
        temp_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assess outdoor thermal comfort"""
        mean_temp = temp_results["mean_surface_temperature_c"]
        
        # Simplified thermal comfort assessment
        # Based on standard effective temperature
        
        if mean_temp < 26:
            comfort_level = "comfortable"
            comfort_score = 90
        elif mean_temp < 30:
            comfort_level = "slightly_warm"
            comfort_score = 70
        elif mean_temp < 34:
            comfort_level = "warm"
            comfort_score = 50
        else:
            comfort_level = "hot"
            comfort_score = 30
        
        return {
            "comfort_level": comfort_level,
            "comfort_score": comfort_score,
            "comfortable_area_percent": max(0, 90 - (mean_temp - 26) * 5),
            "heat_stress_risk": "low" if comfort_score > 70 else "moderate" if comfort_score > 50 else "high"
        }
    
    def _analyze_heat_island(
        self,
        temp_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze urban heat island effect"""
        mean_temp = temp_results["mean_surface_temperature_c"]
        temp_range = temp_results["temperature_range_c"]
        
        # Heat island intensity (difference from rural reference)
        rural_reference = self.ambient_temperature
        heat_island_intensity = mean_temp - rural_reference
        
        return {
            "heat_island_intensity_c": heat_island_intensity,
            "classification": "strong" if heat_island_intensity > 4 else "moderate" if heat_island_intensity > 2 else "weak",
            "hotspot_percentage": min(100, max(0, heat_island_intensity * 10)),
            "cool_island_percentage": max(0, 30 - heat_island_intensity * 5)
        }
    
    def _calculate_cooling_potential(self, green_coverage: float) -> Dict[str, Any]:
        """Calculate potential cooling from green interventions"""
        current_cooling = green_coverage * 4
        max_cooling = 0.5 * 4  # Maximum 50% green coverage
        
        additional_potential = max_cooling - current_cooling
        
        return {
            "current_cooling_c": current_cooling,
            "maximum_potential_c": max_cooling,
            "additional_achievable_c": max(0, additional_potential),
            "green_coverage_needed_percent": max(0, (0.5 - green_coverage) * 100)
        }
    
    def _generate_recommendations(
        self,
        temp_results: Dict[str, Any],
        green_coverage: float
    ) -> List[str]:
        """Generate microclimate improvement recommendations"""
        recommendations = []
        
        heat_effect = temp_results["heating_effect_c"]
        cooling_effect = temp_results["cooling_effect_c"]
        
        if heat_effect > cooling_effect:
            recommendations.append(
                "Increase vegetation coverage to offset urban heat island effect"
            )
        
        if green_coverage < 0.25:
            recommendations.append(
                "Target 25% minimum green coverage for meaningful cooling"
            )
        
        recommendations.append(
            "Plant shade trees along pedestrian routes for thermal comfort"
        )
        
        recommendations.append(
            "Consider green roofs and walls on buildings to reduce surface temperatures"
        )
        
        return recommendations

