"""
Document Generator Module
Creates formatted Word documents with extracted information
"""

import logging
from typing import Dict, List
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


class DocumentGenerator:
    """Generate formatted Word documents from extracted data"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.output_config = config.get('output_formatting', {})
        
    def create_document(self, extracted_data: Dict[str, Dict], 
                       output_path: str,
                       metadata: Dict = None) -> bool:
        """
        Create a formatted Word document
        
        Args:
            extracted_data: Dictionary with category -> parameter -> content
            output_path: Path to save the document
            metadata: Optional metadata about the research
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info("Creating Word document...")
            
            # Create document
            doc = Document()
            
            # Set up styles
            self._setup_styles(doc)
            
            # Add title and metadata
            self._add_title_section(doc, metadata)
            
            # Add table of contents placeholder
            if self.output_config.get('include_table_of_contents', True):
                self._add_toc_placeholder(doc)
            
            # Add summary if configured
            if self.output_config.get('include_summary', True):
                self._add_summary_section(doc, extracted_data)
            
            # Add main content
            self._add_content_sections(doc, extracted_data)
            
            # Save document
            doc.save(output_path)
            self.logger.info(f"Document saved successfully: {output_path}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating document: {str(e)}")
            return False
    
    def _setup_styles(self, doc: Document):
        """Set up custom styles for the document"""
        styles = doc.styles
        
        # Heading 1 style
        if 'Heading 1' not in [s.name for s in styles]:
            heading1 = styles.add_style('Heading 1', WD_STYLE_TYPE.PARAGRAPH)
            heading1.font.name = 'Calibri'
            heading1.font.size = Pt(16)
            heading1.font.bold = True
            heading1.font.color.rgb = RGBColor(0, 51, 102)
        
        # Heading 2 style
        if 'Heading 2' not in [s.name for s in styles]:
            heading2 = styles.add_style('Heading 2', WD_STYLE_TYPE.PARAGRAPH)
            heading2.font.name = 'Calibri'
            heading2.font.size = Pt(14)
            heading2.font.bold = True
            heading2.font.color.rgb = RGBColor(0, 102, 153)
    
    def _add_title_section(self, doc: Document, metadata: Dict = None):
        """Add title and metadata section"""
        # Title
        title = doc.add_heading(self.output_config.get('document_title', 'Research Report'), 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add a line break
        doc.add_paragraph()
        
        # Metadata table
        if metadata:
            meta_table = doc.add_table(rows=0, cols=2)
            meta_table.style = 'Light Grid Accent 1'
            
            # Add metadata rows
            if 'author' in metadata:
                row = meta_table.add_row()
                row.cells[0].text = 'Author'
                row.cells[1].text = metadata['author']
            
            if 'date' in metadata:
                row = meta_table.add_row()
                row.cells[0].text = 'Date'
                row.cells[1].text = metadata['date']
            
            if 'model' in metadata:
                row = meta_table.add_row()
                row.cells[0].text = 'LLM Model'
                row.cells[1].text = metadata['model']
            
            if 'sources_count' in metadata:
                row = meta_table.add_row()
                row.cells[0].text = 'Sources Analyzed'
                row.cells[1].text = str(metadata['sources_count'])
        
        # Add page break
        doc.add_page_break()
    
    def _add_toc_placeholder(self, doc: Document):
        """Add table of contents placeholder"""
        doc.add_heading('Table of Contents', 1)
        
        toc_paragraph = doc.add_paragraph()
        toc_paragraph.add_run('(Table of Contents will be generated when you open the document and press F9 or right-click and select "Update Field")')
        toc_paragraph.style = 'Intense Quote'
        
        doc.add_page_break()
    
    def _add_summary_section(self, doc: Document, extracted_data: Dict):
        """Add executive summary section"""
        doc.add_heading('Executive Summary', 1)
        
        summary_text = f"This document contains research findings across {len(extracted_data)} major categories. "
        summary_text += "Each category contains detailed information extracted from analyzed documents and web sources."
        
        doc.add_paragraph(summary_text)
        doc.add_paragraph()
    
    def _add_content_sections(self, doc: Document, extracted_data: Dict):
        """Add main content sections"""
        for category_name, parameters in extracted_data.items():
            # Add category heading
            doc.add_heading(category_name, 1)
            
            for param_name, content in parameters.items():
                # Add parameter heading
                doc.add_heading(param_name.replace('_', ' ').title(), 2)
                
                # Check if content suggests table format
                if self._should_format_as_table(content):
                    self._add_table_content(doc, content)
                else:
                    # Add text content
                    self._add_text_content(doc, content)
                
                # Add spacing
                doc.add_paragraph()
    
    def _should_format_as_table(self, content: str) -> bool:
        """
        Determine if content should be formatted as a table
        
        Args:
            content: The content to check
            
        Returns:
            True if should be formatted as table
        """
        # Simple heuristic: check for table indicators
        table_indicators = [
            '|', '\t\t', 'TABLE:', 'tabular format',
            'comparison', 'benchmark', 'scores'
        ]
        
        content_lower = content.lower()
        
        # Check for multiple rows with consistent delimiters
        lines = content.split('\n')
        pipe_count = sum(1 for line in lines if '|' in line)
        
        if pipe_count >= 3:  # At least 3 lines with pipes
            return True
        
        # Check for table indicators
        for indicator in table_indicators:
            if indicator in content_lower:
                return True
        
        return False
    
    def _add_table_content(self, doc: Document, content: str):
        """
        Add content formatted as a table
        
        Args:
            doc: Document object
            content: Content to format as table
        """
        try:
            lines = content.strip().split('\n')
            
            # Try to parse table structure
            table_data = []
            for line in lines:
                if '|' in line:
                    # Split by pipe and clean
                    cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                    if cells:
                        table_data.append(cells)
            
            if not table_data:
                # Fallback to regular text
                self._add_text_content(doc, content)
                return
            
            # Determine number of columns
            max_cols = max(len(row) for row in table_data)
            
            # Create table
            table = doc.add_table(rows=len(table_data), cols=max_cols)
            table.style = self.output_config.get('table_style', 'Light Grid Accent 1')
            
            # Populate table
            for i, row_data in enumerate(table_data):
                row = table.rows[i]
                for j, cell_data in enumerate(row_data):
                    if j < max_cols:
                        row.cells[j].text = cell_data
                        # Make first row bold (header)
                        if i == 0:
                            row.cells[j].paragraphs[0].runs[0].font.bold = True
            
        except Exception as e:
            self.logger.warning(f"Error creating table, using text format: {str(e)}")
            self._add_text_content(doc, content)
    
    def _add_text_content(self, doc: Document, content: str):
        """
        Add content as regular text with proper formatting
        
        Args:
            doc: Document object
            content: Content to add
        """
        # Split content into paragraphs
        paragraphs = content.split('\n\n')
        
        for para in paragraphs:
            if para.strip():
                # Check for bullet points or numbered lists
                if para.strip().startswith(('•', '-', '*', '1.', '2.', '3.')):
                    # Handle as list
                    items = para.split('\n')
                    for item in items:
                        if item.strip():
                            p = doc.add_paragraph(item.strip().lstrip('•-*'), style='List Bullet')
                else:
                    # Regular paragraph
                    doc.add_paragraph(para.strip())
    
    def _add_sources_section(self, doc: Document, sources: List[str]):
        """Add sources/references section"""
        if not sources:
            return
        
        doc.add_page_break()
        doc.add_heading('Sources and References', 1)
        
        for idx, source in enumerate(sources, 1):
            doc.add_paragraph(f"{idx}. {source}", style='List Number')
