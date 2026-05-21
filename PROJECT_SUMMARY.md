# Trip Advisor AI - Multi-Agent Travel Assistant

## 🎯 Project Overview
A Python-based web application featuring a multi-agent AI system powered by Claude 3.5 Sonnet. The app helps users plan trips with specialized AI agents for different travel needs.

## 🚀 Key Features

### Multi-Agent AI System (6 Specialized Agents)
1. **Master Coordinator** 🎯 - Routes queries to specialist agents
2. **Destination Expert** 🏨 - Finds hotels, restaurants & attractions
3. **Budget Analyzer** 💰 - Cost estimates & budget optimization
4. **Activity Planner** 📅 - Creates day-by-day itineraries
5. **Local Guide** 🗺️ - Cultural tips & local knowledge
6. **Weather & Timing Advisor** 🌤️ - Best times to visit destinations

### Beautiful Web Interface
- Modern gradient design (purple to blue)
- Responsive chat interface
- Agent selector with visual feedback
- Smooth animations and transitions
- Clean, professional UI

## 🛠️ Technology Stack

### Backend (FastAPI)
- **Framework**: FastAPI (Python)
- **AI Integration**: Claude 3.5 Sonnet via Emergent LLM API
- **Database**: MongoDB
- **API**: RESTful endpoints for chat, agents, trips

### Frontend (Flask)
- **Framework**: Flask (Python)
- **UI**: Custom HTML/CSS/JavaScript
- **Design**: Modern gradient design with Inter font
- **Features**: Real-time chat, agent selection, message history

## 📂 Project Structure

```
/app
├── backend/
│   ├── server.py          # FastAPI backend with 6 AI agents
│   ├── .env               # Environment variables (EMERGENT_LLM_KEY)
│   └── requirements.txt   # Python dependencies
│
├── frontend_flask/
│   ├── app.py            # Flask web server
│   ├── templates/
│   │   └── index.html    # Main web page
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css # Beautiful modern CSS
│   │   └── js/
│   │       └── script.js # Chat functionality
│   └── .env              # Backend URL configuration
│
└── test_result.md        # Testing documentation
```

## 🔌 API Endpoints

### Backend (FastAPI - Port 8001)
- `GET /api/health` - Health check
- `GET /api/agents` - List all AI agents
- `POST /api/chat` - Send message to AI agents
- `GET /api/chat/history/{session_id}` - Get chat history
- `DELETE /api/chat/history/{session_id}` - Clear chat history
- `POST /api/trips` - Create new trip
- `GET /api/trips/{user_id}` - Get user trips
- `GET /api/trips/detail/{trip_id}` - Get trip details

### Frontend (Flask - Port 3000)
- `GET /` - Main web interface
- `GET /api/agents` - Proxied to backend
- `POST /api/chat` - Proxied to backend

## 🎨 Design Features

### Color Palette
- Primary: #667eea (Purple-Blue)
- Secondary: #764ba2 (Deep Purple)
- Background: Linear gradients
- Text: Dark gray (#1a202c) on white

### UI Components
- Gradient sidebar with agent cards
- Chat bubbles with agent badges
- Smooth loading animations
- Auto-resizing textarea
- Responsive layout

## 🧪 Testing

All backend APIs tested and passing:
- ✅ Multi-agent AI system (Claude 3.5 Sonnet)
- ✅ Chat functionality with conversation history
- ✅ Agent selection and routing
- ✅ Trip management CRUD operations
- ✅ Flask web interface
- ✅ API proxying

## 🚀 How to Run

### Start Backend (FastAPI)
```bash
cd /app/backend
python server.py
# Runs on http://0.0.0.0:8001
```

### Start Frontend (Flask)
```bash
cd /app/frontend_flask
python app.py
# Runs on http://0.0.0.0:3000
```

### Access the App
Open browser and navigate to:
- **Web Interface**: https://location-finder-ai-1.preview.emergentagent.com
- **Backend API**: https://location-finder-ai-1.preview.emergentagent.com/api

## 💡 Usage Examples

### Ask the Coordinator
"I want to plan a 5-day trip to Paris. Can you help?"

### Ask Destination Expert
"What are the best hotels in Tokyo near Shibuya?"

### Ask Budget Analyzer
"How much would a week in Bali cost for 2 people?"

### Ask Activity Planner
"Create a 3-day itinerary for Rome with historical sites."

### Ask Local Guide
"What cultural customs should I know before visiting Japan?"

### Ask Weather Advisor
"When is the best time to visit Iceland?"

## 🔑 Environment Variables

### Backend (.env)
```
MONGO_URL=mongodb://localhost:27017/
EMERGENT_LLM_KEY=sk-emergent-***
```

### Frontend (.env)
```
BACKEND_URL=http://localhost:8001
```

## 📝 Notes

- No voice commands (removed as per requirements)
- AI responses powered by Claude 3.5 Sonnet (anthropic/claude-sonnet-4-6)
- Conversation history stored in MongoDB
- Beautiful, modern UI with gradients and animations
- Fully responsive design
- All agents have specialized system prompts for travel expertise

## 🎉 Project Status

✅ **Complete and Fully Functional**
- All 6 AI agents working correctly
- Beautiful Flask web interface
- Backend APIs tested and passing
- Chat functionality operational
- Ready for deployment

## 🔮 Future Enhancements (Optional)

- Add Google Places API integration for real location data
- Weather API for real-time weather information
- User authentication and saved trips
- Export itineraries as PDF
- Multi-language support
- Mobile responsive improvements
