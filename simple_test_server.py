#!/usr/bin/env python3
"""
Simple test server to verify basic connectivity
"""

from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/health')
def health():
    return jsonify({"status": "ok", "message": "Simple test server is running!"})

@app.route('/test')
def test():
    return jsonify({"message": "Server is working!", "port": 8000})

if __name__ == '__main__':
    print("🚀 Starting simple test server on port 8000...")
    print("📡 Test endpoints:")
    print("   GET http://localhost:8000/health")
    print("   GET http://localhost:8000/test")
    app.run(host='0.0.0.0', port=8000, debug=True)
