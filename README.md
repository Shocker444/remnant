# Remnant

Remnant is an AI voice interviewer that conducts real-time, competency-based interviews from a candidate's resume and job description.

It combines speech recognition, conversational AI, text-to-speech, resume analysis, interview evaluation, and a reactive Svelte interface in one end-to-end application.

## Features

- Voice-first candidate interviews over WebSockets
- Resume and PDF processing
- Job-description analysis and role-specific questioning
- Structured interview timing and session state
- Real-time speech-to-text and text-to-speech
- LangGraph-powered interviewer behavior
- Candidate and interview feedback storage
- Interview score and evaluation results
- Real-time audio visualization and pipeline activity

## Tech Stack

### Backend

- Python 3.10+
- FastAPI
- WebSockets
- LangChain and LangGraph
- Deepgram for speech-to-text
- Deepgram or ElevenLabs for text-to-speech
- MongoDB
- Poetry

### Frontend

- Svelte 5
- TypeScript
- Vite
- Tailwind CSS

## Prerequisites

- Python 3.10 or higher
- Node.js and npm
- Poetry
- MongoDB
- API keys for the speech and language providers you use

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd remnant
```

### 2. Configure the backend

Install the Python dependencies:

```bash
poetry install
```

Create a `.env` file in the repository root:

```ini
ENVIRONMENT=development

DEEPGRAM_API_KEY=your_deepgram_api_key
OPENAI_API_KEY=your_openai_api_key
# GEMINI_API_KEY=your_gemini_api_key
# ELEVENLABS_API_KEY=your_elevenlabs_api_key

DATABASE_HOST=mongodb://localhost:27017
DATABASE_NAME=InfraDB
DATABASE_AUTH_SOURCE=admin
# DATABASE_USERNAME=your_mongodb_username
# DATABASE_PASSWORD=your_mongodb_password
```

The Deepgram API key is used for speech recognition. Configure either OpenAI or Gemini as the language-model provider and optionally set ElevenLabs if the ElevenLabs TTS provider is used.

### 3. Install frontend dependencies

```bash
cd web
npm install
cd ..
```

You can also install the root development script dependencies:

```bash
npm install
```

## Running Remnant

### Run everything

From the repository root:

```bash
npm start
```

This starts the FastAPI backend on port `8000` and the Vite frontend on port `5173`.

### Run the backend only

```bash
poetry run python main.py
```

FastAPI is available at `http://localhost:8000`, and the voice WebSocket endpoint is `ws://localhost:8000/ws`.

### Run the frontend only

```bash
cd web
npm run dev
```

Open the URL printed by Vite, usually `http://localhost:5173`.

To connect the frontend to a different backend, set `VITE_WS_URL` in `web/.env`:

```ini
VITE_WS_URL=wss://your-backend.example/ws
```

## Project Structure

```text
remnant/
├── main.py              # FastAPI app, REST endpoints, and WebSocket pipeline
├── agent.py             # LangGraph interviewer agent
├── prompts.py           # Interview and response prompts
├── deepgram.py          # Deepgram STT/TTS integration
├── elevenlabs_tts.py    # ElevenLabs TTS integration
├── evaluator.py         # Resume and interview evaluation
├── events.py            # Real-time pipeline event types
├── schema.py            # API and interview data models
├── settings.py          # Environment configuration
├── Database/            # MongoDB connector
├── misc/                # Example job descriptions
├── web/
│   ├── src/
│   │   ├── App.svelte       # Main application
│   │   ├── lib/
│   │   │   ├── audio/      # Microphone capture and playback
│   │   │   ├── components/ # Interview UI components
│   │   │   ├── stores/     # Svelte application state
│   │   │   └── websocket.ts
│   └── package.json
└── package.json         # Combined development scripts
```

## Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the recommended Railway/Render backend and Vercel frontend deployment flow.
