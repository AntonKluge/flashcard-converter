# Flashcard Converter

A CLI tool for converting flashcards between different formats including Notion, Anki, Flashtex, Markdown, and .deck files, as well as exporting to an interactive HTML flashcard app.

## Features

- **Multiple Format Support**: Convert between Notion pages, Anki decks (.apkg), Flashtex markdown, regular Markdown, FlashTex Deck (.deck), and interactive HTML
- **Batch Processing**: Handle multiple input sources and convert them to a single output format
- **Notion Integration**: Direct integration with Notion API to fetch pages and convert them to flashcards
- **Image Support**: Handles images within flashcards across formats with base64 encoding
- **Tag Management**: Supports tagging and categorization of flashcards
- **Interactive HTML Export**: Export decks as interactive learning websites with MathJax support for LaTeX rendering
- **Metadata Preservation**: Maintains flashcard metadata like ease factors, intervals, repetitions, and due dates

## Supported Formats

### Input Formats

| Format | Extension | Description |
|--------|-----------|-------------|
| Notion | Page ID | 32-character hex page IDs (with or without dashes) |
| Markdown | `.md` | `**Question** → Answer` format with `### Tag` headers |
| Flashtex Markdown | `.md` | `**Que:**` and `**Ans:**` markers separated by `---` |
| FlashTex Deck | `.deck` | LZFSE-compressed JSON format (iOS Flashcards app) |
| Interactive HTML | `.html`, `.htm` | Previously exported HTML flashcard websites |

### Output Formats

| Format | Extension | Description |
|--------|-----------|-------------|
| Anki | `.apkg` | Anki package files for import into Anki |
| Markdown | `.md` | Markdown with tag headers and arrow separators |
| Flashtex Markdown | `.md` | Structured markdown with question/answer markers |
| FlashTex Deck | `.deck` | Compressed JSON for iOS Flashcards app |
| Interactive HTML | `.html` | Interactive learning website with JavaScript/CSS |

## Installation

```bash
git clone https://github.com/AntonKluge/flashcard-converter
cd flashcard-converter
poetry install
```

### External Requirements

For `.deck` format support, the `lzfse` binary is required:

```bash
# macOS
brew install lzfse

# Linux (build from source)
git clone https://github.com/lzfse/lzfse.git
cd lzfse && make && sudo make install
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
NOTION_TOKEN=your_notion_integration_token
```

### Notion Setup

1. Create a Notion integration at https://www.notion.so/my-integrations
2. Copy the integration token to your `.env` file
3. Share the pages you want to convert with your integration

## Usage

### Basic Usage

```bash
# Using poetry
poetry run flashcard-converter <inputs> <output>

# Using the installed script (after poetry install)
flashcard-converter <inputs> <output>
```

### Examples

```bash
# Convert Notion page to Anki deck
flashcard-converter 5a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d deck.apkg

# Convert Markdown to Anki
flashcard-converter notes.md cards.apkg

# Convert .deck file to Markdown
flashcard-converter study.deck output.md

# Export to interactive HTML
flashcard-converter notes.md flashcards.html

# Convert with explicit Notion token
flashcard-converter --notion-token your_token abc-def-ghi-jkl notes.md

# Convert multiple sources
flashcard-converter notion_page_id file.md folder/ output.apkg
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--strategy` | Conversion strategy (`merge` or `rebase`) | `merge` |
| `--notion-token` | Notion API token (overrides environment variable) | - |
| `--delimiter` | Delimiter between question and answer | `:` |

### Input Types

1. **File Path**: Convert a specific file (e.g., `notes.md`)
2. **Directory Path**: Convert all supported files in a directory
3. **Notion Page ID**: 32-character hex ID to fetch and convert a Notion page

## Format Examples

### Flashtex Markdown Format

```markdown
---

**Tags:** tag1, tag2

**Que:** What is the capital of France?

**Ans:** Paris is the capital of France.

---

**Que:** What is 2 + 2?

**Ans:** 4
```

### Standard Markdown Format

```markdown
### Geography

**What is the capital of France?** → Paris is the capital of France.

**What is the largest country?** → Russia is the largest country by area.

### Math

**What is 2 + 2?** → 4
```

## Architecture

```
src/flashcard_converter/
├── cli.py                    # Click-based CLI interface
├── core/
│   └── service.py            # Conversion orchestration
├── models/
│   └── flashcard.py          # Flashcard, FlashcardDeck, Image models
├── converter/
│   ├── converter.py          # Abstract base class
│   ├── anki.py               # Anki (.apkg) converter
│   ├── markdown.py           # Standard Markdown converter
│   ├── flashtex_md.py        # Flashtex Markdown converter
│   ├── flashtex_deck.py      # FlashTex Deck (.deck) converter
│   ├── notion.py             # Notion converter
│   └── html.py               # Interactive HTML converter
└── utils/
    ├── config.py             # Configuration management
    ├── notion.py             # Notion API integration
    └── utils.py              # Utility functions
```

## Development

### Setup

```bash
poetry install
poetry shell
```

### Code Quality

```bash
# Linting
poetry run ruff check

# Formatting
poetry run ruff format
poetry run black .
poetry run isort .

# Type checking
poetry run pyright

# Security analysis
poetry run bandit -r src/
poetry run safety check

# Pre-commit hooks
poetry run pre-commit run --all-files
```

### Testing

```bash
poetry run pytest
poetry run pytest --cov
```

## Requirements

- Python 3.11+
- Poetry for dependency management
- `lzfse` binary (for .deck format support)

### Key Dependencies

- `click` - CLI framework
- `genanki` - Anki deck generation
- `notion-client` + `notion2md` - Notion integration
- `python-dotenv` - Environment configuration
- `jinja2` - HTML templating

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request
