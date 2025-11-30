# AI Setup Prompt for Gemini Knowledge Hub

## Setup Steps

1. **Validate Environment**
   ```bash
   C:\Users\Adrie\AppData\Local\Programs\Python\Python312\python.exe validate_setup.py
   ```

2. **Create Knowledge Base**
   ```bash
   C:\Users\Adrie\AppData\Local\Programs\Python\Python312\python.exe setup_gemini.py
   ```

3. **Verify Setup**
   ```bash
   C:\Users\Adrie\AppData\Local\Programs\Python\Python312\python.exe verify_system.py
   C:\Users\Adrie\AppData\Local\Programs\Python\Python312\python.exe test_query.py
   ```

## Store Name Format
- Expected format: `fileSearchStores/my-knowledge-base-xxxxxxxx`
- Generated automatically by Google Gemini API

## API Key
- Located in `project_config.json`
- Format: `AIza...`

## Model
- Default: `gemini-2.5-flash`
- Configurable in `project_config.json`