#Version and metadata information
__version__ = '1.0.0'
__author__ = 'Raffay and Usama'
__description__ = 'Word Ladder Adventure Game with AI-powered hint system'

#Import core components from subpackages
from .game import (
    WordLadderGame,
    GameMode,
    GameState,
    GameConfig,
    WordLadderGUI
)

from .algorithms import (
    AStarSearch,
    UniformCostSearch,
    BreadthFirstSearch,
    SearchFactory,
    HeuristicFactory
)


from .utils import (
    DictionaryHandler,
    validate_word,
    calculate_word_distance
)

#Define package exports
__all__ = [ 
    'WordLadderGame',
    'GameMode',
    'GameState',
    'GameConfig',
    'WordLadderGUI',
    'AStarSearch',
    'UniformCostSearch',
    'BreadthFirstSearch',
    'SearchFactory',
    'HeuristicFactory',
    'DictionaryHandler',
    'validate_word',
    'calculate_word_distance',
    'initialize_game',
    'run_game'
]

#Import required standard libraries
import os
import logging
from typing import Optional, Dict

#Setup basic logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def initialize_game(config: Optional[Dict] = None) -> WordLadderGame:
    """
    Initialize a new Word Ladder game with optional configuration.
    
    Args:
        config: Optional configuration dictionary
        
    Returns:
        WordLadderGame: Initialized game instance
    """
    try:
        #Create default configuration if none provided
        if config is None:
            config = {
                'mode': GameMode.BEGINNER,
                'max_moves': 10,
                'dictionary_path': os.path.join('resources', 'dictionary.txt')
            }
            
        #Initialize game components
        game = WordLadderGame()
        
        #Log initialization
        logger.info(f"Game initialized with mode: {config.get('mode', GameMode.BEGINNER)}")
        
        return game
        
    except Exception as e:
        logger.error(f"Error initializing game: {str(e)}")
        raise

def run_game(gui: bool = True) -> None:
    """
    Run the Word Ladder game.
    
    Args:
        gui: Boolean indicating whether to run GUI version
    """
    try:
        if gui:
            #Initialize and run GUI version
            import tkinter as tk
            root = tk.Tk()
            app = WordLadderGUI(root)
            app.run()
        else:
            #Initialize and run console version

            raise NotImplementedError("Console version not implemented")
            
    except Exception as e:
        logger.error(f"Error running game: {str(e)}")
        raise

#Environment setup and validation
def validate_environment() -> bool:
    """
    Validate the runtime environment and dependencies.
    
    Returns:
        bool: True if environment is valid, False otherwise
    """
    try:
        #Check for required directories
        required_dirs = ['resources']
        for directory in required_dirs:
            if not os.path.exists(directory):
                os.makedirs(directory)
        
        #Check for dictionary file
        dict_path = os.path.join('resources', 'dictionary.txt')
        if not os.path.exists(dict_path):
            logger.warning(f"Dictionary file not found at {dict_path}")
            return False
            
        return True
        
    except Exception as e:
        logger.error(f"Environment validation failed: {str(e)}")
        return False
    
#Performance monitoring setup
def setup_performance_monitoring(enabled: bool = True) -> None:
    """
    Configure performance monitoring for the game.
    
    Args:
        enabled: Boolean indicating whether to enable monitoring
    """
    if enabled:
        #Set up performance loggers
        perf_logger = logging.getLogger('word_ladder.performance')
        perf_logger.setLevel(logging.INFO)
        
        #Add performance monitoring handlers
        handler = logging.FileHandler('game_performance.log')
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        perf_logger.addHandler(handler)

#Initialize environment when module is imported
if validate_environment():
    logger.info("Environment validated successfully")
    setup_performance_monitoring()
else:
    logger.warning("Environment validation failed")

#Main entry point
if __name__ == '__main__':
    try:
        run_game(gui=True)
    except Exception as e:
        logger.error(f"Game execution failed: {str(e)}")


 