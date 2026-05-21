from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Backend API URL
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8001')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/agents', methods=['GET'])
def get_agents():
    try:
        response = requests.get(f'{BACKEND_URL}/api/agents')
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        response = requests.post(f'{BACKEND_URL}/api/chat', json=data)
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/history/<session_id>', methods=['GET'])
def get_history(session_id):
    try:
        response = requests.get(f'{BACKEND_URL}/api/chat/history/{session_id}')
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/history/<session_id>', methods=['DELETE'])
def clear_history(session_id):
    try:
        response = requests.delete(f'{BACKEND_URL}/api/chat/history/{session_id}')
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)