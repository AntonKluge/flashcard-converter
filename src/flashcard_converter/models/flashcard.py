from dataclasses import dataclass, field
from typing import Any

DEFAULT_DECK_TITLE = "Untitled Deck"


@dataclass
class Image:
    """
    An image for a flashcard.
    """

    path: str
    image_data: str


@dataclass
class Flashcard:
    """
    Internal representation of a flashcard, used as the conversion medium
    between different flashcard formats.
    """

    question: str
    answer: str
    tags: list[str] = field(default_factory=list)
    arguments: dict[str, Any] = field(default_factory=dict)
    images: list[Image] = field(default_factory=list)


@dataclass
class FlashcardDeck:
    title: str
    flashcards: list[Flashcard] = field(default_factory=list)
    origin_path: str | None = None

    def equals_content(self, other: object) -> bool:
        """
        Compare two decks for content equality, ignoring origin_path.
        This is useful for testing save/load operations where the path might change.
        """
        if not isinstance(other, FlashcardDeck):
            return False

        return (
            self.title == other.title
            and len(self.flashcards) == len(other.flashcards)
            and all(card1 == card2 for card1, card2 in zip(self.flashcards, other.flashcards))
        )

    def equals_cards_unordered(self, other: object) -> bool:
        """
        Compare two decks for content equality, ignoring card order and origin_path.
        This is useful when the save/load process might reorder cards (e.g., by tags).
        """
        if not isinstance(other, FlashcardDeck):
            return False

        if self.title != other.title or len(self.flashcards) != len(other.flashcards):
            return False

        # Convert to sets of tuples for unordered comparison
        self_cards = set(
            (
                card.question,
                card.answer,
                tuple(sorted(card.tags)),
                tuple(sorted(card.arguments.items())),
            )
            for card in self.flashcards
        )
        other_cards = set(
            (
                card.question,
                card.answer,
                tuple(sorted(card.tags)),
                tuple(sorted(card.arguments.items())),
            )
            for card in other.flashcards
        )

        return self_cards == other_cards
