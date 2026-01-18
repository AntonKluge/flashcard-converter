import base64
import hashlib
import os
import re

from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.models.flashcard import (
    DEFAULT_DECK_TITLE,
    Flashcard,
    FlashcardDeck,
    Image,
)
from flashcard_converter.utils.utils import load_image

_SEPARATOR = "→"


class MarkdownConverter(FlashcardConverter):
    def __init__(self):
        super().__init__("markdown")

    def load_deck_from(self, src: str) -> FlashcardDeck:
        base_path = os.path.dirname(src)
        with open(src, "r", encoding="utf-8") as file:
            content = file.read()

        title, flashcards = self.parse_markdown_content(content, base_path)
        return FlashcardDeck(title, flashcards, src)

    @staticmethod
    def parse_markdown_content(
        content: str, base_path: str | None = None
    ) -> tuple[str, list[Flashcard]]:
        """
        Parse markdown content into a title and list of flashcards.

        Args:
            content: Markdown text content
            base_path: Optional base path for resolving image paths

        Returns:
            Tuple of (title, list of flashcards)
        """
        lines = [line.rstrip() for line in content.split("\n") if line.strip()]

        title = DEFAULT_DECK_TITLE
        if lines and lines[0].strip().startswith("# "):
            title = lines[0].strip()[2:].strip()
            lines = lines[1:]

        flashcards: list[Flashcard] = []
        current_tag: str | None = None
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            if line.startswith("### ") or line.startswith("## "):
                current_tag = line.lstrip("#").strip()
                i += 1
            elif _SEPARATOR in line:
                question, answer_start = line.split(_SEPARATOR, 1)
                question = question.replace("**", "").strip()

                answer_parts = [answer_start.strip()]
                i += 1

                while i < len(lines):
                    next_line = lines[i].strip()
                    if (
                        not next_line
                        or next_line.startswith("###")
                        or next_line.startswith("##")
                        or _SEPARATOR in next_line
                    ):
                        break
                    answer_parts.append(lines[i].rstrip())
                    i += 1

                answer = "\n".join(answer_parts).strip()
                tags = [current_tag] if current_tag else []
                images = MarkdownConverter._get_images(answer, base_path) if base_path else []
                flashcards.append(Flashcard(question, answer, tags, {}, images))
            else:
                i += 1

        return title, flashcards

    @staticmethod
    def _get_images(answer: str, base_path: str) -> list[Image]:
        images = re.findall(r"!\[.*?\]\((.*?)\)", answer)
        result: list[Image] = []
        for path in images:
            # Handle both absolute paths and relative paths in assets folder
            if path.startswith("assets/") or path.startswith("./assets/"):
                full_path = os.path.join(base_path, path)
            else:
                full_path = os.path.join(base_path, "assets", path)

            if os.path.exists(full_path):
                result.append(Image(path, load_image(full_path)))
        return result

    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        base_path = os.path.dirname(dst)
        assets_path = os.path.join(base_path, "assets")
        os.makedirs(assets_path, exist_ok=True)

        # Maintain tag order as encountered for consistent output
        tag_order: list[str] = []
        grouped_cards: dict[str, list[Flashcard]] = {}
        for card in deck.flashcards:
            for tag in card.tags:
                if tag not in grouped_cards:
                    tag_order.append(tag)
                    grouped_cards[tag] = []
                grouped_cards[tag].append(card)

        with open(dst, "w", encoding="utf-8") as file:
            file.write(f"# {deck.title}\n\n")
            for tag in tag_order:
                file.write(f"### {tag}\n\n")
                for card in grouped_cards[tag]:
                    updated_answer = MarkdownConverter._save_images_and_update_answer(
                        card, assets_path
                    )
                    file.write(f"**{card.question}** {_SEPARATOR} {updated_answer}\n\n")

    @staticmethod
    def _save_images_and_update_answer(card: Flashcard, assets_path: str) -> str:
        updated_answer = card.answer

        for image in card.images:
            # Hash-based filename ensures uniqueness and deduplication
            image_hash = hashlib.sha256(image.image_data.encode()).hexdigest()
            filename = f"{image_hash}.png"
            image_path = os.path.join(assets_path, filename)

            with open(image_path, "wb") as f:
                f.write(base64.b64decode(image.image_data))

            assets_relative_path = f"assets/{filename}"
            if image.path in updated_answer:
                updated_answer = updated_answer.replace(image.path, assets_relative_path)
            else:
                # No existing reference - append image at end as fallback
                updated_answer += f"\n\n![](assets/{filename})"

        return updated_answer

    def is_supported(self, src: str) -> bool:
        return src.lower().endswith(".md")
