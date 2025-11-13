#!/usr/bin/env python3
"""
Setup and Validation Script for Research Agent
Checks prerequisites and helps with initial configuration
"""

import sys
import subprocess
import shutil
from pathlib import Path
import json


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)


def print_status(message, status="info"):
    """Print status message with icon"""
    icons = {
        "success": "✓",
        "error": "✗",
        "warning": "⚠",
        "info": "ℹ"
    }
    icon = icons.get(status, "•")
    print(f"{icon} {message}")


def check_python_version():
    """Check if Python version is adequate"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major >= 3 and version.minor >= 8:
        print_status(f"Python {version_str} - OK", "success")
        return True
    else:
        print_status(f"Python {version_str} - Need 3.8+", "error")
        return False


def check_pip():
    """Check if pip is available"""
    print_header("Checking pip")
    
    if shutil.which("pip") or shutil.which("pip3"):
        print_status("pip is available", "success")
        return True
    else:
        print_status("pip not found", "error")
        return False


def install_dependencies():
    """Install Python dependencies"""
    print_header("Installing Dependencies")
    
    try:
        print_status("Installing packages from requirements.txt...", "info")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print_status("All dependencies installed successfully", "success")
        return True
    except subprocess.CalledProcessError as e:
        print_status(f"Failed to install dependencies: {e}", "error")
        return False


def check_aws_credentials():
    """Check if AWS credentials are configured"""
    print_header("Checking AWS Credentials")
    
    try:
        import boto3
        
        # Try to create a Bedrock client
        try:
            bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
            print_status("AWS credentials configured", "success")
            return True
        except Exception as e:
            print_status("AWS credentials not found or invalid", "warning")
            print_status("Please run: aws configure", "info")
            return False
            
    except ImportError:
        print_status("boto3 not installed yet", "info")
        return False


def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = [
        'input_docs',
        'output',
        'config'
    ]
    
    for directory in directories:
        path = Path(directory)
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            print_status(f"Created: {directory}/", "success")
        else:
            print_status(f"Exists: {directory}/", "info")
    
    return True


def validate_config():
    """Validate configuration files"""
    print_header("Validating Configuration")
    
    config_file = Path("config/config.yaml")
    template_file = Path("config/modelcard_template_plain.json")
    
    issues = []
    
    if not config_file.exists():
        print_status("config.yaml not found", "error")
        issues.append("config")
    else:
        print_status("config.yaml exists", "success")
    
    if not template_file.exists():
        print_status("modelcard_template_plain.json not found", "error")
        issues.append("template")
    else:
        print_status("modelcard_template_plain.json exists", "success")
    
    return len(issues) == 0


def check_input_docs():
    """Check for input documents"""
    print_header("Checking Input Documents")
    
    input_dir = Path("input_docs")
    
    if not input_dir.exists():
        print_status("input_docs/ directory not found", "error")
        return False
    
    files = list(input_dir.glob("*"))
    doc_files = [f for f in files if f.is_file() and f.suffix in ['.txt', '.pdf', '.docx', '.json']]
    
    if doc_files:
        print_status(f"Found {len(doc_files)} document(s)", "success")
        for doc in doc_files[:5]:  # Show first 5
            print(f"    • {doc.name}")
        if len(doc_files) > 5:
            print(f"    • ... and {len(doc_files) - 5} more")
        return True
    else:
        print_status("No documents found in input_docs/", "warning")
        print_status("Sample document will be used", "info")
        return True


def test_imports():
    """Test if all required modules can be imported"""
    print_header("Testing Module Imports")
    
    modules = [
        'boto3',
        'docx',
        'PyPDF2',
        'duckduckgo_search',
        'bs4',
        'requests',
        'yaml'
    ]
    
    failed = []
    
    for module in modules:
        try:
            __import__(module)
            print_status(f"{module} - OK", "success")
        except ImportError:
            print_status(f"{module} - MISSING", "error")
            failed.append(module)
    
    if failed:
        print_status(f"\nMissing modules: {', '.join(failed)}", "error")
        print_status("Run: pip install -r requirements.txt", "info")
        return False
    
    return True


def provide_next_steps(all_checks_passed):
    """Provide next steps based on validation results"""
    print_header("Next Steps")
    
    if all_checks_passed:
        print_status("All checks passed! You're ready to go.", "success")
        print("\nTo run the research agent:")
        print("  python main.py")
        print("\nTo see examples:")
        print("  python examples.py")
        print("\nFor more information:")
        print("  See QUICKSTART.md")
        print("  See README.md")
    else:
        print_status("Some checks failed. Please fix the issues above.", "warning")
        print("\nCommon fixes:")
        print("  • Install dependencies: pip install -r requirements.txt")
        print("  • Configure AWS: aws configure")
        print("  • Add documents to input_docs/ folder")


def main():
    """Main setup and validation function"""
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║              Research Agent - Setup & Validation               ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    checks = []
    
    # Run all checks
    checks.append(("Python Version", check_python_version()))
    checks.append(("pip", check_pip()))
    
    # Ask about installing dependencies
    if checks[-1][1]:  # If pip is available
        print("\n")
        response = input("Install/update dependencies now? (y/n): ").lower().strip()
        if response == 'y':
            checks.append(("Dependencies", install_dependencies()))
        else:
            print_status("Skipping dependency installation", "info")
            checks.append(("Dependencies", None))
    
    checks.append(("Directories", create_directories()))
    checks.append(("Configuration", validate_config()))
    checks.append(("Input Documents", check_input_docs()))
    
    # Test imports if dependencies were installed
    if any(check[0] == "Dependencies" and check[1] for check in checks):
        checks.append(("Module Imports", test_imports()))
        checks.append(("AWS Credentials", check_aws_credentials()))
    
    # Summary
    print_header("Validation Summary")
    
    for check_name, result in checks:
        if result is None:
            print_status(f"{check_name}: Skipped", "info")
        elif result:
            print_status(f"{check_name}: Pass", "success")
        else:
            print_status(f"{check_name}: Fail", "error")
    
    # Count results
    passed = sum(1 for _, result in checks if result is True)
    failed = sum(1 for _, result in checks if result is False)
    total = len([c for c in checks if c[1] is not None])
    
    print(f"\nResults: {passed}/{total} checks passed")
    
    all_checks_passed = failed == 0 and total > 0
    
    # Next steps
    provide_next_steps(all_checks_passed)
    
    return 0 if all_checks_passed else 1


if __name__ == "__main__":
    sys.exit(main())
