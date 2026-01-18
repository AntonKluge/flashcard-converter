# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Package Management and Setup

- `poetry install` - Install dependencies
- `poetry shell` - Activate virtual environment

### Code Quality and Linting

- `poetry run ruff check` - Run linting
- `poetry run ruff format` - Format code
- `poetry run black .` - Format code with Black
- `poetry run isort .` - Sort imports
- `poetry run pyright` - Type checking (faster than mypy)
- `poetry run bandit -r src/` - Security analysis
- `poetry run safety check` - Check for security vulnerabilities
- `poetry run pre-commit run --all-files` - Run pre-commit hooks

### Testing

- `poetry run pytest` - Run tests
- `poetry run pytest --cov` - Run tests with coverage

### Running the Application

- `poetry run flashcard-converter <inputs> <output> [options]` - Run using installed script
- `python -m flashcard_converter <inputs> <output> [options]` - Run as module

## Project Architecture

This is a Python CLI tool for converting flashcards between different formats (Notion, Anki, Flashtex, Deck).

### Project Structure

- Modern Poetry structure with `src/flashcard_converter/` package layout
- Entry point: `flashcard-converter` script defined in pyproject.toml

### Core Components

**Data Models (`src/flashcard_converter/models/`)**

- `Flashcard`: Internal representation with question, answer, tags, and additional arguments
- `FlashcardDeck`: Collection of flashcards with title and origin path

**Converter Pattern (`src/flashcard_converter/converter/`)**

- `FlashcardConverter`: Abstract base class defining the converter interface
- `AnkiConverter`: Handles .apkg format using genanki library
- `FlashtexConverter`: Handles custom markdown format with **Que:** and **Ans:** sections
- `DeckConverter`: Handles .deck format (LZFSE compressed JSON for iOS Flashcards app)
- Each converter implements: `load_deck_from()`, `save_deck_to()`, `is_supported()`

**CLI Interface (`src/flashcard_converter/cli.py`)**

- Uses Click framework
- Supports multiple input paths/IDs and one output path
- Options: `--strategy` (merge/rebase), `--notion-token`, `--delimiter`
- Handles file paths, folder paths, and Notion page IDs

**Utilities (`src/flashcard_converter/utils/`)**

- `config.py`: Environment configuration management with dotenv support
- `notion.py`: Notion API integration using notion-client and notion2md

### Key Dependencies

- `genanki`: Anki deck generation
- `notion-client` + `notion2md`: Notion integration
- `click`: CLI framework
- `python-dotenv`: Environment configuration

### Configuration

- Requires `NOTION_TOKEN` environment variable for Notion integration
- Can be set via CLI option `--notion-token` or `.env` file
- Configuration managed through singleton `config` instance

### Code Style

- Uses Ruff + Black for linting and formatting (line length: 88)
- isort for import sorting (black profile)
- Type hints required (pyright for type checking - faster than mypy)
- Security analysis with bandit and safety
- Pre-commit hooks for code quality
- Python 3.11+ required
- pytest for testing with coverage support and hypothesis for property testing
- Code complexity analysis with xenon and radon
