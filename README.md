# CampusConnect AI

**A voice-powered AI assistant helping international students navigate university services through natural conversations and verified guidance.**

## About the Project

Starting university in a new country can be challenging. International students often need help understanding university services, academic procedures, course registration and other important information.

CampusConnect AI aims to make this process easier through an AI-powered assistant that provides conversational guidance and retrieves relevant information from a university knowledge base.

## Key Features

- **AI-powered responses:** Uses Google's Gemini API to generate conversational answers.
- **Knowledge base:** Retrieves relevant information from university guidance articles.
- **Grounded guidance:** Uses available knowledge-base content to support answers.
- **Conversation management:** Maintains conversation sessions.
- **Voice integration:** Includes Twilio Conversation Relay integration endpoints.
- **API:** Built using FastAPI.
- **Automated testing:** Includes tests for API functionality, knowledge-base retrieval and error handling.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend API |
| Google Gemini | AI response generation |
| Twilio Conversation Relay | Voice integration |
| JSON | Knowledge-base storage |
| Pytest | Automated testing |

## Project Structure

```text
CampusConnect-AI/
├── knowledge_base/
│   └── articles.json
├── submission/
│   ├── DEMO_VIDEO_SCRIPT.md
│   ├── ELEVATOR_PITCH.md
│   ├── JUDGING_CRITERIA_MAPPING.md
│   ├── KEY_FEATURES.md
│   ├── PROJECT_DESCRIPTION.md
│   ├── SUBMISSION_CHECKLIST.md
│   └── TECHNICAL_ARCHITECTURE.md
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_error_handling.py
│   └── test_knowledge_base.py
├── conversation_store.py
├── main.py
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── .env.example
└── LICENSE
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Manchidi-MJ/CampusConnect-AI.git
cd CampusConnect-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

Add your own credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
PUBLIC_BASE_URL=
TWILIO_CONVERSATION_RELAY_ENABLED=false
```

**Important:** Never commit your `.env` file or expose API keys and authentication tokens publicly.

### 5. Start the application

```bash
python -m uvicorn main:app --reload
```

The application should be available at:

- Homepage: http://127.0.0.1:8000
- API health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

## Current Development Status

- FastAPI backend implemented.
- Gemini API integration tested.
- University knowledge-base retrieval implemented.
- Conversation session management implemented.
- Twilio Conversation Relay integration endpoints implemented.
- Automated test suite previously passed: 18 tests.
- Docker deployment configuration prepared.

**Outstanding work:** Public deployment, Conversation Relay account enablement and real telephone-call verification.

## Hackathon

Built for the **Twilio Voice AI Hackathon**.

**Track:** Track 1 — The Voice AI Agent.

## Author

**John Manchidi**

GitHub: [@Manchidi-MJ](https://github.com/Manchidi-MJ)

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
