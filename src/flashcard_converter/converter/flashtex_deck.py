import json
import os
import subprocess  # nosec B404 - subprocess is required for lzfse compression
import sys
import uuid
from pathlib import Path

from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.models.flashcard import (
    DEFAULT_DECK_TITLE,
    Flashcard,
    FlashcardDeck,
    Image,
)
from flashcard_converter.utils.utils import ensure_output_path

# FlashTex format constants
FLASHTEX_UNLIMITED_CARDS = sys.maxsize  # Used to indicate no card limit in study options
FLASHTEX_NO_FLAG_DATE = -63114076800  # Epoch timestamp representing "no flag date" in FlashTex


class FlashTexDeckConverter(FlashcardConverter):
    """
    Converter for .deck files (JSON-based compressed flashcard format)
    """

    def __init__(self):
        super().__init__("FlashTex Deck")
        self.background_color = {"red": 0.62, "green": 0.47, "blue": 0.91}
        self.study_options = [
            {
                "title": "Shuffled",
                "excludeNewCards": False,
                "numberOfCards": FLASHTEX_UNLIMITED_CARDS,
                "sortOption": "randomised order",
                "alwaysShowAnswer": False,
                "studyBothSides": False,
                "swapSides": False,
                "symbolName": "shuffle",
                "onlyDueCards": False,
                "excludedTags": "",
                "limitNumberOfCards": False,
                "searchTerm": "",
                "reversedOrder": False,
                "onlyFlaggedCards": False,
                "onlyNewCards": False,
                "tags": "",
                "practiceMode": False,
            }
        ]

    def _run_lzfse(self, args: list[str], operation: str) -> None:
        """
        Run lzfse command with standardized error handling.

        Args:
            args: Command arguments for lzfse
            operation: Description for error messages (e.g., "decompressing", "compressing")
        """
        try:
            subprocess.run(  # nosec B603, B607 - safe subprocess call with known binary
                args,
                check=True,
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Error {operation} .deck file: {e}")
        except FileNotFoundError:
            raise RuntimeError(
                "lzfse binary not found. Please install lzfse: 'brew install lzfse' on macOS or equivalent on other systems."
            )

    def load_deck_from(self, src: str) -> FlashcardDeck:
        """
        Load a deck from a .deck file (LZFSE compressed JSON).
        """
        if not os.path.exists(src):
            raise FileNotFoundError(f"File {src} does not exist")

        temp_json_file = str(Path(src).with_suffix(".deck_temp.json"))
        try:
            self._run_lzfse(
                ["lzfse", "-decode", "-i", src, "-o", temp_json_file],
                "decompressing",
            )

            with open(temp_json_file, "r", encoding="utf-8") as file:
                deck_data = json.load(file)

            flashcards: list[Flashcard] = []
            for card_data in deck_data.get("cards", []):
                question = card_data.get("question", "")
                answer = card_data.get("answer", "")
                tags = [card_data.get("tags", "")] if card_data.get("tags") else []

                images: list[Image] = [
                    Image(image_dict.get("id", "") + ".png", image_dict.get("data", ""))
                    for image_dict in card_data.get("images", [])
                ]

                arguments = {
                    "ease": card_data.get("ease", 2.5),
                    "interval": card_data.get("interval", 1),
                    "repetitions": card_data.get("repetitions", 0),
                    "dueDate": card_data.get("dueDate", 0),
                    "flagDate": card_data.get("flagDate", FLASHTEX_NO_FLAG_DATE),
                    "images": card_data.get("images", []),
                    "sketches": card_data.get("sketches", []),
                    "reference": card_data.get("reference", ""),
                    "stats": card_data.get("stats", []),
                }

                flashcards.append(Flashcard(question, answer, tags, arguments, images))

            return FlashcardDeck(deck_data.get("title", DEFAULT_DECK_TITLE), flashcards, src)

        finally:
            if os.path.exists(temp_json_file):
                os.remove(temp_json_file)

    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        """
        Save a FlashcardDeck to a .deck file (LZFSE compressed JSON).
        """
        cards = []
        tags_lost = 0
        for card in deck.flashcards:
            answer = card.answer
            question = card.question
            images_data = []

            if len(card.tags) > 1:
                tags_lost += len(card.tags) - 1

            for image in card.images:
                image_uuid = str(uuid.uuid4()).upper()
                new_image_filename = f"{image_uuid}.png"
                images_data.append(
                    {
                        "id": image_uuid,
                        "data": image.image_data,
                        "colorMode": "colorful",
                    }
                )
                answer = answer.replace(image.path, new_image_filename)
                question = question.replace(image.path, new_image_filename)

            card_data: dict[str, str | list[dict[str, str]] | int | float] = {
                "question": question,
                "answer": answer,
                "tags": (
                    card.tags[0] if card.tags else ""
                ),  # Note: Deck format only supports single tag - data loss warning needed
                "images": images_data,
                "sketches": card.arguments.get("sketches", []),
                "reference": card.arguments.get("reference", ""),
                "ease": card.arguments.get("ease", 2.5),
                "interval": card.arguments.get("interval", 1),
                "repetitions": card.arguments.get("repetitions", 0),
                "dueDate": card.arguments.get("dueDate", 0),
                "stats": card.arguments.get("stats", []),
                "flagDate": card.arguments.get("flagDate", FLASHTEX_NO_FLAG_DATE),
            }
            cards.append(card_data)

        output_data = {
            "title": deck.title,
            "cards": cards,
            "studyOptions": self.study_options,
            "backgroundColor": self.background_color,
            "languageCode": "",
            "latexGlobal": "",
            "cssGlobal": "",
        }

        output_file = ensure_output_path(dst, ".deck")

        temp_json_file = str(Path(output_file).with_suffix(".deck_temp.json"))
        try:
            with open(temp_json_file, "w", encoding="utf-8") as file:
                json.dump(output_data, file, ensure_ascii=False, indent=4)

            self._run_lzfse(
                ["lzfse", "-encode", "-i", temp_json_file, "-o", output_file],
                "compressing",
            )
            print(f"Deck '{deck.title}' has been saved to '{output_file}'.")
            if tags_lost > 0:
                print(
                    f"Warning: {tags_lost} tags were lost during conversion (FlashTex .deck format only supports one tag per card)"
                )

        finally:
            if os.path.exists(temp_json_file):
                os.remove(temp_json_file)

    def is_supported(self, src: str) -> bool:
        return src.lower().endswith(".deck")
