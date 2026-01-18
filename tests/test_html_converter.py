"""Tests for HTML converter save/load functionality."""

import os
import tempfile

import pytest

from flashcard_converter.converter.html import HTMLConverter
from flashcard_converter.models.flashcard import Flashcard, FlashcardDeck


class TestHTMLConverter:
    """Test HTML converter functionality."""

    @pytest.fixture
    def sample_deck(self) -> FlashcardDeck:
        """Create a sample deck for testing."""
        flashcards = [
            Flashcard(question="What is 2+2?", answer="4", tags=["Math", "Basic"]),
            Flashcard(
                question="What are Python data types?",
                answer="int, float, str, list, dict, tuple, set, bool",
                tags=["Python", "Programming"],
            ),
            Flashcard(
                question="What is markdown?",
                answer="A **lightweight** markup language with *formatting* syntax.\n\n- Easy to read\n- Easy to write",
                tags=["Documentation"],
            ),
        ]
        return FlashcardDeck(title="Test Deck", flashcards=flashcards)

    def test_is_supported(self):
        """Test the is_supported method."""
        assert HTMLConverter().is_supported("test.html")
        assert HTMLConverter().is_supported("test.htm")
        assert not HTMLConverter().is_supported("test.md")
        assert not HTMLConverter().is_supported("test.deck")

    def test_save_deck_creates_valid_html(self, sample_deck: FlashcardDeck):
        """Test that save_deck_to creates valid HTML with proper structure."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            temp_path = f.name

        try:
            HTMLConverter().save_deck_to(sample_deck, temp_path)

            assert os.path.exists(temp_path)

            with open(temp_path, "r", encoding="utf-8") as f:
                content = f.read()

            assert "<!DOCTYPE html>" in content
            assert '<html lang="en">' in content
            assert f"<title>{sample_deck.title}</title>" in content
            assert f"<h1>{sample_deck.title}</h1>" in content

            assert "const flashcards = " in content
            assert "What is 2+2?" in content
            assert "What are Python data types?" in content

            for card in sample_deck.flashcards:
                assert card.question in content
                # For answers with newlines, they'll be JSON-encoded, so check for that
                if "\n" in card.answer:
                    import json

                    encoded_answer = json.dumps(card.answer)
                    assert encoded_answer in content
                else:
                    assert card.answer in content
                for tag in card.tags:
                    assert tag in content

        finally:
            os.unlink(temp_path)

    def test_load_deck_from_html(self, sample_deck: FlashcardDeck):
        """Test loading a deck from HTML file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            temp_path = f.name

        try:
            HTMLConverter().save_deck_to(sample_deck, temp_path)
            loaded_deck = HTMLConverter().load_deck_from(temp_path)

            assert loaded_deck.title == sample_deck.title
            assert len(loaded_deck.flashcards) == len(sample_deck.flashcards)

            for original, loaded in zip(sample_deck.flashcards, loaded_deck.flashcards):
                assert loaded.question == original.question
                assert loaded.answer == original.answer
                assert loaded.tags == original.tags

        finally:
            os.unlink(temp_path)

    def test_round_trip_consistency(self, sample_deck: FlashcardDeck):
        """Test that save/load operations preserve all data."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            temp_path = f.name

        try:
            HTMLConverter().save_deck_to(sample_deck, temp_path)
            loaded_deck = HTMLConverter().load_deck_from(temp_path)

            assert loaded_deck.equals_content(sample_deck)

        finally:
            os.unlink(temp_path)

    def test_load_missing_flashcards_data(self):
        """Test error handling when HTML doesn't contain flashcards data."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body>
    <h1>No Flashcards Here</h1>
    <script>
        // No flashcards constant
        console.log("Hello world");
    </script>
</body>
</html>"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(html_content)
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match="No flashcards data found"):
                HTMLConverter().load_deck_from(temp_path)
        finally:
            os.unlink(temp_path)

    def test_load_with_title_from_h1(self):
        """Test that title is extracted from H1 tag."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Page Title</title></head>
<body>
    <h1>Custom Deck Title</h1>
    <script>
        const flashcards = [
            {"question": "Test Q", "answer": "Test A", "tags": ["Test"]}
        ];
    </script>
</body>
</html>"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(html_content)
            temp_path = f.name

        try:
            loaded_deck = HTMLConverter().load_deck_from(temp_path)
            assert loaded_deck.title == "Custom Deck Title"
            assert len(loaded_deck.flashcards) == 1
            assert loaded_deck.flashcards[0].question == "Test Q"
        finally:
            os.unlink(temp_path)

    def test_load_fallback_title(self):
        """Test fallback title when no H1 tag is found."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Page Title</title></head>
<body>
    <div>No H1 tag here</div>
    <script>
        const flashcards = [
            {"question": "Test Q", "answer": "Test A", "tags": ["Test"]}
        ];
    </script>
</body>
</html>"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(html_content)
            temp_path = f.name

        try:
            loaded_deck = HTMLConverter().load_deck_from(temp_path)
            assert loaded_deck.title == "Flashcard Deck"
        finally:
            os.unlink(temp_path)

    def test_special_characters_and_formatting(self):
        """Test handling of special characters and markdown formatting."""
        special_deck = FlashcardDeck(
            title="Special Characters & Formatting",
            flashcards=[
                Flashcard(
                    question="What are mathematical symbols?",
                    answer="∑∏∫∂∇∞±≤≥≠≈∈∉",
                    tags=["Math", "Symbols"],
                ),
                Flashcard(
                    question="How about JSON special chars?",
                    answer="Quotes: \"hello\" and 'world'\nBackslashes: \\n \\t \\r",
                    tags=["JSON"],
                ),
                Flashcard(
                    question="What about HTML entities?",
                    answer="Less than: < Greater than: > Ampersand: &",
                    tags=["HTML"],
                ),
            ],
        )

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            temp_path = f.name

        try:
            HTMLConverter().save_deck_to(special_deck, temp_path)
            loaded_deck = HTMLConverter().load_deck_from(temp_path)

            # Verify special characters are preserved
            assert loaded_deck.equals_content(special_deck)

            # Check specific special characters
            math_card = loaded_deck.flashcards[0]
            assert "∑∏∫∂∇∞±≤≥≠≈∈∉" in math_card.answer

            json_card = loaded_deck.flashcards[1]
            assert '"hello"' in json_card.answer
            assert "'world'" in json_card.answer

            html_card = loaded_deck.flashcards[2]
            assert "< Greater than: >" in html_card.answer

        finally:
            os.unlink(temp_path)

    def test_empty_deck(self):
        """Test handling of empty decks."""
        empty_deck = FlashcardDeck(title="Empty Deck", flashcards=[])

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            temp_path = f.name

        try:
            HTMLConverter().save_deck_to(empty_deck, temp_path)
            loaded_deck = HTMLConverter().load_deck_from(temp_path)

            assert loaded_deck.title == "Empty Deck"
            assert len(loaded_deck.flashcards) == 0

        finally:
            os.unlink(temp_path)

    def test_flashcards_without_tags(self):
        """Test handling of flashcards without tags."""
        no_tags_deck = FlashcardDeck(
            title="No Tags Deck",
            flashcards=[
                Flashcard(question="Q1", answer="A1", tags=[]),
                Flashcard(question="Q2", answer="A2"),  # Default empty tags
            ],
        )

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            temp_path = f.name

        try:
            HTMLConverter().save_deck_to(no_tags_deck, temp_path)
            loaded_deck = HTMLConverter().load_deck_from(temp_path)

            assert loaded_deck.equals_content(no_tags_deck)
            for card in loaded_deck.flashcards:
                assert card.tags == []

        finally:
            os.unlink(temp_path)
