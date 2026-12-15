# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ESL Educational NLP Agent built with LangGraph - an adaptive tutoring system for ESL students (Grades 1-12). The agent generates reading passages aimed at an approximate Lexile-style target for each student, teaches vocabulary, asks comprehension questions, and adapts difficulty between sessions through the saved student model. In-session routing (curriculum_router) is disabled for now: a session is one round.

## Project Structure

The project follows a professional Python package structure with clear separation of concerns:

```
EnglishUnseenTutorAgent/
├── src/esl_tutor/           # Main package
│   ├── models/              # Domain models and state
│   ├── services/            # Persistence and external integrations
│   ├── nodes/               # LangGraph node functions
│   ├── graph/               # Graph construction
│   ├── utils/               # Utility functions (Lexile, etc.)
│   ├── config/              # Configuration and settings
│   └── main.py              # Entry point
├── tests/                   # Unit and integration tests
├── artifacts/               # Generated files (DB, logs)
├── resources/               # Documentation and extension guides
└── requirements.txt         # Dependencies
```

## Running the Agent

**Installation:**
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

**Configuration:**
1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Add your Anthropic API key to `.env`:
```bash
ANTHROPIC_API_KEY=your_api_key_here
```

The application will automatically load environment variables from the `.env` file.

**Quick test (using module):**
```bash
cd src
python -m esl_tutor.main --student-id stu_001 --name Gilli --grade 7
```

**Using installed command:**
```bash
pip install -e .
esl-tutor --student-id stu_001 --name Gilli --grade 7
```

**CLI Options:**
- `--student-id`: Unique student identifier (default: stu_001)
- `--name`: Student's name (default: Gilli)
- `--grade`: Grade level 1-12 (default: 7)
- `--native-language`: Native language (default: Hebrew)
- `--topic`: Starting topic (default: daily life)
- `--provider`: `anthropic` (default) or `ollama`
- `--ollama-model`: Ollama model (default: `OLLAMA_MODEL` or qwen3-coder:30b); only used with `--provider ollama`

**Programmatic usage:**
```python
from esl_tutor.main import run_session

run_session(
    student_id="stu_002",
    name="Alex",
    grade=8,
    native_language="Mandarin",
    starting_topic="science and discovery",
)
```

## Architecture

**LangGraph State Machine:**
The agent is designed as a directed graph with conditional routing. **Currently the routing is disabled** (`graph/builder.py`): `update_student_model` goes straight to `end_session`, so a session is one round. The full design:

```
START → intake → scaffold_vocabulary → generate_passage → generate_qa
      → present_and_collect → assess_answers → give_feedback
      → update_student_model → curriculum_router
            ├─► scaffold_vocabulary (advance/remediate: new topic or simpler)
            ├─► generate_passage (repeat: same topic, similar difficulty)
            └─► end_session (max turns reached)
```

**Key Components:**

1. **Student Model (StudentModel)**: Persistent learner profile with multi-dimensional skill tracking:
   - `reading_level`, `vocabulary_score`, `comprehension_score`, `inference_score`, `grammar_score` (0.0-1.0)
   - `frustration_signal`: triggers easier content after 2 consecutive low scores
   - `current_topic`, `topics_completed`: curriculum progression through `TOPIC_SEQUENCE`

2. **Lexile-style target (target_lexile)**: An approximate target from a grade-to-range table; the LLM is prompted with it, the text is not measured. Calculates passage difficulty based on grade + reading_level percentile within grade band. Reduces by up to 100L when frustration_signal=True, floored at the bottom of the grade's range.

3. **Assessment Node (assess_answers_node)**: Uses LLM as flexible evaluator tolerant of ESL spelling errors. Returns partial credit (0.0-1.0) and formative feedback at simplified Lexile level.

4. **Adaptive Update (update_student_model_node)**: EMA (α=0.3) updates skill scores per question type. Overall reading_level = weighted average (30% comprehension, 25% vocab, 25% inference, 20% grammar).

5. **Curriculum Router (curriculum_router_node)**: Decision logic based on session average:
   - `< 50%` → remediate (same topic, easier)
   - `50-70%` → repeat (same topic, similar)
   - `≥ 70%` → advance (next topic in sequence)

**Persistence:**
- SQLite database (`artifacts/student_models.db`) stores serialized StudentModel JSON
- Auto-creates table on first run
- Load/save handled by `StudentModelDB` class in `src/esl_tutor/services/persistence.py`
- Access via `get_db()` singleton function

**Two LLM Instances:**
- Factory functions in `src/esl_tutor/config/settings.py`
- `get_llm()` (temperature=0.7): creative content generation (passages, vocabulary)
- `get_llm_structured()` (temperature=0.2): deterministic assessment and JSON-structured outputs

## Data Flow

All node functions are in `src/esl_tutor/nodes/`:

1. **intake_node** (`nodes/intake.py`): Loads existing student from DB or initializes new
2. **scaffold_vocabulary_node** (`nodes/content_generation.py`): Pre-teaches 6 words for upcoming passage
3. **generate_passage_node** (`nodes/content_generation.py`): Creates text aimed at the Lexile-style target, incorporating scaffold words
4. **generate_qa_node** (`nodes/content_generation.py`): Generates 4 questions (comprehension, vocabulary_in_context, inference, grammar_pattern)
5. **present_and_collect_node** (`nodes/interaction.py`): **⚠️ Stub for UI integration** - currently uses `input()` for CLI
6. **assess_answers_node** (`nodes/assessment.py`): LLM grades each answer, returns is_correct + score + explanation
7. **give_feedback_node** (`nodes/assessment.py`): Prints per-question feedback + session percentage
8. **update_student_model_node** (`nodes/adaptation.py`): Updates all skill dimensions via EMA, saves to DB
9. **curriculum_router_node** (`nodes/adaptation.py`): Routes to next action based on performance (not wired into the graph for now)

## Constants & Configuration

All configuration in `src/esl_tutor/config/settings.py`:

**Model:** `MODEL_NAME = "claude-sonnet-5-5"`

**Database:** `DB_PATH = "artifacts/student_models.db"`

**Grade → Lexile Mapping:** `GRADE_LEXILE` dict in `src/esl_tutor/utils/lexile.py` maps grades 1-12 to (low, high) Lexile bounds (e.g., Grade 5: 830-1010L).

**Topic Sequence:** `TOPIC_SEQUENCE` = 10 topics from "daily life" to "academic writing". Router advances linearly through this curriculum.

**Passage Length:**
- Grades 1-3: 80-120 words
- Grades 4-6: 150-250 words
- Grades 7-12: 250-400 words

## Production Integration Points

**Frontend Replacement:**
Replace `present_and_collect_node` in `src/esl_tutor/nodes/interaction.py` with:
- Web UI (React/Vue) posting answers to REST endpoint
- Mobile app (Flutter/React Native)
- Voice interface for early learners

**Extending the Graph:**
See `resources/extensions.md` for detailed extension ideas:
- Insert `image_generation_node` after `generate_passage` for visual learners (Grades 1-3)
- Add `write_response_node` for free-text writing assessment (Grades 7-12)
- Insert `motivational_break_node` when `frustration_signal=True`

**Advanced Student Modeling:**
Current EMA approach in `src/esl_tutor/nodes/adaptation.py` is a placeholder. For production:
- Replace with Bayesian Knowledge Tracer (BKT) using py-bkt
- Or Item Response Theory (IRT) model for more precise skill estimation

**Teacher Dashboard:**
Expose StudentModel via FastAPI endpoint:
```python
from esl_tutor.services import get_db

@app.get("/students/{student_id}")
def get_student(student_id: str):
    student = get_db().load(student_id)
    return student.dict() if student else {"error": "Not found"}
```

## Development

**Running tests:**
```bash
pytest tests/ -v
```

**Test specific modules:**
```bash
pytest tests/test_utils/test_lexile.py -v
pytest tests/test_models/test_domain.py -v
```


## Debugging

**Database inspection:**
```bash
sqlite3 artifacts/student_models.db "SELECT student_id, json_extract(model_json, '$.reading_level') FROM student_models;"
```

**Graph visualization:**
LangGraph supports Mermaid diagram export - useful for onboarding new developers to the state machine.

**Lexile calculation troubleshooting:**
If passages feel too hard/easy, verify `target_lexile()` in `src/esl_tutor/utils/lexile.py` is interpolating correctly within grade band and applying frustration penalty.

## Key Files Reference

- **Models**: `src/esl_tutor/models/domain.py` - StudentModel, QAPair, AssessmentResult
- **State**: `src/esl_tutor/models/state.py` - AgentState TypedDict
- **Config**: `src/esl_tutor/config/settings.py` - LLM instances, constants
- **Utils**: `src/esl_tutor/utils/lexile.py` - Lexile calculations
- **Database**: `src/esl_tutor/services/persistence.py` - StudentModelDB
- **Graph**: `src/esl_tutor/graph/builder.py` - build_graph()
- **Entry**: `src/esl_tutor/main.py` - run_session(), CLI
