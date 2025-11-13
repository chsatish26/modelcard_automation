"""
Research Agent Module
Main orchestrator for the research agent system
"""

import json
import logging
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

from document_processor import DocumentProcessor
from web_searcher import WebSearcher
from bedrock_client import BedrockLLMClient
from document_generator import DocumentGenerator


class ResearchAgent:
    """Main research agent that coordinates all components"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.logger.info("Initializing research agent components...")
        
        self.doc_processor = DocumentProcessor(config)
        self.web_searcher = WebSearcher(config)
        self.llm_client = BedrockLLMClient(config)
        self.doc_generator = DocumentGenerator(config)
        
        # Load template
        self.template = self._load_template()
        
        self.logger.info("Research agent initialized successfully")
    
    def _load_template(self) -> Dict:
        """Load the model card template"""
        template_path = self.config.get('paths', {}).get('template_file')
        
        if not template_path:
            raise ValueError("Template file path not specified in config")
        
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                template = json.load(f)
            
            self.logger.info(f"Loaded template with {len(template.get('categories', []))} categories")
            return template
            
        except Exception as e:
            self.logger.error(f"Error loading template: {str(e)}")
            raise
    
    def run_research(self) -> bool:
        """
        Run the complete research process
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info("=" * 80)
            self.logger.info("Starting research agent process")
            self.logger.info("=" * 80)
            
            # Step 1: Test Bedrock connection
            self.logger.info("\n[1/6] Testing AWS Bedrock connection...")
            if not self.llm_client.test_connection():
                self.logger.error("Bedrock connection test failed. Please check your AWS credentials and configuration.")
                return False
            
            # Step 2: Process input documents
            self.logger.info("\n[2/6] Processing input documents...")
            input_folder = self.config.get('paths', {}).get('input_folder')
            documents = self.doc_processor.process_input_folder(input_folder)
            
            if not documents:
                self.logger.warning("No documents found in input folder")
            
            # Step 3: Fetch web content
            self.logger.info("\n[3/6] Fetching web content...")
            web_links = self.config.get('web_links', [])
            web_contents = []
            
            if web_links:
                web_contents = self.web_searcher.fetch_configured_links(web_links)
                self.logger.info(f"Fetched content from {len(web_contents)} web sources")
            else:
                self.logger.warning("No web links configured")
            
            # Step 4: Combine all sources
            self.logger.info("\n[4/6] Combining sources...")
            combined_sources = self._combine_sources(documents, web_contents)
            
            if not combined_sources:
                self.logger.error("No sources available for research")
                return False
            
            self.logger.info(f"Total combined content: {len(combined_sources)} characters")
            
            # Step 5: Extract information for each category and parameter
            self.logger.info("\n[5/6] Extracting information using LLM...")
            extracted_data = self._extract_all_information(combined_sources)
            
            # Step 6: Generate Word document
            self.logger.info("\n[6/6] Generating Word document...")
            output_path = self._generate_output_path()
            
            metadata = {
                'author': self.config.get('output_formatting', {}).get('author', 'Research Agent'),
                'date': datetime.now().strftime(self.config.get('output_formatting', {}).get('date_format', '%Y-%m-%d %H:%M:%S')),
                'model': self.config.get('bedrock', {}).get('primary_model', 'Unknown'),
                'sources_count': len(documents) + len(web_contents)
            }
            
            success = self.doc_generator.create_document(
                extracted_data=extracted_data,
                output_path=output_path,
                metadata=metadata
            )
            
            if success:
                self.logger.info("=" * 80)
                self.logger.info(f"Research completed successfully!")
                self.logger.info(f"Output document: {output_path}")
                self.logger.info("=" * 80)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error during research process: {str(e)}", exc_info=True)
            return False
    
    def _combine_sources(self, documents: List[Dict], web_contents: List[Dict]) -> str:
        """
        Combine all sources into a single text
        
        Args:
            documents: List of processed documents
            web_contents: List of web content
            
        Returns:
            Combined source text
        """
        combined = []
        
        # Add document content
        if documents:
            combined.append("=" * 80)
            combined.append("LOCAL DOCUMENTS")
            combined.append("=" * 80)
            combined.append(self.doc_processor.get_combined_content(documents))
        
        # Add web content
        if web_contents:
            combined.append("\n" + "=" * 80)
            combined.append("WEB SOURCES")
            combined.append("=" * 80)
            combined.append(self.web_searcher.get_combined_web_content(web_contents))
        
        return '\n'.join(combined)
    
    def _extract_all_information(self, sources: str) -> Dict[str, Dict[str, str]]:
        """
        Extract information for all categories and parameters
        
        Args:
            sources: Combined source content
            
        Returns:
            Nested dictionary with extracted information
        """
        extracted_data = {}
        
        categories = self.template.get('categories', [])
        total_parameters = sum(len(cat.get('parameters', [])) for cat in categories)
        current_param = 0
        
        self.logger.info(f"Processing {len(categories)} categories with {total_parameters} total parameters")
        
        for category in categories:
            category_id = category.get('id')
            category_name = category.get('name')
            parameters = category.get('parameters', [])
            
            self.logger.info(f"\nProcessing category: {category_name} ({len(parameters)} parameters)")
            
            extracted_data[category_name] = {}
            
            for param in parameters:
                current_param += 1
                param_name = param.get('parameter')
                prompt = param.get('prompt')
                
                self.logger.info(f"  [{current_param}/{total_parameters}] Extracting: {param_name}")
                
                # Extract information using LLM
                try:
                    content = self.llm_client.extract_information(prompt, sources)
                    extracted_data[category_name][param_name] = content
                    
                    # Log preview of extracted content
                    preview = content[:200] + "..." if len(content) > 200 else content
                    self.logger.debug(f"    Extracted: {preview}")
                    
                except Exception as e:
                    self.logger.error(f"    Error extracting {param_name}: {str(e)}")
                    extracted_data[category_name][param_name] = f"Error extracting information: {str(e)}"
        
        self.logger.info(f"\nCompleted extraction for all {total_parameters} parameters")
        return extracted_data
    
    def _generate_output_path(self) -> str:
        """Generate output file path with timestamp"""
        output_folder = self.config.get('paths', {}).get('output_folder', './output')
        
        # Create output folder if it doesn't exist
        Path(output_folder).mkdir(parents=True, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"research_report_{timestamp}.docx"
        
        return str(Path(output_folder) / filename)
    
    def search_additional_info(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Perform additional web search for specific information
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of search results
        """
        return self.web_searcher.search(query, max_results)
    
    def update_template(self, new_template_path: str) -> bool:
        """
        Update the template being used
        
        Args:
            new_template_path: Path to new template file
            
        Returns:
            True if successful
        """
        try:
            with open(new_template_path, 'r', encoding='utf-8') as f:
                self.template = json.load(f)
            
            self.logger.info(f"Updated template from {new_template_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating template: {str(e)}")
            return False
