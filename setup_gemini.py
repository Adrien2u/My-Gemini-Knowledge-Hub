"""
Gemini File Search Knowledge Hub
Uses google-genai SDK v1.51.0+ with Client() pattern for File Search API.
"""

import os
import time
import json
from google import genai
from google.genai import types
from typing import List, Dict, Optional, Set, Any


class GeminiFileSearch:
    """Interface for Google's Gemini File Search API to create queryable knowledge bases."""
    
    def __init__(self, api_key: str, model: str = 'gemini-2.5-flash'):
        """Initialize with API key and model."""
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key)
        self.model_name = model
        self.store_name: Optional[str] = None
        self.store_display_name: Optional[str] = None
        self.document_paths: List[str] = []
        self.uploaded_files: Set[str] = set()
    
    def create_file_search_store(self, display_name: str) -> str:
        """
        Create a new file search store for indexing documents.
        
        Args:
            display_name: Human-readable name for the store
            
        Returns:
            The store resource name (e.g., 'fileSearchStores/abc123')
        """
        try:
            store_config = types.CreateFileSearchStoreConfig(
                display_name=display_name
            )
            store = self.client.file_search_stores.create(config=store_config)
            self.store_name = store.name
            self.store_display_name = display_name
            print(f"[OK] Created file search store: {display_name}")
            print(f"[OK] Store name: {self.store_name}")
            return self.store_name
        except Exception as e:
            error_msg = f"Failed to create file search store: {e}"
            print(f"[ERROR] {error_msg}")
            raise RuntimeError(error_msg)
    
    def get_store_by_display_name(self, display_name: str) -> Optional[str]:
        """
        Find an existing store by its display name.
        
        Args:
            display_name: The display name to search for
            
        Returns:
            Store resource name if found, None otherwise
        """
        try:
            stores = list(self.client.file_search_stores.list())
            for store in stores:
                # Access display_name through store.config
                if hasattr(store, 'config') and store.config.display_name == display_name:
                    print(f"[OK] Found existing store: {store.name}")
                    return store.name
                # Fallback: check direct attribute
                elif hasattr(store, 'display_name') and store.display_name == display_name:
                    print(f"[OK] Found existing store: {store.name}")
                    return store.name
            print(f"[OK] No existing store found with name: {display_name}")
            return None
        except Exception as e:
            print(f"[ERROR] Failed to list stores: {e}")
            return None
    
    def get_supported_extensions(self) -> Set[str]:
        """Return set of file extensions supported by Gemini File Search."""
        return {
            '.txt', '.md', '.markdown', '.html', '.htm', '.css', '.js',
            '.json', '.xml', '.csv', '.pdf', '.doc', '.docx', '.ppt',
            '.pptx', '.xls', '.xlsx', '.py', '.java', '.c', '.cpp',
            '.h', '.hpp', '.cs', '.rb', '.go', '.rs', '.swift', '.kt',
            '.ts', '.tsx', '.jsx', '.vue', '.php', '.sql', '.sh',
            '.bash', '.ps1', '.bat', '.yaml', '.yml', '.toml', '.ini',
            '.cfg', '.conf', '.log', '.rtf', '.tex', '.r', '.rmd'
        }
    
    def is_supported_file(self, file_path: str) -> bool:
        """Check if a file type is supported for upload."""
        _, ext = os.path.splitext(file_path)
        return ext.lower() in self.get_supported_extensions()
    
    def upload_file(self, file_path: str) -> Optional[str]:
        """
        Upload a single file to the file search store.
        
        Args:
            file_path: Path to the file to upload
            
        Returns:
            File resource name if successful, None otherwise
        """
        if not self.store_name:
            print("[ERROR] No store initialized. Call create_file_search_store first.")
            return None
        
        if not os.path.isfile(file_path):
            print(f"[ERROR] File not found: {file_path}")
            return None
        
        if not self.is_supported_file(file_path):
            print(f"[ERROR] Unsupported file type: {file_path}")
            return None
        
        display_name = os.path.basename(file_path)
        
        try:
            # Upload file to the store using upload_to_file_search_store
            upload_op = self.client.file_search_stores.upload_to_file_search_store(
                file=file_path,
                file_search_store_name=self.store_name,
                config={'display_name': display_name}
            )
            
            # Wait for upload operation to complete
            max_wait_time = 300  # 5 minutes
            elapsed = 0
            
            while not upload_op.done and elapsed < max_wait_time:
                time.sleep(2)
                elapsed += 2
                # CRITICAL: Pass the operation object, not .name
                upload_op = self.client.operations.get(upload_op)
            
            if upload_op.done:
                if hasattr(upload_op, 'error') and upload_op.error:
                    print(f"[ERROR] Upload failed for {display_name}: {upload_op.error}")
                    return None
                
                self.uploaded_files.add(file_path)
                print(f"[OK] Uploaded and indexed: {display_name}")
                # Return display_name as success indicator (result.name may not exist)
                return display_name
            else:
                print(f"[ERROR] Upload timed out for {display_name}")
                return None
                
        except Exception as e:
            print(f"[ERROR] Failed to upload {display_name}: {e}")
            return None
    
    def upload_documents(self, document_paths: List[str]) -> Dict[str, Any]:
        """
        Upload multiple documents/directories to the file search store.
        
        Args:
            document_paths: List of file paths or directory paths
            
        Returns:
            Dictionary with upload statistics
        """
        if not self.store_name:
            error_msg = "No store initialized. Call create_file_search_store first."
            print(f"[ERROR] {error_msg}")
            return {'success': False, 'error': error_msg}
        
        # Collect all unique files to upload
        unique_files: Set[str] = set()
        
        for path in document_paths:
            if os.path.isdir(path):
                # Walk directory recursively
                for root, dirs, files_in_dir in os.walk(path):
                    # Skip hidden directories
                    dirs[:] = [d for d in dirs if not d.startswith('.')]
                    for file in files_in_dir:
                        if not file.startswith('.'):
                            full_path = os.path.join(root, file)
                            if self.is_supported_file(full_path):
                                unique_files.add(full_path)
            elif os.path.isfile(path):
                if self.is_supported_file(path):
                    unique_files.add(path)
                else:
                    print(f"[ERROR] Unsupported file type: {path}")
            else:
                print(f"[ERROR] Path not found: {path}")
        
        if not unique_files:
            print("[ERROR] No supported files found to upload")
            return {'success': False, 'uploaded': 0, 'failed': 0, 'total': 0}
        
        print(f"[OK] Found {len(unique_files)} files to upload")
        
        # Upload each file
        successful = 0
        failed = 0
        
        for file_path in unique_files:
            result = self.upload_file(file_path)
            if result:
                successful += 1
            else:
                failed += 1
        
        print(f"[OK] Successfully uploaded {successful} files")
        if failed > 0:
            print(f"[ERROR] Failed to upload {failed} files")
        
        return {
            'success': True,
            'uploaded': successful,
            'failed': failed,
            'total': len(unique_files)
        }
    
    def query(self, query_text: str, include_citations: bool = True) -> Dict[str, Any]:
        """
        Query the knowledge base and return answer with citations.
        
        Args:
            query_text: The question or query to ask
            include_citations: Whether to extract citation information
            
        Returns:
            Dictionary containing 'answer' and 'citations' list
        """
        if not self.store_name:
            print("[ERROR] No store initialized. Cannot query.")
            return {'answer': '', 'citations': [], 'error': 'No store initialized'}
        
        try:
            # Configure file search tool
            file_search_tool = types.Tool(
                file_search=types.FileSearch(
                    file_search_store_names=[self.store_name]
                )
            )
            
            # Generate response with file search grounding
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=query_text,
                config=types.GenerateContentConfig(
                    tools=[file_search_tool]
                )
            )
            
            result: Dict[str, Any] = {
                'answer': '',
                'citations': [],
                'grounded': False
            }
            
            # Extract answer text
            if response.candidates and response.candidates[0].content:
                parts = response.candidates[0].content.parts
                if parts:
                    result['answer'] = ''.join(
                        part.text for part in parts if hasattr(part, 'text') and part.text
                    )
            
            # Extract citation sources from File Search grounding
            if include_citations and response.candidates:
                candidate = response.candidates[0]
                
                # Check for grounding metadata
                if hasattr(candidate, 'grounding_metadata'):
                    metadata = candidate.grounding_metadata
                    result['grounded'] = True
                    
                    # Extract from grounding_chunks
                    if hasattr(metadata, 'grounding_chunks') and metadata.grounding_chunks:
                        for chunk in metadata.grounding_chunks:
                            # File Search uses retrieved_context (NOT web)
                            if hasattr(chunk, 'retrieved_context') and chunk.retrieved_context:
                                ctx = chunk.retrieved_context
                                result['citations'].append({
                                    'title': getattr(ctx, 'title', 'Unknown Source'),
                                    'uri': getattr(ctx, 'uri', '') or 'File Search Result',
                                    'text_snippet': getattr(ctx, 'text', '')[:150] + '...' if getattr(ctx, 'text', '') else ''
                                })
                            # Fallback for web-based grounding (if ever used)
                            elif hasattr(chunk, 'web') and chunk.web:
                                result['citations'].append({
                                    'title': getattr(chunk.web, 'title', 'Unknown'),
                                    'uri': getattr(chunk.web, 'uri', 'Unknown'),
                                    'text_snippet': ''
                                })
                    
                    # Also check grounding_supports for additional context
                    if hasattr(metadata, 'grounding_supports') and metadata.grounding_supports:
                        for support in metadata.grounding_supports:
                            if hasattr(support, 'grounding_chunk_indices'):
                                result['support_indices'] = list(support.grounding_chunk_indices)
            
            return result
            
        except Exception as e:
            error_msg = f"Query failed: {e}"
            print(f"[ERROR] {error_msg}")
            return {'answer': '', 'citations': [], 'error': error_msg}
    
    def delete_store(self) -> bool:
        """Delete the current file search store."""
        if not self.store_name:
            print("[ERROR] No store to delete")
            return False
        
        try:
            self.client.file_search_stores.delete(name=self.store_name)
            print(f"[OK] Deleted store: {self.store_name}")
            self.store_name = None
            self.store_display_name = None
            self.uploaded_files.clear()
            return True
        except Exception as e:
            print(f"[ERROR] Failed to delete store: {e}")
            return False
    
    def list_stores(self) -> List[Dict[str, str]]:
        """List all available file search stores."""
        try:
            stores = list(self.client.file_search_stores.list())
            result = []
            for store in stores:
                display_name = ''
                if hasattr(store, 'config') and hasattr(store.config, 'display_name'):
                    display_name = store.config.display_name
                elif hasattr(store, 'display_name'):
                    display_name = store.display_name
                result.append({
                    'name': store.name,
                    'display_name': display_name
                })
            return result
        except Exception as e:
            print(f"[ERROR] Failed to list stores: {e}")
            return []
    
    def setup(self) -> bool:
        """
        Complete setup process: find/create store and upload documents.
        
        Returns:
            True if setup completed successfully
        """
        try:
            print("=== Gemini File Search Setup ===")
            
            # Step 1: Find or create store
            if self.store_display_name:
                existing = self.get_store_by_display_name(self.store_display_name)
                if existing:
                    self.store_name = existing
                    print(f"[OK] Using existing store: {self.store_name}")
                else:
                    self.create_file_search_store(self.store_display_name)
            else:
                print("[ERROR] store_display_name not set")
                return False
            
            # Step 2: Upload documents
            if self.document_paths:
                result = self.upload_documents(self.document_paths)
                if not result.get('success') or result.get('uploaded', 0) == 0:
                    print("[ERROR] No documents were uploaded")
                    return False
            else:
                print("[ERROR] No document paths configured")
                return False
            
            # Success summary
            print("\n=== Setup Complete ===")
            print(f"Store: {self.store_display_name}")
            print(f"Store ID: {self.store_name}")
            print(f"Files indexed: {len(self.uploaded_files)}")
            
            # Show user documents (exclude Hub's own files)
            hub_dir = os.path.dirname(os.path.abspath(__file__))
            user_files = [f for f in self.uploaded_files 
                         if not os.path.abspath(f).startswith(hub_dir)]
            
            if user_files:
                print("\nYour Indexed Documents:")
                sorted_files = sorted([os.path.basename(f) for f in user_files])
                for i, filename in enumerate(sorted_files[:10], 1):
                    print(f"  {i}. {filename}")
                if len(sorted_files) > 10:
                    print(f"  ... and {len(sorted_files) - 10} more")
            elif self.uploaded_files:
                print(f"\n({len(self.uploaded_files)} Hub files indexed for reference)")
            
            # Next steps
            print("\n--- What You Can Do Now ---")
            print("- Ask questions about your documents using test_query.py")
            print("- Get answers with citations from your indexed files")
            print("- Import this module in your own scripts for custom queries")
            print("\nTo add more documents: Copy files to your document folder and run setup again.")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Setup failed: {e}")
            return False


def main():
    """Main entry point for command-line usage."""
    # Load configuration
    config_path = 'project_config.json'
    
    if not os.path.exists(config_path):
        print(f"[ERROR] Configuration file not found: {config_path}")
        return
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON in config file: {e}")
        return
    
    # Validate required keys
    required_keys = ['gemini_api_key', 'store_display_name', 'documents']
    for key in required_keys:
        if key not in config:
            print(f"[ERROR] Missing required config key: {key}")
            return
    
    api_key = config['gemini_api_key']
    store_display_name = config['store_display_name']
    document_paths = config['documents']
    model = config.get('model', 'gemini-2.5-flash')
    
    if not api_key:
        print("[ERROR] API key is empty")
        return
    
    if not document_paths:
        print("[ERROR] No document paths specified")
        return
    
    # Initialize and run setup
    gemini = GeminiFileSearch(api_key, model)
    gemini.store_display_name = store_display_name
    gemini.document_paths = document_paths
    
    success = gemini.setup()
    
    if not success:
        print("[ERROR] Setup failed")


if __name__ == '__main__':
    main()
