import genanki

from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.models import FlashcardDeck
from flashcard_converter.utils.utils import ensure_output_path

# Anki uses 64-bit IDs but we limit to 10 digits for compatibility
ANKI_MAX_ID = 10**10


class AnkiConverter(FlashcardConverter):
    """
    Converter for Anki flashcard decks (.apkg format)
    """

    def __init__(self):
        super().__init__("Anki")
        self.model = genanki.Model(
            model_id=abs(hash("Simple Model")) % ANKI_MAX_ID,
            name="Simple Model",
            fields=[
                {"name": "Question"},
                {"name": "Answer"},
            ],
            templates=[
                {
                    "name": "Card 1",
                    "qfmt": "{{Question}}",
                    "afmt": '{{FrontSide}}\n\n<hr id="answer">\n\n{{Answer}}',
                },
            ],
        )

    def load_deck_from(self, src: str) -> FlashcardDeck:
        """
        Load a deck from an Anki package file.
        Note: This is currently not implemented as reading .apkg files is complex.
        """
        raise NotImplementedError("Loading from Anki packages is not yet supported")

    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        anki_deck = genanki.Deck(deck_id=abs(hash(deck.title)) % ANKI_MAX_ID, name=deck.title)

        for card in deck.flashcards:
            # Sanitize tags: Anki doesn't allow spaces or special characters in tags
            sanitized_tags = []
            for tag in card.tags:
                sanitized_tag = (
                    tag.replace(" ", "_").replace("(", "").replace(")", "").replace("-", "_")
                )
                if sanitized_tag:  # Only add non-empty tags
                    sanitized_tags.append(sanitized_tag)

            note = genanki.Note(
                model=self.model,
                fields=[card.question, card.answer],
                tags=sanitized_tags,
            )
            anki_deck.add_note(note)

        output_file = ensure_output_path(dst, ".apkg")
        genanki.Package(anki_deck).write_to_file(output_file)
        print(f"Anki deck '{deck.title}' has been saved to '{output_file}'.")

    def is_supported(self, src: str) -> bool:
        return src.lower().endswith(".apkg")
