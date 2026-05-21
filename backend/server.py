from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URL)
db = client["trip_advisor_db"]
trips_collection = db["trips"]
messages_collection = db["messages"]
users_collection = db["users"]

# Get API key
EMERGENT_LLM_KEY = os.getenv("EMERGENT_LLM_KEY", "")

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

Analyze the user's request and either:
1. Route to a specific agent if the need is clear
2. Coordinate multiple agents for complex requests
3. Respond directly for simple greetings or clarifications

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

# Pydantic Models
class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    agent_type: Optional[str] = "coordinator"

class TripRequest(BaseModel):
    user_id: str
    destination: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    budget: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None

class TripResponse(BaseModel):
    trip_id: str
    user_id: str
    destination: str
    itinerary: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[Dict[str, Any]]] = None
    created_at: str

# Helper function to create agent chat
async def get_agent_response(agent_type: str, message: str, session_id: str, conversation_history: List[Dict] = None) -> str:
    """Get response from a specific agent"""
    try:
        system_prompt = AGENT_PROMPTS.get(agent_type, AGENT_PROMPTS["coordinator"])
        
        # Create chat instance
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"{session_id}_{agent_type}",
            system_message=system_prompt
        )
        
        # Configure to use Claude 3.5 Sonnet
        chat.with_model("anthropic", "claude-sonnet-4-6")
        
        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history[-6:]:
                if msg.get("role") == "user":
                    user_msg = UserMessage(text=msg.get("content", ""))
                    await chat.send_message(user_msg)
        
        # Send current message
        user_message = UserMessage(text=message)
        response = await chat.send_message(user_message)
        
        return response
    except Exception as e:
        return f"Error getting response from {agent_type}: {str(e)}"

# Routes
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "Trip Advisor Multi-Agent API"}

@app.post("/api/chat")
async def chat(chat_msg: ChatMessage):
    """Main chat endpoint - routes to appropriate agent"""
    try:
        session_id = chat_msg.session_id or "default"
        
        # Get conversation history
        history = list(messages_collection.find(
            {"session_id": session_id}
        ).sort("timestamp", -1).limit(10))
        
        history.reverse()
        
        # Save user message
        user_msg_doc = {
            "session_id": session_id,
            "role": "user",
            "content": chat_msg.message,
            "timestamp": datetime.utcnow().isoformat()
        }
        messages_collection.insert_one(user_msg_doc)
        
        # Determine which agent to use
        agent_type = chat_msg.agent_type or "coordinator"
        
        # If coordinator, it might route to multiple agents
        if agent_type == "coordinator":
            # First, let coordinator decide
            coordinator_response = await get_agent_response(
                "coordinator",
                chat_msg.message,
                session_id,
                history
            )
            
            # For now, coordinator handles it all
            # In a more complex setup, coordinator could call other agents
            response_text = coordinator_response
            agent_used = "coordinator"
        else:
            # Direct agent call
            response_text = await get_agent_response(
                agent_type,
                chat_msg.message,
                session_id,
                history
            )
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
        
        return {
            "response": response_text,
            "agent": agent_used,
            "session_id": session_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/agents")
async def get_agents():
    """Get list of available agents"""
    return {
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
    }

@app.get("/api/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    try:
        history = list(messages_collection.find(
            {"session_id": session_id}
        ).sort("timestamp", 1))
        
        for msg in history:
            msg["_id"] = str(msg["_id"])
        
        return {"messages": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/chat/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session"""
    try:
        messages_collection.delete_many({"session_id": session_id})
        return {"message": "Chat history cleared", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/trips")
async def create_trip(trip_req: TripRequest):
    """Create a new trip"""
    try:
        trip_doc = {
            "user_id": trip_req.user_id,
            "destination": trip_req.destination,
            "start_date": trip_req.start_date,
            "end_date": trip_req.end_date,
            "budget": trip_req.budget,
            "preferences": trip_req.preferences or {},
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        result = trips_collection.insert_one(trip_doc)
        trip_doc["_id"] = str(result.inserted_id)
        
        return {"trip": trip_doc}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/trips/{user_id}")
async def get_user_trips(user_id: str):
    """Get all trips for a user"""
    try:
        trips = list(trips_collection.find({"user_id": user_id}).sort("created_at", -1))
        
        for trip in trips:
            trip["_id"] = str(trip["_id"])
        
        return {"trips": trips}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/trips/detail/{trip_id}")
async def get_trip(trip_id: str):
    """Get a specific trip by ID"""
    try:
        trip = trips_collection.find_one({"_id": ObjectId(trip_id)})
        
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        
        trip["_id"] = str(trip["_id"])
        return {"trip": trip}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)