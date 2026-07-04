#Version information
__version__ = '1.0.0'
__author__ = 'Raffay and Usama'

#Import main game components
from .game_logic import (
    WordLadderGame,
    GameMode,
    GameState,
    GameConfig
)

from .user_interface import (
    WordLadderGUI,
    CustomStyle
)

#Define what should be available when using "from game import *"
__all__ = [
    'WordLadderGame',
    'GameMode',
    'GameState',
    'GameConfig',
    'WordLadderGUI',
    'CustomStyle',
]

@dataclass
class GameConfig:
    max_moves: int
    mode: GameMode
    banned_words: List[str] = None
    restricted_letters: List[str] = None
    time_limit: int = None
    min_word_length: int = 3        # Add this
    max_word_length: int = 15       # Add this
    allow_proper_nouns: bool = False # Add this
    challenge_constraints: bool = False # Add this

#Game configuration constants
DEFAULT_CONFIG = {
    'BEGINNER_MAX_MOVES': 10,
    'ADVANCED_MAX_MOVES': 15,
    'CHALLENGE_MAX_MOVES': 20,
    'DEFAULT_TIME_LIMIT': 300,  # 5 minutes in seconds
    'MIN_WORD_LENGTH': 3,
    'MAX_WORD_LENGTH': 15,
}

#Game scoring constants
SCORING_CONFIG = {
    'BASE_SCORE': 100,
    'MOVE_PENALTY': 10,
    'TIME_BONUS_THRESHOLD': 60,  # seconds
    'TIME_BONUS_POINTS': 50,
    'DIFFICULTY_MULTIPLIERS': {
        'beginner': 1.0,
        'advanced': 1.5,
        'challenge': 2.0
    }
}

def initialize_game(
    start_word: str = None,
    target_word: str = None,
    mode: GameMode = GameMode.BEGINNER,
    **kwargs
) -> WordLadderGame:
    
    config = GameConfig(
        max_moves=DEFAULT_CONFIG[f'{mode.value.upper()}_MAX_MOVES'],
        mode=mode,
        banned_words=kwargs.get('banned_words', []),
        restricted_letters=kwargs.get('restricted_letters', []),
        time_limit=kwargs.get('time_limit', DEFAULT_CONFIG['DEFAULT_TIME_LIMIT'])
    )
    
    game = WordLadderGame()
    
    if start_word and target_word:
        if not game.initialize_game(start_word, target_word, config):
            raise ValueError("Invalid start or target word provided")
            
    return game

def calculate_final_score(
    moves_taken: int,
    time_taken: int,
    difficulty: str,
    word_length: int
) -> int:
    
    base_score = SCORING_CONFIG['BASE_SCORE'] * word_length
    
    move_penalty = moves_taken * SCORING_CONFIG['MOVE_PENALTY']
    
    time_bonus = 0
    if time_taken < SCORING_CONFIG['TIME_BONUS_THRESHOLD']:
        time_bonus = SCORING_CONFIG['TIME_BONUS_POINTS']
    
    difficulty_multiplier = SCORING_CONFIG['DIFFICULTY_MULTIPLIERS'][difficulty]
    
    final_score = (base_score - move_penalty + time_bonus) * difficulty_multiplier
    
    return max(0, int(final_score))

def validate_game_config(config: GameConfig) -> bool:
    try:
        if config.max_moves <= 0:
            return False
            
        if config.time_limit is not None and config.time_limit <= 0:
            return False
            
        if config.banned_words:
            if not all(isinstance(word, str) and word.isalpha() for word in config.banned_words):
                return False
                
        if config.restricted_letters:
            if not all(len(letter) == 1 and letter.isalpha() for letter in config.restricted_letters):
                return False
                
        return True
        
    except Exception:
        return False
    
#Optional: Debug mode configuration
DEBUG_MODE = False

def set_debug_mode(enabled: bool = True) -> None:
    global DEBUG_MODE
    DEBUG_MODE = enabled

