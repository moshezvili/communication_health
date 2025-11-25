# Communication Health Analyzer

A **LangGraph-based multi-agent workflow** that takes digital conversations (email threads, chat logs, meeting transcripts) and produces structured "communication health" analysis using OpenAI LLMs.

## Why This Matters

Instead of ad-hoc sentiment analysis, this project delivers a **research-informed framework** grounded in:
- Clinical communication research (RIAS, patient-centered communication)
- Organizational communication (psychological safety, team dynamics)
- Conversation intelligence (participation metrics, risk signals)

## Six Dimensions of Communication Health

Each conversation is scored (1-5) with explanations across:

1. **Structural Balance** - participation equality, turn distribution
2. **Semantic Coherence** - shared understanding, topic continuity
3. **Affective Safety** - respect, psychological safety, tone
4. **Responsivity** - listening, acknowledgment, question answering
5. **Clarity & Actionability** - decisions, owners, next steps
6. **Risk & Conflict** - how disagreements and risks are handled

## Technical Design

**Multi-Agent Architecture:**
- Specialist agents per dimension (each with focused prompts)
- Hybrid reasoning (LLM interpretation + statistical heuristics)
- OpenAI structured outputs (Pydantic models, no fragile JSON parsing)
- LangGraph StateGraph for orchestration

**Why LangGraph?** Explicit state management, parallel agent execution, and checkpointing for production workflows.

## Installation

```bash
pip install -e .
# Development: pip install -e ".[dev]"
```

## Configuration

Create `.env` file:
```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o  # optional, defaults to gpt-4o-mini
```

## Quick Start

**CLI:**
```bash
comm-health analyze examples/sample_meeting.txt
```

**API Server:**
```bash
python -m uvicorn communication_health.api.fastapi_app:app --reload
# Visit http://localhost:8000/docs for interactive API docs
```

**Python:**
```python
from communication_health.domain.models import Conversation, Turn
from communication_health.workflows import analyze_conversation

conversation = Conversation(
    id="meeting-001",
    channel_type="meeting",
    turns=[
        Turn(speaker="Alice", text="Let's discuss the Q4 roadmap."),
        Turn(speaker="Bob", text="I think we should prioritize mobile."),
    ]
)

result = analyze_conversation(conversation)
print(f"Score: {result.health.overall_score_1_to_5}/5")
print(f"Summary: {result.health.summary}")
```

## How It Works

```mermaid
graph TD
  START --> normalize_input
  normalize_input --> compute_heuristics
  compute_heuristics --> classify_context

  classify_context --> score_structural
  classify_context --> score_semantic
  classify_context --> score_affective
  classify_context --> score_responsivity
  classify_context --> score_clarity
  classify_context --> score_risk

  score_structural --> aggregate
  score_semantic --> aggregate
  score_affective --> aggregate
  score_responsivity --> aggregate
  score_clarity --> aggregate
  score_risk --> aggregate

  aggregate --> END
```

1. **Normalize** - Convert any format to structured `Conversation`
2. **Heuristics** - Compute participation metrics, Gini coefficient, question ratios
3. **Context Router** - Classify conversation type (team, sales, support, etc.)
4. **Dimension Agents** - 6 specialist LLM agents run in parallel
5. **Aggregator** - Synthesize scores into overall health assessment

## Testing

```bash
pytest                            # All tests (19 tests, 67% coverage)
pytest tests/test_integration.py  # Integration tests with real LLM calls
```

## Project Structure

```
src/communication_health/
  ├── agents/          # 6 dimension agents + context router + aggregator
  ├── llm/             # OpenAI client, structured outputs, prompts
  ├── domain/          # Models, heuristics, normalization
  ├── workflows/       # LangGraph StateGraph orchestration
  └── api/             # FastAPI server + Typer CLI
```

## Extension Ideas

- **Multi-model support** - Route dimensions to different LLMs (GPT-4, Claude, Gemini)
- **Context-aware scoring** - Adjust expectations per conversation type
- **Longitudinal tracking** - Trend analysis across multiple conversations
- **Custom dimensions** - Add domain-specific health metrics

## License

MIT
