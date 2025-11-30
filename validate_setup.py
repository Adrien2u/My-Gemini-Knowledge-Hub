"""
Pre-flight validation for Gemini Knowledge Hub.
Checks Python version, dependencies, config, and API connectivity.
"""

import os
import sys
import json


def check_python_version():
    """Check if Python version is 3.8 or higher."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"[OK] Python version {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"[ERROR] Python version {version.major}.{version.minor}.{version.micro} - requires 3.8+")
        return False


def check_dependencies():
    """Check if required packages are installed."""
    all_installed = True
    
    # Check google-genai
    try:
        from google import genai
        version = getattr(genai, '__version__', 'unknown')
        print(f"[OK] google-genai installed (version {version})")
    except ImportError:
        print("[ERROR] google-genai not installed")
        print("       Run: pip install google-genai")
        all_installed = False
    
    # Check python-dotenv
    try:
        import dotenv
        print("[OK] python-dotenv installed")
    except ImportError:
        print("[ERROR] python-dotenv not installed")
        print("       Run: pip install python-dotenv")
        all_installed = False
    
    return all_installed


def check_config_file():
    """Check if project_config.json exists and has required keys."""
    if not os.path.exists('project_config.json'):
        print("[ERROR] project_config.json not found")
        return False
    
    try:
        with open('project_config.json', 'r') as f:
            config = json.load(f)
        
        required_keys = ['gemini_api_key', 'store_display_name', 'documents']
        for key in required_keys:
            if key not in config:
                print(f"[ERROR] Missing required key: {key}")
                return False
            elif key == 'gemini_api_key' and not config[key]:
                print("[ERROR] API key is empty")
                return False
            elif key == 'documents' and not config[key]:
                print("[ERROR] No document paths specified")
                return False
        
        print("[OK] project_config.json valid")
        return True
    except json.JSONDecodeError:
        print("[ERROR] project_config.json is not valid JSON")
        return False


def test_api_key(api_key):
    """Test API key authentication using google-genai Client."""
    try:
        from google import genai
        
        client = genai.Client(api_key=api_key)
        
        # Try to list models to validate key
        models = list(client.models.list())
        if models:
            print("[OK] API key authentication successful")
            return True
        else:
            print("[ERROR] API key authentication failed - no models returned")
            return False
    except Exception as e:
        print(f"[ERROR] API key authentication failed: {e}")
        return False


def check_document_paths(documents):
    """Check if document paths exist."""
    valid_paths = 0
    
    for path in documents:
        if os.path.exists(path):
            if os.path.isdir(path):
                try:
                    files = os.listdir(path)
                    file_count = len([f for f in files if os.path.isfile(os.path.join(path, f))])
                    print(f"[OK] Directory exists: {path} ({file_count} files)")
                    valid_paths += 1
                except PermissionError:
                    print(f"[ERROR] Cannot access directory: {path}")
            elif os.path.isfile(path):
                print(f"[OK] File exists: {path}")
                valid_paths += 1
        else:
            print(f"[ERROR] Path does not exist: {path}")
    
    return valid_paths > 0


def main():
    """Run all validation checks."""
    print("=== Pre-flight Validation ===\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Config File", check_config_file),
    ]
    
    all_passed = True
    for name, check_func in checks:
        print(f"Checking {name}...")
        if not check_func():
            all_passed = False
        print()
    
    if not all_passed:
        print("[ERROR] Validation failed. Please fix issues before proceeding.")
        return False
    
    # Load config for further checks
    try:
        with open('project_config.json', 'r') as f:
            config = json.load(f)
        
        print("Checking API Key...")
        if not test_api_key(config['gemini_api_key']):
            all_passed = False
        print()
        
        print("Checking Document Paths...")
        if not check_document_paths(config['documents']):
            all_passed = False
        print()
            
    except Exception as e:
        print(f"[ERROR] Failed to load config: {e}")
        all_passed = False
    
    if all_passed:
        print("[OK] All validation checks passed. Ready to proceed.")
    else:
        print("[ERROR] Validation failed. Please fix issues before proceeding.")
    
    return all_passed


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
