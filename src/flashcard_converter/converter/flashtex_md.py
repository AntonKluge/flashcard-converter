import os

from flashcard_converter.converter.converter import FlashcardConverter
from flashcard_converter.models import Flashcard, FlashcardDeck
from flashcard_converter.utils.utils import ensure_output_path


class FlashtexMarkdownConverter(FlashcardConverter):
    """
    Converter for Flashtex format (.md files with specific markdown structure)
    """

    def __init__(self):
        super().__init__("Flashtex Markdown")

    @staticmethod
    def format_tags(tags: list[str]) -> str:
        return f"\n\n**Tags:** {', '.join(tags)}" if tags else ""

    @staticmethod
    def format_card(card: Flashcard) -> str:
        tag_section = FlashtexMarkdownConverter.format_tags(card.tags)
        return f"---{tag_section}\n\n**Que:** {card.question}\n\n**Ans:** {card.answer}\n\n"

    def load_deck_from(self, src: str) -> FlashcardDeck:
        if not os.path.exists(src):
            raise FileNotFoundError(f"File {src} does not exist")

        with open(src, "r", encoding="utf-8") as file:
            content = file.read()

        sections = content.split("---")
        if not sections:
            raise ValueError("Invalid Flashtex file format")

        # First section contains the title per Flashtex format spec
        title = sections[0].strip().lstrip("# ").strip()
        if not title:
            title = os.path.basename(src).replace(".md", "")

        flashcards: list[Flashcard] = []
        for section in sections[1:]:
            if not section.strip():
                continue

            lines = section.strip().split("\n")
            question = ""
            answer = ""
            tags = []

            for line in lines:
                line = line.strip()
                if line.startswith("**Que:**"):
                    question = line.replace("**Que:**", "").strip()
                elif line.startswith("**Ans:**"):
                    answer = line.replace("**Ans:**", "").strip()
                elif line.startswith("**Tags:**"):
                    tags = [t.strip() for t in line.replace("**Tags:**", "").split(",")]

            if question and answer:  # Only add if both question and answer are present
                flashcards.append(Flashcard(question, answer, tags, {}))

        return FlashcardDeck(title, flashcards, src)

    def save_deck_to(self, deck: FlashcardDeck, dst: str) -> None:
        header = f"# {deck.title}\n\n"

        body = ""
        for card in deck.flashcards:
            body += FlashtexMarkdownConverter.format_card(card)

        content = header + body + "---\n"

        output_file = ensure_output_path(dst, ".md")

        with open(output_file, "w", encoding="utf-8") as file:
            file.write(content)
        print(f"Flashtex deck '{deck.title}' has been saved to '{output_file}'.")

    def is_supported(self, src: str) -> bool:
        """
        Check if the file path has the .md extension and contains Flashtex format.
        We check for Flashtex-specific markers to distinguish from regular markdown.
        """
        if not src.lower().endswith(".md"):
            return False

        # If file doesn't exist, we can't determine format
        if not os.path.exists(src):
            return False

        try:
            with open(src, "r", encoding="utf-8") as file:
                content = file.read(1000)  # Read first 1000 chars for format detection
                return "**Que:**" in content and "**Ans:**" in content
        except (OSError, UnicodeDecodeError):
            return False
