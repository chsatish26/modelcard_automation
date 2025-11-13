import os
import requests

def download_pdf(url: str, save_dir: str, filename: str = None):
    """
    Download a PDF from a URL into a local folder.

    :param url: Direct link to the PDF file
    :param save_dir: Local directory where the PDF should be saved
    :param filename: Optional custom filename (e.g., 'file.pdf').
                     If None, it will try to infer it from the URL.
    """
    # Create folder if it doesn't exist
    os.makedirs(save_dir, exist_ok=True)

    # Infer filename from URL if not provided
    if filename is None:
        filename = url.split("/")[-1] or "downloaded.pdf"
        # Ensure it has .pdf extension
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

    file_path = os.path.join(save_dir, filename)

    try:
        # Stream the download so we don’t load the whole file in memory
        with requests.get(url, stream=True) as r:
            r.raise_for_status()  # Raise error for bad status codes
            with open(file_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:  # Filter out keep-alive chunks
                        f.write(chunk)

        print(f"Downloaded PDF to: {file_path}")

    except requests.exceptions.RequestException as e:
        print(f"Error downloading file: {e}")

# Example usage:
if __name__ == "__main__":
    pdf_url = "https://assets.anthropic.com/m/99128ddd009bdcb/Claude-Haiku-4-5-System-Card.pdf"  # <- put your link here
    local_folder = "/home/sagemaker-user/project/modelcard_content_framework/input_documents"                    # <- folder to save into
    download_pdf(pdf_url, local_folder)
