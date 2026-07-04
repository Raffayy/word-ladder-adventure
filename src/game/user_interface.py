from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.animation import Animation
from kivy.properties import StringProperty, NumericProperty, ListProperty, ObjectProperty
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Line
from kivy.metrics import dp
from kivy.lang import Builder
from kivy.uix.scrollview import ScrollView
from kivy.uix.dropdown import DropDown
import time
import random
import logging
from typing import List, Optional, Dict, Tuple
# Import our game logic
from src.game.game_logic import WordLadderGame, GameMode, GameConfig, GameState

# Try to import kivy.garden.graph, use fallback if it fails
try:
    from kivy.garden.graph import Graph, MeshLinePlot  # For graph visualization
    GARDEN_GRAPH_AVAILABLE = True
except ImportError:
    logger = logging.getLogger(__name__)
    logger.warning("kivy.garden.graph not available, using fallback visualization")
    GARDEN_GRAPH_AVAILABLE = False

# Set up logging for debugging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Set window size
Window.size = (400, 700)

# Define the KV language string for our UI styling
kv_string = '''
#:import utils kivy.utils

<RoundedButton@Button>:
    background_color: 0, 0, 0, 0
    background_normal: ''
    back_color: utils.get_color_from_hex('#4C6FFF')
    border_radius: dp(10)
    font_name: 'Roboto'
    font_size: dp(18)
    bold: True
    canvas.before:
        Color:
            rgba: self.back_color if self.back_color and self.state == 'normal' else [c*0.8 for c in self.back_color] if self.back_color else [0.3, 0.3, 0.3, 1]
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(10), dp(10), dp(10), dp(10)]  # Use a list of numeric values

<LetterTile>:
    size_hint: None, None
    size: dp(60), dp(60)
    bg_color: [1, 1, 1, 1]
    text_color: [0.1, 0.1, 0.1, 1]
    canvas.before:
        Color:
            rgba: self.bg_color
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(10), dp(10), dp(10), dp(10)]
    Label:
        pos: root.pos
        size: root.size
        text: root.letter
        font_size: dp(24)
        font_name: 'Roboto-Bold'
        color: root.text_color

<WordRow>:
    orientation: 'horizontal'
    spacing: dp(5)
    size_hint: 1, None
    height: dp(70)
    
<TitleBar>:
    orientation: 'horizontal'
    size_hint: 1, None
    height: dp(60)
    canvas.before:
        Color:
            rgba: utils.get_color_from_hex('#4C6FFF')
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: 'Word Ladder'
        font_size: dp(24)
        font_name: 'Roboto-Bold'
        color: 1, 1, 1, 1

<GameScreen>:
    orientation: 'vertical'
    spacing: dp(10)
    padding: dp(15)
    canvas.before:
        Color:
            rgba: utils.get_color_from_hex('#F5F5F5')
        Rectangle:
            pos: self.pos
            size: self.size

    TitleBar:
        id: title_bar
    
    BoxLayout:
        orientation: 'horizontal'
        size_hint: 1, None
        height: dp(40)
        
        Label:
            id: score_label
            text: 'Score: 0'
            font_size: dp(18)
            color: utils.get_color_from_hex('#333333')
            halign: 'left'
            
        Label:
            id: timer_label
            text: '00:00'
            font_size: dp(18)
            color: utils.get_color_from_hex('#333333')
            halign: 'right'
    
    ScrollView:
        id: word_ladder_scroll
        size_hint: 1, 0.3  # Reduced to make room for graph
        do_scroll_x: False
        
        BoxLayout:
            id: word_ladder
            orientation: 'vertical'
            spacing: dp(10)
            size_hint_y: None
            height: self.minimum_height
    
    ScrollView:
        id: graph_scroll
        size_hint: 1, 0.4  # Increased to ensure graph has more space
        do_scroll_x: False
        do_scroll_y: True  # Ensure vertical scrolling is enabled
        
        BoxLayout:
            id: graph_view
            orientation: 'vertical'
            spacing: dp(5)
            size_hint_y: None
            height: self.minimum_height
            
    BoxLayout:
        orientation: 'horizontal'
        size_hint: 1, None
        height: dp(50)
        spacing: dp(10)
        
        TextInput:
            id: word_input
            hint_text: 'Enter your word'
            font_size: dp(18)
            multiline: False
            size_hint: 0.5, 1
            padding: dp(10)
            background_color: utils.get_color_from_hex('#FFFFFF')
            foreground_color: utils.get_color_from_hex('#333333')
        
        RoundedButton:
            text: 'Submit'
            size_hint: 0.2, 1
            back_color: utils.get_color_from_hex('#4C6FFF')
            on_release: root.submit_move()
        
        RoundedButton:
            id: hint_button
            text: 'Get Hint'
            size_hint: 0.3, 1
            back_color: utils.get_color_from_hex('#FFB300')
            on_release: root.show_hint_menu()
    
    BoxLayout:
        orientation: 'horizontal'
        size_hint: 1, None
        height: dp(50)
        spacing: dp(10)
        
        RoundedButton:
            text: 'New Game'
            size_hint: 0.5, 1
            back_color: utils.get_color_from_hex('#00C853')
            on_release: root.show_new_game_popup()
        
        RoundedButton:
            text: 'Compare Algorithms'
            size_hint: 0.5, 1
            back_color: utils.get_color_from_hex('#FF6F00')
            on_release: root.show_algorithm_comparison()

<NewGamePopup>:
    title: 'New Game'
    size_hint: 0.9, 0.6
    auto_dismiss: False
    
    BoxLayout:
        orientation: 'vertical'
        spacing: dp(15)
        padding: dp(15)
        
        Label:
            text: 'Enter start and target words'
            font_size: dp(18)
            size_hint: 1, None
            height: dp(30)
            
        TextInput:
            id: start_word
            hint_text: 'Start Word'
            multiline: False
            size_hint: 1, None
            height: dp(50)
            
        TextInput:
            id: target_word
            hint_text: 'Target Word'
            multiline: False
            size_hint: 1, None
            height: dp(50)
            
        Label:
            text: 'Game Mode'
            font_size: dp(18)
            size_hint: 1, None
            height: dp(30)
            
        GridLayout:
            cols: 3
            size_hint: 1, None
            height: dp(50)
            
            ToggleButton:
                id: beginner_mode
                text: 'Beginner'
                group: 'game_mode'
                state: 'down'
                
            ToggleButton:
                id: advanced_mode
                text: 'Advanced'
                group: 'game_mode'
                
            ToggleButton:
                id: challenge_mode
                text: 'Challenge'
                group: 'game_mode'
                
        BoxLayout:
            orientation: 'horizontal'
            size_hint: 1, None
            height: dp(50)
            spacing: dp(10)
            
            RoundedButton:
                text: 'Random Challenge'
                back_color: utils.get_color_from_hex('#FFB300')
                on_release: root.random_challenge()
                
            RoundedButton:
                text: 'Cancel'
                back_color: utils.get_color_from_hex('#FF4B4B')
                on_release: root.dismiss()
                
            RoundedButton:
                text: 'Start'
                back_color: utils.get_color_from_hex('#00C853')
                on_release: root.start_game()

<HintMenu@Popup>:
    title: 'Select Hint Algorithm'
    size_hint: 0.8, 0.4
    auto_dismiss: False
    
    BoxLayout:
        orientation: 'vertical'
        spacing: dp(10)
        padding: dp(10)
        
        RoundedButton:
            text: 'A* Search'
            back_color: utils.get_color_from_hex('#4C6FFF')
            on_release: root.select_algorithm('a_star')
            
        RoundedButton:
            text: 'Uniform Cost Search'
            back_color: utils.get_color_from_hex('#00C853')
            on_release: root.select_algorithm('ucs')
            
        RoundedButton:
            text: 'Breadth-First Search'
            back_color: utils.get_color_from_hex('#FFB300')
            on_release: root.select_algorithm('bfs')

<AlgorithmComparisonPopup@Popup>:
    title: 'Algorithm Comparison'
    size_hint: 0.9, 0.6
    auto_dismiss: False
    
    ScrollView:
        size_hint: 1, 1
        do_scroll_x: False
        
        BoxLayout:
            id: comparison_content
            orientation: 'vertical'
            spacing: dp(10)
            size_hint_y: None
            height: self.minimum_height
'''

# Load the KV string
Builder.load_string(kv_string)

class LetterTile(BoxLayout):
    """Individual letter tile with animation capabilities"""
    letter = StringProperty("")
    bg_color = ListProperty([1, 1, 1, 1])  # White background by default
    text_color = ListProperty([0.1, 0.1, 0.1, 1])  # Dark text by default
    
    def __init__(self, letter: str, **kwargs):
        super(LetterTile, self).__init__(**kwargs)
        self.letter = letter.upper()
    
    def highlight(self, color: List[float]):
        """Animate highlight of the tile"""
        anim = Animation(bg_color=color, duration=0.3)
        anim.start(self)

class WordRow(BoxLayout):
    """Row of letter tiles forming a word"""
    
    def __init__(self, word: str, **kwargs):
        super(WordRow, self).__init__(**kwargs)
        self.word = word
        self.tiles = []
        self._create_tiles()
    
    def _create_tiles(self):
        """Create letter tiles for the word"""
        for letter in self.word:
            tile = LetterTile(letter)
            self.tiles.append(tile)
            self.add_widget(tile)
    
    def highlight_differences(self, other_row: 'WordRow'):
        """Highlight different letters between rows"""
        for tile1, tile2 in zip(self.tiles, other_row.tiles):
            if tile1.letter.lower() != tile2.letter.lower():
                # Amber highlight color
                tile1.highlight([1.0, 0.7, 0.2, 1.0])

class TitleBar(BoxLayout):
    """Custom title bar for the app"""
    pass

class NewGamePopup(Popup):
    """Popup for starting a new game"""
    
    def __init__(self, game_screen, **kwargs):
        super(NewGamePopup, self).__init__(**kwargs)
        self.game_screen = game_screen
    
    def start_game(self):
        """Start a new game with the entered parameters or predefined pair"""
        start_word = self.ids.start_word.text.strip().lower()
        target_word = self.ids.target_word.text.strip().lower()
        
        # Determine selected game mode
        game_mode = GameMode.BEGINNER
        if self.ids.advanced_mode.state == 'down':
            game_mode = GameMode.ADVANCED
        elif self.ids.challenge_mode.state == 'down':
            game_mode = GameMode.CHALLENGE
        
        if not start_word or not target_word:
            # Use a random predefined pair if no custom words provided
            predefined_pairs = self.game_screen.game.get_difficulty_words(game_mode)
            if predefined_pairs:
                start_word, target_word = random.choice(predefined_pairs)
                self.ids.start_word.text = start_word
                self.ids.target_word.text = target_word
        
        # Initialize game
        self.game_screen.start_new_game(start_word, target_word, game_mode)
        self.dismiss()
    
    def random_challenge(self):
        """Set random predefined words based on selected game mode and update UI"""
        game_mode = GameMode.BEGINNER
        if self.ids.advanced_mode.state == 'down':
            game_mode = GameMode.ADVANCED
        elif self.ids.challenge_mode.state == 'down':
            game_mode = GameMode.CHALLENGE
        
        predefined_pairs = self.game_screen.game.get_difficulty_words(game_mode)
        if predefined_pairs:
            start_word, target_word = random.choice(predefined_pairs)
            self.ids.start_word.text = start_word
            self.ids.target_word.text = target_word
        
        # Update the game mode toggle button to match the selected pair's mode
        if game_mode == GameMode.BEGINNER:
            self.ids.beginner_mode.state = 'down'
            self.ids.advanced_mode.state = 'normal'
            self.ids.challenge_mode.state = 'normal'
        elif game_mode == GameMode.ADVANCED:
            self.ids.beginner_mode.state = 'normal'
            self.ids.advanced_mode.state = 'down'
            self.ids.challenge_mode.state = 'normal'
        elif game_mode == GameMode.CHALLENGE:
            self.ids.beginner_mode.state = 'normal'
            self.ids.advanced_mode.state = 'normal'
            self.ids.challenge_mode.state = 'down'

class GraphNode(Label):  # Simplified to Label for performance
    """Node for graph visualization"""
    word = StringProperty("")
    
    def __init__(self, word: str, **kwargs):
        super(GraphNode, self).__init__(**kwargs)
        self.word = word
        self.size_hint = (None, None)
        self.size = (dp(50), dp(50))
        self.halign = 'center'
        self.valign = 'middle'
        self.font_size = dp(12)
        self.color = [1, 1, 1, 1]
        with self.canvas.before:
            Color(rgba=[0.2, 0.6, 0.9, 1])  # Blue for nodes
            Rectangle(pos=self.pos, size=self.size)

class HintMenu(Popup):
    """Popup for selecting hint algorithm"""
    
    def __init__(self, game_screen, **kwargs):
        super(HintMenu, self).__init__(**kwargs)
        self.game_screen = game_screen
    
    def select_algorithm(self, algorithm_name):
        hint, message = self.game_screen.get_hint(algorithm_name)
        if hint:
            self.game_screen.show_hint_popup(hint)
        else:
            self.game_screen.show_error(message)
        self.dismiss()

class AlgorithmComparisonPopup(Popup):
    """Popup for displaying algorithm comparison results"""
    pass  # Let KV handle the structure

class GameScreen(BoxLayout):
    """Main game screen"""
    
    def __init__(self, **kwargs):
        super(GameScreen, self).__init__(**kwargs)
        self.game = WordLadderGame()
        self.word_rows = []
        self.start_time = 0
        self.timer_event = None
        self.selected_algorithm = 'a_star'  # Default algorithm for hints
    
    def show_new_game_popup(self):
        """Show popup for starting a new game"""
        popup = NewGamePopup(self)
        popup.open()
    
    def start_new_game(self, start_word: str, target_word: str, game_mode: GameMode):
        """Start a new game with the given parameters"""
        # Create game configuration
        config = GameConfig(
            max_moves=20,
            mode=game_mode,
            banned_words=[],
            restricted_letters=[],
            time_limit=300  # 5 minutes time limit for bonus
        )
        
        # Initialize game
        if self.game.initialize_game(start_word, target_word, config):
            # Clear existing word ladder and graph
            self.ids.word_ladder.clear_widgets()
            self.ids.graph_view.clear_widgets()
            self.word_rows = []
            
            # Add initial word
            self.add_word_row(start_word)
            
            # Reset score and timer
            self.ids.score_label.text = 'Score: 0'
            self.start_time = time.time()
            if self.timer_event:
                self.timer_event.cancel()
            self.timer_event = Clock.schedule_interval(self.update_timer, 5)  # Update every 5 seconds for performance
            
            # Enable input
            self.ids.word_input.text = ''
            self.ids.word_input.disabled = False
            self.ids.word_input.focus = True
            
            # Update graph visualization
            self.update_graph_visualization()
        else:
            self.show_error("Invalid words. Please try again.")
    
    def add_word_row(self, word: str):
        """Add a word row to the ladder"""
        row = WordRow(word)
        self.ids.word_ladder.add_widget(row)
        self.word_rows.append(row)
        
        # Highlight differences with previous row
        if len(self.word_rows) > 1:
            row.highlight_differences(self.word_rows[-2])
        
        # Scroll to the bottom
        Clock.schedule_once(lambda dt: setattr(self.ids.word_ladder_scroll, 'scroll_y', 0), 0.1)
    
    def submit_move(self):
        """Process player's move"""
        new_word = self.ids.word_input.text.strip().lower()
        
        if not new_word:
            self.show_error("Please enter a word")
            return
        
        success, message = self.game.make_move(new_word)
        
        if success:
            # Add new word to ladder
            self.add_word_row(new_word)
            
            # Update score
            state = self.game.get_game_state()
            self.ids.score_label.text = f"Score: {state['score']}"
            
            # Clear input
            self.ids.word_input.text = ''
            
            # Update graph visualization (conditionally, e.g., every 5 moves or on completion)
            if len(self.game.move_history) % 5 == 0 or self.game.current_state in [GameState.COMPLETED, GameState.FAILED]:
                self.update_graph_visualization()
            
            # Check game completion
            if self.game.current_state == GameState.COMPLETED:
                self.show_completion_popup()
                if self.timer_event:
                    self.timer_event.cancel()
            elif self.game.current_state == GameState.FAILED:
                self.show_game_over_popup()
                if self.timer_event:
                    self.timer_event.cancel()
        else:
            self.show_error(message)
    
    def show_hint_menu(self):
        """Show menu to select hint algorithm"""
        popup = HintMenu(self)
        popup.open()
    
    def get_hint(self, algorithm_name: str):
        """Get AI hint for the next move using the specified algorithm"""
        if self.game.current_state != GameState.IN_PROGRESS:
            return None, "No active game in progress"
        
        hint, message = self.game.get_hint(algorithm_name)
        return hint, message
    
    def update_timer(self, dt):
        """Update the timer display"""
        if self.game.current_state == GameState.IN_PROGRESS:
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.ids.timer_label.text = f"{minutes:02d}:{seconds:02d}"
    
    def show_error(self, message: str):
        """Show error message popup"""
        popup = Popup(
            title='Error',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()
        
        # Auto-dismiss after 2 seconds
        Clock.schedule_once(popup.dismiss, 2)
    
    def show_hint_popup(self, hint: str):
        """Show hint popup"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(
            text=f"Try this word: {hint}",
            font_size=dp(18)
        ))
        button = Button(
            text="Got it!",
            size_hint=(1, None),
            height=dp(50)
        )
        content.add_widget(button)
        
        popup = Popup(
            title='Hint',
            content=content,
            size_hint=(0.8, 0.4),
            auto_dismiss=False
        )
        
        button.bind(on_release=popup.dismiss)
        popup.open()
    
    def show_completion_popup(self):
        """Show game completion popup"""
        state = self.game.get_game_state()
        time_taken = int(time.time() - self.start_time)
        
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(
            text="Congratulations!",
            font_size=dp(24),
            size_hint=(1, None),
            height=dp(40)
        ))
        content.add_widget(Label(
            text="You've completed the word ladder!",
            font_size=dp(16),
            size_hint=(1, None),
            height=dp(30)
        ))
        content.add_widget(Label(
            text=f"Final Score: {state['score']}",
            font_size=dp(18),
            size_hint=(1, None),
            height=dp(30)
        ))
        content.add_widget(Label(
            text=f"Moves Used: {len(state['move_history']) - 1}",
            font_size=dp(16),
            size_hint=(1, None),
            height=dp(30)
        ))
        content.add_widget(Label(
            text=f"Time Taken: {time_taken // 60:02d}:{time_taken % 60:02d}",
            font_size=dp(16),
            size_hint=(1, None),
            height=dp(30)
        ))
        
        button = Button(
            text="New Game",
            size_hint=(1, None),
            height=dp(50)
        )
        content.add_widget(button)
        
        popup = Popup(
            title='Game Completed',
            content=content,
            size_hint=(0.9, 0.6),
            auto_dismiss=False
        )
        
        button.bind(on_release=lambda x: self.close_popup_and_new_game(popup))
        popup.open()
    
    def show_game_over_popup(self):
        """Show game over popup"""
        state = self.game.get_game_state()
        time_taken = int(time.time() - self.start_time)
        
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(
            text="Game Over",
            font_size=dp(24),
            size_hint=(1, None),
            height=dp(40)
        ))
        content.add_widget(Label(
            text="You've run out of moves!",
            font_size=dp(16),
            size_hint=(1, None),
            height=dp(30)
        ))
        content.add_widget(Label(
            text=f"Target word was: {self.game.target_word}",
            font_size=dp(18),
            size_hint=(1, None),
            height=dp(30)
        ))
        content.add_widget(Label(
            text=f"Final Score: {state['score']}",
            font_size=dp(16),
            size_hint=(1, None),
            height=dp(30)
        ))
        content.add_widget(Label(
            text=f"Time Taken: {time_taken // 60:02d}:{time_taken % 60:02d}",
            font_size=dp(16),
            size_hint=(1, None),
            height=dp(30)
        ))
        
        button = Button(
            text="Try Again",
            size_hint=(1, None),
            height=dp(50)
        )
        content.add_widget(button)
        
        popup = Popup(
            title='Game Over',
            content=content,
            size_hint=(0.9, 0.6),
            auto_dismiss=False
        )
        
        button.bind(on_release=lambda x: self.close_popup_and_new_game(popup))
        popup.open()
    
    def close_popup_and_new_game(self, popup):
        """Close popup and show new game popup"""
        popup.dismiss()
        self.show_new_game_popup()

    def update_graph_visualization(self):
        """Update the graph visualization based on current game state"""
        try:
            graph_data = self.game.get_graph_visualization_data()
            self.ids.graph_view.clear_widgets()
            
            logger.debug(f"Graph data: nodes={graph_data['nodes']}, edges={graph_data['edges']}")
            
            if not graph_data['nodes']:
                logger.warning("No nodes available for graph visualization")
                self.ids.graph_view.add_widget(Label(text="No graph data available", size_hint=(1, None), height=dp(50)))
                return
            
            # Use fallback visualization if kivy.garden.graph is not available
            if not GARDEN_GRAPH_AVAILABLE:
                self._render_fallback_graph(graph_data)
                return
            
            # Use kivy.garden.graph for advanced visualization
            graph = Graph(xlabel='Words', ylabel='Connections', 
                         x_ticks_major=1, y_ticks_major=1,
                         x_grid_label=False, y_grid_label=False,
                         padding=dp(10), x_grid=False, y_grid=False,
                         size_hint=(1, None), height=dp(300))  # Increased height for visibility
            
            # Add nodes in a vertical layout
            plot_points = []
            node_positions = {}
            for i, node in enumerate(graph_data['nodes']):
                node_positions[node] = (0, i * 50)  # Vertical layout (x=0, y=i*50)
                plot_points.append((0, i * 50))
            
            # Add nodes with labels
            for node, pos in node_positions.items():
                label = Label(text=node, pos=(pos[0] - dp(25), pos[1] - dp(25)), size=(dp(50), dp(50)),
                             color=[1, 1, 1, 1], font_size=dp(12))
                graph.add_widget(label)
            
            # Add edges as lines
            if graph_data['edges']:
                plot_lines = MeshLinePlot(color=[0, 0, 1, 1])  # Blue lines
                edge_points = []
                for src, tgt in graph_data['edges']:
                    if src in node_positions and tgt in node_positions:
                        src_pos = node_positions[src]
                        tgt_pos = node_positions[tgt]
                        edge_points.extend([src_pos, tgt_pos])
                plot_lines.points = edge_points
                graph.add_plot(plot_lines)
            else:
                logger.warning("No edges available for graph visualization")
                self._render_fallback_graph(graph_data)  # Fallback if no edges
            
            self.ids.graph_view.add_widget(graph)
            self.ids.graph_view.height = dp(350)  # Ensure enough height for the graph and labels
            
        except Exception as e:
            logger.error(f"Error in update_graph_visualization: {str(e)}")
            self._render_fallback_graph(graph_data)

    def _render_fallback_graph(self, graph_data):
        """Render a simple fallback graph using basic Kivy graphics"""
        layout = BoxLayout(orientation='vertical', size_hint=(1, None), height=dp(300))
        
        # Add nodes as labels with colored backgrounds
        for node in graph_data['nodes']:
            node_widget = BoxLayout(orientation='horizontal', size_hint=(1, None), height=dp(50), padding=dp(5))
            with node_widget.canvas.before:
                Color(rgba=[0.2, 0.6, 0.9, 1])  # Blue for nodes
                Rectangle(pos=node_widget.pos, size=node_widget.size)
            node_label = Label(text=node, color=[1, 1, 1, 1], font_size=dp(12), size_hint=(1, 1))
            node_widget.add_widget(node_label)
            layout.add_widget(node_widget)
        
        # Add edges as text or simple lines
        if graph_data['edges']:
            edges_text = Label(text=f"Edges: {', '.join([f'{src} → {tgt}' for src, tgt in graph_data['edges']])}",
                              size_hint=(1, None), height=dp(50), color=[0, 0, 1, 1])
            layout.add_widget(edges_text)
        else:
            logger.warning("No edges available for fallback graph visualization")
            no_edges_label = Label(text="No connections between words", size_hint=(1, None), height=dp(50), color=[1, 0, 0, 1])
            layout.add_widget(no_edges_label)
        
        self.ids.graph_view.add_widget(layout)
        self.ids.graph_view.height = dp(350)  # Ensure enough height for the fallback layout

    def show_algorithm_comparison(self):
        """Show comparison of algorithm performance"""
        comparison = self.game.get_algorithm_comparison()
        
        # Get the comparison_content BoxLayout from the popup (defined in KV)
        popup = AlgorithmComparisonPopup(
            title='Algorithm Comparison',
            size_hint=(0.9, 0.6),
            auto_dismiss=False
        )
        
        # Clear existing content and add new comparison data
        comparison_content = popup.ids.comparison_content
        comparison_content.clear_widgets()
        
        for algo, metrics in comparison.items():
            comparison_content.add_widget(Label(
                text=f"{algo}: Path Length={metrics['path_length']}, "
                     f"Nodes Expanded={metrics['nodes_expanded']}, "
                     f"Time={metrics['execution_time']:.3f}s",
                font_size=dp(16),
                color=(0.1, 0.1, 0.1, 1),
                size_hint_y=None,
                height=dp(30)
            ))
        
        # Add close button
        close_button = Button(
            text="Close",
            size_hint=(1, None),
            height=dp(50)
        )
        comparison_content.add_widget(close_button)
        
        # Bind close button to dismiss the popup
        close_button.bind(on_release=popup.dismiss)
        popup.open()

class HelpScreen(Screen):
    """Screen for displaying help information"""
    
    def __init__(self, **kwargs):
        super(HelpScreen, self).__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # Title
        title_bar = TitleBar()
        title_label = Label(
            text='How to Play',
            font_size=dp(24),
            font_name='Roboto-Bold',
            color=(1, 1, 1, 1)
        )
        title_bar.add_widget(title_label)
        self.layout.add_widget(title_bar)
        
        # Help content
        help_text = """
Word Ladder Adventure

1. Choose a game mode:
   - Beginner: Simple transformations
   - Advanced: Longer, complex paths
   - Challenge: Additional restrictions

2. Enter start and target words or use 'Random Challenge' for predefined pairs
3. Transform one word into another by:
   - Changing one letter at a time
   - Making sure each word is valid
   - Using as few moves as possible

4. Use hints when needed (select algorithm):
   - A* Search: Optimal pathfinding using heuristics
   - Uniform Cost Search: Finds shortest path with consistent costs
   - Breadth-First Search: Explores level by level

5. View graph visualization of words and transformations

Scoring:
- Based on word length
- Penalties for moves taken
- Bonuses for quick solutions
        """
        
        help_content = ScrollView()
        help_label = Label(
            text=help_text,
            font_size=dp(16),
            color=(0.1, 0.1, 0.1, 1),
            size_hint_y=None,
            text_size=(Window.width - dp(40), None),
            halign='left',
            valign='top'
        )
        help_label.bind(texture_size=help_label.setter('size'))
        help_content.add_widget(help_label)
        self.layout.add_widget(help_content)
        
        # Back button
        back_button = Button(
            text='Back to Game',
            size_hint=(1, None),
            height=dp(50)
        )
        back_button.bind(on_release=self.go_back)
        self.layout.add_widget(back_button)
        
        self.add_widget(self.layout)
    
    def go_back(self, instance):
        """Return to the game screen"""
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'game'

class AboutScreen(Screen):
    """Screen for displaying information about the game"""
    
    def __init__(self, **kwargs):
        super(AboutScreen, self).__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # Title
        title_bar = TitleBar()
        title_label = Label(
            text='About',
            font_size=dp(24),
            font_name='Roboto-Bold',
            color=(1, 1, 1, 1)
        )
        title_bar.add_widget(title_label)
        self.layout.add_widget(title_bar)
        
        # About content
        about_text = """
Word Ladder Adventure v1.0

A game-based implementation using search algorithms
where players transform words one letter at a time.

Features:
- Multiple game modes with predefined challenges
- AI-powered hint system using 3 algorithms (A*, UCS, BFS)
- Interactive UI with graph visualization
- Score tracking, timing, and time bonuses
- Algorithm comparison for educational purposes

Created as part of Applied AI Course

© 2024
        """
        
        about_content = ScrollView()
        about_label = Label(
            text=about_text,
            font_size=dp(16),
            color=(0.1, 0.1, 0.1, 1),
            size_hint_y=None,
            text_size=(Window.width - dp(40), None),
            halign='left',
            valign='top'
        )
        about_label.bind(texture_size=about_label.setter('size'))
        about_content.add_widget(about_label)
        self.layout.add_widget(about_content)
        
        # Back button
        back_button = Button(
            text='Back to Game',
            size_hint=(1, None),
            height=dp(50)
        )
        back_button.bind(on_release=self.go_back)
        self.layout.add_widget(back_button)
        
        self.add_widget(self.layout)
    
    def go_back(self, instance):
        """Return to the game screen"""
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'game'

class MainGameScreen(Screen):
    """Main game screen wrapper"""
    
    def __init__(self, **kwargs):
        super(MainGameScreen, self).__init__(**kwargs)
        game_screen = GameScreen()
        
        # Add menu bar
        menu_bar = BoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(50),
            padding=dp(5)
        )
        
        help_button = Button(
            text='Help',
            size_hint=(0.5, 1),
            background_color=(0, 0, 0, 0)
        )
        help_button.bind(on_release=self.show_help)
        
        about_button = Button(
            text='About',
            size_hint=(0.5, 1),
            background_color=(0, 0, 0, 0)
        )
        about_button.bind(on_release=self.show_about)
        
        menu_bar.add_widget(help_button)
        menu_bar.add_widget(about_button)
        
        # Layout
        layout = BoxLayout(orientation='vertical')
        layout.add_widget(game_screen)
        layout.add_widget(menu_bar)
        
        self.add_widget(layout)
        self.game_screen = game_screen
    
    def show_help(self, instance):
        """Show help screen"""
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'help'
    
    def show_about(self, instance):
        """Show about screen"""
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'about'

class WordLadderApp(App):
    """Main application class"""
    
    def build(self):
        # Create screen manager
        sm = ScreenManager()
        
        # Add screens
        sm.add_widget(MainGameScreen(name='game'))
        sm.add_widget(HelpScreen(name='help'))
        sm.add_widget(AboutScreen(name='about'))
        
        return sm

if __name__ == '__main__':
    WordLadderApp().run()