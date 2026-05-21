#!/usr/bin/env python3
"""
Backend Test Suite for Trip Advisor Multi-Agent AI System
Tests the Flask web application and its API endpoints
"""

import requests
import json
import time
from typing import Dict, Any

# Base URL for Flask app
BASE_URL = "http://localhost:3000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_test_header(test_name: str):
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BLUE}{Colors.BOLD}TEST: {test_name}{Colors.RESET}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*80}{Colors.RESET}")

def print_success(message: str):
    print(f"{Colors.GREEN}✓ {message}{Colors.RESET}")

def print_error(message: str):
    print(f"{Colors.RED}✗ {message}{Colors.RESET}")

def print_info(message: str):
    print(f"{Colors.YELLOW}ℹ {message}{Colors.RESET}")

def test_flask_homepage():
    """Test 1: GET / - Main Flask web page should load with beautiful CSS"""
    print_test_header("Flask Homepage")
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        
        if response.status_code == 200:
            print_success(f"Homepage loaded successfully (Status: {response.status_code})")
            
            # Check for key HTML elements
            html_content = response.text
            
            checks = [
                ("Trip Advisor AI" in html_content, "Title 'Trip Advisor AI' found"),
                ("Multi-Agent Travel Assistant" in html_content, "Subtitle found"),
                ("/static/css/style.css" in html_content, "CSS stylesheet linked"),
                ("/static/js/script.js" in html_content, "JavaScript file linked"),
                ("messagesContainer" in html_content, "Messages container present"),
                ("agentsList" in html_content, "Agents list container present"),
                ("messageInput" in html_content, "Message input field present"),
                ("sendBtn" in html_content, "Send button present"),
            ]
            
            all_passed = True
            for check, message in checks:
                if check:
                    print_success(message)
                else:
                    print_error(message)
                    all_passed = False
            
            return all_passed
        else:
            print_error(f"Homepage failed to load (Status: {response.status_code})")
            return False
            
    except Exception as e:
        print_error(f"Error testing homepage: {str(e)}")
        return False

def test_css_loading():
    """Test: Verify CSS file is accessible"""
    print_test_header("CSS Loading")
    
    try:
        response = requests.get(f"{BASE_URL}/static/css/style.css", timeout=10)
        
        if response.status_code == 200:
            print_success(f"CSS file loaded successfully (Status: {response.status_code})")
            
            css_content = response.text
            
            # Check for key CSS classes
            checks = [
                (".app-container" in css_content, "App container styles present"),
                (".sidebar" in css_content, "Sidebar styles present"),
                (".message" in css_content, "Message styles present"),
                (".agent-card" in css_content, "Agent card styles present"),
                ("gradient" in css_content or "linear-gradient" in css_content, "Gradient styles present"),
            ]
            
            all_passed = True
            for check, message in checks:
                if check:
                    print_success(message)
                else:
                    print_error(message)
                    all_passed = False
            
            return all_passed
        else:
            print_error(f"CSS file failed to load (Status: {response.status_code})")
            return False
            
    except Exception as e:
        print_error(f"Error loading CSS: {str(e)}")
        return False

def test_javascript_loading():
    """Test: Verify JavaScript file is accessible"""
    print_test_header("JavaScript Loading")
    
    try:
        response = requests.get(f"{BASE_URL}/static/js/script.js", timeout=10)
        
        if response.status_code == 200:
            print_success(f"JavaScript file loaded successfully (Status: {response.status_code})")
            
            js_content = response.text
            
            # Check for key JavaScript functions
            checks = [
                ("loadAgents" in js_content, "loadAgents function present"),
                ("sendMessage" in js_content, "sendMessage function present"),
                ("selectAgent" in js_content, "selectAgent function present"),
                ("clearChat" in js_content, "clearChat function present"),
                ("/api/agents" in js_content, "API agents endpoint referenced"),
                ("/api/chat" in js_content, "API chat endpoint referenced"),
            ]
            
            all_passed = True
            for check, message in checks:
                if check:
                    print_success(message)
                else:
                    print_error(message)
                    all_passed = False
            
            return all_passed
        else:
            print_error(f"JavaScript file failed to load (Status: {response.status_code})")
            return False
            
    except Exception as e:
        print_error(f"Error loading JavaScript: {str(e)}")
        return False

def test_agents_api():
    """Test 2: GET /api/agents - Should return 6 AI agents (proxied through Flask)"""
    print_test_header("Agents API Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/api/agents", timeout=10)
        
        if response.status_code == 200:
            print_success(f"Agents API responded successfully (Status: {response.status_code})")
            
            data = response.json()
            
            if "agents" in data:
                agents = data["agents"]
                print_success(f"Found {len(agents)} agents")
                
                if len(agents) == 6:
                    print_success("Correct number of agents (6)")
                else:
                    print_error(f"Expected 6 agents, got {len(agents)}")
                    return False
                
                # Expected agents
                expected_agents = [
                    "coordinator",
                    "destination_expert",
                    "budget_analyzer",
                    "activity_planner",
                    "local_guide",
                    "weather_advisor"
                ]
                
                agent_ids = [agent.get("id") for agent in agents]
                
                all_present = True
                for expected_id in expected_agents:
                    if expected_id in agent_ids:
                        agent = next(a for a in agents if a.get("id") == expected_id)
                        print_success(f"Agent '{agent.get('name')}' ({expected_id}) - {agent.get('icon')}")
                        
                        # Verify agent has required fields
                        if not all(key in agent for key in ["id", "name", "description", "icon"]):
                            print_error(f"Agent {expected_id} missing required fields")
                            all_present = False
                    else:
                        print_error(f"Missing agent: {expected_id}")
                        all_present = False
                
                return all_present
            else:
                print_error("Response missing 'agents' key")
                return False
        else:
            print_error(f"Agents API failed (Status: {response.status_code})")
            return False
            
    except Exception as e:
        print_error(f"Error testing agents API: {str(e)}")
        return False

def test_chat_api():
    """Test 3: POST /api/chat - Test chat functionality with Claude 3.5 Sonnet"""
    print_test_header("Chat API Endpoint")
    
    try:
        # Test message about Tokyo
        test_message = "I want to visit Tokyo for a week. What are the best areas to stay?"
        session_id = f"test_session_{int(time.time())}"
        
        print_info(f"Sending message: '{test_message}'")
        print_info(f"Session ID: {session_id}")
        
        payload = {
            "message": test_message,
            "session_id": session_id,
            "agent_type": "coordinator"
        }
        
        print_info("Waiting for AI response (this may take 10-30 seconds)...")
        
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            print_success(f"Chat API responded successfully (Status: {response.status_code})")
            
            data = response.json()
            
            # Check response structure
            checks = [
                ("response" in data, "Response contains 'response' field"),
                ("agent" in data, "Response contains 'agent' field"),
                ("session_id" in data, "Response contains 'session_id' field"),
            ]
            
            all_passed = True
            for check, message in checks:
                if check:
                    print_success(message)
                else:
                    print_error(message)
                    all_passed = False
            
            if not all_passed:
                return False
            
            # Verify response content
            response_text = data.get("response", "")
            agent_used = data.get("agent", "")
            
            print_success(f"Agent used: {agent_used}")
            print_success(f"Response length: {len(response_text)} characters")
            
            if len(response_text) > 50:
                print_success("Response has substantial content")
                print_info(f"Response preview: {response_text[:200]}...")
            else:
                print_error("Response is too short or empty")
                return False
            
            # Check if response is relevant to Tokyo
            tokyo_keywords = ["tokyo", "japan", "shibuya", "shinjuku", "area", "stay", "hotel", "accommodation"]
            found_keywords = [kw for kw in tokyo_keywords if kw.lower() in response_text.lower()]
            
            if found_keywords:
                print_success(f"Response is relevant (found keywords: {', '.join(found_keywords)})")
            else:
                print_error("Response may not be relevant to the query")
            
            # Check if it's not an error message
            if "error" in response_text.lower() and "Error getting response" in response_text:
                print_error("Response contains error message")
                print_error(f"Error: {response_text}")
                return False
            
            return True
        else:
            print_error(f"Chat API failed (Status: {response.status_code})")
            try:
                error_data = response.json()
                print_error(f"Error details: {json.dumps(error_data, indent=2)}")
            except:
                print_error(f"Response text: {response.text}")
            return False
            
    except requests.Timeout:
        print_error("Chat API request timed out (>60 seconds)")
        return False
    except Exception as e:
        print_error(f"Error testing chat API: {str(e)}")
        return False

def test_chat_with_different_agents():
    """Test: Chat with different specialized agents"""
    print_test_header("Chat with Different Agents")
    
    test_cases = [
        {
            "agent": "destination_expert",
            "message": "What are the best hotels in Paris?",
            "keywords": ["hotel", "paris", "accommodation"]
        },
        {
            "agent": "budget_analyzer",
            "message": "How much does a week in Bali cost?",
            "keywords": ["cost", "budget", "price", "bali"]
        },
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        agent = test_case["agent"]
        message = test_case["message"]
        keywords = test_case["keywords"]
        
        print_info(f"\nTesting agent: {agent}")
        print_info(f"Message: '{message}'")
        
        try:
            session_id = f"test_{agent}_{int(time.time())}"
            
            payload = {
                "message": message,
                "session_id": session_id,
                "agent_type": agent
            }
            
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get("response", "")
                
                if len(response_text) > 50:
                    print_success(f"Agent {agent} responded with {len(response_text)} characters")
                    
                    # Check for relevant keywords
                    found = [kw for kw in keywords if kw.lower() in response_text.lower()]
                    if found:
                        print_success(f"Response is relevant (found: {', '.join(found)})")
                    else:
                        print_error(f"Response may not be relevant (expected keywords: {', '.join(keywords)})")
                        all_passed = False
                else:
                    print_error(f"Agent {agent} response too short")
                    all_passed = False
            else:
                print_error(f"Agent {agent} failed (Status: {response.status_code})")
                all_passed = False
                
        except Exception as e:
            print_error(f"Error testing agent {agent}: {str(e)}")
            all_passed = False
        
        time.sleep(2)  # Brief pause between requests
    
    return all_passed

def test_chat_history_api():
    """Test: Chat history endpoints"""
    print_test_header("Chat History API")
    
    try:
        session_id = f"test_history_{int(time.time())}"
        
        # Send a message first
        print_info("Sending test message...")
        payload = {
            "message": "Hello, I want to plan a trip to Rome",
            "session_id": session_id,
            "agent_type": "coordinator"
        }
        
        response = requests.post(f"{BASE_URL}/api/chat", json=payload, timeout=60)
        
        if response.status_code != 200:
            print_error("Failed to send initial message")
            return False
        
        print_success("Message sent successfully")
        
        # Get chat history
        print_info("Retrieving chat history...")
        response = requests.get(f"{BASE_URL}/api/chat/history/{session_id}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if "messages" in data:
                messages = data["messages"]
                print_success(f"Retrieved {len(messages)} messages")
                
                if len(messages) >= 2:  # Should have user message and assistant response
                    print_success("Chat history contains expected messages")
                    return True
                else:
                    print_error(f"Expected at least 2 messages, got {len(messages)}")
                    return False
            else:
                print_error("Response missing 'messages' key")
                return False
        else:
            print_error(f"Failed to get chat history (Status: {response.status_code})")
            return False
            
    except Exception as e:
        print_error(f"Error testing chat history: {str(e)}")
        return False

def run_all_tests():
    """Run all tests and generate summary"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("="*80)
    print("TRIP ADVISOR AI - FLASK WEB APPLICATION TEST SUITE")
    print("="*80)
    print(f"{Colors.RESET}\n")
    
    tests = [
        ("Flask Homepage", test_flask_homepage),
        ("CSS Loading", test_css_loading),
        ("JavaScript Loading", test_javascript_loading),
        ("Agents API", test_agents_api),
        ("Chat API (Main Test)", test_chat_api),
        ("Chat with Different Agents", test_chat_with_different_agents),
        ("Chat History API", test_chat_history_api),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print_error(f"Test '{test_name}' crashed: {str(e)}")
            results[test_name] = False
        
        time.sleep(1)  # Brief pause between tests
    
    # Print summary
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"{Colors.RESET}\n")
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    
    for test_name, result in results.items():
        if result:
            print_success(f"{test_name}: PASSED")
        else:
            print_error(f"{test_name}: FAILED")
    
    print(f"\n{Colors.BOLD}")
    print(f"Total: {passed}/{total} tests passed")
    print(f"{Colors.RESET}\n")
    
    if passed == total:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ ALL TESTS PASSED!{Colors.RESET}\n")
        return True
    else:
        print(f"{Colors.RED}{Colors.BOLD}✗ SOME TESTS FAILED{Colors.RESET}\n")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
