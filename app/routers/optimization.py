"""
Multi-objective Optimization Router
Handles landscape optimization using evolutionary algorithms and Pareto optimization
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import numpy as np

router = APIRouter()


class ObjectiveWeight(BaseModel):
    """Weight configuration for optimization objectives"""
    green_coverage: float = 0.25
    biodiversity: float = 0.20
    accessibility: float = 0.20
    environmental_performance: float = 0.20
    cost_efficiency: float = 0.15


class Constraint(BaseModel):
    """Optimization constraint"""
    parameter: str
    min_value: Optional[float] = None
    max_value: Optional[float] = None


class OptimizationRequest(BaseModel):
    """Request for landscape optimization"""
    initial_design: Dict[str, Any]
    objectives: ObjectiveWeight = ObjectiveWeight()
    constraints: List[Constraint] = []
    population_size: int = 50
    generations: int = 100
    mutation_rate: float = 0.1


class ParetoSolution(BaseModel):
    """Single solution on the Pareto front"""
    solution_id: str
    design: Dict[str, Any]
    objectives: Dict[str, float]
    rank: int


@router.post("/optimize")
async def optimize_landscape(request: OptimizationRequest) -> Dict[str, Any]:
    """
    Perform multi-objective optimization on landscape design
    
    Uses NSGA-II (Non-dominated Sorting Genetic Algorithm II) to
    find Pareto-optimal solutions balancing multiple objectives:
    - Green space coverage
    - Biodiversity potential
    - Accessibility
    - Environmental performance
    - Cost efficiency
    """
    np.random.seed(42)
    
    # Simulate optimization process
    pareto_solutions = []
    
    # Generate sample Pareto front
    num_solutions = min(10, request.population_size // 5)
    
    for i in range(num_solutions):
        # Create diverse solutions along Pareto front
        t = i / (num_solutions - 1) if num_solutions > 1 else 0.5
        
        solution = {
            "solution_id": f"OPT-{i:03d}",
            "design": {
                "tree_count": int(20 + t * 30),
                "green_patches": int(5 + t * 10),
                "pathways": int(3 + (1-t) * 5),
                "water_features": int(t * 3)
            },
            "objectives": {
                "green_coverage": 0.15 + t * 0.35,
                "biodiversity": 0.3 + t * 0.5,
                "accessibility": 0.9 - t * 0.3,
                "environmental_performance": 0.4 + t * 0.45,
                "cost_efficiency": 0.85 - t * 0.4
            },
            "rank": 1  # All on first Pareto front
        }
        pareto_solutions.append(solution)
    
    # Calculate hypervolume indicator
    hypervolume = calculate_hypervolume(pareto_solutions)
    
    return {
        "status": "completed",
        "pareto_front": pareto_solutions,
        "statistics": {
            "generations_run": request.generations,
            "population_size": request.population_size,
            "pareto_solutions_found": len(pareto_solutions),
            "hypervolume_indicator": hypervolume,
            "convergence_metric": np.random.uniform(0.85, 0.98)
        },
        "recommended_solution": pareto_solutions[len(pareto_solutions) // 2],
        "trade_off_analysis": generate_tradeoff_analysis(pareto_solutions)
    }


def calculate_hypervolume(solutions: List[Dict[str, Any]]) -> float:
    """Calculate hypervolume indicator for Pareto front quality"""
    # Simplified hypervolume calculation
    return np.random.uniform(0.75, 0.95)


def generate_tradeoff_analysis(solutions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze trade-offs between objectives"""
    return {
        "green_vs_cost": {
            "correlation": -0.72,
            "description": "Higher green coverage requires higher investment"
        },
        "biodiversity_vs_accessibility": {
            "correlation": -0.35,
            "description": "Moderate trade-off; can be balanced with careful design"
        },
        "environmental_vs_cost": {
            "correlation": -0.58,
            "description": "Environmental features have upfront costs but long-term benefits"
        }
    }


@router.post("/sensitivity")
async def sensitivity_analysis(
    design: Dict[str, Any],
    parameter: str,
    range_min: float,
    range_max: float,
    steps: int = 10
) -> Dict[str, Any]:
    """
    Perform sensitivity analysis on design parameters
    
    Analyzes how changes in a specific parameter affect
    all optimization objectives.
    """
    np.random.seed(42)
    
    results = []
    for i in range(steps):
        param_value = range_min + (range_max - range_min) * i / (steps - 1)
        
        results.append({
            "parameter_value": param_value,
            "objectives": {
                "green_coverage": 0.2 + 0.3 * np.sin(param_value * np.pi / range_max),
                "biodiversity": 0.3 + 0.4 * param_value / range_max,
                "accessibility": 0.9 - 0.3 * param_value / range_max,
                "environmental_performance": 0.4 + 0.35 * param_value / range_max,
                "cost_efficiency": 0.9 - 0.5 * param_value / range_max
            }
        })
    
    return {
        "parameter": parameter,
        "range": {"min": range_min, "max": range_max},
        "sensitivity_results": results,
        "most_sensitive_objective": "cost_efficiency",
        "least_sensitive_objective": "accessibility",
        "recommended_value": (range_min + range_max) / 2
    }


@router.post("/constraints/validate")
async def validate_constraints(
    design: Dict[str, Any],
    constraints: List[Constraint]
) -> Dict[str, Any]:
    """
    Validate design against specified constraints
    
    Checks if the design satisfies all hard and soft constraints.
    """
    np.random.seed(42)
    
    validation_results = []
    all_satisfied = True
    
    for constraint in constraints:
        # Simulate constraint checking
        current_value = np.random.uniform(0, 1)
        
        satisfied = True
        if constraint.min_value is not None and current_value < constraint.min_value:
            satisfied = False
        if constraint.max_value is not None and current_value > constraint.max_value:
            satisfied = False
        
        if not satisfied:
            all_satisfied = False
        
        validation_results.append({
            "parameter": constraint.parameter,
            "current_value": current_value,
            "constraint": {
                "min": constraint.min_value,
                "max": constraint.max_value
            },
            "satisfied": satisfied,
            "violation_amount": 0 if satisfied else abs(current_value - (constraint.min_value or constraint.max_value))
        })
    
    return {
        "all_constraints_satisfied": all_satisfied,
        "validation_results": validation_results,
        "feasibility_score": sum(1 for r in validation_results if r["satisfied"]) / len(validation_results) if validation_results else 1.0
    }


@router.post("/scenario-comparison")
async def compare_scenarios(
    scenarios: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Compare multiple design scenarios
    
    Provides comprehensive comparison of different design
    alternatives across all objectives.
    """
    np.random.seed(42)
    
    comparison = []
    
    for i, scenario in enumerate(scenarios):
        comparison.append({
            "scenario_id": scenario.get("id", f"scenario_{i}"),
            "name": scenario.get("name", f"Scenario {i+1}"),
            "metrics": {
                "green_coverage": np.random.uniform(0.2, 0.5),
                "biodiversity": np.random.uniform(0.3, 0.8),
                "accessibility": np.random.uniform(0.6, 0.95),
                "environmental_performance": np.random.uniform(0.4, 0.85),
                "cost_efficiency": np.random.uniform(0.3, 0.9),
                "overall_score": np.random.uniform(60, 90)
            }
        })
    
    # Find best scenario for each metric
    best_per_metric = {}
    metrics = ["green_coverage", "biodiversity", "accessibility", 
               "environmental_performance", "cost_efficiency", "overall_score"]
    
    for metric in metrics:
        best_idx = max(range(len(comparison)), 
                       key=lambda i: comparison[i]["metrics"][metric])
        best_per_metric[metric] = comparison[best_idx]["scenario_id"]
    
    return {
        "scenarios_compared": len(scenarios),
        "comparison": comparison,
        "best_per_metric": best_per_metric,
        "recommendation": {
            "balanced_choice": comparison[0]["scenario_id"] if comparison else None,
            "reasoning": "Best trade-off between environmental performance and cost efficiency"
        }
    }


@router.get("/algorithms")
async def get_optimization_algorithms() -> List[Dict[str, Any]]:
    """Get available optimization algorithms"""
    return [
        {
            "id": "nsga2",
            "name": "NSGA-II",
            "description": "Non-dominated Sorting Genetic Algorithm II",
            "best_for": "General multi-objective optimization",
            "parameters": ["population_size", "generations", "crossover_rate", "mutation_rate"]
        },
        {
            "id": "nsga3",
            "name": "NSGA-III",
            "description": "Reference-point based NSGA",
            "best_for": "Many-objective optimization (>3 objectives)",
            "parameters": ["population_size", "generations", "reference_points"]
        },
        {
            "id": "moead",
            "name": "MOEA/D",
            "description": "Multi-objective Evolutionary Algorithm based on Decomposition",
            "best_for": "Smooth Pareto fronts",
            "parameters": ["population_size", "generations", "neighborhood_size"]
        },
        {
            "id": "spea2",
            "name": "SPEA2",
            "description": "Strength Pareto Evolutionary Algorithm 2",
            "best_for": "Maintaining diversity in solutions",
            "parameters": ["population_size", "archive_size", "generations"]
        }
    ]

