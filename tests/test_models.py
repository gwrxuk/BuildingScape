"""
Tests for AI models in BuildingScape AI
"""

import pytest
import numpy as np
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.optimizer import (
    LandscapeDesign,
    GreenCoverageObjective,
    BiodiversityObjective,
    AccessibilityObjective,
    CostEfficiencyObjective,
    NSGAIIOptimizer,
    create_default_optimizer
)
from app.models.evaluator import DesignEvaluator, EvaluationCategory


class TestLandscapeDesign:
    """Tests for LandscapeDesign dataclass"""
    
    def test_creation(self):
        """Test basic design creation"""
        genes = np.random.rand(64)
        design = LandscapeDesign(genes=genes)
        
        assert design.genes is not None
        assert len(design.genes) == 64
        assert design.rank == 0
        assert design.crowding_distance == 0.0
    
    def test_objectives_dict(self):
        """Test objectives dictionary initialization"""
        design = LandscapeDesign(genes=np.zeros(32))
        
        assert isinstance(design.objectives, dict)
        assert isinstance(design.constraints, dict)


class TestObjectiveFunctions:
    """Tests for optimization objectives"""
    
    def test_green_coverage(self):
        """Test green coverage objective"""
        obj = GreenCoverageObjective()
        design = LandscapeDesign(genes=np.full(64, 0.8))
        
        score = obj.evaluate(design)
        
        assert obj.name == "green_coverage"
        assert 0 <= score <= 1
        assert score > 0.5  # High green values should give high score
    
    def test_biodiversity(self):
        """Test biodiversity objective"""
        obj = BiodiversityObjective()
        design = LandscapeDesign(genes=np.random.rand(64))
        
        score = obj.evaluate(design)
        
        assert obj.name == "biodiversity"
        assert 0 <= score <= 1
    
    def test_accessibility(self):
        """Test accessibility objective"""
        obj = AccessibilityObjective()
        design = LandscapeDesign(genes=np.full(64, 0.7))
        
        score = obj.evaluate(design)
        
        assert obj.name == "accessibility"
        assert 0 <= score <= 1
    
    def test_cost_efficiency(self):
        """Test cost efficiency objective"""
        obj = CostEfficiencyObjective()
        design_cheap = LandscapeDesign(genes=np.full(64, 0.2))
        design_expensive = LandscapeDesign(genes=np.full(64, 0.9))
        
        score_cheap = obj.evaluate(design_cheap)
        score_expensive = obj.evaluate(design_expensive)
        
        assert obj.name == "cost_efficiency"
        assert score_cheap > score_expensive  # Cheaper should be more efficient


class TestNSGAIIOptimizer:
    """Tests for NSGA-II optimizer"""
    
    def test_creation(self):
        """Test optimizer creation"""
        optimizer = create_default_optimizer(gene_length=64)
        
        assert optimizer is not None
        assert len(optimizer.objectives) == 4
        assert optimizer.gene_length == 64
    
    def test_random_design(self):
        """Test random design generation"""
        optimizer = create_default_optimizer(gene_length=32)
        design = optimizer.random_design()
        
        assert design is not None
        assert len(design.genes) == 32
        assert np.all(design.genes >= 0)
        assert np.all(design.genes <= 1)
    
    def test_evaluate_design(self):
        """Test design evaluation"""
        optimizer = create_default_optimizer(gene_length=32)
        design = optimizer.random_design()
        
        evaluated = optimizer.evaluate_design(design)
        
        assert len(evaluated.objectives) == 4
        assert "green_coverage" in evaluated.objectives
        assert "biodiversity" in evaluated.objectives
    
    def test_optimization_short_run(self):
        """Test short optimization run"""
        optimizer = create_default_optimizer(gene_length=16)
        
        results = optimizer.optimize(
            generations=5,
            population_size=10,
            seed=42
        )
        
        assert len(results) > 0
        assert all(d.rank == 1 for d in results)  # All should be Pareto optimal


class TestDesignEvaluator:
    """Tests for design evaluator"""
    
    def test_creation(self):
        """Test evaluator creation"""
        evaluator = DesignEvaluator(
            region_population=10000,
            region_area_sqm=100000
        )
        
        assert evaluator.region_population == 10000
        assert evaluator.region_area_sqm == 100000
    
    def test_evaluate(self):
        """Test design evaluation"""
        evaluator = DesignEvaluator()
        design = {
            "tree_count": 50,
            "green_coverage": 0.3,
            "total_green_area": 30000,
            "accessibility_score": 75
        }
        
        result = evaluator.evaluate(design)
        
        assert "metrics" in result
        assert "category_scores" in result
        assert "overall_score" in result
        assert "rating" in result
        assert "recommendations" in result
    
    def test_evaluate_specific_categories(self):
        """Test evaluation of specific categories"""
        evaluator = DesignEvaluator()
        design = {"tree_count": 30}
        
        result = evaluator.evaluate(
            design,
            include_categories=[EvaluationCategory.ENVIRONMENTAL]
        )
        
        assert "environmental" in result["category_scores"]
        assert "social" not in result["category_scores"]
    
    def test_compare_designs(self):
        """Test design comparison"""
        evaluator = DesignEvaluator()
        designs = [
            {"id": "design_1", "green_coverage": 0.2},
            {"id": "design_2", "green_coverage": 0.4},
            {"id": "design_3", "green_coverage": 0.3}
        ]
        
        comparison = evaluator.compare_designs(designs)
        
        assert "comparisons" in comparison
        assert len(comparison["comparisons"]) == 3
        assert "best_design" in comparison
        assert "score_range" in comparison


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

