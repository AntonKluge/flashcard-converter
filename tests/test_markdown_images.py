"""
Tests for image handling in markdown converter.
"""

import base64
import os
import tempfile

import pytest

from flashcard_converter.converter.markdown import MarkdownConverter
from flashcard_converter.models.flashcard import Flashcard, FlashcardDeck, Image

_IMAGE_CONTENT = """# Test Deck

### Images

**Test question** → Image: ![]({path_format})
"""


class TestMarkdownImageHandling:
    """Test image handling in markdown converter."""

    @pytest.fixture
    def sample_image_data(self) -> str:
        """Create a minimal PNG image as base64 string."""
        # Minimal PNG: 1x1 pixel, transparent
        png_data = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
            b"\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        return base64.b64encode(png_data).decode("utf-8")

    def test_save_deck_with_images(self, sample_image_data: str):
        """Test saving a deck with images creates assets folder and saves images."""
        deck = FlashcardDeck(
            title="Test Deck with Images",
            flashcards=[
                Flashcard(
                    question="What is shown in the image?",
                    answer="This is an image: ![](test-image.png)",
                    tags=["Images"],
                    arguments={},
                    images=[Image("test-image.png", sample_image_data)],
                )
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")
            MarkdownConverter().save_deck_to(deck, md_path)

            assets_path = os.path.join(temp_dir, "assets")
            assert os.path.exists(assets_path)
            assert os.path.isdir(assets_path)

            image_files = os.listdir(assets_path)
            assert len(image_files) == 1
            assert image_files[0].endswith(".png")

            with open(md_path, "r") as f:
                content = f.read()
                assert "assets/" in content
                assert ".png" in content

    def test_load_deck_with_images(self, sample_image_data: str):
        """Test loading a deck with images from assets folder."""
        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")
            assets_path = os.path.join(temp_dir, "assets")
            os.makedirs(assets_path)

            image_filename = "test-image.png"
            image_path = os.path.join(assets_path, image_filename)
            with open(image_path, "wb") as f:
                f.write(base64.b64decode(sample_image_data))

            markdown_content = f"""# Test Deck

### Images

**What is shown in the image?** → This is an image: ![](assets/{image_filename})
"""
            with open(md_path, "w") as f:
                f.write(markdown_content)

            deck = MarkdownConverter().load_deck_from(md_path)

            assert len(deck.flashcards) == 1
            card = deck.flashcards[0]
            assert len(card.images) == 1

            image = card.images[0]
            assert image.path == f"assets/{image_filename}"
            assert image.image_data == sample_image_data

    def test_save_load_round_trip_with_images(self, sample_image_data: str):
        """Test that images survive a save/load round trip."""
        original_deck = FlashcardDeck(
            title="Round Trip Test",
            flashcards=[
                Flashcard(
                    question="Question with image",
                    answer="Answer with image: ![](original.png)",
                    tags=["Test"],
                    arguments={},
                    images=[Image("original.png", sample_image_data)],
                )
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")

            MarkdownConverter().save_deck_to(original_deck, md_path)
            loaded_deck = MarkdownConverter().load_deck_from(md_path)

            assert loaded_deck.title == original_deck.title
            assert len(loaded_deck.flashcards) == 1

            loaded_card = loaded_deck.flashcards[0]
            assert loaded_card.question == original_deck.flashcards[0].question
            assert len(loaded_card.images) == 1
            assert loaded_card.images[0].image_data == sample_image_data

    def test_multiple_images_in_single_card(self, sample_image_data: str):
        """Test handling multiple images in a single card."""
        second_image_data = base64.b64encode(b"different image data").decode("utf-8")

        deck = FlashcardDeck(
            title="Multiple Images Test",
            flashcards=[
                Flashcard(
                    question="What do these images show?",
                    answer="First: ![](image1.png) Second: ![](image2.png)",
                    tags=["Multi"],
                    arguments={},
                    images=[
                        Image("image1.png", sample_image_data),
                        Image("image2.png", second_image_data),
                    ],
                )
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")
            MarkdownConverter().save_deck_to(deck, md_path)

            assets_path = os.path.join(temp_dir, "assets")
            image_files = os.listdir(assets_path)
            assert len(image_files) == 2

            loaded_deck = MarkdownConverter().load_deck_from(md_path)
            card = loaded_deck.flashcards[0]
            assert len(card.images) == 2

    def test_empty_images_list(self):
        """Test handling cards with empty images list."""
        deck = FlashcardDeck(
            title="No Images Test",
            flashcards=[
                Flashcard(
                    question="No image question",
                    answer="No image answer",
                    tags=["Test"],
                    arguments={},
                    images=[],
                )
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")
            MarkdownConverter().save_deck_to(deck, md_path)

            # Assets folder should still be created (even if empty)
            assets_path = os.path.join(temp_dir, "assets")
            assert os.path.exists(assets_path)
            assert len(os.listdir(assets_path)) == 0

    def test_load_with_missing_image_file(self):
        """Test loading when referenced image file is missing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")

            markdown_content = """# Test Deck

### Images

**Missing image test** → This references missing: ![](assets/missing.png)
"""
            with open(md_path, "w") as f:
                f.write(markdown_content)

            # Should load successfully but with empty images list for missing files
            deck = MarkdownConverter().load_deck_from(md_path)

            assert len(deck.flashcards) == 1
            card = deck.flashcards[0]
            assert len(card.images) == 0

    def test_image_filename_generation(self, sample_image_data: str):
        """Test that image filenames are generated deterministically from content."""
        deck = FlashcardDeck(
            title="Filename Test",
            flashcards=[
                Flashcard(
                    question="Test question",
                    answer="Test answer",
                    tags=["Test"],
                    arguments={},
                    images=[Image("any-name.png", sample_image_data)],
                )
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            md_path = os.path.join(temp_dir, "test.md")
            MarkdownConverter().save_deck_to(deck, md_path)

            assets_path = os.path.join(temp_dir, "assets")
            image_files = os.listdir(assets_path)
            assert len(image_files) == 1

            # Filename is a deterministic SHA256 hash of the image content
            filename = image_files[0]
            assert filename.endswith(".png")
            assert len(filename) == 64 + 4  # SHA256 hash (64 chars) + ".png" (4 chars)

    def test_image_path_handling_variations(self, sample_image_data: str):
        """Test different ways of referencing images in markdown."""
        with tempfile.TemporaryDirectory() as temp_dir:
            assets_path = os.path.join(temp_dir, "assets")
            os.makedirs(assets_path)

            image_filename = "test.png"
            image_path = os.path.join(assets_path, image_filename)
            with open(image_path, "wb") as f:
                f.write(base64.b64decode(sample_image_data))

            test_cases = [
                f"assets/{image_filename}",  # Standard relative path
                f"./assets/{image_filename}",  # Explicit current directory
            ]

            for path_format in test_cases:
                md_path = os.path.join(
                    temp_dir, f"test_{path_format.replace('/', '_').replace('.', '')}.md"
                )
                markdown_content = _IMAGE_CONTENT.format(path_format=path_format)

                with open(md_path, "w") as f:
                    f.write(markdown_content)

                deck = MarkdownConverter().load_deck_from(md_path)
                assert len(deck.flashcards) == 1
                card = deck.flashcards[0]
                assert len(card.images) == 1
                assert card.images[0].image_data == sample_image_data
