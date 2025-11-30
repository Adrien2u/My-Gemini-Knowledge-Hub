# AI Setup Prompt for Gemini Knowledge Hub

## Instructions for AI Assistant

You are setting up a Gemini File Search knowledge base. Follow these steps in order.

### Prerequisites
- Repository: `C:\Repositories\My Gemini Knowledge Hub`
- Python 3.8+ installed on system
- Valid API key in `project_config.json`
- Documents in configured path

---

## Step 1: Read the Guide
First, read `Gemini Knowledge Hub Guide.md` for context on the SDK and troubleshooting.

## Step 2: Create Virtual Environment
```powershell
cd "C:\Repositories\My Gemini Knowledge Hub"
python -m venv .venv
```

## Step 3: Activate & Install Dependencies
```powershell
.\.venv\Scripts\Activate.ps1
pip install google-genai python-dotenv
```

**Critical:** Must use `google-genai` package (NOT `google-generativeai`)

## Step 4: Validate Environment
```powershell
python validate_setup.py
```

Check for:
- [OK] Python version
- [OK] google-genai installed
- [OK] python-dotenv installed
- [OK] project_config.json valid
- [OK] API key authentication
- [OK] Document paths exist

**If validation fails:** Fix issues before proceeding.

## Step 5: Run Setup
```powershell
python setup_gemini.py
```

This will:
1. Create or find existing file search store
2. Upload and index all documents
3. Report success/failure for each file

## Step 6: Verify & Test
```powershell
python verify_system.py
python test_query.py
```

---

## Expected Outputs

### Store Name Format
`fileSearchStores/my-knowledge-base-xxxxxxxx`

### Successful Setup
```
[OK] Created file search store: My Knowledge Base
[OK] Store name: fileSearchStores/...
[OK] Uploaded and indexed: document1.pdf
[OK] Successfully uploaded X files
[OK] Ready for queries
```

### Successful Query
```
[OK] Query successful
Answer: ...
Citations (X found):
  1. document_name.pdf
```

---

## Troubleshooting Quick Reference

| Error | Fix |
|-------|-----|
| `google-genai not installed` | `pip install google-genai` |
| `API key authentication failed` | Get new key from AI Studio |
| `No supported files found` | Add .txt, .md, .pdf, .docx to doc folder |
| `UnicodeEncodeError` | Set `PYTHONIOENCODING=utf-8` |

See `Gemini Knowledge Hub Guide.md` for detailed troubleshooting.

---

## Configuration Reference

**project_config.json:**
```json
{
  "gemini_api_key": "YOUR_API_KEY",
  "store_display_name": "My Knowledge Base",
  "documents": ["C:\\Path\\To\\Documents"],
  "model": "gemini-2.5-flash"
}
```

---

## Hot-Reload Workflow

To add new documents without recreating the store:
1. Add files to document folder
2. Run `python setup_gemini.py` (finds existing store, uploads new files)
3. Query immediately - no restart needed
