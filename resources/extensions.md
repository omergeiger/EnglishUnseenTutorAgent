# Extension Hooks

Placeholder interfaces for production extensions.

## 1. BKT / IRT Model

Replace `update_student_model_node`'s EMA with a proper Bayesian Knowledge Tracer (py-bkt) or Item Response Theory model for more accurate skill estimation.

## 2. Text-to-Speech

Wrap `present_and_collect_node` with a TTS call (e.g. Google TTS) to read the passage aloud - critical for early ESL learners.

## 3. Multimodal Passages

Add an `image_generation_node` between `generate_passage` and `generate_qa` using DALL-E / Stable Diffusion to illustrate passages for Grades 1-3.

## 4. Teacher Dashboard

Expose StudentModel fields via a REST API (FastAPI recommended) so teachers can monitor class-wide reading_level distributions.

Example:
```python
@app.get("/students/{student_id}")
def get_student(student_id: str):
    from esl_tutor.services import get_db
    student = get_db().load(student_id)
    return student.dict() if student else {"error": "Not found"}
```

## 5. Anti-Frustration Intervention

When `frustration_signal` is True, insert a `motivational_break_node` that presents a short, fun, guaranteed-success activity.

## 6. Writing Extension

Add a `write_response_node` after inference questions for Grades 7-12, collecting free-text writing samples and scoring them for:
- Grammar accuracy
- Vocabulary range (Type-Token Ratio)
- Coherence (discourse markers)
