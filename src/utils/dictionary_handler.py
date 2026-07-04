import os
from typing import Set, List, Dict, Optional
from pathlib import Path
import logging
from collections import defaultdict
import string

class DictionaryHandler:
    """
    Handles dictionary operations for the Word Ladder game including
    word loading, validation, and filtering.
    """
    
    def __init__(self, dictionary_path: str = "resources/dictionary.txt"):
        """
        Initialize the dictionary handler.
        
        Args:
            dictionary_path: Path to the dictionary file
            
        Raises:
            FileNotFoundError: If dictionary file doesn't exist
        """
        self.dictionary_path = dictionary_path
        self.words: Set[str] = set()
        self.word_length_map: Dict[int, Set[str]] = defaultdict(set)
        self.cached_neighbors: Dict[str, Set[str]] = {}
        
        # Set up logging
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        
        # Load dictionary
        self._load_dictionary()
        self.logger.info(f"Loaded {len(self.words)} words from dictionary")

    def _load_dictionary(self) -> None:
        """
        Load words from the dictionary file.
        
        Raises:
            FileNotFoundError: If dictionary file doesn't exist
        """
        try:
            with open(self.dictionary_path, 'r', encoding='utf-8') as file:
                for line in file:
                    word = line.strip().lower()
                    if self._is_valid_word_format(word):
                        self.words.add(word)
                        self.word_length_map[len(word)].add(word)
        except FileNotFoundError:
            self.logger.error(f"Dictionary file not found: {self.dictionary_path}")
            raise
        except Exception as e:
            self.logger.error(f"Error loading dictionary: {str(e)}")
            raise

    def _is_valid_word_format(self, word: str) -> bool:
        """
        Check if a word meets the basic format requirements.
        
        Args:
            word: Word to validate
            
        Returns:
            bool: True if word format is valid, False otherwise
        """
        # Check if word contains only letters
        if not word.isalpha():
            return False
            
        # Check word length (typically between 2 and 15 letters)
        if not (2 <= len(word) <= 15):
            return False
            
        # Check for valid characters
        if not all(c in string.ascii_lowercase for c in word):
            return False
            
        return True

    def is_valid_word(self, word: str) -> bool:
        """
        Check if a word exists in the dictionary.
        
        Args:
            word: Word to check
            
        Returns:
            bool: True if word exists in dictionary, False otherwise
        """
        return word.lower
    
    def get_words_of_length(self, length: int) -> Set[str]:
        """
        Get all words of a specific length.
        
        Args:
            length: Desired word length
            
        Returns:
            Set[str]: Set of words with the specified length
        """
        return self.word_length_map.get(length, set())
    
    def get_word_neighbors(self, word: str) -> Set[str]:
        """
        Get all valid words that differ by one letter from the given word.
        Uses caching for performance optimization.
        
        Args:
            word: Base word to find neighbors for
            
        Returns:
            Set[str]: Set of neighboring words
        """
        word = word.lower()
        
        # Check cache first
        if word in self.cached_neighbors:
            return self.cached_neighbors[word]
            
        neighbors = set()
        
        # Try changing each letter position
        for i in range(len(word)):
            for c in string.ascii_lowercase:
                if c != word[i]:
                    new_word = word[:i] + c + word[i+1:]
                    if new_word in self.words:
                        neighbors.add(new_word)
        
        # Cache the results
        self.cached_neighbors[word] = neighbors
        return neighbors
    
    def filter_words(self,
                    min_length: int = None,
                    max_length: int = None,
                    prefix: str = None,
                    suffix: str = None,
                    contains: str = None,
                    excludes: str = None) -> Set[str]:
        """
        Filter words based on various criteria.

        Args:
            min_length: Minimum word length
            max_length: Maximum word length
            prefix: Required word prefix
            suffix: Required word suffix
            contains: String that word must contain
            excludes: String that word must not contain

        Returns:

            Set[str]: Filtered set of words
        """
        filtered_words = self.words.copy()

        if min_length is not None:
            filtered_words = {w for w in filtered_words if len(w) >= min_length}

        if max_length is not None:
            filtered_words = {w for w in filtered_words if len(w) <= max_length}

        if prefix:
            filtered_words = {w for w in filtered_words if w.startswith(prefix)}

        if suffix:
            filtered_words = {w for w in filtered_words if w.endswith(suffix)}

        if contains:
            filtered_words = {w for w in filtered_words if contains in w}

        if excludes:
            filtered_words = {w for w in filtered_words if excludes not in w}

        return filtered_words
    
    def get_difficulty_words(self, difficulty: str) -> List[tuple]:
        """
        Get word pairs suitable for different difficulty levels.

        Args:
            difficulty: Game difficulty level ('beginner', 'advanced', 'challenge')

        Returns:
            List[tuple]: List of (start_word, target_word) pairs
        """
        if difficulty == 'beginner':
            # Simple 3-4 letter words with clear paths
            return self._get_beginner_word_pairs()
        elif difficulty == 'advanced':
            # 5-6 letter words with more complex paths
            return self._get_advanced_word_pairs()
        else:   # challenge
            # 7+ letter words with complex transformations
            return self._get_challenge_word_pairs() 
        
    def _get_beginner_word_pairs(self) -> List[tuple]:
        """Generate word pairs for beginner level"""
        word_pairs = []
        for word in self.get_words_of_length(3):
            neighbors = self.get_word_neighbors(word)
            for neighbor in neighbors:
                if len(self.get_word_neighbors(neighbor)) >= 2:
                    word_pairs.append((word, neighbor))
                if len(word_pairs) >= 10:
                    return word_pairs
        return word_pairs
    
    def _get_advanced_word_pairs(self) -> List[tuple]:
        """Generate word pairs for advanced level"""
        word_pairs = []
        words_5 = self.get_words_of_length(5)
        for word in words_5:
            neighbors = self.get_word_neighbors(word)
            for neighbor in neighbors:
                if len(self.get_word_neighbors(neighbor)) >= 3:
                    word_pairs.append((word, neighbor))
                if len(word_pairs) >= 10:
                    return word_pairs
        return word_pairs
    
    def _get_challenge_word_pairs(self) -> List[tuple]:
        """Generate word pairs for challenge level"""
        word_pairs = []
        words_7 = self.get_words_of_length(7)
        for word in words_7:
            neighbors = self.get_word_neighbors(word)
            for neighbor in neighbors:
                if len(self.get_word_neighbors(neighbor)) >= 4:
                    word_pairs.append((word, neighbor))
                if len(word_pairs) >= 10:
                    return word_pairs
        return word_pairs
    
    def save_custom_dictionary(self, words: Set[str], path: str) -> bool:
        """
        Save a custom set of words to a file.

        Args:
            words: Set of words to save

            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(path, 'w', encoding='utf-8') as file:
                for word in sorted(words):
                    file.write(f"{word}\n")
            return True
        except Exception as e:
            self.logger.error(f"Error saving custom dictionary: {str(e)}")
            return False

    def merge_dictionaries(self, other_dict_path: str) -> bool:
        """
        Merge another dictionary file with the current dictionary.

        Args:
            other_dict_path: Path to the dictionary file to merge

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(other_dict_path, 'r', encoding='utf-8') as file:
                new_words = {word.strip().lower() for word in file 
                           if self._is_valid_word_format(word.strip())}
            
            # Add new words to the dictionary
            self.words.update(new_words)
            
            # Update length map
            for word in new_words:
                self.word_length_map[len(word)].add(word)
                
            # Clear neighbor cache as it might be invalidated
            self.cached_neighbors.clear()
            
            return True
        except Exception as e:
            self.logger.error(f"Error merging dictionaries: {str(e)}")
            return False


