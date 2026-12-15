# English Unseen Tutor Agent

An adaptive reading tutor for students learning English as a second
language (ESL), Grades 1-12, built as a LangGraph state machine. It
practices the "unseen": a short passage the student has not read before,
followed by questions on it.

For developers and educators who want to see how an LLM tutor can keep a
persistent learner model and adjust difficulty from one session to the
next. It runs in the terminal, with Claude or with a local model through
Ollama.

Status: **Prototype.**

A real session, run locally with Ollama (`qwen3-coder:30b`), no API key.
The answers were picked by a simulated student (a small local model).

![Vocabulary guide and the generated passage](docs/session-vocabulary-passage.png)

![Questions, answers, feedback and the updated reading level](docs/session-questions-feedback.png)

The same student comes back: the saved model is loaded, and the next
passage is aimed higher.

![A returning student's second session](docs/returning-student.png)

## What a session does

1. Loads the student from a local SQLite file, or creates a new one.
2. Pre-teaches 6 vocabulary words for the topic, in simpler language.
3. Writes a passage for the student's grade and topic, aimed at an
   approximate Lexile-style target (see "Difficulty" below).
4. Asks 4 questions: comprehension, vocabulary in context, inference and a
   grammar pattern. The student types the answers.
5. Grades each answer with the LLM (lenient on spelling, partial credit
   from 0.0 to 1.0) and prints short formative feedback.
6. Updates the learner model (comprehension, vocabulary, inference,
   grammar and an overall reading level) and saves it.

### Difficulty

Difficulty adapts **between sessions**, through the saved learner model:
the next session's passage target follows the updated reading level, and
after two sessions in a row below 40% a frustration signal lowers it by up
to 100, never below the bottom of the grade's range.

In-session routing (the `curriculum_router` node: advance, repeat or
remediate within one session, and move through the topic sequence) is
written but **disabled for now**. A session is one round: one passage, four
questions, feedback, then it ends. See `src/esl_tutor/graph/builder.py`.

The passage target is an approximate Lexile-style number from a
grade-to-range table in `src/esl_tutor/utils/lexile.py`, taken from the
per-grade text ranges MetaMetrics publishes (which refine the Common Core
Appendix A grade bands). The LLM is asked
to write at about that level; the text is not measured or certified.
Lexile is a trademark of MetaMetrics; this project is not affiliated.

## Quickstart

Requires Python 3.9 or newer.

```bash
git clone https://github.com/omergeiger/EnglishUnseenTutorAgent.git
cd EnglishUnseenTutorAgent
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

### With Claude (default)

Needs an Anthropic API key. Create one in the
[Claude Console](https://console.anthropic.com/settings/keys); see
[Get started with Claude](https://docs.anthropic.com/en/docs/get-started)
for account setup and billing.

```bash
cp .env.example .env              # then set ANTHROPIC_API_KEY in .env
python scripts/check_setup.py     # optional: checks packages and key
esl-tutor --student-id stu_001 --name Gilli --grade 7
```

The key is read from `ANTHROPIC_API_KEY` (environment or `.env`). If that
is not set, `ESL_TUTOR_KEY_FILE` can point to a file that holds the key.
Without a key the CLI stops with a clear message before starting.
`MODEL_NAME` sets the Claude model (default `claude-sonnet-5-5`).

### Locally with Ollama (no API key)

Requires [Ollama](https://ollama.com) installed and its server running
(the desktop app, or `ollama serve`).

```bash
pip install -e ".[ollama]"        # optional extra: langchain-ollama
ollama pull qwen3-coder:30b       # the default local model, about 18 GB
esl-tutor --provider ollama --name Gilli --grade 7
```

The default Ollama model is `qwen3-coder:30b` (`OLLAMA_MODEL`, or
`--ollama-model` to pick another), and the server address is `http://localhost:11434` (`OLLAMA_HOST`). If the server
is not running or the model is not pulled, the CLI says so and exits.
The screenshots above use it too. Smaller local models may
return malformed JSON for the vocabulary, question or grading steps.

### CLI options

| Option | Default | Meaning |
|---|---|---|
| `--student-id` | `stu_001` | Learner record to load or create |
| `--name` | `Gilli` | Student name (new students only) |
| `--grade` | `7` | Grade 1-12 (new students only) |
| `--native-language` | `Hebrew` | Used in the vocabulary prompt (new students only) |
| `--topic` | `daily life` | Topic (new students only) |
| `--provider` | `anthropic` | `anthropic` or `ollama` |
| `--ollama-model` | `qwen3-coder:30b` | Only used with `--provider ollama` |

Learner models are saved in `artifacts/student_models.db` (`DB_PATH`).
Run the same `--student-id` again to continue from the saved model.

### From Python

```python
from esl_tutor.main import run_session

run_session(student_id="stu_002", name="Alex", grade=8,
            native_language="Mandarin", starting_topic="science and discovery")
```

## Tests

```bash
pip install pytest
pytest tests/ -v
```

The tests cover the learner model, the difficulty table, provider setup
and answer handling. They need no API key and no network.

## How it was built

- Python, [LangGraph](https://github.com/langchain-ai/langgraph) for the
  state machine, LangChain chat models (Claude through
  `langchain-anthropic`, local models through `langchain-ollama`),
  pydantic models and SQLite for persistence.
- Graph nodes live in `src/esl_tutor/nodes/`: intake, vocabulary
  scaffold, passage, questions, present and collect, assessment, feedback,
  learner model update, curriculum router (disabled), end of session.
- The learner model update is an exponential moving average per skill.
- `CLAUDE.md` holds the architecture notes used while developing it with
  Claude Code. `resources/extensions.md` lists ideas for extending it.

## Limitations

- Terminal only: `present_and_collect_node` uses `input()` as a stand-in
  for a real UI.
- One round per session (see "Difficulty").
- Passage difficulty is an LLM target, not a measured readability score.

## License

MIT, see [LICENSE](LICENSE).

Built by Omer Geiger - [omergeiger.com](https://omergeiger.com), where I
also write about AI in education.
