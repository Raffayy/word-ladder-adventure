from typing import List, Dict, Set, Optional, Tuple
from queue import PriorityQueue, Queue
import networkx as nx
import time
from .heuristics import Heuristic, HeuristicFactory

class SearchAlgorithm:
    """Base class for search algorithms"""
    
    def __init__(self):
        self.expanded_nodes = 0
        self.path_cost = 0

    def find_path(self, graph: nx.Graph, start: str, goal: str) -> Optional[List[str]]:
        """Find path from start to goal word"""
        self.expanded_nodes = 0
        self.path_cost = 0
        return None

    def get_statistics(self) -> Dict:
        """Return search statistics"""
        return {
            'expanded_nodes': self.expanded_nodes,
            'path_cost': self.path_cost
        }

    def reconstruct_path(self, came_from: Dict[str, str], current: str) -> List[str]:
        """Reconstruct path from start to current node"""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        return path[::-1]

class AStarSearch(SearchAlgorithm):
    """A* Search Algorithm implementation"""
    
    def __init__(self, heuristic_type: str = 'hamming'):
        super().__init__()
        self.heuristic = HeuristicFactory.create_heuristic(heuristic_type)

    def find_path(self, graph: nx.Graph, start: str, goal: str) -> Optional[List[str]]:
        """
        Find the optimal path using A* search algorithm
        
        Args:
            graph: NetworkX graph representing valid word transformations
            start: Starting word
            goal: Target word
            
        Returns:
            Optional[List[str]]: Path from start to goal if found, None otherwise
        """
        if start not in graph or goal not in graph:
            return None

        # Priority queue for frontier nodes
        frontier = PriorityQueue()
        frontier.put((0, start))

        # Track path and costs
        came_from: Dict[str, str] = {}
        cost_so_far: Dict[str, float] = {start: 0}

        while not frontier.empty():
            _, current = frontier.get()
            self.expanded_nodes += 1

            if current == goal:
                self.path_cost = cost_so_far[current]
                return self.reconstruct_path(came_from, goal)

            # Explore neighbors
            for next_word in graph.neighbors(current):
                new_cost = cost_so_far[current] + 1  # Cost of 1 per transformation

                if next_word not in cost_so_far or new_cost < cost_so_far[next_word]:
                    cost_so_far[next_word] = new_cost
                    priority = new_cost + self.heuristic.calculate(next_word, goal)
                    frontier.put((priority, next_word))
                    came_from[next_word] = current

        return None

class UniformCostSearch(SearchAlgorithm):
    """Uniform Cost Search (Dijkstra's) Algorithm implementation"""
    
    def find_path(self, graph: nx.Graph, start: str, goal: str) -> Optional[List[str]]:
        """
        Find the optimal path using Uniform Cost Search
        
        Args:
            graph: NetworkX graph representing valid word transformations
            start: Starting word
            goal: Target word
            
        Returns:
            Optional[List[str]]: Path from start to goal if found, None otherwise
        """
        if start not in graph or goal not in graph:
            return None

        frontier = PriorityQueue()
        frontier.put((0, start))
        came_from: Dict[str, str] = {}
        cost_so_far: Dict[str, float] = {start: 0}

        while not frontier.empty():
            current_cost, current = frontier.get()
            self.expanded_nodes += 1

            if current == goal:
                self.path_cost = current_cost
                return self.reconstruct_path(came_from, goal)

            # Explore neighbors
            for next_word in graph.neighbors(current):
                new_cost = cost_so_far[current] + 1

                if next_word not in cost_so_far or new_cost < cost_so_far[next_word]:
                    cost_so_far[next_word] = new_cost
                    frontier.put((new_cost, next_word))
                    came_from[next_word] = current

        return None

class BreadthFirstSearch(SearchAlgorithm):
    """Breadth-First Search Algorithm implementation"""
    
    def find_path(self, graph: nx.Graph, start: str, goal: str) -> Optional[List[str]]:
        """
        Find a path using Breadth-First Search
        
        Args:
            graph: NetworkX graph representing valid word transformations
            start: Starting word
            goal: Target word
            
        Returns:
            Optional[List[str]]: Path from start to goal if found, None otherwise
        """
        if start not in graph or goal not in graph:
            return None

        # Initialize search
        frontier = Queue()
        frontier.put(start)
        came_from: Dict[str, str] = {start: start}
        
        while not frontier.empty():
            current = frontier.get()
            self.expanded_nodes += 1

            if current == goal:
                path = self.reconstruct_path(came_from, goal)
                self.path_cost = len(path) - 1
                return path

            # Explore neighbors
            for next_word in graph.neighbors(current):
                if next_word not in came_from:
                    frontier.put(next_word)
                    came_from[next_word] = current 

        return None

class SearchFactory:
    """Factory class for creating search algorithm instances"""

    @staticmethod
    def create_algorithm(algorithm_type: str, **kwargs) -> SearchAlgorithm:
        """
        Create and return a search algorithm instance
        
        Args:
            algorithm_type: Type of search algorithm to create
            **kwargs: Additional arguments for algorithm initialization
            
        Returns:
            SearchAlgorithm: Instance of the specified search algorithm
            
        Raises:
            ValueError: If algorithm_type is not recognized
        """
        algorithms = {
            'a_star': lambda: AStarSearch(kwargs.get('heuristic_type', 'hamming')),
            'ucs': lambda: UniformCostSearch(),
            'bfs': lambda: BreadthFirstSearch()
        }

        if algorithm_type not in algorithms:
            raise ValueError(f"Unknown algorithm type: {algorithm_type}")

        return algorithms[algorithm_type]()

class SearchComparer:
    """Utility class for comparing search algorithm performance"""

    @staticmethod
    def compare_algorithms(
        graph: nx.Graph,
        start: str,
        goal: str,
        algorithms: List[SearchAlgorithm]
    ) -> Dict[str, Dict]:
        """
        Compare multiple search algorithms on the same problem
        
        Args:
            graph: NetworkX graph representing valid word transformations
            start: Starting word
            goal: Target word
            algorithms: List of search algorithm instances to compare
            
        Returns:
            Dict[str, Dict]: Comparison results for each algorithm
        """
        results = {}
        
        for algorithm in algorithms:
            # Run algorithm and time it
            start_time = time.time()
            path = algorithm.find_path(graph, start, goal)
            end_time = time.time()
            
            # Store results
            algorithm_name = algorithm.__class__.__name__
            results[algorithm_name] = {
                'path_found': path is not None,
                'path_length': len(path) if path else 0,
                'path': path,
                'expanded_nodes': algorithm.expanded_nodes,
                'execution_time': end_time - start_time
            }
            
        return results

def get_optimal_algorithm(
    word_length: int,
    difficulty: str,
    graph_size: int
) -> SearchAlgorithm:
    """
    Select the most appropriate search algorithm based on problem characteristics
    
    Args:
        word_length: Length of words being transformed
        difficulty: Game difficulty level
        graph_size: Number of nodes in the word graph
        
    Returns:
        SearchAlgorithm: Most appropriate algorithm instance
    """
    if difficulty == 'beginner':
        return BreadthFirstSearch()
    elif difficulty == 'advanced':
        if graph_size > 1000:
            return AStarSearch('weighted_hamming') 
        else:
            return UniformCostSearch()
    else:  # challenge mode
        return AStarSearch('pattern')

        