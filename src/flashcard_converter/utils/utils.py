import base64
import os


def ensure_output_path(dst: str, extension: str) -> str:
    """
    Ensure the output path has the correct extension and its directory exists.

    Args:
        dst: Destination path
        extension: File extension (e.g., ".apkg", ".deck", ".md")

    Returns:
        Output file path with correct extension
    """
    if not extension.startswith("."):
        extension = "." + extension
    output_file = dst if dst.endswith(extension) else dst + extension
    output_dir = os.path.dirname(output_file)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    return output_file


def load_image(path: str) -> str:
    """Load an image file and return its base64-encoded content."""
    if not path:
        raise ValueError("Image path cannot be empty")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image file not found: {path}")
    with open(path, "rb") as file:
        return base64.b64encode(file.read()).decode("utf-8")
