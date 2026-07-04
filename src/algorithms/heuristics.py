""""
Rewrite the whole code down below again in here

Code:



    


"""

from typing import Callable, Dict, List, Optional
import string
from abc import ABC, abstractmethod

class Heuristic(ABC):
    """Abstract base class for heuristic functions"""
    
    @abstractmethod
    def calculate(self, current_word: str, target_word: str) -> float:
        """Calculate the heuristic value between current and target word"""
        pass

    def validate_words(self, word1: str, word2: str) -> bool:
        """Validate that two words can be compared"""
        if not word1 or not word2:
            return False
        return len(word1) == len(word2)

class HammingDistance(Heuristic):
    """
    Hamming distance heuristic - counts the number of positions 
    where two words differ. This is admissible for word ladder
    as each letter can only be changed once.
    """
    
    def calculate(self, current_word: str, target_word: str) -> float:
        if not self.validate_words(current_word, target_word):
            raise ValueError("Words must be of equal length and non-empty")
            
        return sum(1 for c1, c2 in zip(current_word, target_word) if c1 != c2)

class WeightedHammingDistance(Heuristic):
    """
    Enhanced Hamming distance that considers letter frequency
    and common transformation patterns in English words.
    """
    
    def __init__(self):
        # Letter frequency in English language for better estimates
        self.letter_frequencies = {
            'e': 0.13, 't': 0.09, 'a': 0.08, 'o': 0.08,
            'i': 0.07, 'n': 0.07, 's': 0.06, 'h': 0.06,
            'r': 0.06, 'd': 0.04, 'l': 0.04, 'c': 0.03,
            'u': 0.03, 'm': 0.02, 'w': 0.02, 'f': 0.02,
            'g': 0.02, 'y': 0.02, 'p': 0.02, 'b': 0.01,
            'v': 0.01, 'k': 0.01, 'j': 0.01, 'x': 0.01,
            'q': 0.01, 'z': 0.01
        }
        
        # Common vowel and consonant patterns
        self.vowels = set('aeiou')
        self.consonants = set(string.ascii_lowercase) - self.vowels

    def calculate(self, current_word: str, target_word: str) -> float:
        if not self.validate_words(current_word, target_word):
            raise ValueError("Words must be of equal length and non-empty")

        total_cost = 0.0
        for c1, c2 in zip(current_word, target_word):
            if c1 != c2:
                # Base cost
                cost = 1.0
                
                # Adjust cost based on letter frequencies
                freq_diff = abs(self.letter_frequencies[c1] - self.letter_frequencies[c2])
                cost += freq_diff
                
                # Adjust cost for vowel-consonant transitions
                if (c1 in self.vowels and c2 in self.consonants) or \
                   (c1 in self.consonants and c2 in self.vowels):
                    cost += 0.5
                
                total_cost += cost

        return total_cost

class PositionalWeightHeuristic(Heuristic):
    """
    Heuristic that considers the position of differences,
    giving more weight to differences in certain positions.
    """
    
    def calculate(self, current_word: str, target_word: str) -> float:
        if not self.validate_words(current_word, target_word):
            raise ValueError("Words must be of equal length and non-empty")

        total_cost = 0.0
        word_length = len(current_word)
        
        for i, (c1, c2) in enumerate(zip(current_word, target_word)):
            if c1 != c2:
                # Position-based weight
                if i == 0 or i == word_length - 1:
                    # First and last positions are often harder to change
                    weight = 1.5
                elif i == 1 or i == word_length - 2:
                    # Second and second-to-last positions
                    weight = 1.2
                else:
                    # Middle positions
                    weight = 1.0
                    
                total_cost += weight

        return total_cost

class PatternBasedHeuristic(Heuristic):
    """
    Heuristic that considers common word transformation patterns
    and linguistic rules to estimate the difficulty of transformation.
    """
    
    def __init__(self):
        # Common prefixes and suffixes
        self.common_prefixes = {'un', 're', 'in', 'dis', 'en', 'em', 'pre'}
        self.common_suffixes = {'ed', 'ing', 'ly', 'er', 'est', 'able', 'ible'}
        
        # Common letter combinations
        self.common_pairs = {'th', 'ch', 'sh', 'ph', 'wh', 'ck'}    
    def calculate(self, current_word: str, target_word: str) -> float:
        if not self.validate_words(current_word, target_word):
            raise ValueError("Words must be of equal length and non-empty")

        base_cost = HammingDistance().calculate(current_word, target_word)
        additional_cost = 0.0
        
        # Check for pattern-based differences
        for prefix in self.common_prefixes:
            if current_word.startswith(prefix) != target_word.startswith(prefix):
                additional_cost += 0.5

        for suffix in self.common_suffixes:
            if current_word.endswith(suffix) != target_word.endswith(suffix):
                additional_cost += 0.5

        # Check for breaking common letter pairs
        for pair in self.common_pairs:
            if (pair in current_word) != (pair in target_word):
                additional_cost += 0.3  
        return base_cost + additional_cost

class HeuristicFactory:
    """Factory class for creating heuristic instances"""
    
    @staticmethod
    def create_heuristic(heuristic_type: str) -> Heuristic:
        """
        Create and return a heuristic instance based on the specified type.
        
        Args:
            heuristic_type: String identifier for the desired heuristic 

        Returns:
            Heuristic: Instance of the specified heuristic class

        Raises:
            ValueError: If heuristic_type is not recognized
        """
        heuristics = {
            'hamming': HammingDistance(),
            'weighted_hamming': WeightedHammingDistance(),
            'positional': PositionalWeightHeuristic(),
            'pattern': PatternBasedHeuristic()
        }
        
        if heuristic_type not in heuristics:
            raise ValueError(f"Unknown heuristic type: {heuristic_type}")
            
        return heuristics[heuristic_type]

def get_optimal_heuristic(word_length: int, difficulty: str) -> Heuristic:
    """
    Select the most appropriate heuristic based on word length and difficulty.
    
    Args:
        word_length: Length of the words being transformed
        difficulty: Difficulty level of the game ('beginner', 'advanced', 'challenge')
        
    Returns:
        Heuristic: Most appropriate heuristic instance for the given parameters
    """
    if difficulty == 'beginner':
        return HammingDistance()
    elif difficulty == 'advanced':
        if word_length <= 4:
            return WeightedHammingDistance()
        else:
            return PositionalWeightHeuristic()
    else: 
        return PatternBasedHeuristic()