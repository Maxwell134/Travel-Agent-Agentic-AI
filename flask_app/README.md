# Trip Advisor AI - Flask + LangChain

## Overview
A Python-based web application using Flask and LangChain with 6 specialized AI agents powered by Claude 3.5 Sonnet.

## Technology Stack
- **Backend**: Flask (Python)
- **AI Framework**: LangChain
- **AI Model**: Claude 3.5 Sonnet (Anthropic)
- **Database**: MongoDB
- **Frontend**: HTML/CSS/JavaScript

## Installation

### 1. Install Dependencies
```bash
cd /app/flask_app
pip install -r requirements.txt
```

### 2. Configure Environment
Create `.env` file:
```bash
MONGO_URL=mongodb://localhost:27017/
ANTHROPIC_API_KEY=your-anthropic-api-key-here
```

### 3. Run the Application
```bash
python app.py
```

The app will run on http://localhost:3000

## Project Structure
```
flask_app/
├── app.py                 # Main Flask application with LangChain agents
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Beautiful gradient CSS
│   └── js/
│       └── script.js     # Chat functionality
└── README.md             # This file
```

## Features

### 6 Specialized AI Agents
1. **Master Coordinator** - Routes queries to specialists
2. **Destination Expert** - Hotels, restaurants & attractions
3. **Budget Analyzer** - Cost estimates & optimization
4. **Activity Planner** - Day-by-day itineraries
5. **Local Guide** - Cultural tips & local knowledge
6. **Weather & Timing Advisor** - Best visit times

### API Endpoints
- `GET /` - Main web interface
- `GET /api/health` - Health check
- `GET /api/agents` - List all AI agents
- `POST /api/chat` - Send message to AI agents
- `GET /api/chat/history/<session_id>` - Get chat history
- `DELETE /api/chat/history/<session_id>` - Clear chat history
- `POST /api/trips` - Create new trip
- `GET /api/trips/<user_id>` - Get user trips
- `GET /api/trips/detail/<trip_id>` - Get trip details

## LangChain Integration

The app uses LangChain's `ChatAnthropic` for Claude 3.5 Sonnet:

```python
from langchain_anthropic import ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage, AIMessage

llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    anthropic_api_key=ANTHROPIC_API_KEY,
    temperature=0.7,
    max_tokens=2000
)
```

## Usage Examples

### Ask about destinations
"I want to visit Paris for 5 days. Can you help me plan?"

### Get budget estimates
"How much would a week in Bali cost for 2 people?"

### Create itineraries
"Create a 3-day itinerary for Rome with historical sites."

### Cultural tips
"What cultural customs should I know before visiting Japan?"

## Dependencies
- Flask 3.1.3
- LangChain 0.3.19
- LangChain-Anthropic 0.3.4
- PyMongo 4.5.0
- Python-dotenv 1.2.2

## Notes
- All AI agents use Claude 3.5 Sonnet via LangChain
- Conversation history stored in MongoDB
- Beautiful gradient UI design
- Fully responsive layout
- Real-time chat interface

## License
MIT