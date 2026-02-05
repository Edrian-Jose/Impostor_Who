"""Hardcoded word lists for Impostor Who? game."""

import random

# Each word has a list of helper clues for first-turn impostors
WORDS_WITH_HINTS = {
    "pizza": {
        "category": "Food",
        "hints": ["italian", "cheese", "round", "food", "restaurant"]
    },
    "burger": {
        "category": "Food",
        "hints": ["meat", "bun", "fast food", "grilled", "restaurant"]
    },
    "sushi": {
        "category": "Food",
        "hints": ["japanese", "fish", "rice", "food", "restaurant"]
    },
    "pasta": {
        "category": "Food",
        "hints": ["italian", "noodles", "sauce", "food", "restaurant"]
    },
    "taco": {
        "category": "Food",
        "hints": ["mexican", "shell", "meat", "food", "restaurant"]
    },
    "salad": {
        "category": "Food",
        "hints": ["vegetables", "healthy", "green", "food", "bowl"]
    },
    "steak": {
        "category": "Food",
        "hints": ["meat", "beef", "grilled", "food", "restaurant"]
    },
    "soup": {
        "category": "Food",
        "hints": ["hot", "liquid", "bowl", "food", "warm"]
    },
    "sandwich": {
        "category": "Food",
        "hints": ["bread", "lunch", "layered", "food", "handheld"]
    },
    "noodles": {
        "category": "Food",
        "hints": ["asian", "long", "bowl", "food", "pasta"]
    },
    "dog": {
        "category": "Animals",
        "hints": ["pet", "furry", "mammal", "loyal", "animal"]
    },
    "cat": {
        "category": "Animals",
        "hints": ["pet", "furry", "mammal", "independent", "animal"]
    },
    "elephant": {
        "category": "Animals",
        "hints": ["large", "trunk", "mammal", "gray", "animal"]
    },
    "tiger": {
        "category": "Animals",
        "hints": ["striped", "cat", "mammal", "wild", "animal"]
    },
    "penguin": {
        "category": "Animals",
        "hints": ["bird", "cold", "waddle", "black and white", "animal"]
    },
    "dolphin": {
        "category": "Animals",
        "hints": ["ocean", "mammal", "smart", "water", "animal"]
    },
    "eagle": {
        "category": "Animals",
        "hints": ["bird", "flying", "predator", "sky", "animal"]
    },
    "snake": {
        "category": "Animals",
        "hints": ["reptile", "slither", "long", "scales", "animal"]
    },
    "rabbit": {
        "category": "Animals",
        "hints": ["furry", "mammal", "ears", "hopping", "animal"]
    },
    "bear": {
        "category": "Animals",
        "hints": ["large", "furry", "mammal", "wild", "animal"]
    },
}


def get_random_word() -> tuple[str, str]:
    """
    Get a random word.

    Returns:
        Tuple of (category_name, word)
    """
    word = random.choice(list(WORDS_WITH_HINTS.keys()))
    category = WORDS_WITH_HINTS[word]["category"]
    return category, word


def get_helper_clue(word: str) -> str:
    """
    Get a random helper clue for a word (for first-turn impostor).

    Returns:
        A hint word that's related but doesn't reveal the secret
    """
    if word not in WORDS_WITH_HINTS:
        return "something"

    hints = WORDS_WITH_HINTS[word]["hints"]
    return random.choice(hints)


def get_all_categories() -> list[str]:
    """Get list of all available categories."""
    categories = set(data["category"] for data in WORDS_WITH_HINTS.values())
    return list(categories)
