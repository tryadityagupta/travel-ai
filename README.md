# Travel AI

Travel AI is a voice-first, multi-user travel planner. It guides a group through
a short spoken conversation, remembers each person's interests, and generates a
balanced itinerary only after everyone has contributed.

The project is intentionally built as a learning-oriented prototype: the voice
client handles the conversation, FastAPI provides a clean service boundary, and
the planner keeps LLM tasks separate from deterministic state and aggregation.

## What the demo does

The conversation always follows this order:

1. The assistant asks where the group wants to go.
2. It asks for the total group budget.
3. It asks for the duration in days, nights, or hours.
4. It asks who is speaking. This is self-identification; the prototype does not
   attempt voice identification.
5. It asks that person what they want to do.
6. It asks whether another person would like to speak, then repeats steps 4-5.
7. When the group says no, it generates and speaks the final itinerary.

Every assistant question and the itinerary are spoken. On Windows the project
uses the built-in `System.Speech` engine because it is more reliable for
multi-turn local conversations; other operating systems use `pyttsx3`.

## Architecture

The complete component diagram, state shape, data provenance, and an
interview-ready explanation live in [docs/architecture.md](docs/architecture.md).

At a high level:

```mermaid
flowchart LR
    Voice["Voice client"] --> STT["Speech-to-text"]
    STT --> API["FastAPI"]
    API --> Extract["Preference extraction LLM"]
    Extract --> Memory["Trip-scoped in-memory store"]
    Memory --> Aggregate["Counter frequency aggregation"]
    Aggregate --> Plan["Itinerary LLM"]
    Plan --> TTS["Text-to-speech"]
```

## Folder responsibilities

| Path | Responsibility |
| --- | --- |
| `voice_client.py` | The guided voice conversation and calls to the backend. |
| `voice/` | Microphone recording, transcription, and local text-to-speech adapters. |
| `api/routes.py` | HTTP endpoints and request/response validation. |
| `core/planner.py` | Orchestrates preference capture and final itinerary generation. |
| `core/trip_input.py` | Deterministic parsing for duration and self-identified user ids. |
| `memory/user_store.py` | Trip-scoped, in-memory session state. |
| `memory/aggregator.py` | Deterministic group-interest ranking using `Counter`. |
| `llm/preference_extractor.py` | Converts one participant's statement into normalized interests. |
| `llm/itinerary_generator.py` | Creates the balanced final itinerary. |
| `docs/architecture.md` | Detailed architecture diagram and interview narrative. |

## Setup

Prerequisites: Python 3.10+, an OpenAI API key, a working microphone, and a
local speech engine supported by `pyttsx3`.

```powershell
cd C:\Users\adity\source\repos\Project\travel_ai
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_key_here

# Optional model and local-client overrides
PREFERENCE_EXTRACTION_MODEL=gpt-4o-mini
ITINERARY_GENERATION_MODEL=gpt-4o
TRANSCRIPTION_MODEL=gpt-4o-mini-transcribe
TRAVEL_AI_API_URL=http://127.0.0.1:8000
RECORDING_DURATION_SECONDS=7
TRAVEL_AI_INPUT_MODE=voice
LOG_LEVEL=INFO
```

The `.env` file is ignored by Git. Never commit API keys.

## Run the voice demo

Start the backend in one terminal:

```powershell
uvicorn main:app --reload
```

Start the guided voice client in a second terminal:

```powershell
python voice_client.py
```

The client creates a new opaque trip id automatically. In the default `voice`
mode, it speaks a prompt, records a seven-second answer automatically, then
continues the conversation. Set `TRAVEL_AI_INPUT_MODE=text` in `.env` when
developing without a microphone. Open `http://127.0.0.1:8000/docs` to inspect
and manually try the API.

## API flow

| Endpoint | Purpose | Called when |
| --- | --- | --- |
| `POST /trips` | Creates trip details in memory. | Destination, budget, and duration are complete. |
| `POST /trips/{trip_id}/preferences` | Extracts and stores one speaker's interests. | One person has stated their preference. |
| `POST /trips/{trip_id}/itinerary` | Aggregates the group and generates the final plan. | The group says everyone has spoken. |
| `GET /health` | Simple service health check. | Local or deployment health probe. |

Example trip setup request:

```json
{
  "trip_id": "trip_demo123",
  "destination": "Puri",
  "budget": "50,000 INR",
  "duration_value": 3,
  "duration_unit": "days"
}
```

## How the AI pipeline works

1. `sounddevice` records a WAV file and `gpt-4o-mini-transcribe` produces text.
2. The preference extractor sends one speaker statement to `gpt-4o-mini` and
   returns normalized JSON such as `{"interests": ["culture", "food"]}`.
3. `UserStore` appends those interests under the correct trip and speaker.
4. `Counter` counts interest frequency across participants and produces an
   ordered group-priority list.
5. The itinerary generator receives trip constraints, the ranked list, and each
   individual participant's preferences. It uses `gpt-4o` to return day-wise JSON.
6. The voice client formats that JSON and speaks it through `pyttsx3`.

Structured state matters because it gives the system deterministic facts to
reason over. The LLM interprets unstructured language, but the application owns
the trip id, budget, duration, participants, and stored preferences. This makes
the flow testable and makes a future Redis migration straightforward.

## Verify deterministic behavior

These tests do not call OpenAI or need a microphone. They validate duration
parsing, user-id normalization, preference deduplication, and frequency ranking.

```powershell
python -m unittest discover -s tests -v
```

## Current limits and production path

- Users state their names themselves. There is no voice identification or
  speaker diarization in this prototype.
- Session state lives in one Python process and disappears on restart. Multiple
  FastAPI workers would not share it. Redis is the next storage replacement.
- Budget is captured as a human-readable constraint and is not verified against
  live prices. Add RAG and travel-provider tools before treating an itinerary as
  bookable or price-guaranteed.
- Transcription, planning, and TTS are turn-based. Streaming can reduce latency
  once the core flow is stable.

## Interview summary

"I built the system as a guided, stateful conversation. The client gathers
shared constraints before collecting individual preferences, so the planner has
complete group context. Preference extraction is an LLM task, but state updates
and aggregation are deterministic code. At completion, the itinerary model sees
both frequency-ranked group priorities and every person's preferences, which
helps balance majority and minority interests. The layer boundaries let us scale
the prototype by replacing only the in-memory store with Redis, then adding RAG
and live travel tools."
