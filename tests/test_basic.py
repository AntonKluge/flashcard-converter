"""Basic tests to ensure the package imports correctly."""


def test_import_models():
    """Test that models can be imported."""
    from flashcard_converter.models import Flashcard, FlashcardDeck

    assert Flashcard is not None
    assert FlashcardDeck is not None


def test_import_cli():
    """Test that CLI can be imported."""
    from flashcard_converter.cli import cli

    assert cli is not None


def test_flashcard_creation():
    """Test basic flashcard creation."""
    from flashcard_converter.models import Flashcard

    card = Flashcard(question="What is 2+2?", answer="4", tags=["math", "basic"], arguments={})

    assert card.question == "What is 2+2?"
    assert card.answer == "4"
    assert card.tags == ["math", "basic"]
    assert card.arguments == {}


def test_flashcard_deck_creation():
    """Test basic flashcard deck creation."""
    from flashcard_converter.models import Flashcard, FlashcardDeck

    card = Flashcard("Q", "A", [], {})
    deck = FlashcardDeck("Test Deck", [card], "/test/path")

    assert deck.title == "Test Deck"
    assert len(deck.flashcards) == 1
    assert deck.origin_path == "/test/path"
