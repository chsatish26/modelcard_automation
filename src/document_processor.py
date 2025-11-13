"""
Document Processor Module
Handles reading and processing of various document formats
"""

import os
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path
import PyPDF2
from docx import Document as DocxDocument


class DocumentProcessor:
    """Process various document formats and extract text content"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.supported_formats = config.get('document_processing', {}).get('supported_formats', [])
        self.max_file_size = config.get('document_processing', {}).get('max_file_size_mb', 50) * 1024 * 1024
        
    def process_input_folder(self, folder_path: str) -> List[Dict[str, str]]:
        """
        Process all supported documents in the input folder
        
        Args:
            folder_path: Path to the input folder
            
        Returns:
            List of dictionaries containing filename and content
        """
        documents = []
        folder = Path(folder_path)
        
        if not folder.exists():
            self.logger.error(f"Input folder does not exist: {folder_path}")
            return documents
        
        self.logger.info(f"Processing documents from: {folder_path}")
        
        for file_path in folder.rglob('*'):
            if file_path.is_file():
                file_ext = file_path.suffix.lower()
                
                if file_ext in self.supported_formats:
                    # Check file size
                    if file_path.stat().st_size > self.max_file_size:
                        self.logger.warning(f"File too large, skipping: {file_path.name}")
                        continue
                    
                    content = self._read_file(file_path)
                    if content:
                        documents.append({
                            'filename': file_path.name,
                            'path': str(file_path),
                            'content': content,
                            'type': file_ext[1:]  # Remove the dot
                        })
                        self.logger.info(f"Processed: {file_path.name}")
        
        self.logger.info(f"Total documents processed: {len(documents)}")
        return documents
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """
        Read file content based on file type
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as string or None if error
        """
        try:
            file_ext = file_path.suffix.lower()
            
            if file_ext == '.txt':
                return self._read_txt(file_path)
            elif file_ext == '.pdf':
                return self._read_pdf(file_path)
            elif file_ext == '.docx':
                return self._read_docx(file_path)
            elif file_ext == '.json':
                return self._read_json(file_path)
            else:
                self.logger.warning(f"Unsupported file format: {file_ext}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error reading file {file_path.name}: {str(e)}")
            return None
    
    def _read_txt(self, file_path: Path) -> str:
        """Read text file"""
        encoding = self.config.get('document_processing', {}).get('encoding', 'utf-8')
        with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
            return f.read()
    
    def _read_pdf(self, file_path: Path) -> str:
        """Read PDF file"""
        text_content = []
        
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text_content.append(page.extract_text())
        
        return '\n\n'.join(text_content)
    
    def _read_docx(self, file_path: Path) -> str:
        """Read DOCX file"""
        doc = DocxDocument(file_path)
        text_content = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                text_content.append(' | '.join(row_text))
        
        return '\n\n'.join(text_content)
    
    def _read_json(self, file_path: Path) -> str:
        """Read JSON file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Convert JSON to readable text format
        return json.dumps(data, indent=2)
    
    def get_combined_content(self, documents: List[Dict[str, str]]) -> str:
        """
        Combine all document contents into a single text
        
        Args:
            documents: List of document dictionaries
            
        Returns:
            Combined content string
        """
        combined = []
        
        for doc in documents:
            combined.append(f"=== Document: {doc['filename']} ===\n")
            combined.append(doc['content'])
            combined.append('\n\n')
        
        return '\n'.join(combined)
