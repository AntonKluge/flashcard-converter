from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.converter.markdown import MarkdownConverter
from flashcard_converter.models.flashcard import FlashcardDeck
from flashcard_converter.utils.notion import get_page_content, get_page_title


class NotionConverter(FlashcardConverter):
    """
    Converter for Notion pages.

    Loads flashcard decks from Notion pages using their page ID.
    The page content is expected to be in markdown format with:
    - **Question** → Answer format for flashcards
    - ### or ## headers for tags/categories
    """

    def __init__(self):
        super().__init__("Notion")

    def load_deck_from(self, src: str) -> FlashcardDeck:
        """
        Load a deck from a Notion page.

        Args:
            src: Notion page ID (32-char hex string, with or without dashes)

        Returns:
            FlashcardDeck with cards parsed from the page content
        """
        page_id = self._normalize_page_id(src)
        title = get_page_title(page_id)
        content = get_page_content(page_id)

        # Reuse MarkdownConverter's parsing logic
        _, flashcards = MarkdownConverter.parse_markdown_content(content)
        return FlashcardDeck(title, flashcards, src)

    def _normalize_page_id(self, page_id: str) -> str:
        """Remove dashes and validate page ID format."""
        normalized = page_id.replace("-", "")
        if len(normalized) != 32 or not all(c in "0123456789abcdef" for c in normalized.lower()):
            raise ValueError(f"Invalid Notion page ID: {page_id}")
        return normalized

    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        raise NotImplementedError("Exporting to Notion is not currently supported.")

    def is_supported(self, src: str) -> bool:
        """Check if src looks like a Notion page ID (32 hex chars, optionally with dashes)."""
        normalized = src.replace("-", "")
        return len(normalized) == 32 and all(c in "0123456789abcdefABCDEF" for c in normalized)
