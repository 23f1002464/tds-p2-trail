"""
File downloader tool
Downloads files from URLs and saves them locally
"""

import os
import requests
from pathlib import Path
from langchain_core.tools import tool


@tool
def download_file(url: str, filename: str = None) -> str:
    """
    Download a file from a URL and save it locally.
    Use this for downloading PDFs, CSVs, Excel files, images, etc.
    
    Args:
        url: The URL of the file to download
        filename: Optional custom filename. If not provided, extracts from URL
        
    Returns:
        The path to the saved file, or error message
    """
    try:
        # Create directory if it doesn't exist
        download_dir = Path("LLMFiles")
        download_dir.mkdir(exist_ok=True)

        # Determine filename
        if not filename:
            filename = url.split("/")[-1].split("?")[0]
            if not filename:
                filename = "downloaded_file"

        # Full path
        filepath = download_dir / filename

        # Download file
        response = requests.get(url, timeout=60, stream=True)
        response.raise_for_status()

        # Save file
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        return f"File downloaded successfully: {filepath}"

    except Exception as e:
        return f"Error downloading {url}: {str(e)}"