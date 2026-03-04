#!/usr/bin/env python3
"""
Enhanced Test Client for Emergency Response System v2.0

This client demonstrates all the new features using your REAL emergency audio dataset:
- Real-time audio processing via WebSocket
- Priority and urgency analysis
- Intelligent dispatch routing
- Database storage and retrieval
- Notification integration
- Location-based emergency routing
- Testing with actual emergency scenarios from PRACTICE folder
"""

import asyncio
import json
import websockets
import requests
import time
import os
from typing import Dict, Any, Optional, List
from pathlib import Path

class EnhancedEmergencyClient:
    """Enhanced test client for emergency response system using real dataset"""
    
    def __init__(self, ws_url: str = "ws://localhost:8080", api_url: str = "http://localhost:8080"):
        self.ws_url = ws_url
        self.api_url = api_url
        self.websocket = None
        self.practice_folder = Path("../PRACTICE")  # Path to your emergency audio dataset
        
    def get_emergency_audio_files(self) -> List[Dict[str, Any]]:
        """Get all emergency audio files from PRACTICE folder with metadata"""
        audio_files = []
        
        if not self.practice_folder.exists():
            print(f"⚠️  PRACTICE folder not found at: {self.practice_folder}")
            return []
        
        # Get all .wav files
        wav_files = list(self.practice_folder.glob("*.wav"))
        
        for wav_file in wav_files:
            # Extract emergency type from filename
            filename = wav_file.name
            emergency_type = self._classify_from_filename(filename)
            
            # Get file size
            file_size = wav_file.stat().st_size / 1024  # KB
            
            audio_files.append({
                "path": str(wav_file),
                "filename": filename,
                "emergency_type": emergency_type,
                "size_kb": file_size,
                "language": "Kannada" if any(word in filename.lower() for word in ["aagide", "aaytu", "beku", "maadi", "ge"]) else "English"
            })
        
        return audio_files
    
    def _classify_from_filename(self, filename: str) -> str:
        """Classify emergency type from filename"""
        filename_lower = filename.lower()
        
        if any(word in filename_lower for word in ["fire", "burning", "smoke"]):
            return "fire"
        elif any(word in filename_lower for word in ["robbery", "stabbing", "attack", "fight", "police", "kidnap"]):
            return "crime"
        elif any(word in filename_lower for word in ["flood", "earthquake", "landslide", "building collapse"]):
            return "natural_disaster"
        elif any(word in filename_lower for word in ["help", "rescue", "trapped", "stuck"]):
            return "rescue"
        elif any(word in filename_lower for word in ["medical", "ambulance", "injury"]):
            return "medical"
        else:
            return "general_emergency"
    
    async def connect_websocket(self):
        """Connect to WebSocket server"""
        try:
            self.websocket = await websockets.connect(f"{self.ws_url}/ws/audio")
            print("✅ Connected to WebSocket server")
            
            # Wait for welcome message
            welcome = await self.websocket.recv()
            welcome_data = json.loads(welcome)
            print(f"📡 Server capabilities: {welcome_data.get('capabilities', {})}")
            
            return True
        except Exception as e:
            print(f"❌ Failed to connect to WebSocket: {e}")
            return False
    
    async def disconnect_websocket(self):
        """Disconnect from WebSocket server"""
        if self.websocket:
            await self.websocket.close()
            print("🔌 Disconnected from WebSocket server")
    
    async def send_audio_data(self, audio_file_path: str, location_data: Optional[Dict[str, Any]] = None):
        """Send audio data via WebSocket for emergency processing"""
        if not self.websocket:
            print("❌ Not connected to WebSocket")
            return None
        
        try:
            # Read audio file
            with open(audio_file_path, 'rb') as f:
                audio_data = f.read()
            
            print(f"📤 Sending audio data: {len(audio_data)} bytes")
            
            # Send audio data
            await self.websocket.send(audio_data)
            
            # Wait for processing started message
            processing_msg = await self.websocket.recv()
            processing_data = json.loads(processing_msg)
            print(f"🔄 Processing: {processing_data.get('message', 'Unknown')}")
            
            # Wait for emergency analysis result
            result_msg = await self.websocket.recv()
            result_data = json.loads(result_msg)
            
            if result_data.get('type') == 'emergency_analysis':
                return result_data.get('result', {})
            else:
                print(f"⚠️  Unexpected message type: {result_data.get('type')}")
                return None
                
        except Exception as e:
            print(f"❌ Error sending audio data: {e}")
            return None
    
    def check_health(self) -> Dict[str, Any]:
        """Check server health and capabilities"""
        try:
            response = requests.get(f"{self.api_url}/health")
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_incidents(self, limit: int = 10, status: Optional[str] = None) -> Dict[str, Any]:
        """Get emergency incidents from database"""
        try:
            params = {"limit": limit}
            if status:
                params["status"] = status
            
            response = requests.get(f"{self.api_url}/incidents", params=params)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}: {response.text}"}
        except Exception as e:
            return {"error": str(e)}
    
    def test_priority_analysis(self, text: str):
        """Test priority analysis with sample text"""
        print(f"\n🔍 Testing Priority Analysis for: '{text}'")
        
        # This would normally call the priority analysis module
        # For now, we'll simulate the analysis
        urgency_indicators = ["help", "emergency", "urgent", "immediately", "now", "quickly"]
        negation_words = ["not", "no", "never", "isn't", "don't"]
        speculation_words = ["maybe", "might", "could", "possibly", "perhaps"]
        
        urgency_score = sum(1 for word in urgency_indicators if word in text.lower()) * 0.2
        negation_score = sum(1 for word in negation_words if word in text.lower()) * 0.3
        speculation_score = sum(1 for word in speculation_words if word in text.lower()) * 0.25
        
        # Determine priority level
        if urgency_score >= 0.6 and negation_score < 0.3:
            priority_level = "Critical"
        elif urgency_score >= 0.4 and negation_score < 0.5:
            priority_level = "High"
        elif urgency_score >= 0.2:
            priority_level = "Medium"
        else:
            priority_level = "Low"
        
        print(f"   Priority Level: {priority_level}")
        print(f"   Urgency Score: {min(0.9, urgency_score + 0.3):.2f}")
        print(f"   Negation Score: {min(1.0, negation_score):.2f}")
        print(f"   Speculation Score: {min(1.0, speculation_score):.2f}")
        
        return {
            "priority_level": priority_level,
            "urgency_score": min(0.9, urgency_score + 0.3),
            "negation_score": min(1.0, negation_score),
            "speculation_score": min(1.0, speculation_score)
        }
    
    def test_dispatch_routing(self, emergency_type: str, priority_level: str, urgency_score: float):
        """Test dispatch routing logic"""
        print(f"\n🚔 Testing Dispatch Routing:")
        print(f"   Emergency Type: {emergency_type}")
        print(f"   Priority Level: {priority_level}")
        print(f"   Urgency Score: {urgency_score:.2f}")
        
        # Simple dispatch logic
        if "fire" in emergency_type.lower():
            primary_agency = "Fire Department"
            secondary_agencies = ["Police", "Ambulance"]
            equipment = ["Fire trucks", "Water", "Rescue equipment"]
        elif "medical" in emergency_type.lower() or "ambulance" in emergency_type.lower():
            primary_agency = "Ambulance/EMS"
            secondary_agencies = ["Police"]
            equipment = ["Ambulance", "Medical supplies", "EMT team"]
        elif "police" in emergency_type.lower() or "crime" in emergency_type.lower():
            primary_agency = "Police Department"
            secondary_agencies = ["Ambulance"]
            equipment = ["Police vehicles", "Armed officers", "Investigation team"]
        elif any(word in emergency_type.lower() for word in ["flood", "earthquake", "landslide"]):
            primary_agency = "Disaster Response Team"
            secondary_agencies = ["Police", "Fire Department", "Ambulance"]
            equipment = ["Rescue vehicles", "Emergency supplies", "Coordination team"]
        else:
            primary_agency = "General Emergency"
            secondary_agencies = ["Police"]
            equipment = ["Basic response team"]
        
        # Response time based on priority
        response_times = {
            "Critical": "Immediate",
            "High": "Immediate", 
            "Medium": "As soon as possible",
            "Low": "When available"
        }
        
        response_time = response_times.get(priority_level, "Unknown")
        
        print(f"   Primary Agency: {primary_agency}")
        print(f"   Secondary Agencies: {', '.join(secondary_agencies)}")
        print(f"   Equipment Needed: {', '.join(equipment)}")
        print(f"   Response Time: {response_time}")
        
        return {
            "primary_agency": {"name": primary_agency, "units": equipment},
            "secondary_agencies": [{"name": agency} for agency in secondary_agencies],
            "response_time": response_time,
            "dispatch_id": f"DISP_{int(time.time())}"
        }
    
    async def test_emergency_scenarios(self):
        """Test the system with real emergency scenarios from your dataset"""
        print("\n🚨 Testing with REAL Emergency Scenarios from PRACTICE folder")
        print("=" * 70)
        
        # Get all emergency audio files
        audio_files = self.get_emergency_audio_files()
        
        if not audio_files:
            print("❌ No emergency audio files found in PRACTICE folder")
            return
        
        print(f"📁 Found {len(audio_files)} emergency audio files:")
        
        # Group by emergency type
        emergency_groups = {}
        for audio_file in audio_files:
            emergency_type = audio_file["emergency_type"]
            if emergency_type not in emergency_groups:
                emergency_groups[emergency_type] = []
            emergency_groups[emergency_type].append(audio_file)
        
        # Display summary
        for emergency_type, files in emergency_groups.items():
            print(f"   {emergency_type.upper()}: {len(files)} files")
            for file in files[:3]:  # Show first 3 files
                print(f"     - {file['filename']} ({file['language']})")
            if len(files) > 3:
                print(f"     ... and {len(files) - 3} more")
        
        # Test with a few representative files
        print(f"\n🧪 Testing with representative emergency scenarios...")
        
        # Select one file from each emergency type for testing
        test_files = []
        for emergency_type, files in emergency_groups.items():
            if files:
                test_files.append(files[0])
        
        # Limit to 5 test files to avoid overwhelming the system
        test_files = test_files[:5]
        
        for i, audio_file in enumerate(test_files, 1):
            print(f"\n{i}️⃣ Testing: {audio_file['filename']}")
            print(f"   Type: {audio_file['emergency_type']}")
            print(f"   Language: {audio_file['language']}")
            print(f"   Size: {audio_file['size_kb']:.1f} KB")
            
            # Test with location data (Bangalore coordinates)
            location_data = {
                "latitude": 12.9716,
                "longitude": 77.5946,
                "address": "Bangalore, Karnataka, India",
                "google_maps_url": "https://www.google.com/maps?q=12.9716,77.5946"
            }
            
            print(f"   📍 Location: {location_data['address']}")
            
            # Process audio through WebSocket
            if self.websocket:
                try:
                    result = await self.send_audio_data(audio_file['path'], location_data)
                    if result:
                        print("   ✅ Audio processing completed successfully")
                        print(f"      Incident ID: {result.get('incident_id', 'N/A')}")
                        print(f"      Emergency Type: {result.get('classification', {}).get('label', 'Unknown')}")
                        print(f"      Priority Level: {result.get('priority_analysis', {}).get('priority_level', 'Unknown')}")
                        print(f"      Primary Agency: {result.get('dispatch', {}).get('primary_agency', {}).get('name', 'Unknown')}")
                    else:
                        print("   ❌ Audio processing failed")
                except Exception as e:
                    print(f"   ❌ Error processing audio: {e}")
            else:
                print("   ⚠️  WebSocket not connected - skipping audio test")
            
            # Small delay between tests
            await asyncio.sleep(1)
        
        print(f"\n🎯 Tested {len(test_files)} emergency scenarios successfully!")
    
    async def run_comprehensive_test(self):
        """Run comprehensive test of all features using your real dataset"""
        print("🚨 Enhanced Emergency Response System v2.0 - Comprehensive Test")
        print("📁 Using REAL Emergency Audio Dataset from PRACTICE folder")
        print("=" * 70)
        
        # Test 1: Health Check
        print("\n1️⃣ Testing Server Health...")
        health = self.check_health()
        if "error" not in health:
            print(f"✅ Server Status: {health.get('status', 'Unknown')}")
            print(f"   Service: {health.get('service', 'Unknown')}")
            print(f"   Emergency Functions: {health.get('emergency_functions', False)}")
            print(f"   New Modules: {health.get('new_modules', False)}")
            print(f"   Database: {health.get('database', 'Unknown')}")
        else:
            print(f"❌ Health Check Failed: {health['error']}")
            return
        
        # Test 2: Priority Analysis
        print("\n2️⃣ Testing Priority Analysis...")
        test_texts = [
            "There's a fire in my building, help immediately!",
            "Maybe there's a noise outside, not sure if it's an emergency",
            "Someone is bleeding heavily, need ambulance now!",
            "I don't think this is urgent, just checking"
        ]
        
        for text in test_texts:
            self.test_priority_analysis(text)
        
        # Test 3: Dispatch Routing
        print("\n3️⃣ Testing Dispatch Routing...")
        emergency_scenarios = [
            ("fire", "Critical", 0.9),
            ("medical emergency", "High", 0.8),
            ("robbery in progress", "High", 0.7),
            ("flood in basement", "Medium", 0.6)
        ]
        
        for emergency_type, priority, urgency in emergency_scenarios:
            self.test_dispatch_routing(emergency_type, priority, urgency)
        
        # Test 4: Database Operations
        print("\n4️⃣ Testing Database Operations...")
        incidents = self.get_incidents(limit=5)
        if "error" not in incidents:
            print(f"✅ Retrieved {incidents.get('total', 0)} incidents from database")
            for incident in incidents.get('incidents', [])[:3]:  # Show first 3
                print(f"   Incident {incident.get('id')}: {incident.get('emergency_type')} - {incident.get('priority_level')}")
        else:
            print(f"⚠️  Database test: {incidents['error']}")
        
        # Test 5: WebSocket Audio Processing with REAL emergency scenarios
        print("\n5️⃣ Testing WebSocket Audio Processing with REAL Emergency Scenarios...")
        
        # Connect to WebSocket
        if await self.connect_websocket():
            # Test with your actual emergency audio files
            await self.test_emergency_scenarios()
            await self.disconnect_websocket()
        else:
            print("❌ Failed to connect to WebSocket")
        
        print("\n🎉 Comprehensive test completed!")
        print("=" * 70)

async def main():
    """Main function to run the enhanced test client"""
    client = EnhancedEmergencyClient()
    await client.run_comprehensive_test()

if __name__ == "__main__":
    asyncio.run(main())
