"""
System verification for Gemini Knowledge Hub.
Tests store connectivity and query functionality.
"""

import json
from setup_gemini import GeminiFileSearch


def main():
    """Verify system setup and test a query."""
    print("=== System Verification ===\n")
    
    try:
        # Load configuration
        with open('project_config.json', 'r') as f:
            config = json.load(f)
        
        # Initialize GeminiFileSearch
        gemini = GeminiFileSearch(
            config['gemini_api_key'], 
            config.get('model', 'gemini-2.5-flash')
        )
        gemini.store_display_name = config['store_display_name']
        
        # Try to find existing store
        print("Checking for existing store...")
        existing_store = gemini.get_store_by_display_name(gemini.store_display_name)
        
        if existing_store:
            gemini.store_name = existing_store
            print(f"[OK] Store found: {existing_store}\n")
        else:
            print("[ERROR] Store not found. Run setup_gemini.py first.\n")
            
            # List available stores
            print("Available stores:")
            stores = gemini.list_stores()
            if stores:
                for store in stores:
                    print(f"  - {store['name']} ({store['display_name']})")
            else:
                print("  (none)")
            return
        
        # Test query
        test_query = "What information is available in this knowledge base?"
        print(f"Testing query: {test_query}\n")
        
        result = gemini.query(test_query)
        
        if result.get('answer'):
            print("[OK] Query successful\n")
            print(f"Answer:\n{result['answer'][:500]}...")
            
            if result.get('citations'):
                print(f"\n[OK] Citations found ({len(result['citations'])})")
                for i, citation in enumerate(result['citations'][:3], 1):
                    print(f"  {i}. {citation['title']}")
            else:
                print("\n[ERROR] No citations returned - may indicate indexing issue")
        else:
            error = result.get('error', 'Unknown error')
            print(f"[ERROR] Query failed: {error}")
            return
        
        print("\n[OK] System verification completed successfully")
        
    except FileNotFoundError:
        print("[ERROR] project_config.json not found")
    except Exception as e:
        print(f"[ERROR] Verification failed: {e}")


if __name__ == '__main__':
    main()
