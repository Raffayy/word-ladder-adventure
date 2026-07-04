# Word Ladder Adventure

## Overview
Word Ladder Adventure is an interactive educational game built with Python and the Kivy framework, designed to teach users about search algorithms (A*, Uniform Cost Search, and Breadth-First Search) through a word transformation challenge. Players transform a starting word into a target word by changing one letter at a time, ensuring each intermediate word is valid and exists in a predefined dictionary. The game features multiple difficulty levels, AI-powered hints, graph visualization of word transformations, and performance comparison of search algorithms.

This project is ideal for students learning AI, graph theory, and search algorithms, as well as game enthusiasts and developers exploring Kivy for cross-platform UI development.

## Features
- **Multiple Game Modes**: Beginner, Advanced, and Challenge, with predefined word pairs.
- **AI Hints**: Use A*, Uniform Cost Search, or Breadth-First Search to get suggestions for the next word.
- **Graph Visualization**: Display word connections (nodes and edges) in a scrollable area using Kivy or a fallback text-based approach.
- **Algorithm Comparison**: Compare the performance of A*, UCS, and BFS for educational purposes.
- **Scoring System**: Track score based on word length, moves, and time bonuses (up to 5 minutes).
- **Cross-Platform UI**: Built with Kivy for Windows, macOS, Linux, and potentially mobile devices.

## Prerequisites
- Python 3.13.2 or later
- Kivy 2.3.1 and its dependencies
- NetworkX for graph operations
- Kivy Garden (optional for advanced graph visualization)

