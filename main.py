#!/usr/bin/env python3
"""
Research Agent - Main Entry Point
Orchestrates document analysis, web research, and report generation using AWS Bedrock LLMs
"""

import sys
import logging
from pathlib import Path
import yaml
from datetime import datetime

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from research_agent import ResearchAgent


def setup_logging(config: dict) -> logging.Logger:
    """
    Set up logging configuration
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Configured logger
    """
    log_config = config.get('logging', {})
    log_level = getattr(logging, log_config.get('level', 'INFO'))
    log_file = log_config.get('log_file', './output/research_agent.log')
    console_output = log_config.get('console_output', True)
    
    # Create output directory if it doesn't exist
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    # Configure logging
    handlers = []
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(log_level)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    handlers.append(file_handler)
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_formatter = logging.Formatter(
            '%(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        handlers.append(console_handler)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        handlers=handlers
    )
    
    return logging.getLogger(__name__)


def load_config(config_path: str = './config/config.yaml') -> dict:
    """
    Load configuration from YAML file
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        print(f"Error loading configuration: {str(e)}")
        sys.exit(1)


def print_banner():
    """Print application banner"""
    banner = """
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║              AI RESEARCH AGENT WITH AWS BEDROCK                ║
    ║                                                                ║
    ║     Document Analysis • Web Research • Report Generation       ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def validate_config(config: dict, logger: logging.Logger) -> bool:
    """
    Validate configuration
    
    Args:
        config: Configuration dictionary
        logger: Logger instance
        
    Returns:
        True if valid, False otherwise
    """
    required_keys = ['bedrock', 'paths', 'web_search']
    
    for key in required_keys:
        if key not in config:
            logger.error(f"Missing required configuration section: {key}")
            return False
    
    # Check paths
    paths = config.get('paths', {})
    input_folder = Path(paths.get('input_folder', './input_docs'))
    template_file = Path(paths.get('template_file', './config/modelcard_template_plain.json'))
    
    if not input_folder.exists():
        logger.warning(f"Input folder does not exist: {input_folder}")
        logger.warning("Creating input folder...")
        input_folder.mkdir(parents=True, exist_ok=True)
    
    if not template_file.exists():
        logger.error(f"Template file not found: {template_file}")
        return False
    
    return True


def main():
    """Main entry point"""
    try:
        # Print banner
        print_banner()
        
        # Load configuration
        config = load_config()
        
        # Setup logging
        logger = setup_logging(config)
        
        logger.info("Starting Research Agent")
        logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Validate configuration
        if not validate_config(config, logger):
            logger.error("Configuration validation failed")
            return 1
        
        # Display configuration summary
        logger.info("\nConfiguration Summary:")
        logger.info(f"  LLM Model: {config.get('bedrock', {}).get('primary_model')}")
        logger.info(f"  Region: {config.get('bedrock', {}).get('region')}")
        logger.info(f"  Input Folder: {config.get('paths', {}).get('input_folder')}")
        logger.info(f"  Output Folder: {config.get('paths', {}).get('output_folder')}")
        logger.info(f"  Web Links: {len(config.get('web_links', []))} configured")
        
        # Create and run research agent
        agent = ResearchAgent(config)
        success = agent.run_research()
        
        if success:
            logger.info("\n✓ Research agent completed successfully!")
            return 0
        else:
            logger.error("\n✗ Research agent failed")
            return 1
            
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user")
        return 130
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
