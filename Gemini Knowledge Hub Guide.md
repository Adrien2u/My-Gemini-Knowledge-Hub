# Gemini Knowledge Hub Guide

The **Gemini Knowledge Hub** is a Python-based interface for Google's Gemini File Search API. It creates queryable knowledge bases from local documents with citation support.

## Project Overview

The `GeminiFileSearch` class provides:
- **Store Management**: Create/retrieve file search stores
- **Document Ingestion**: Recursive upload of supported files (PDF, TXT, MD, DOCX, etc.)
- **Querying**: Semantic search with file search grounding
- **Citation Handling**: Automatic extraction of source attributions

**Key Scripts:**
- `setup_gemini.py`: Core `GeminiFileSearch` class
- `validate_setup.py`: Pre-flight environment check
- `verify_system.py`: Verify existing stores
- `test_query.py`: Query testing

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- Google Cloud Project with Gemini API access
- API Key from Google AI Studio

### 2. Install Dependencies
```bash
pip install google-genai python-dotenv
```
**Important:** Use `google-genai` v1.51.0+ (NOT `google-generativeai`)

### 3. Configuration
Edit `project_config.json`:
```json
{
  "gemini_api_key": "YOUR_API_KEY_HERE",
  "store_display_name": "My Knowledge Base",
  "documents": [
    "C:\\Path\\To\\Your\\Documents"
  ],
  "model": "gemini-2.5-flash"
}
```

### 4. Validation
```bash
python validate_setup.py
```

### 5. Run Setup
```bash
python setup_gemini.py
```

## API Reference

### `GeminiFileSearch` Class

Uses `google.genai.Client()` pattern (NOT `google.generativeai`).

#### `__init__(self, api_key: str, model: str = 'gemini-2.5-flash')`
Initialize with API key and model.

#### `create_file_search_store(self, display_name: str) -> str`
Create new file search store. Returns store resource name.

#### `get_store_by_display_name(self, display_name: str) -> Optional[str]`
Find existing store by display name.

#### `upload_documents(self, document_paths: List[str]) -> Dict[str, Any]`
Upload files/directories. Returns stats dict.

#### `query(self, query_text: str) -> Dict[str, Any]`
Query knowledge base. Returns:
- `answer`: Generated response text
- `citations`: List with `title`, `uri`, `text_snippet`
- `grounded`: Boolean indicating file search grounding

## Usage Examples

### Basic Query
```python
from setup_gemini import GeminiFileSearch
import json

with open('project_config.json', 'r') as f:
    config = json.load(f)

gemini = GeminiFileSearch(config['gemini_api_key'])
gemini.store_display_name = config['store_display_name']
gemini.document_paths = config['documents']

gemini.setup()

result = gemini.query("What are the key takeaways?")
print(result['answer'])
```

### Handling Citations
```python
result = gemini.query("Explain the safety protocols.")
for citation in result['citations']:
    print(f"Source: {citation['title']}")
    print(f"Snippet: {citation['text_snippet']}")
```

---

## Troubleshooting

### 1. NameError: name 'Any' is not defined
**Cause:** Missing `Any` in typing imports.
**Solution:** Ensure imports include:
```python
from typing import List, Dict, Optional, Set, Any
```

### 2. UnicodeEncodeError with checkmarks (Windows)
**Cause:** Windows PowerShell cannot display Unicode characters like checkmarks.
**Error:** `UnicodeEncodeError: 'charmap' codec can't encode character`
**Solution:** All print statements use ASCII:
- Use `[OK]` instead of Unicode checkmarks
- Use `[ERROR]` instead of Unicode X marks
- Set `PYTHONIOENCODING=utf-8` environment variable

### 3. 'str' object has no attribute 'name'
**Cause:** Incorrect API operation polling. Passing `.name` string instead of operation object.
**Wrong:**
```python
upload_op = self.client.operations.get(upload_op.name)  # WRONG
```
**Correct:**
```python
upload_op = self.client.operations.get(upload_op)  # Pass object, not .name
```

### 4. Citations not appearing (0 citations)
**Cause:** Code checking `chunk.web` instead of `chunk.retrieved_context`.
**Solution:** File Search uses `retrieved_context`, not `web`:
```python
if hasattr(chunk, 'retrieved_context') and chunk.retrieved_context:
    ctx = chunk.retrieved_context
    # Extract citation from ctx
```

### 5. AttributeError: module has no attribute 'list_file_stores'
**Cause:** Using wrong SDK (`google.generativeai` instead of `google.genai`).
**Solution:** Use correct imports:
```python
from google import genai  # NOT google.generativeai

client = genai.Client(api_key=api_key)
stores = list(client.file_search_stores.list())  # NOT genai.list_file_stores()
```

### 6. Store retrieval returning None
**Cause:** Display name mismatch or store deleted.
**Solution:**
1. Check `store_display_name` in config matches exactly
2. Store names accessed via `store.config.display_name`
3. Run `setup_gemini.py` to create new store if needed

### 7. API key authentication failed
**Cause:** Invalid, expired, or quota-exceeded API key.
**Solution:**
1. Verify key in Google AI Studio
2. Check quota limits
3. Generate new key if needed

### 8. No supported files found
**Cause:** Files in document path have unsupported extensions.
**Supported extensions:** `.txt`, `.md`, `.pdf`, `.doc`, `.docx`, `.html`, `.json`, `.py`, `.js`, `.csv`, and many more code/text formats.

---

## SDK Version Notes

This project uses **google-genai** SDK (v1.51.0+) with the Client() pattern:

```python
from google import genai
client = genai.Client(api_key=api_key)
```

**NOT** the older google-generativeai pattern:
```python
# DEPRECATED - DO NOT USE
import google.generativeai as genai
genai.configure(api_key=api_key)
```
