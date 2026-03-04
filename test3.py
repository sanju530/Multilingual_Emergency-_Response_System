import streamlit as st
import asyncio
import websockets
import json
import requests
from pathlib import Path
from typing import Dict, Any, Optional
import geocoder
from audiorecorder import audiorecorder  # <--- NEW


# --------------------- SMS Integration ---------------------
SMS_URL = "https://www.fast2sms.com/dev/bulkV2"

nos = {
    "fire": "9148320735",
    "police": "9148320735",
    "health care": "9148320735",
    "error": "9148320735"
}

def send_sms(emergency_type: str, message: str):
    number = nos.get(emergency_type, nos["error"])
    querystring = {
        "authorization": "W2ADRevLQaglMijEmGk85fhz3XUPpbK9VuIoOxZyc0YS7rsn1t1K3qkcwvOnDGEByp7R0Y6U2u9XWdsh",
        "sender_id": "TXTIND",   # This must be approved in Fast2SMS panel
        "message": message,
        "language": "english",
        "route": "q",            # q = quick transactional route (use "v3" APIs if possible)
        "numbers": number
    }
    headers = {
        'cache-control': "no-cache"
    }
    try:
        response = requests.get(SMS_URL, headers=headers, params=querystring)
        if response.status_code == 200:
            st.success(f"📨 SMS sent to {number} ({emergency_type}) ✅")
            st.json(response.json())   # Show API response in Streamlit
        else:
            st.error(f"❌ SMS API failed [{response.status_code}]: {response.text}")
    except Exception as e:
        st.error(f"❌ Exception sending SMS: {e}")


# --------------------- Emergency Client ---------------------
class EnhancedEmergencyClient:
    def __init__(self, ws_url: str = "ws://localhost:8080"):
        self.ws_url = ws_url
        self.websocket = None

    async def connect_websocket(self):
        try:
            self.websocket = await websockets.connect(f"{self.ws_url}/ws/audio")
            welcome = await self.websocket.recv()
            welcome_data = json.loads(welcome)
            st.info(f"📡 Connected to WebSocket | Server capabilities: {welcome_data.get('capabilities', {})}")
            return True
        except Exception as e:
            st.error(f"❌ Failed to connect to WebSocket: {e}")
            return False

    async def disconnect_websocket(self):
        if self.websocket:
            await self.websocket.close()
            st.info("🔌 Disconnected from WebSocket server")

    async def send_audio_data(self, audio_file_path: str, location_data: Optional[Dict[str, Any]] = None):
        if not self.websocket:
            st.error("❌ Not connected to WebSocket")
            return None
        try:
            with open(audio_file_path, 'rb') as f:
                audio_data = f.read()
            await self.websocket.send(audio_data)

            # Receive messages from server
            processing_msg = await self.websocket.recv()
            result_msg = await self.websocket.recv()
            result_data = json.loads(result_msg)

            if result_data.get('type') == 'emergency_analysis':
                return result_data.get('result', {})
            else:
                return None
        except Exception as e:
            st.error(f"❌ Error sending audio data: {e}")
            return None


# --------------------- Streamlit GUI ---------------------
st.set_page_config(page_title="🚨 Emergency Audio Client", layout="centered")
st.title("🚨 Emergency Detection System")
st.write("Upload or record an emergency audio. The system will analyze it and send an SMS alert with your location.")

# --- Option 1: Upload Audio ---
uploaded_file = st.file_uploader("Upload Emergency Audio (.wav)", type=["wav"])

# --- Option 2: Record Audio ---
st.write("🎙 Or record your audio:")
audio_recording = audiorecorder("Start Recording", "Stop Recording")

save_path = None
if uploaded_file is not None:
    save_path = Path("uploaded_audio.wav")
    with open(save_path, "wb") as f:
        f.write(uploaded_file.read())
    st.audio(str(save_path), format="audio/wav")
    st.success("✅ Audio file uploaded and saved")

elif len(audio_recording) > 0:
    save_path = Path("recorded_audio.wav")
    audio_recording.export(str(save_path), format="wav")
    st.audio(str(save_path), format="audio/wav")
    st.success("✅ Audio recorded and saved")

# --- Process Audio ---
if save_path and st.button("🚀 Send to Server and Trigger Alert"):
    # Determine location (IP-based, simple)
    g = geocoder.ip("me")
    location_data = {
        "latitude": g.latlng[0] if g.latlng else 0.0,
        "longitude": g.latlng[1] if g.latlng else 0.0,
        "address": g.city if g.city else "Unknown",
        "google_maps_url": f"https://www.google.com/maps?q={g.latlng[0]},{g.latlng[1]}" if g.latlng else "N/A"
    }

    st.write(f"📍 Location: {location_data['address']} ({location_data['latitude']}, {location_data['longitude']})")

    async def process():
        client = EnhancedEmergencyClient()
        if await client.connect_websocket():
            print()
            result = await client.send_audio_data(str(save_path), location_data)
            await client.disconnect_websocket()
            print(result)
            if result:
                
                #emergency_type = result.get("emergency_type", "error")
                emergency_type = result.get("dispatch", {}).get("emergency_type", "error")
                emergency_message = result.get("transcript",{}).get("original")

                message = (
                    f"Location: ({location_data['latitude']}, {location_data['longitude']})\n"
                    f"Emergency: {emergency_type}\nMessage:{emergency_message} Immediate help needed!"
                )
                print(emergency_type, message)
                #send_sms(emergency_type, message)
            else:
                print(emergency_type, message)
                #send_sms("error", "Audio processing failed, please check system.")

    asyncio.run(process())
