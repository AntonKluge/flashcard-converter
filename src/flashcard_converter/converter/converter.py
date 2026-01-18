from abc import ABC, abstractmethod

from flashcard_converter.models import FlashcardDeck


class FlashcardConverter(ABC):
    """
    A generic flashcard converter that can be used to convert a markdown string into a list of flashcards.
    """

    def __init__(self, name: str):
        self._name = name

    @property
    def name(self) -> str:
        """The name of this converter format."""
        return self._name

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self._name!r})"

    @abstractmethod
    def load_deck_from(self, src: str) -> FlashcardDeck:
        pass

    @abstractmethod
    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        pass

    @abstractmethod
    def is_supported(self, src: str) -> bool:
        pass
