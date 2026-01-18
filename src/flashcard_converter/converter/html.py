import html
import json
import os
import re
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.models import Flashcard, FlashcardDeck


class HTMLConverter(FlashcardConverter):
    """
    Converts flashcard decks to interactive HTML learning websites.
    """

    def __init__(self):
        super().__init__("html")

    def load_deck_from(self, src: str) -> FlashcardDeck:
        if not os.path.exists(src):
            raise FileNotFoundError(f"File {src} does not exist")
        with open(src, "r", encoding="utf-8") as f:
            content = f.read()

        # Match the embedded flashcards JSON in the generated HTML template.
        # Pattern breakdown: captures the JSON array assigned to 'const flashcards'
        # - "const flashcards = " matches the variable declaration literally
        # - "(.+?)" captures the JSON content (non-greedy to stop at first semicolon)
        # - ";" matches the statement terminator
        pattern = r"const flashcards = (.+?);"
        match = re.search(pattern, content, re.DOTALL)

        if not match:
            raise ValueError("No flashcards data found in HTML file")

        json_data = match.group(1)
        flashcards_data = json.loads(json_data)

        # Extract title from h1 tag and decode HTML entities
        title_match = re.search(r"<h1[^>]*>([^<]+)</h1>", content)
        title = html.unescape(title_match.group(1)) if title_match else "Flashcard Deck"

        flashcards: list[Flashcard] = []
        for card_data in flashcards_data:
            flashcard = Flashcard(
                question=card_data["question"],
                answer=card_data["answer"],
                tags=card_data.get("tags", []),
            )
            flashcards.append(flashcard)

        return FlashcardDeck(title=title, flashcards=flashcards)

    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        """
        Save a deck to an interactive HTML flashcard learning website.
        """
        current_dir = Path(__file__).parent.parent.parent.parent
        templates_dir = current_dir / "templates"

        env = Environment(loader=FileSystemLoader(templates_dir), autoescape=True)

        # Custom filter to serialize flashcard data as JSON for embedding in template
        def safe_json(data: Any) -> str:
            return json.dumps(data)

        env.filters["safe_json"] = safe_json

        template = env.get_template("flashcard_learning.html")

        # Convert flashcards to the format expected by the Jinja2 template
        flashcards_data = []
        for card in deck.flashcards:
            flashcards_data.append(
                {"tags": card.tags, "question": card.question, "answer": card.answer}
            )

        html_content = template.render(flashcards=flashcards_data, title=deck.title)

        with open(dst, "w", encoding="utf-8") as f:
            f.write(html_content)

    def is_supported(self, src: str) -> bool:
        """
        Check if the source path has an HTML file extension.
        """
        return src.lower().endswith(".html") or src.lower().endswith(".htm")
