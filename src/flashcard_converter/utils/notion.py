import re

from notion2md.exporter.block import StringExporter
from notion_client import Client

from flashcard_converter.utils.config import config


class NotionService:
    """Service for interacting with the Notion API with lazy client initialization."""

    def __init__(self) -> None:
        self._client: Client | None = None
        self._token: str | None = None

    def set_token(self, token: str) -> None:
        """Set the Notion token and reset the client for lazy re-initialization."""
        self._token = token
        self._client = None

    @property
    def client(self) -> Client:
        """Lazily initialize and return the Notion client."""
        if self._client is None:
            token = self._token or config.get_config("NOTION_TOKEN")
            self._client = Client(auth=token)
        return self._client

    def get_child_pages(self, page_id: str) -> list[dict[str, str]]:
        child_pages: list[dict[str, str]] = []
        response = self.client.blocks.children.list(page_id)
        for block in response["results"]:  # type: ignore
            if block["type"] == "child_page":
                child_page = {"id": block["id"], "title": block["child_page"]["title"]}  # type: ignore
                child_pages.append(child_page)  # type: ignore
        return child_pages

    def get_page_title(self, page_id: str) -> str:
        response = self.client.pages.retrieve(page_id)
        try:
            return response["properties"]["title"]["title"][0]["text"]["content"]  # type: ignore
        except (KeyError, IndexError, TypeError) as e:
            raise ValueError(f"Unable to extract page title from Notion response: {e}")

    def get_page_content(self, page_id: str) -> str:
        markdown = StringExporter(block_id=page_id).export()
        # remove <br/> tags and replace with newline
        markdown = markdown.replace("<br/>", "\n")
        # replace repeated newlines with single newline using regex
        markdown = re.sub(r"\n\n+", "\n\n", markdown)
        return markdown


# Global service instance
_notion_service = NotionService()


def set_notion_token(token: str) -> None:
    """Set the Notion token for the global service instance."""
    _notion_service.set_token(token)


def get_child_pages(page_id: str) -> list[dict[str, str]]:
    return _notion_service.get_child_pages(page_id)


def get_page_title(page_id: str) -> str:
    return _notion_service.get_page_title(page_id)


def get_page_content(page_id: str) -> str:
    return _notion_service.get_page_content(page_id)
