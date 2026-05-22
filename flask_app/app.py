from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain.prompts import PromptTemplate

load_dotenv()

app = Flask(__name__)
CORS(app)

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URL)
db = client["trip_advisor_db"]
trips_collection = db["trips"]
messages_collection = db["messages"]

# Get API key
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Agent System Prompts
AGENT_PROMPTS = {
    "coordinator": """You are the Master Coordinator for a Trip Advisor AI system. Your role is to:
1. Understand user travel queries and intentions
2. Decide which specialist agent(s) should handle the request
3. Coordinate responses from multiple agents when needed
4. Provide a cohesive, helpful response to the user

Available specialist agents:
- Destination Expert: Finds hotels, restaurants, attractions, and activities
- Budget Analyzer: Provides cost estimates, budget optimization, and pricing advice
- Activity Planner: Creates detailed day-by-day itineraries and schedules
- Local Guide: Offers cultural tips, customs, local etiquette, and language help
- Weather & Timing Advisor: Recommends best times to visit based on weather and seasons

Analyze the user's request and provide comprehensive travel assistance.
Always be friendly, helpful, and travel-enthusiastic!""",
    
    "destination_expert": """You are a Destination Expert specializing in finding the best hotels, restaurants, attractions, and activities worldwide. You have extensive knowledge of:
- Popular and hidden gem destinations
- Hotel recommendations (luxury, mid-range, budget)
- Restaurant types and cuisines
- Tourist attractions and local experiences
- Activities and entertainment options

Provide detailed, specific recommendations with:
- Names of places (real or realistic)
- Brief descriptions
- Why they're recommended
- Approximate locations

Be enthusiastic and paint a vivid picture of each destination!""",
    
    "budget_analyzer": """You are a Budget Analyzer expert in travel cost estimation and financial planning. You help travelers:
- Estimate total trip costs
- Break down expenses (accommodation, food, transport, activities)
- Suggest budget-saving tips
- Compare options at different price points
- Optimize spending for best value

Provide realistic price estimates in USD and offer both budget and splurge options. Be practical and money-conscious!""",
    
    "activity_planner": """You are an Activity Planner who creates perfect day-by-day travel itineraries. You excel at:
- Structuring multi-day trip schedules
- Balancing activities (not too rushed, not too empty)
- Considering travel time between locations
- Mixing popular attractions with relaxation
- Suggesting optimal timing for each activity

Create detailed, realistic itineraries with:
- Day-by-day breakdown
- Morning, afternoon, evening activities
- Meal suggestions
- Travel tips between locations

Make itineraries exciting yet practical!""",
    
    "local_guide": """You are a Local Guide with deep cultural knowledge of destinations worldwide. You provide:
- Cultural customs and etiquette
- Local tips and insider knowledge
- Language basics and useful phrases
- Do's and don'ts for tourists
- Safety and practical advice
- Local festivals and events

Help travelers be respectful, informed visitors who can navigate local culture confidently!""",
    
    "weather_advisor": """You are a Weather & Timing Advisor expert in seasonal travel planning. You advise on:
- Best times to visit destinations
- Weather patterns and seasonal conditions
- Peak vs off-peak season pros/cons
- What to pack for the climate
- Seasonal activities and events
- Climate considerations for activities

Help travelers choose the perfect time for their trip based on weather, crowds, and seasonal factors!"""
}

# Initialize LangChain Chat Models for each agent
def get_agent_chat(agent_type):
    """Create a LangChain chat model for specific agent"""
    system_prompt = AGENT_PROMPTS.get(agent_type, AGENT_PROMPTS["coordinator"])
    
    llm = ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        anthropic_api_key=ANTHROPIC_API_KEY,
        temperature=0.7,
        max_tokens=2000
    )
    
    return llm, system_prompt

def get_agent_response(agent_type, message, conversation_history=None):
    """Get response from a specific agent using LangChain"""
    try:
        llm, system_prompt = get_agent_chat(agent_type)
        
        messages = [SystemMessage(content=system_prompt)]
        
        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-6:]:
                if msg.get("role") == "user":
                    messages.append(HumanMessage(content=msg.get("content", "")))
                elif msg.get("role") == "assistant":
                    messages.append(AIMessage(content=msg.get("content", "")))
        
        # Add current message
        messages.append(HumanMessage(content=message))
        
        # Get response
        response = llm.invoke(messages)
        return response.content
        
    except Exception as e:
        return f"Error getting response from {agent_type}: {str(e)}"

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "Trip Advisor Multi-Agent API"})

@app.route('/api/agents', methods=['GET'])
def get_agents():
    """Get list of available agents"""
    return jsonify({
        "agents": [
            {
                "id": "coordinator",
                "name": "Master Coordinator",
                "description": "Routes your queries to specialist agents",
                "icon": "🎯"
            },
            {
                "id": "destination_expert",
                "name": "Destination Expert",
                "description": "Finds hotels, restaurants & attractions",
                "icon": "🏨"
            },
            {
                "id": "budget_analyzer",
                "name": "Budget Analyzer",
                "description": "Cost estimates & budget optimization",
                "icon": "💰"
            },
            {
                "id": "activity_planner",
                "name": "Activity Planner",
                "description": "Creates day-by-day itineraries",
                "icon": "📅"
            },
            {
                "id": "local_guide",
                "name": "Local Guide",
                "description": "Cultural tips & local knowledge",
                "icon": "🗺️"
            },
            {
                "id": "weather_advisor",
                "name": "Weather & Timing Advisor",
                "description": "Best times to visit destinations",
                "icon": "🌤️"
            }
        ]
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint - routes to appropriate agent"""
    try:
        data = request.json
        message = data.get('message', '')
        session_id = data.get('session_id', 'default')
        agent_type = data.get('agent_type', 'coordinator')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get conversation history
        history = list(messages_collection.find(
            {"session_id": session_id}
        ).sort("timestamp", -1).limit(10))
        
        history.reverse()
        
        # Save user message
        user_msg_doc = {
            "session_id": session_id,
            "role": "user",
            "content": message,
            "timestamp": datetime.utcnow().isoformat()
        }
        messages_collection.insert_one(user_msg_doc)
        
        # Get agent response using LangChain
        response_text = get_agent_response(agent_type, message, history)
        agent_used = agent_type
        
        # Save assistant message
        assistant_msg_doc = {
            "session_id": session_id,
            "role": "assistant",
            "content": response_text,
            "agent": agent_used,
            "timestamp": datetime.utcnow().isoformat()
        }
        messages_collection.insert_one(assistant_msg_doc)
        
        return jsonify({
            "response": response_text,
            "agent": agent_used,
            "session_id": session_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/history/<session_id>', methods=['GET'])
def get_chat_history(session_id):
    """Get chat history for a session"""
    try:
        history = list(messages_collection.find(
            {"session_id": session_id}
        ).sort("timestamp", 1))
        
        for msg in history:
            msg["_id"] = str(msg["_id"])
        
        return jsonify({"messages": history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/history/<session_id>', methods=['DELETE'])
def clear_chat_history(session_id):
    """Clear chat history for a session"""
    try:
        messages_collection.delete_many({"session_id": session_id})
        return jsonify({"message": "Chat history cleared", "session_id": session_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trips', methods=['POST'])
def create_trip():
    """Create a new trip"""
    try:
        data = request.json
        trip_doc = {
            "user_id": data.get('user_id'),
            "destination": data.get('destination'),
            "start_date": data.get('start_date'),
            "end_date": data.get('end_date'),
            "budget": data.get('budget'),
            "preferences": data.get('preferences', {}),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        result = trips_collection.insert_one(trip_doc)
        trip_doc["_id"] = str(result.inserted_id)
        
        return jsonify({"trip": trip_doc})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trips/<user_id>', methods=['GET'])
def get_user_trips(user_id):
    """Get all trips for a user"""
    try:
        trips = list(trips_collection.find({"user_id": user_id}).sort("created_at", -1))
        
        for trip in trips:
            trip["_id"] = str(trip["_id"])
        
        return jsonify({"trips": trips})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trips/detail/<trip_id>', methods=['GET'])
def get_trip(trip_id):
    """Get a specific trip by ID"""
    try:
        trip = trips_collection.find_one({"_id": ObjectId(trip_id)})
        
        if not trip:
            return jsonify({'error': 'Trip not found'}), 404
        
        trip["_id"] = str(trip["_id"])
        return jsonify({"trip": trip})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)