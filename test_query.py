"""
Query testing for Gemini Knowledge Hub.
Runs test queries against the knowledge base.
"""

import json
from setup_gemini import GeminiFileSearch


def main():
    """Load GeminiFileSearch instance and test a query."""
    print("=== Query Testing ===\n")
    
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
        gemini.document_paths = config['documents']

        if not gemini.store_display_name:
            print("[ERROR] store_display_name is not set in config")
            return

        # Try to get existing store
        existing_store = gemini.get_store_by_display_name(gemini.store_display_name)
        if existing_store:
            gemini.store_name = existing_store
        else:
            print("[ERROR] No existing store found. Run setup_gemini.py first.")
            return
        
        # Test query
        test_query = "What are best practices for code documentation?"
        print(f"Query: {test_query}\n")
        
        result = gemini.query(test_query)
        
        if result.get('answer'):
            print("[OK] Query successful\n")
            print(f"Answer:\n{result['answer']}\n")
            
            if result.get('citations'):
                print(f"Citations ({len(result['citations'])} found):")
                for i, citation in enumerate(result['citations'], 1):
                    print(f"  {i}. {citation['title']}")
                    if citation.get('uri'):
                        print(f"     URI: {citation['uri']}")
                    if citation.get('text_snippet'):
                        print(f"     Snippet: {citation['text_snippet'][:80]}...")
            else:
                print("[ERROR] No citations found - knowledge base may not be properly indexed")
        else:
            error = result.get('error', 'Unknown error')
            print(f"[ERROR] Query failed: {error}")
            
    except FileNotFoundError:
        print("[ERROR] project_config.json not found")
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")


if __name__ == '__main__':
    main()
