"""
Design Evaluator for Urban Landscape Assessment

Provides comprehensive evaluation of landscape designs across
multiple performance dimensions including environmental,
social, and economic metrics.
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class EvaluationCategory(Enum):
    """Categories of design evaluation metrics"""
    ENVIRONMENTAL = "environmental"
    SOCIAL = "social"
    ECONOMIC = "economic"
    AESTHETIC = "aesthetic"
    ECOLOGICAL = "ecological"


@dataclass
class EvaluationResult:
    """Result of design evaluation"""
    category: EvaluationCategory
    metric_name: str
    value: float
    unit: str
    benchmark: Optional[float] = None
    rating: Optional[str] = None  # excellent, good, fair, poor
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category.value,
            "metric_name": self.metric_name,
            "value": self.value,
            "unit": self.unit,
            "benchmark": self.benchmark,
            "rating": self.rating
        }


class DesignEvaluator:
    """
    Comprehensive evaluator for urban landscape designs
    
    Evaluates designs across multiple performance dimensions:
    - Environmental: carbon, water, microclimate
    - Social: accessibility, equity, recreation
    - Economic: construction cost, maintenance, land value
    - Aesthetic: visual quality, harmony, distinctiveness
    - Ecological: biodiversity, connectivity, habitat
    """
    
    def __init__(
        self,
        region_population: int = 10000,
        region_area_sqm: float = 100000,
        climate_zone: str = "tropical"
    ):
        self.region_population = region_population
        self.region_area_sqm = region_area_sqm
        self.climate_zone = climate_zone
        
        # Benchmarks based on urban planning standards
        self.benchmarks = {
            "green_coverage": 0.30,  # 30% target
            "per_capita_green_sqm": 9.0,  # WHO recommendation
            "tree_canopy": 0.25,  # 25% urban tree canopy goal
            "accessibility_300m": 0.90,  # 90% within 300m of green space
            "connectivity_index": 0.70,  # Ecological connectivity target
        }
    
    def evaluate(
        self,
        design: Dict[str, Any],
        include_categories: Optional[List[EvaluationCategory]] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive design evaluation
        
        Args:
            design: Design specification dictionary
            include_categories: Optional list of categories to evaluate
        
        Returns:
            Dictionary with evaluation results and overall scores
        """
        if include_categories is None:
            include_categories = list(EvaluationCategory)
        
        results = []
        category_scores = {}
        
        for category in include_categories:
            if category == EvaluationCategory.ENVIRONMENTAL:
                metrics = self._evaluate_environmental(design)
            elif category == EvaluationCategory.SOCIAL:
                metrics = self._evaluate_social(design)
            elif category == EvaluationCategory.ECONOMIC:
                metrics = self._evaluate_economic(design)
            elif category == EvaluationCategory.AESTHETIC:
                metrics = self._evaluate_aesthetic(design)
            elif category == EvaluationCategory.ECOLOGICAL:
                metrics = self._evaluate_ecological(design)
            else:
                continue
            
            results.extend(metrics)
            
            # Calculate category score
            if metrics:
                category_scores[category.value] = np.mean([
                    self._normalize_score(m) for m in metrics
                ])
        
        # Calculate overall score
        overall_score = np.mean(list(category_scores.values())) if category_scores else 0
        
        return {
            "metrics": [r.to_dict() for r in results],
            "category_scores": category_scores,
            "overall_score": overall_score,
            "rating": self._get_rating(overall_score),
            "recommendations": self._generate_recommendations(results)
        }
    
    def _evaluate_environmental(
        self,
        design: Dict[str, Any]
    ) -> List[EvaluationResult]:
        """Evaluate environmental performance metrics"""
        np.random.seed(42)
        
        metrics = []
        
        # Carbon sequestration
        tree_count = design.get("tree_count", 50)
        carbon_seq = tree_count * np.random.uniform(15, 25)  # kg CO2/year per tree
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ENVIRONMENTAL,
            metric_name="carbon_sequestration",
            value=carbon_seq,
            unit="kg CO2/year",
            benchmark=1000,
            rating=self._get_metric_rating(carbon_seq / 1000)
        ))
        
        # Heat island reduction
        green_coverage = design.get("green_coverage", 0.25)
        temp_reduction = green_coverage * np.random.uniform(2, 5)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ENVIRONMENTAL,
            metric_name="heat_island_reduction",
            value=temp_reduction,
            unit="°C",
            benchmark=2.0,
            rating=self._get_metric_rating(temp_reduction / 2.0)
        ))
        
        # Stormwater retention
        permeable_area = design.get("permeable_area", 5000)
        water_retention = permeable_area * np.random.uniform(0.3, 0.6)  # m3
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ENVIRONMENTAL,
            metric_name="stormwater_retention",
            value=water_retention,
            unit="m³",
            benchmark=1500,
            rating=self._get_metric_rating(water_retention / 1500)
        ))
        
        # Air quality improvement
        air_quality = green_coverage * np.random.uniform(10, 20)  # % improvement
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ENVIRONMENTAL,
            metric_name="air_quality_improvement",
            value=air_quality,
            unit="%",
            benchmark=10,
            rating=self._get_metric_rating(air_quality / 10)
        ))
        
        return metrics
    
    def _evaluate_social(
        self,
        design: Dict[str, Any]
    ) -> List[EvaluationResult]:
        """Evaluate social performance metrics"""
        np.random.seed(42)
        
        metrics = []
        
        # Green space accessibility
        accessibility = design.get("accessibility_score", 75)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.SOCIAL,
            metric_name="green_space_accessibility",
            value=accessibility,
            unit="%",
            benchmark=90,
            rating=self._get_metric_rating(accessibility / 90)
        ))
        
        # Per capita green space
        total_green = design.get("total_green_area", 30000)
        per_capita = total_green / self.region_population
        metrics.append(EvaluationResult(
            category=EvaluationCategory.SOCIAL,
            metric_name="per_capita_green_space",
            value=per_capita,
            unit="m²/person",
            benchmark=9.0,
            rating=self._get_metric_rating(per_capita / 9.0)
        ))
        
        # Social equity index
        equity = np.random.uniform(0.6, 0.9)  # Distribution evenness
        metrics.append(EvaluationResult(
            category=EvaluationCategory.SOCIAL,
            metric_name="equity_index",
            value=equity,
            unit="index",
            benchmark=0.8,
            rating=self._get_metric_rating(equity / 0.8)
        ))
        
        # Recreation capacity
        seating_count = design.get("seating_count", 20)
        recreation_capacity = seating_count * 50 + design.get("open_lawn_area", 0) * 0.5
        metrics.append(EvaluationResult(
            category=EvaluationCategory.SOCIAL,
            metric_name="recreation_capacity",
            value=recreation_capacity,
            unit="person-hours/day",
            benchmark=5000,
            rating=self._get_metric_rating(recreation_capacity / 5000)
        ))
        
        return metrics
    
    def _evaluate_economic(
        self,
        design: Dict[str, Any]
    ) -> List[EvaluationResult]:
        """Evaluate economic performance metrics"""
        np.random.seed(42)
        
        metrics = []
        
        # Construction cost estimate
        total_area = design.get("total_area", self.region_area_sqm)
        base_cost = total_area * np.random.uniform(50, 150)  # $/m²
        construction_cost = base_cost * (1 + 0.5 * design.get("complexity", 0.5))
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECONOMIC,
            metric_name="construction_cost",
            value=construction_cost,
            unit="USD",
            benchmark=total_area * 100,
            rating=self._get_metric_rating(1 - construction_cost / (total_area * 200))
        ))
        
        # Annual maintenance cost
        green_coverage = design.get("green_coverage", 0.25)
        maintenance_cost = total_area * green_coverage * np.random.uniform(5, 15)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECONOMIC,
            metric_name="annual_maintenance",
            value=maintenance_cost,
            unit="USD/year",
            benchmark=total_area * 5,
            rating=self._get_metric_rating(1 - maintenance_cost / (total_area * 20))
        ))
        
        # Property value impact
        value_increase = green_coverage * np.random.uniform(3, 8)  # % increase
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECONOMIC,
            metric_name="property_value_impact",
            value=value_increase,
            unit="% increase",
            benchmark=5.0,
            rating=self._get_metric_rating(value_increase / 5.0)
        ))
        
        # Cost-benefit ratio (simplified)
        benefits = value_increase * total_area * 10  # Simplified benefit calculation
        cost_benefit = benefits / (construction_cost + maintenance_cost * 10)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECONOMIC,
            metric_name="cost_benefit_ratio",
            value=cost_benefit,
            unit="ratio",
            benchmark=1.5,
            rating=self._get_metric_rating(cost_benefit / 1.5)
        ))
        
        return metrics
    
    def _evaluate_aesthetic(
        self,
        design: Dict[str, Any]
    ) -> List[EvaluationResult]:
        """Evaluate aesthetic quality metrics"""
        np.random.seed(42)
        
        metrics = []
        
        # Visual diversity
        diversity = design.get("vegetation_diversity", 0.6)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.AESTHETIC,
            metric_name="visual_diversity",
            value=diversity * 100,
            unit="%",
            benchmark=70,
            rating=self._get_metric_rating(diversity / 0.7)
        ))
        
        # Spatial harmony
        harmony = np.random.uniform(0.6, 0.95)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.AESTHETIC,
            metric_name="spatial_harmony",
            value=harmony * 100,
            unit="%",
            benchmark=80,
            rating=self._get_metric_rating(harmony / 0.8)
        ))
        
        # Seasonal interest
        seasonal = design.get("seasonal_variation", 0.7)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.AESTHETIC,
            metric_name="seasonal_interest",
            value=seasonal * 100,
            unit="%",
            benchmark=75,
            rating=self._get_metric_rating(seasonal / 0.75)
        ))
        
        # View quality
        view_quality = np.random.uniform(60, 95)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.AESTHETIC,
            metric_name="view_quality",
            value=view_quality,
            unit="score",
            benchmark=80,
            rating=self._get_metric_rating(view_quality / 80)
        ))
        
        return metrics
    
    def _evaluate_ecological(
        self,
        design: Dict[str, Any]
    ) -> List[EvaluationResult]:
        """Evaluate ecological performance metrics"""
        np.random.seed(42)
        
        metrics = []
        
        # Biodiversity index
        biodiversity = design.get("biodiversity_score", 0.6)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECOLOGICAL,
            metric_name="biodiversity_index",
            value=biodiversity * 100,
            unit="%",
            benchmark=70,
            rating=self._get_metric_rating(biodiversity / 0.7)
        ))
        
        # Ecological connectivity
        connectivity = design.get("connectivity_index", 0.5)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECOLOGICAL,
            metric_name="ecological_connectivity",
            value=connectivity * 100,
            unit="%",
            benchmark=70,
            rating=self._get_metric_rating(connectivity / 0.7)
        ))
        
        # Native species ratio
        native_ratio = design.get("native_species_ratio", 0.5)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECOLOGICAL,
            metric_name="native_species_ratio",
            value=native_ratio * 100,
            unit="%",
            benchmark=60,
            rating=self._get_metric_rating(native_ratio / 0.6)
        ))
        
        # Habitat provision
        habitat_area = design.get("habitat_area", 5000)
        habitat_score = habitat_area / self.region_area_sqm * 100
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECOLOGICAL,
            metric_name="habitat_provision",
            value=habitat_score,
            unit="%",
            benchmark=15,
            rating=self._get_metric_rating(habitat_score / 15)
        ))
        
        # Pollinator support
        pollinator_plants = design.get("pollinator_plants", 0.3)
        metrics.append(EvaluationResult(
            category=EvaluationCategory.ECOLOGICAL,
            metric_name="pollinator_support",
            value=pollinator_plants * 100,
            unit="%",
            benchmark=30,
            rating=self._get_metric_rating(pollinator_plants / 0.3)
        ))
        
        return metrics
    
    def _normalize_score(self, metric: EvaluationResult) -> float:
        """Normalize metric to 0-1 score"""
        if metric.benchmark and metric.benchmark > 0:
            return min(1.0, metric.value / metric.benchmark)
        return 0.5
    
    def _get_metric_rating(self, ratio: float) -> str:
        """Get rating string based on ratio to benchmark"""
        if ratio >= 1.0:
            return "excellent"
        elif ratio >= 0.75:
            return "good"
        elif ratio >= 0.5:
            return "fair"
        else:
            return "poor"
    
    def _get_rating(self, score: float) -> str:
        """Get overall rating based on score"""
        if score >= 0.85:
            return "excellent"
        elif score >= 0.70:
            return "good"
        elif score >= 0.50:
            return "fair"
        else:
            return "poor"
    
    def _generate_recommendations(
        self,
        results: List[EvaluationResult]
    ) -> List[str]:
        """Generate improvement recommendations based on results"""
        recommendations = []
        
        for result in results:
            if result.rating in ["poor", "fair"]:
                if result.metric_name == "green_space_accessibility":
                    recommendations.append(
                        "Improve green space distribution to ensure more residents "
                        "have access within 300m walking distance"
                    )
                elif result.metric_name == "biodiversity_index":
                    recommendations.append(
                        "Increase plant diversity and introduce more native species "
                        "to enhance biodiversity"
                    )
                elif result.metric_name == "ecological_connectivity":
                    recommendations.append(
                        "Create green corridors to connect isolated green patches "
                        "and support wildlife movement"
                    )
                elif result.metric_name == "per_capita_green_space":
                    recommendations.append(
                        "Expand green areas to meet WHO recommendation of 9m² "
                        "per capita"
                    )
                elif result.metric_name == "heat_island_reduction":
                    recommendations.append(
                        "Increase tree canopy coverage and green surfaces to "
                        "reduce urban heat island effect"
                    )
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                seen.add(rec)
                unique_recommendations.append(rec)
        
        return unique_recommendations[:5]  # Return top 5 recommendations
    
    def compare_designs(
        self,
        designs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Compare multiple design alternatives
        
        Args:
            designs: List of design specifications
        
        Returns:
            Comparison results with rankings
        """
        evaluations = []
        
        for i, design in enumerate(designs):
            eval_result = self.evaluate(design)
            eval_result["design_id"] = design.get("id", f"design_{i}")
            evaluations.append(eval_result)
        
        # Rank by overall score
        ranked = sorted(
            evaluations,
            key=lambda x: x["overall_score"],
            reverse=True
        )
        
        for rank, eval_result in enumerate(ranked, 1):
            eval_result["rank"] = rank
        
        return {
            "comparisons": ranked,
            "best_design": ranked[0]["design_id"] if ranked else None,
            "score_range": {
                "min": min(e["overall_score"] for e in evaluations) if evaluations else 0,
                "max": max(e["overall_score"] for e in evaluations) if evaluations else 0
            }
        }

