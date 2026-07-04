# dictionary_setup.py (should be in your project root)
import os
import nltk
from nltk.corpus import words

def setup_dictionaries():
    # Create directories if they don't exist
    os.makedirs('resources', exist_ok=True)
    
    # Download NLTK words if not already downloaded
    nltk.download('words')
    
    # Get word list
    word_list = words.words()
    
    # Process all words for main dictionary
    filtered_words = [
        word.lower() for word in word_list
        if word.isalpha() and not word[0].isupper()
    ]
    
    # Save to main dictionary file
    with open('resources/dictionary.txt', 'w', encoding='utf-8') as f:
        for word in sorted(set(filtered_words)):
            f.write(f"{word}\n")
    
    print(f"Created dictionary with {len(filtered_words)} words")

if __name__ == '__main__':
    setup_dictionaries()