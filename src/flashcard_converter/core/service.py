import logging
import os
from collections.abc import Iterable

from flashcard_converter.converter.anki import AnkiConverter
from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.converter.flashtex_deck import FlashTexDeckConverter
from flashcard_converter.converter.flashtex_md import FlashtexMarkdownConverter
from flashcard_converter.converter.html import HTMLConverter
from flashcard_converter.converter.markdown import MarkdownConverter
from flashcard_converter.converter.notion import NotionConverter

logger = logging.getLogger(__name__)


def _find_converter(
    path: str, converters: Iterable[FlashcardConverter]
) -> FlashcardConverter | None:
    """Find a converter that supports the given path."""
    for converter in converters:
        if converter.is_supported(path):
            return converter
    return None


def convert_deck(src: str, dst: str) -> None:
    """Convert a flashcard deck from source format to destination format."""
    converters = [
        MarkdownConverter(),
        AnkiConverter(),
        FlashTexDeckConverter(),
        FlashtexMarkdownConverter(),
        NotionConverter(),
        HTMLConverter(),
    ]

    input_converter = _find_converter(src, converters)
    if input_converter is None:
        raise ValueError(f"No converter found for input file: {src}")

    output_converter = _find_converter(dst, converters)
    if output_converter is None:
        raise ValueError(f"No converter found for output file: {dst}")

    deck = input_converter.load_deck_from(src)

    # Create output directory if needed
    output_dir = os.path.dirname(dst)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    output_converter.save_deck_to(deck, dst)

    logger.info("Successfully converted %s to %s", src, dst)
    logger.info("Deck: %s (%d cards)", deck.title, len(deck.flashcards))
