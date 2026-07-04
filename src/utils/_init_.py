#Version information
__version__ = '1.0.0'
__author__ = 'Raffay and Usama'

#Import dictionary handler
from .dictionary_handler import DictionaryHandler

#Define package exports
__all__ = [
    'DictionaryHandler',
    'validate_word',
    'calculate_word_distance',
    'get_word_patterns',
    'load_custom_dictionary'
]

#Utility Functions
def validate_word(word: str) -> bool:
    """
    Validate if a word consists only of alphabetic characters.
    
    Args:
        word: Word to validate
        
    Returns:
        bool: True if word is valid, False otherwise
    """
    return bool(word and word.isalpha())

def calculate_word_distance(word1: str, word2: str) -> int:
    """
    Calculate the number of different letters between two words.
    
    Args:
        word1: First word
        word2: Second word
        
    Returns:
        int: Number of different letters, or -1 if words are of different lengths
    """
    if len(word1) != len(word2):
        return -1
    return sum(1 for c1, c2 in zip(word1, word2) if c1 != c2)

def get_word_patterns(word: str) -> list:
    """
    Generate all possible single-letter-change patterns for a word.
    
    Args:
        word: Input word
        
    Returns:
        list: List of word patterns with wildcards
    """
    patterns = []
    for i in range(len(word)):
        pattern = word[:i] + '*' + word[i+1:]
        patterns.append(pattern)
    return patterns

def load_custom_dictionary(file_path: str) -> DictionaryHandler:
    """
    Create a dictionary handler with a custom dictionary file.
    
    Args:
        file_path: Path to custom dictionary file
        
    Returns:
        DictionaryHandler: Initialized dictionary handler
        
    Raises:
        FileNotFoundError: If dictionary file doesn't exist
    """
    return DictionaryHandler(file_path)

#Configuration validation
def validate_config(config: dict) -> bool:
    """
    Validate configuration dictionary.
    
    Args:
        config: Configuration dictionary to validate
        
    Returns:
        bool: True if configuration is valid, False otherwise
    """
    required_keys = ['dictionary_path', 'min_word_length', 'max_word_length']
    return all(key in config for key in required_keys)

#Constants
COMMON_PREFIXES = {'un', 're', 'in', 'dis', 'pre', 'post', 'anti', 'sub', 'inter'}
COMMON_SUFFIXES = {'ing', 'ed', 'er', 'est', 'ful', 'ness', 'less', 'tion', 'able'}

#Error messages
ERROR_MESSAGES = {
    'invalid_word': 'Word contains invalid characters',
    'word_length': 'Words must be of equal length',
    'file_not_found': 'Dictionary file not found',
    'invalid_config': 'Invalid configuration provided'
}

#Optional: Logging configuration
import logging

def setup_logging(debug: bool = False) -> None:
    """
    Configure logging for the utilities package.
    
    Args:
        debug: Boolean indicating whether to enable debug logging
    """
    logger = logging.getLogger('word_ladder.utils')
    logger.setLevel(logging.DEBUG if debug else logging.INFO)
    
    #Create console handler
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

#Performance monitoring
class PerformanceMonitor:
    """Monitor and log utility performance metrics"""
    
    @staticmethod
    def log_dictionary_stats(dictionary: DictionaryHandler) -> None:
        """
        Log dictionary statistics.
        
        Args:
            dictionary: DictionaryHandler instance
        """
        stats = {
            'total_words': len(dictionary.words),
            'word_lengths': {
                length: len(words) 
                for length, words in dictionary.word_length_map.items()
            }
        }
        
        logger = logging.getLogger('word_ladder.utils.performance')
        logger.info("Dictionary Statistics:")
        for key, value in stats.items():
            logger.info(f"{key}: {value}")

#Cache management
class CacheManager:
    """Manage caching for utility functions"""
    
    def __init__(self, max_size: int = 1000):
        """
        Initialize cache manager.
        
        Args:
            max_size: Maximum number of items to cache
        """
        self.max_size = max_size
        self.cache = {}
        
    def clear(self) -> None:
        """Clear all cached data"""
        self.cache.clear()
        
    def get(self, key: str) -> any:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            any: Cached value or None if not found
        """
        return self.cache.get(key)
        
    def set(self, key: str, value: any) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        if len(self.cache) >= self.max_size:
            #Remove oldest item
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = value

#Create global cache manager instance
cache_manager = CacheManager()

#Initialize logging
setup_logging()
