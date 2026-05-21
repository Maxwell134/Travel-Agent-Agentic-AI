#!/usr/bin/env python3
"""
Backend API Tests for Trip Advisor Multi-Agent System
Tests all endpoints with realistic travel data
"""

import requests
import json
import time
from datetime import datetime
import uuid

# Base URL from environment
BASE_URL = "https://location-finder-ai-1.preview.emergentagent.com/api"

# Test session ID
TEST_SESSION_ID = f"test_session_{uuid.uuid4().hex[:8]}"
TEST_USER_ID = f"test_user_{uuid.uuid4().hex[:8]}"

def print_test_header(test_name):
    """Print formatted test header"""
    print("\n" + "="*80)
    print(f"TEST: {test_name}")
    print("="*80)

def print_result(success, message, details=None):
    """Print test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")
    if details:
        print(f"Details: {json.dumps(details, indent=2)}")
    print()

def test_health_check():
    """Test 1: Health check endpoint"""
    print_test_header("Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if "status" in data and data["status"] == "healthy":
                print_result(True, "Health check passed", data)
                return True
            else:
                print_result(False, "Health check returned unexpected data", data)
                return False
        else:
            print_result(False, f"Health check failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Health check error: {str(e)}")
        return False

def test_get_agents():
    """Test 2: Get list of AI agents"""
    print_test_header("Get Agents List")
    try:
        response = requests.get(f"{BASE_URL}/agents", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            agents = data.get("agents", [])
            
            # Check if we have 6 agents
            if len(agents) != 6:
                print_result(False, f"Expected 6 agents, got {len(agents)}", data)
                return False
            
            # Check for required agent types
            agent_ids = [agent["id"] for agent in agents]
            expected_ids = ["coordinator", "destination_expert", "budget_analyzer", 
                          "activity_planner", "local_guide", "weather_advisor"]
            
            missing_agents = [aid for aid in expected_ids if aid not in agent_ids]
            if missing_agents:
                print_result(False, f"Missing agents: {missing_agents}", data)
                return False
            
            # Check agent structure
            for agent in agents:
                if not all(key in agent for key in ["id", "name", "description", "icon"]):
                    print_result(False, f"Agent missing required fields", agent)
                    return False
            
            print_result(True, "All 6 agents returned with correct structure", 
                        {"agent_count": len(agents), "agent_ids": agent_ids})
            return True
        else:
            print_result(False, f"Get agents failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Get agents error: {str(e)}")
        return False

def test_chat_coordinator():
    """Test 3: Chat with coordinator agent"""
    print_test_header("Chat with Coordinator Agent")
    try:
        payload = {
            "message": "I want to visit Paris for 5 days. Can you help me plan?",
            "session_id": TEST_SESSION_ID,
            "agent_type": "coordinator"
        }
        
        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check response structure
            if not all(key in data for key in ["response", "agent", "session_id"]):
                print_result(False, "Response missing required fields", data)
                return False
            
            # Check if response is meaningful (not an error message)
            response_text = data["response"]
            if "Error" in response_text or len(response_text) < 50:
                print_result(False, "Response seems to be an error or too short", 
                           {"response_length": len(response_text), "response": response_text[:200]})
                return False
            
            # Check if agent is coordinator
            if data["agent"] != "coordinator":
                print_result(False, f"Expected coordinator agent, got {data['agent']}", data)
                return False
            
            print_result(True, "Coordinator responded with meaningful travel advice", 
                        {"agent": data["agent"], "response_length": len(response_text),
                         "response_preview": response_text[:200] + "..."})
            return True
        else:
            print_result(False, f"Chat failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Chat error: {str(e)}")
        return False

def test_chat_destination_expert():
    """Test 4: Chat with destination expert agent"""
    print_test_header("Chat with Destination Expert Agent")
    try:
        payload = {
            "message": "What are the best hotels in Paris near the Eiffel Tower?",
            "session_id": TEST_SESSION_ID,
            "agent_type": "destination_expert"
        }
        
        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check response structure
            if not all(key in data for key in ["response", "agent", "session_id"]):
                print_result(False, "Response missing required fields", data)
                return False
            
            # Check if response is meaningful
            response_text = data["response"]
            if "Error" in response_text or len(response_text) < 50:
                print_result(False, "Response seems to be an error or too short", 
                           {"response_length": len(response_text), "response": response_text[:200]})
                return False
            
            # Check if agent is destination_expert
            if data["agent"] != "destination_expert":
                print_result(False, f"Expected destination_expert agent, got {data['agent']}", data)
                return False
            
            print_result(True, "Destination Expert responded with hotel recommendations", 
                        {"agent": data["agent"], "response_length": len(response_text),
                         "response_preview": response_text[:200] + "..."})
            return True
        else:
            print_result(False, f"Chat failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Chat error: {str(e)}")
        return False

def test_chat_budget_analyzer():
    """Test 5: Chat with budget analyzer agent"""
    print_test_header("Chat with Budget Analyzer Agent")
    try:
        payload = {
            "message": "How much would a 5-day trip to Paris cost for 2 people?",
            "session_id": TEST_SESSION_ID,
            "agent_type": "budget_analyzer"
        }
        
        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check response structure
            if not all(key in data for key in ["response", "agent", "session_id"]):
                print_result(False, "Response missing required fields", data)
                return False
            
            # Check if response is meaningful
            response_text = data["response"]
            if "Error" in response_text or len(response_text) < 50:
                print_result(False, "Response seems to be an error or too short", 
                           {"response_length": len(response_text), "response": response_text[:200]})
                return False
            
            # Check if agent is budget_analyzer
            if data["agent"] != "budget_analyzer":
                print_result(False, f"Expected budget_analyzer agent, got {data['agent']}", data)
                return False
            
            print_result(True, "Budget Analyzer responded with cost estimates", 
                        {"agent": data["agent"], "response_length": len(response_text),
                         "response_preview": response_text[:200] + "..."})
            return True
        else:
            print_result(False, f"Chat failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Chat error: {str(e)}")
        return False

def test_get_chat_history():
    """Test 6: Get chat history"""
    print_test_header("Get Chat History")
    try:
        response = requests.get(f"{BASE_URL}/chat/history/{TEST_SESSION_ID}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            messages = data.get("messages", [])
            
            # We should have at least 6 messages (3 user + 3 assistant from previous tests)
            if len(messages) < 6:
                print_result(False, f"Expected at least 6 messages, got {len(messages)}", 
                           {"message_count": len(messages)})
                return False
            
            # Check message structure
            for msg in messages:
                if not all(key in msg for key in ["session_id", "role", "content", "timestamp"]):
                    print_result(False, "Message missing required fields", msg)
                    return False
            
            # Count user and assistant messages
            user_msgs = [m for m in messages if m["role"] == "user"]
            assistant_msgs = [m for m in messages if m["role"] == "assistant"]
            
            print_result(True, "Chat history retrieved successfully", 
                        {"total_messages": len(messages), "user_messages": len(user_msgs),
                         "assistant_messages": len(assistant_msgs)})
            return True
        else:
            print_result(False, f"Get chat history failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Get chat history error: {str(e)}")
        return False

def test_create_trip():
    """Test 7: Create a new trip"""
    print_test_header("Create Trip")
    try:
        payload = {
            "user_id": TEST_USER_ID,
            "destination": "Paris, France",
            "start_date": "2024-06-01",
            "end_date": "2024-06-05",
            "budget": "3000 USD",
            "preferences": {
                "accommodation": "mid-range hotel",
                "activities": ["museums", "restaurants", "sightseeing"],
                "pace": "relaxed"
            }
        }
        
        response = requests.post(f"{BASE_URL}/trips", json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            trip = data.get("trip", {})
            
            # Check trip structure
            required_fields = ["_id", "user_id", "destination", "created_at"]
            if not all(key in trip for key in required_fields):
                print_result(False, "Trip missing required fields", trip)
                return False
            
            # Store trip_id for later tests
            global CREATED_TRIP_ID
            CREATED_TRIP_ID = trip["_id"]
            
            print_result(True, "Trip created successfully", 
                        {"trip_id": trip["_id"], "destination": trip["destination"]})
            return True
        else:
            print_result(False, f"Create trip failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Create trip error: {str(e)}")
        return False

def test_get_user_trips():
    """Test 8: Get trips for a user"""
    print_test_header("Get User Trips")
    try:
        response = requests.get(f"{BASE_URL}/trips/{TEST_USER_ID}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            trips = data.get("trips", [])
            
            # We should have at least 1 trip from the previous test
            if len(trips) < 1:
                print_result(False, f"Expected at least 1 trip, got {len(trips)}", data)
                return False
            
            # Check trip structure
            for trip in trips:
                if not all(key in trip for key in ["_id", "user_id", "destination"]):
                    print_result(False, "Trip missing required fields", trip)
                    return False
            
            print_result(True, "User trips retrieved successfully", 
                        {"trip_count": len(trips)})
            return True
        else:
            print_result(False, f"Get user trips failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Get user trips error: {str(e)}")
        return False

def test_get_trip_detail():
    """Test 9: Get specific trip details"""
    print_test_header("Get Trip Detail")
    try:
        if not CREATED_TRIP_ID:
            print_result(False, "No trip ID available from previous test")
            return False
        
        response = requests.get(f"{BASE_URL}/trips/detail/{CREATED_TRIP_ID}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            trip = data.get("trip", {})
            
            # Check trip structure
            required_fields = ["_id", "user_id", "destination"]
            if not all(key in trip for key in required_fields):
                print_result(False, "Trip missing required fields", trip)
                return False
            
            # Verify it's the correct trip
            if trip["_id"] != CREATED_TRIP_ID:
                print_result(False, f"Trip ID mismatch: expected {CREATED_TRIP_ID}, got {trip['_id']}")
                return False
            
            print_result(True, "Trip details retrieved successfully", 
                        {"trip_id": trip["_id"], "destination": trip["destination"]})
            return True
        else:
            print_result(False, f"Get trip detail failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Get trip detail error: {str(e)}")
        return False

def test_clear_chat_history():
    """Test 10: Clear chat history"""
    print_test_header("Clear Chat History")
    try:
        response = requests.delete(f"{BASE_URL}/chat/history/{TEST_SESSION_ID}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify the history is cleared by fetching it again
            verify_response = requests.get(f"{BASE_URL}/chat/history/{TEST_SESSION_ID}", timeout=10)
            if verify_response.status_code == 200:
                verify_data = verify_response.json()
                messages = verify_data.get("messages", [])
                
                if len(messages) == 0:
                    print_result(True, "Chat history cleared successfully", data)
                    return True
                else:
                    print_result(False, f"Chat history not cleared, still has {len(messages)} messages")
                    return False
            else:
                print_result(False, "Could not verify chat history was cleared")
                return False
        else:
            print_result(False, f"Clear chat history failed with status {response.status_code}", 
                        {"response": response.text})
            return False
    except Exception as e:
        print_result(False, f"Clear chat history error: {str(e)}")
        return False

# Global variable to store created trip ID
CREATED_TRIP_ID = None

def run_all_tests():
    """Run all backend tests"""
    print("\n" + "="*80)
    print("TRIP ADVISOR MULTI-AGENT API - BACKEND TESTS")
    print("="*80)
    print(f"Base URL: {BASE_URL}")
    print(f"Test Session ID: {TEST_SESSION_ID}")
    print(f"Test User ID: {TEST_USER_ID}")
    print(f"Started at: {datetime.now().isoformat()}")
    
    results = {}
    
    # Run tests in order
    results["health_check"] = test_health_check()
    results["get_agents"] = test_get_agents()
    results["chat_coordinator"] = test_chat_coordinator()
    results["chat_destination_expert"] = test_chat_destination_expert()
    results["chat_budget_analyzer"] = test_chat_budget_analyzer()
    results["get_chat_history"] = test_get_chat_history()
    results["create_trip"] = test_create_trip()
    results["get_user_trips"] = test_get_user_trips()
    results["get_trip_detail"] = test_get_trip_detail()
    results["clear_chat_history"] = test_clear_chat_history()
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "-"*80)
    print(f"Total: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print(f"Completed at: {datetime.now().isoformat()}")
    print("="*80 + "\n")
    
    return results

if __name__ == "__main__":
    run_all_tests()
