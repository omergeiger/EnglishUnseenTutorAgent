# ESL Tutor Agent - Setup Guide

## Quick Start

### 1. Clone and Navigate
```bash
cd EnglishUnseenTutorAgent
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
pip install -e .
```

### 4. Configure API Key

**Step 4.1: Copy the example environment file**
```bash
cp .env.example .env
```

**Step 4.2: Get your Anthropic API key**
- Visit https://console.anthropic.com/settings/keys
- Create a new API key if you don't have one
- Copy the key (starts with `sk-ant-`)

**Step 4.3: Edit .env file**
```bash
# Open .env in your text editor
nano .env  # or vim, code, etc.
```

Replace `your_api_key_here` with your actual key:
```bash
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
```

### 5. Verify Setup
```bash
python scripts/check_setup.py
```

You should see:
```
✅ All checks passed! Setup is complete.
```

### 6. Run the Agent
```bash
esl-tutor --help
esl-tutor --student-id stu_001 --name Gilli --grade 7
```

No API key? Run locally with Ollama instead (see the README):
```bash
pip install -e ".[ollama]"
esl-tutor --provider ollama --ollama-model llama3.1:8b
```

## Where API Calls Are Made

The Anthropic API is called in these locations:

1. **LLM Initialization** (`src/esl_tutor/config/settings.py`):
   ```python
   def get_llm(temperature: float = 0.7) -> ChatAnthropic:
       # Creates ChatAnthropic instance
       # Reads ANTHROPIC_API_KEY from environment
   ```

2. **Content Generation** (`src/esl_tutor/nodes/content_generation.py`):
   - `scaffold_vocabulary_node()` - Generates vocabulary words
   - `generate_passage_node()` - Creates reading passages
   - `generate_qa_node()` - Generates questions

3. **Assessment** (`src/esl_tutor/nodes/assessment.py`):
   - `assess_answers_node()` - Grades student answers using LLM

## API Key Loading Process

```
1. Application starts
   ↓
2. config/settings.py imports dotenv
   ↓
3. load_dotenv() reads .env file from project root
   ↓
4. ANTHROPIC_API_KEY loaded into os.environ
   ↓
5. ChatAnthropic reads API key from environment
   ↓
6. API calls use this key automatically
```

## Environment Variables

All environment variables are loaded from `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | *required* | Your Anthropic API key |
| `ESL_TUTOR_KEY_FILE` | *unset* | Optional file holding the key, used when `ANTHROPIC_API_KEY` is not set |
| `MODEL_NAME` | `claude-sonnet-5-5` | Claude model to use |
| `OLLAMA_MODEL` | `qwen3-coder:30b` | Model for `--provider ollama` |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |
| `DB_PATH` | `artifacts/student_models.db` | Database file path |

## Troubleshooting

### "ANTHROPIC_API_KEY not found" Error

**Problem**: The API key isn't set in your environment.

**Solution**:
1. Make sure `.env` file exists: `ls -la .env`
2. Check that it contains your key: `cat .env | grep ANTHROPIC_API_KEY`
3. Verify the key doesn't have the placeholder value
4. Run the verification script: `python scripts/check_setup.py`

### ".env file not found" Error

**Problem**: You haven't created the `.env` file.

**Solution**:
```bash
cp .env.example .env
# Then edit .env and add your API key
```

### API Key Format Issues

**Correct format**: `sk-ant-api03-...`

Common issues:
- ❌ Extra quotes: `ANTHROPIC_API_KEY="sk-ant-..."` (remove quotes)
- ❌ Extra spaces: `ANTHROPIC_API_KEY= sk-ant-...` (no space after =)
- ❌ Wrong variable name: `ANTHROPIC_KEY=...` (must be ANTHROPIC_API_KEY)

**Correct format in .env**:
```bash
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

### Test API Key Without Running Full Agent

```python
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv('ANTHROPIC_API_KEY')
print(f'API key loaded: {key[:15]}...' if key else 'No API key found')
"
```

## Security Notes

⚠️ **Important**:
- Never commit your `.env` file to git
- `.env` is in `.gitignore` by default
- Only share `.env.example` (with placeholder values)
- Rotate your API key if it's accidentally exposed

## Alternative: Using Environment Variables

If you prefer not to use a `.env` file, you can set the environment variable directly:

**macOS/Linux**:
```bash
export ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
esl-tutor --help
```

**Windows PowerShell**:
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-api03-your-key-here"
esl-tutor --help
```

**Windows CMD**:
```cmd
set ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
esl-tutor --help
```

However, using `.env` is recommended for development as it persists across terminal sessions.
