
import os
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import networkx as nx
import time
import logging
from ..utils.dictionary_handler import DictionaryHandler
from ..algorithms.search_algorithms import SearchAlgorithm, AStarSearch, UniformCostSearch, BreadthFirstSearch, SearchFactory, SearchComparer
from ..algorithms.heuristics import HeuristicFactory

# Set up logging for debugging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class GameMode(Enum):
    """Enum representing different game modes"""
    BEGINNER = "beginner"
    ADVANCED = "advanced"
    CHALLENGE = "challenge"

class GameState(Enum):
    """Enum representing different game states"""
    INITIALIZED = "initialized"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    
@dataclass
class GameConfig:
    """Configuration class for game settings"""
    max_moves: int
    mode: GameMode
    banned_words: List[str] = None
    restricted_letters: List[str] = None
    time_limit: int = None

class WordLadderGame:
    def __init__(self, dictionary_path: str = "resources/dictionary.txt"):
        """Initialize the Word Ladder game with dictionary and game settings"""
        self.dictionary = DictionaryHandler(dictionary_path)
        self.word_graph = nx.Graph()
        self.current_state = GameState.INITIALIZED
        self.move_history: List[str] = []
        self.start_word: str = ""
        self.target_word: str = ""
        self.current_word: str = ""
        self.score: int = 0
        self.config: Optional[GameConfig] = None
        self.available_algorithms = {
            'a_star': AStarSearch(),
            'ucs': UniformCostSearch(),
            'bfs': BreadthFirstSearch()
        }
        self._cached_graphs = {}  # Cache for word graphs

    def initialize_game(self, start_word: str, target_word: str, config: GameConfig) -> bool:
        """Initialize a new game with start and target words"""
        if not self._validate_words(start_word, target_word):
            return False

        self.start_word = start_word.lower()
        self.target_word = target_word.lower()
        self.current_word = self.start_word
        self.config = config
        self.move_history = [self.start_word]
        self.current_state = GameState.IN_PROGRESS
        self.score = self._calculate_initial_score()
        
        # Build word graph for the current game (cached)
        self._build_word_graph()
        logger.debug(f"Initialized game: start={self.start_word}, target={self.target_word}, mode={self.config.mode}")
        return True

    def make_move(self, new_word: str) -> Tuple[bool, str]:
        """Process a player's move with the new word"""
        if self.current_state != GameState.IN_PROGRESS:
            return False, "Game is not in progress"

        if not self._is_valid_move(new_word):
            return False, "Invalid move"

        if self.config.banned_words and new_word in self.config.banned_words:
            return False, "Word is banned in this game mode"

        self.current_word = new_word
        self.move_history.append(new_word)
        self.score = self._update_score()

        if new_word == self.target_word:
            self.current_state = GameState.COMPLETED
            time_taken = int(time.time() - self.start_time) if hasattr(self, 'start_time') else 0
            time_bonus = self.calculate_time_bonus(time_taken)
            self.score += time_bonus
            return True, f"Congratulations! You've reached the target word! Time Bonus: {time_bonus}"
        
        if len(self.move_history) >= self.config.max_moves:
            self.current_state = GameState.FAILED
            return False, "Game Over: Maximum moves reached"
        
        return True, "Move accepted"
    
    def get_hint(self, algorithm_name: str = 'a_star') -> Optional[Tuple[str, str]]:
        """Get a hint for the next move using the specified algorithm"""
        if self.current_state != GameState.IN_PROGRESS:
            return None, "No active game in progress"
        
        if algorithm_name not in self.available_algorithms:
            return None, f"Unknown algorithm: {algorithm_name}"

        algorithm = self.available_algorithms[algorithm_name]
        path = algorithm.find_path(self.word_graph, self.current_word, self.target_word)
        
        return path[1] if path and len(path) > 1 else None, "No hint available"
    
    def get_algorithm_comparison(self) -> Dict:
        """Compare performance of different algorithms for current game state"""
        comparison = {}
        start_word = self.current_word
        goal_word = self.target_word
        
        # Limit the graph to relevant nodes (e.g., move history + start/target)
        relevant_nodes = set([start_word, goal_word] + self.move_history)
        subgraph = nx.induced_subgraph(self.word_graph, relevant_nodes)
        
        algorithms = [AStarSearch(), UniformCostSearch(), BreadthFirstSearch()]
        results = SearchComparer.compare_algorithms(subgraph, start_word, goal_word, algorithms)
        
        for name, result in results.items():
            comparison[name] = {
                'path_length': result['path_length'],
                'execution_time': result['execution_time'],
                'nodes_expanded': result['expanded_nodes'],
                'path': result['path']
            }
        
        return comparison
    
    def _validate_words(self, start_word: str, target_word: str) -> bool:
        """Validate the start and target words"""
        if len(start_word) != len(target_word):
            return False
        
        return (self.dictionary.is_valid_word(start_word) and 
                self.dictionary.is_valid_word(target_word))
    
    def _is_valid_move(self, new_word: str) -> bool:
        """Check if the new word is a valid move"""
        if not self.dictionary.is_valid_word(new_word):
            return False

        if len(new_word) != len(self.current_word):
            return False

        # Check if only one letter is different
        differences = sum(1 for a, b in zip(new_word, self.current_word) if a != b)
        if differences != 1:
            return False

        # Check restricted letters in challenge mode
        if (self.config.mode == GameMode.CHALLENGE and 
            self.config.restricted_letters):
            if any(letter in self.config.restricted_letters for letter in new_word):
                return False

        return self.apply_challenge_constraints(new_word)
    
    def _calculate_initial_score(self) -> int:
        """Calculate the initial score based on game mode and word lengths"""
        base_score = 100 * len(self.start_word)
        mode_multiplier = {
            GameMode.BEGINNER: 1,
            GameMode.ADVANCED: 1.5,
            GameMode.CHALLENGE: 2
        }
        return int(base_score * mode_multiplier[self.config.mode])
    
    def _update_score(self) -> int:
        """Update the score based on the number of moves made"""
        moves_penalty = len(self.move_history) * 10
        return max(0, self._calculate_initial_score() - moves_penalty)
    
    def _build_word_graph(self) -> None:
        """Build the word graph for the current game (cached)"""
        word_length = len(self.start_word)
        if word_length in self._cached_graphs:
            self.word_graph = self._cached_graphs[word_length]
            logger.debug(f"Using cached graph for length {word_length}")
            return
         
        self.word_graph.clear()
        valid_words = list(self.dictionary.get_words_of_length(word_length))
        logger.debug(f"Building word graph for length {word_length}, words count: {len(valid_words)}")

        if not valid_words:
            logger.error(f"No valid words found for length {word_length}")
            return
        
        self.word_graph.add_nodes_from(valid_words)

        edge_count = 0
        for i, word1 in enumerate(valid_words):
            for word2 in valid_words[i+1:]:
                if sum(1 for a, b in zip(word1, word2) if a != b) == 1:
                    self.word_graph.add_edge(word1, word2)
                    edge_count += 1
                    if edge_count % 1000 == 0:
                        logger.debug(f"Added {edge_count} edges so far...")

        logger.debug(f"Completed word graph with {len(self.word_graph.nodes)} nodes and {len(self.word_graph.edges)} edges")
        self._cached_graphs[word_length] = self.word_graph.copy()

    def get_game_state(self) -> Dict:
        """Return the current game state"""
        return {
            'current_word': self.current_word,
            'target_word': self.target_word,
            'moves_made': len(self.move_history) - 1,
            'max_moves': self.config.max_moves if self.config else None,
            'score': self.score,
            'game_state': self.current_state.value,
            'move_history': self.move_history
        }

    def get_graph_visualization_data(self) -> Dict:
        """Generate data for graph visualization (nodes and edges) in a format suitable for Kivy Graph"""
        nodes = set([self.current_word, self.target_word] + self.move_history)
        edges = []
        for src, tgt in self.word_graph.edges():
            if src in nodes and tgt in nodes:
                edges.append((src, tgt))
        logger.debug(f"Graph visualization data: nodes={list(nodes)}, edges={edges}")
        
        return {
            'nodes': list(nodes),
            'edges': edges,
            'current_word': self.current_word,
            'target_word': self.target_word,
            'move_history': self.move_history
        }
    
    def get_difficulty_words(self, mode: Optional[GameMode] = None) -> List[Tuple[str, str]]:
        """Get predefined word pairs for the specified or current difficulty level"""
        if mode is None and self.config is None:
            return []
        effective_mode = mode if mode else self.config.mode
        
        word_pairs = {
            GameMode.BEGINNER: [
                ('cat', 'dog'),
                ('cold', 'warm'),
                ('sad', 'joy')
            ],
            GameMode.ADVANCED: [
                ('stone', 'money'),
                ('black', 'white'),
                ('sleep', 'awake')
            ],
            GameMode.CHALLENGE: [
                ('planet', 'galaxy'),
                ('winter', 'summer'),
                ('simple', 'complex')
            ]
        }
        return word_pairs.get(effective_mode, [])
    
    def calculate_time_bonus(self, time_taken: int) -> int:
        """Calculate time bonus for quick solutions"""
        if not self.config.time_limit:
            return 0
        
        remaining_time = self.config.time_limit - time_taken
        if remaining_time > 0:
            return int(remaining_time * 0.5)
        return 0
    
    def apply_challenge_constraints(self, word: str) -> bool:
        """Apply additional constraints for challenge mode"""
        if self.config.mode != GameMode.CHALLENGE:
            return True
        
        restricted_patterns = ['ing', 'ed', 'ly']
        if any(pattern in word for pattern in restricted_patterns):
            return False
        
        if len(set(word)) != len(word):
            return False
        
        return True
    
    def get_possible_next_words(self) -> List[str]:
        """Get all possible valid next words from current position"""
        return [
            word for word in self.dictionary.get_words_of_length(len(self.current_word))
            if self._is_valid_move(word) and self.apply_challenge_constraints(word)
        ]
    
    def get_path_difficulty(self, path: List[str]) -> float:
        """Calculate difficulty rating for a given solution path"""
        if not path:
            return 0.0
        
        factors = {
            'length': len(path),
            'word_length': len(path[0]),
            'unique_letters': len(set(''.join(path))),
            'vowel_changes': sum(1 for i in range(len(path)-1) 
                               if self._count_vowel_changes(path[i], path[i+1]) > 0)
        }
    
        return sum(factors.values()) / len(factors)
    
    def _count_vowel_changes(self, word1: str, word2: str) -> int:
        """Count vowel changes between two words"""
        vowels = set('aeiou')
        return sum(1 for c1, c2 in zip(word1, word2) 
                  if c1 != c2 and (c1 in vowels or c2 in vowels))
    

  