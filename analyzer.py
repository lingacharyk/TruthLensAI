import hashlib
from PIL import Image
from io import BytesIO


def calculate_sha256(image_bytes):
    """Generate SHA-256 fingerprint for the uploaded file."""
    return hashlib.sha256(image_bytes).hexdigest()


def analyze_image_metadata(image_bytes):
    """Extract basic information from an image."""

    image = Image.open(BytesIO(image_bytes))

    return {
        "format": image.format,
        "width": image.width,
        "height": image.height,
        "mode": image.mode,
        "size_bytes": len(image_bytes),
        "sha256": calculate_sha256(image_bytes)
    }


def format_file_size(size_bytes):
    """Convert bytes into a readable size."""

    if size_bytes < 1024:
        return f"{size_bytes} B"

    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"

    return f"{size_bytes / (1024 * 1024):.2f} MB"