"""
Multi-Objective Optimization for Urban Landscape Design

Implements evolutionary algorithms for finding Pareto-optimal
landscape configurations that balance multiple objectives:
- Green space coverage
- Biodiversity potential
- Accessibility
- Environmental performance
- Cost efficiency
"""

import numpy as np
from typing import List, Dict, Any, Tuple, Callable, Optional
from dataclasses import dataclass
from abc import ABC, abstractmethod
import random


@dataclass
class LandscapeDesign:
    """
    Representation of a landscape design solution
    
    Attributes:
        genes: Encoded design parameters
        objectives: Evaluated objective values
        constraints: Constraint violation values
        rank: Pareto rank (1 = non-dominated)
        crowding_distance: Diversity metric
    """
    genes: np.ndarray
    objectives: Optional[Dict[str, float]] = None
    constraints: Optional[Dict[str, float]] = None
    rank: int = 0
    crowding_distance: float = 0.0
    
    def __post_init__(self):
        if self.objectives is None:
            self.objectives = {}
        if self.constraints is None:
            self.constraints = {}


class ObjectiveFunction(ABC):
    """Abstract base class for optimization objectives"""
    
    @abstractmethod
    def evaluate(self, design: LandscapeDesign) -> float:
        """Evaluate the objective for a given design"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the objective"""
        pass
    
    @property
    def maximize(self) -> bool:
        """Whether this objective should be maximized (default True)"""
        return True


class GreenCoverageObjective(ObjectiveFunction):
    """Maximize green space coverage"""
    
    @property
    def name(self) -> str:
        return "green_coverage"
    
    def evaluate(self, design: LandscapeDesign) -> float:
        # Calculate green coverage from design genes
        # Higher values in genes indicate more vegetation
        return np.mean(np.clip(design.genes, 0, 1))


class BiodiversityObjective(ObjectiveFunction):
    """Maximize biodiversity potential"""
    
    @property
    def name(self) -> str:
        return "biodiversity"
    
    def evaluate(self, design: LandscapeDesign) -> float:
        # Biodiversity benefits from diversity and connectivity
        genes = design.genes
        
        # Diversity: entropy-like measure
        hist, _ = np.histogram(genes.flatten(), bins=10, range=(0, 1))
        hist = hist / (hist.sum() + 1e-10)
        diversity = -np.sum(hist * np.log(hist + 1e-10)) / np.log(10)
        
        # Connectivity: correlation between adjacent cells
        if len(genes.shape) == 1:
            genes = genes.reshape(int(np.sqrt(len(genes))), -1)
        
        connectivity = 0
        if genes.shape[0] > 1 and genes.shape[1] > 1:
            h_conn = np.mean(np.abs(genes[:, 1:] - genes[:, :-1]))
            v_conn = np.mean(np.abs(genes[1:, :] - genes[:-1, :]))
            connectivity = 1 - (h_conn + v_conn) / 2
        
        return 0.6 * diversity + 0.4 * connectivity


class AccessibilityObjective(ObjectiveFunction):
    """Maximize accessibility to green spaces"""
    
    @property
    def name(self) -> str:
        return "accessibility"
    
    def evaluate(self, design: LandscapeDesign) -> float:
        genes = design.genes
        
        # Simulate accessibility as proportion of cells
        # within threshold distance of green space
        threshold = 0.5  # Minimum green intensity
        green_mask = genes > threshold
        
        # Simple proximity measure
        total_cells = genes.size
        accessible = np.sum(green_mask)
        
        return accessible / total_cells


class CostEfficiencyObjective(ObjectiveFunction):
    """Maximize cost efficiency (minimize cost)"""
    
    @property
    def name(self) -> str:
        return "cost_efficiency"
    
    @property
    def maximize(self) -> bool:
        return True  # We're maximizing efficiency (1 - normalized cost)
    
    def evaluate(self, design: LandscapeDesign) -> float:
        genes = design.genes
        
        # Cost increases with complexity and green intensity
        base_cost = np.mean(genes)  # Green elements cost more
        complexity_cost = np.std(genes)  # Variety costs more
        
        # Return efficiency (inverse of cost)
        return 1 - 0.6 * base_cost - 0.4 * complexity_cost


class LandscapeOptimizer(ABC):
    """Abstract base class for landscape optimization algorithms"""
    
    def __init__(
        self,
        objectives: List[ObjectiveFunction],
        gene_length: int = 256,
        bounds: Tuple[float, float] = (0.0, 1.0)
    ):
        self.objectives = objectives
        self.gene_length = gene_length
        self.bounds = bounds
    
    @abstractmethod
    def optimize(
        self,
        generations: int,
        population_size: int,
        **kwargs
    ) -> List[LandscapeDesign]:
        """Run optimization and return Pareto-optimal solutions"""
        pass
    
    def evaluate_design(self, design: LandscapeDesign) -> LandscapeDesign:
        """Evaluate all objectives for a design"""
        for obj in self.objectives:
            design.objectives[obj.name] = obj.evaluate(design)
        return design
    
    def random_design(self) -> LandscapeDesign:
        """Create a random design"""
        genes = np.random.uniform(
            self.bounds[0], self.bounds[1], self.gene_length
        )
        return LandscapeDesign(genes=genes)


class NSGAIIOptimizer(LandscapeOptimizer):
    """
    NSGA-II (Non-dominated Sorting Genetic Algorithm II)
    
    A popular multi-objective evolutionary algorithm that:
    1. Uses non-dominated sorting for selection pressure
    2. Maintains diversity through crowding distance
    3. Uses elitism to preserve good solutions
    
    Reference:
        Deb, K., et al. (2002). A fast and elitist multiobjective
        genetic algorithm: NSGA-II.
    """
    
    def __init__(
        self,
        objectives: List[ObjectiveFunction],
        gene_length: int = 256,
        bounds: Tuple[float, float] = (0.0, 1.0),
        crossover_rate: float = 0.9,
        mutation_rate: float = 0.1,
        mutation_strength: float = 0.1
    ):
        super().__init__(objectives, gene_length, bounds)
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.mutation_strength = mutation_strength
    
    def optimize(
        self,
        generations: int = 100,
        population_size: int = 50,
        seed: Optional[int] = None,
        callback: Optional[Callable] = None
    ) -> List[LandscapeDesign]:
        """
        Run NSGA-II optimization
        
        Args:
            generations: Number of generations to evolve
            population_size: Size of population
            seed: Random seed for reproducibility
            callback: Optional callback function(generation, population)
        
        Returns:
            List of Pareto-optimal designs (rank 1)
        """
        if seed is not None:
            np.random.seed(seed)
            random.seed(seed)
        
        # Initialize population
        population = [self.random_design() for _ in range(population_size)]
        population = [self.evaluate_design(d) for d in population]
        
        # Main evolution loop
        for gen in range(generations):
            # Create offspring through selection, crossover, mutation
            offspring = self._create_offspring(population, population_size)
            
            # Evaluate offspring
            offspring = [self.evaluate_design(d) for d in offspring]
            
            # Combine parent and offspring populations
            combined = population + offspring
            
            # Non-dominated sorting
            fronts = self._non_dominated_sort(combined)
            
            # Select next generation
            population = self._select_next_generation(fronts, population_size)
            
            if callback is not None:
                callback(gen, population)
        
        # Return Pareto front (rank 1 solutions)
        return [d for d in population if d.rank == 1]
    
    def _create_offspring(
        self,
        population: List[LandscapeDesign],
        size: int
    ) -> List[LandscapeDesign]:
        """Create offspring through selection, crossover, and mutation"""
        offspring = []
        
        while len(offspring) < size:
            # Tournament selection
            parent1 = self._tournament_select(population)
            parent2 = self._tournament_select(population)
            
            # Crossover
            if np.random.random() < self.crossover_rate:
                child1_genes, child2_genes = self._sbx_crossover(
                    parent1.genes, parent2.genes
                )
            else:
                child1_genes = parent1.genes.copy()
                child2_genes = parent2.genes.copy()
            
            # Mutation
            child1_genes = self._polynomial_mutation(child1_genes)
            child2_genes = self._polynomial_mutation(child2_genes)
            
            offspring.append(LandscapeDesign(genes=child1_genes))
            if len(offspring) < size:
                offspring.append(LandscapeDesign(genes=child2_genes))
        
        return offspring[:size]
    
    def _tournament_select(
        self,
        population: List[LandscapeDesign],
        tournament_size: int = 2
    ) -> LandscapeDesign:
        """Binary tournament selection based on rank and crowding distance"""
        contestants = random.sample(population, tournament_size)
        
        # Compare based on rank first, then crowding distance
        best = contestants[0]
        for contestant in contestants[1:]:
            if contestant.rank < best.rank:
                best = contestant
            elif contestant.rank == best.rank:
                if contestant.crowding_distance > best.crowding_distance:
                    best = contestant
        
        return best
    
    def _sbx_crossover(
        self,
        parent1: np.ndarray,
        parent2: np.ndarray,
        eta: float = 20.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Simulated Binary Crossover (SBX)"""
        child1 = parent1.copy()
        child2 = parent2.copy()
        
        for i in range(len(parent1)):
            if np.random.random() < 0.5:
                if abs(parent1[i] - parent2[i]) > 1e-10:
                    if parent1[i] < parent2[i]:
                        y1, y2 = parent1[i], parent2[i]
                    else:
                        y1, y2 = parent2[i], parent1[i]
                    
                    rand = np.random.random()
                    beta = 1.0 + (2.0 * (y1 - self.bounds[0]) / (y2 - y1))
                    alpha = 2.0 - beta ** (-(eta + 1.0))
                    
                    if rand <= 1.0 / alpha:
                        betaq = (rand * alpha) ** (1.0 / (eta + 1.0))
                    else:
                        betaq = (1.0 / (2.0 - rand * alpha)) ** (1.0 / (eta + 1.0))
                    
                    c1 = 0.5 * ((y1 + y2) - betaq * (y2 - y1))
                    c2 = 0.5 * ((y1 + y2) + betaq * (y2 - y1))
                    
                    child1[i] = np.clip(c1, self.bounds[0], self.bounds[1])
                    child2[i] = np.clip(c2, self.bounds[0], self.bounds[1])
        
        return child1, child2
    
    def _polynomial_mutation(
        self,
        genes: np.ndarray,
        eta: float = 20.0
    ) -> np.ndarray:
        """Polynomial mutation"""
        mutated = genes.copy()
        
        for i in range(len(genes)):
            if np.random.random() < self.mutation_rate:
                y = genes[i]
                delta1 = (y - self.bounds[0]) / (self.bounds[1] - self.bounds[0])
                delta2 = (self.bounds[1] - y) / (self.bounds[1] - self.bounds[0])
                
                rand = np.random.random()
                mut_pow = 1.0 / (eta + 1.0)
                
                if rand < 0.5:
                    xy = 1.0 - delta1
                    val = 2.0 * rand + (1.0 - 2.0 * rand) * (xy ** (eta + 1.0))
                    deltaq = val ** mut_pow - 1.0
                else:
                    xy = 1.0 - delta2
                    val = 2.0 * (1.0 - rand) + 2.0 * (rand - 0.5) * (xy ** (eta + 1.0))
                    deltaq = 1.0 - val ** mut_pow
                
                y = y + deltaq * (self.bounds[1] - self.bounds[0])
                mutated[i] = np.clip(y, self.bounds[0], self.bounds[1])
        
        return mutated
    
    def _non_dominated_sort(
        self,
        population: List[LandscapeDesign]
    ) -> List[List[LandscapeDesign]]:
        """
        Fast non-dominated sorting
        
        Assigns Pareto ranks to all solutions. Rank 1 = non-dominated.
        """
        n = len(population)
        domination_count = [0] * n
        dominated_solutions = [[] for _ in range(n)]
        fronts = [[]]
        
        for i in range(n):
            for j in range(i + 1, n):
                if self._dominates(population[i], population[j]):
                    dominated_solutions[i].append(j)
                    domination_count[j] += 1
                elif self._dominates(population[j], population[i]):
                    dominated_solutions[j].append(i)
                    domination_count[i] += 1
        
        # First front
        for i in range(n):
            if domination_count[i] == 0:
                population[i].rank = 1
                fronts[0].append(population[i])
        
        # Subsequent fronts
        current_front = 0
        while fronts[current_front]:
            next_front = []
            for p_idx, p in enumerate(population):
                if p in fronts[current_front]:
                    original_idx = population.index(p)
                    for q_idx in dominated_solutions[original_idx]:
                        domination_count[q_idx] -= 1
                        if domination_count[q_idx] == 0:
                            population[q_idx].rank = current_front + 2
                            next_front.append(population[q_idx])
            
            current_front += 1
            fronts.append(next_front)
        
        # Remove empty last front
        fronts = [f for f in fronts if f]
        
        # Calculate crowding distance for each front
        for front in fronts:
            self._calculate_crowding_distance(front)
        
        return fronts
    
    def _dominates(self, p1: LandscapeDesign, p2: LandscapeDesign) -> bool:
        """Check if p1 dominates p2 (p1 >= p2 in all objectives, > in at least one)"""
        dominated = False
        for obj in self.objectives:
            v1 = p1.objectives[obj.name]
            v2 = p2.objectives[obj.name]
            
            if obj.maximize:
                if v1 < v2:
                    return False
                if v1 > v2:
                    dominated = True
            else:
                if v1 > v2:
                    return False
                if v1 < v2:
                    dominated = True
        
        return dominated
    
    def _calculate_crowding_distance(self, front: List[LandscapeDesign]):
        """Calculate crowding distance for solutions in a front"""
        if len(front) == 0:
            return
        
        for design in front:
            design.crowding_distance = 0.0
        
        for obj in self.objectives:
            # Sort by this objective
            front.sort(key=lambda d: d.objectives[obj.name])
            
            # Boundary solutions get infinite distance
            front[0].crowding_distance = float('inf')
            front[-1].crowding_distance = float('inf')
            
            # Calculate distance for intermediate solutions
            obj_range = (
                front[-1].objectives[obj.name] - front[0].objectives[obj.name]
            )
            
            if obj_range > 0:
                for i in range(1, len(front) - 1):
                    front[i].crowding_distance += (
                        front[i + 1].objectives[obj.name] -
                        front[i - 1].objectives[obj.name]
                    ) / obj_range
    
    def _select_next_generation(
        self,
        fronts: List[List[LandscapeDesign]],
        population_size: int
    ) -> List[LandscapeDesign]:
        """Select individuals for next generation based on rank and crowding distance"""
        next_gen = []
        
        for front in fronts:
            if len(next_gen) + len(front) <= population_size:
                next_gen.extend(front)
            else:
                # Need to select subset from this front
                remaining = population_size - len(next_gen)
                # Sort by crowding distance (descending)
                front.sort(key=lambda d: d.crowding_distance, reverse=True)
                next_gen.extend(front[:remaining])
                break
        
        return next_gen


def create_default_optimizer(gene_length: int = 256) -> NSGAIIOptimizer:
    """Create optimizer with default landscape objectives"""
    objectives = [
        GreenCoverageObjective(),
        BiodiversityObjective(),
        AccessibilityObjective(),
        CostEfficiencyObjective()
    ]
    
    return NSGAIIOptimizer(
        objectives=objectives,
        gene_length=gene_length,
        crossover_rate=0.9,
        mutation_rate=0.1
    )

