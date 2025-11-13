#!/usr/bin/env python3
"""
Example: Programmatic Usage of Research Agent

This script demonstrates how to use the Research Agent programmatically
with custom configurations and workflows.
"""

import sys
from pathlib import Path
import yaml
import logging

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from research_agent import ResearchAgent


def example_basic_usage():
    """Example 1: Basic usage with default configuration"""
    print("\n" + "="*80)
    print("EXAMPLE 1: Basic Usage")
    print("="*80)
    
    # Load configuration
    with open('./config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Create agent
    agent = ResearchAgent(config)
    
    # Run research
    success = agent.run_research()
    
    if success:
        print("✓ Research completed successfully!")
    else:
        print("✗ Research failed")


def example_custom_config():
    """Example 2: Using custom configuration"""
    print("\n" + "="*80)
    print("EXAMPLE 2: Custom Configuration")
    print("="*80)
    
    # Load base configuration
    with open('./config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Customize configuration
    config['bedrock']['primary_model'] = 'anthropic.claude-3-haiku-20240307-v1:0'  # Faster model
    config['bedrock']['temperature'] = 0.5  # More deterministic
    config['output_formatting']['document_title'] = 'Custom Research Report'
    
    # Create agent with custom config
    agent = ResearchAgent(config)
    
    # Run research
    success = agent.run_research()
    
    return success


def example_additional_search():
    """Example 3: Performing additional web searches"""
    print("\n" + "="*80)
    print("EXAMPLE 3: Additional Web Search")
    print("="*80)
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Load configuration
    with open('./config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Create agent
    agent = ResearchAgent(config)
    
    # Perform additional searches
    queries = [
        "Claude 3.5 Sonnet benchmarks",
        "AWS Bedrock pricing",
        "LLM model comparison 2024"
    ]
    
    for query in queries:
        print(f"\nSearching: {query}")
        results = agent.search_additional_info(query, max_results=3)
        
        for idx, result in enumerate(results, 1):
            print(f"  {idx}. {result.get('title', 'No title')}")
            print(f"     {result.get('link', 'No link')}")


def example_custom_template():
    """Example 4: Using a custom template"""
    print("\n" + "="*80)
    print("EXAMPLE 4: Custom Template")
    print("="*80)
    
    # Create a minimal custom template
    custom_template = {
        "categories": [
            {
                "id": "A",
                "name": "Basic Information",
                "parameters": [
                    {
                        "parameter": "model_name",
                        "prompt": "What is the name of this AI model?"
                    },
                    {
                        "parameter": "developer",
                        "prompt": "Who developed this model?"
                    },
                    {
                        "parameter": "capabilities",
                        "prompt": "What are the main capabilities of this model?"
                    }
                ]
            },
            {
                "id": "B",
                "name": "Performance",
                "parameters": [
                    {
                        "parameter": "benchmarks",
                        "prompt": "What are the benchmark scores for this model? Provide in table format if available."
                    }
                ]
            }
        ]
    }
    
    # Save custom template
    import json
    custom_template_path = './config/custom_template.json'
    with open(custom_template_path, 'w') as f:
        json.dump(custom_template, f, indent=2)
    
    print(f"Created custom template: {custom_template_path}")
    
    # Load configuration and update template path
    with open('./config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    config['paths']['template_file'] = custom_template_path
    
    # Create agent with custom template
    agent = ResearchAgent(config)
    
    # Run research
    success = agent.run_research()
    
    return success


def example_multiple_models():
    """Example 5: Testing multiple models"""
    print("\n" + "="*80)
    print("EXAMPLE 5: Testing Multiple Models")
    print("="*80)
    
    # Load configuration
    with open('./config/config.yaml', 'r') as f:
        base_config = yaml.safe_load(f)
    
    # Models to test
    models = [
        "anthropic.claude-3-5-sonnet-20241022-v2:0",
        "anthropic.claude-3-haiku-20240307-v1:0",
        # Add other models as needed
    ]
    
    results = {}
    
    for model in models:
        print(f"\n{'='*60}")
        print(f"Testing with model: {model}")
        print('='*60)
        
        # Create config for this model
        config = base_config.copy()
        config['bedrock']['primary_model'] = model
        
        # Create agent
        agent = ResearchAgent(config)
        
        # Run research (you might want to use a smaller template for testing)
        success = agent.run_research()
        results[model] = success
    
    # Print summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    for model, success in results.items():
        status = "✓ Success" if success else "✗ Failed"
        print(f"{model}: {status}")


def main():
    """Main function to run examples"""
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║           Research Agent - Programmatic Usage Examples         ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    print("\nAvailable Examples:")
    print("  1. Basic Usage")
    print("  2. Custom Configuration")
    print("  3. Additional Web Search")
    print("  4. Custom Template")
    print("  5. Multiple Models Testing")
    print("  0. Exit")
    
    while True:
        try:
            choice = input("\nSelect an example (0-5): ").strip()
            
            if choice == '0':
                print("Exiting...")
                break
            elif choice == '1':
                example_basic_usage()
            elif choice == '2':
                example_custom_config()
            elif choice == '3':
                example_additional_search()
            elif choice == '4':
                example_custom_template()
            elif choice == '5':
                example_multiple_models()
            else:
                print("Invalid choice. Please select 0-5.")
        
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
            break
        except Exception as e:
            print(f"Error: {str(e)}")
            logging.exception("Error in example")


if __name__ == "__main__":
    main()
