#!/usr/bin/env python3
"""
Simple test client for the Emergency Response AI Pipeline
Usage: python test_client.py <audio_file_path> [location]
"""

import requests
import sys
import os
from pathlib import Path


def test_audio_file(audio_path: str, location: str = "Test Location"):
    """Test the emergency response pipeline with an audio file."""
    
    if not os.path.exists(audio_path):
        print(f"❌ Error: Audio file not found: {audio_path}")
        return
    
    print(f"🎵 Testing audio file: {audio_path}")
    print(f"📍 Location: {location}")
    print("=" * 50)
    
    # Prepare the request
    url = "http://localhost:8000/upload"
    files = {"audio": open(audio_path, "rb")}
    data = {"location": location}
    
    try:
        print("📡 Sending to server...")
        response = requests.post(url, files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! Pipeline Results:")
            print("=" * 50)
            
            # Display transcript
            transcript = result.get("transcript", {})
            print(f"🗣️  Original: {transcript.get('original', 'N/A')}")
            if transcript.get("translated"):
                print(f"🌐 Translated: {transcript['translated']}")
            print(f"🌍 Language: {transcript.get('language', 'N/A')}")
            print(f"📊 Confidence: {transcript.get('confidence', 0):.2f}")
            
            # Display classification
            classification = result.get("classification", {})
            print(f"\n🏷️  Top Classification: {classification.get('label', 'N/A')}")
            print(f"📈 Score: {classification.get('score', 0):.2f}")
            
            # Display lexicon analysis
            lexicon = result.get("lexicon_analysis", {})
            print(f"\n📚 Lexicon Analysis:")
            print(f"   Urgency Level: {lexicon.get('urgency_level', 'N/A')}")
            print(f"   Urgency Score: {lexicon.get('urgency_score', 0):.2f}")
            print(f"   Negation Impact: {lexicon.get('negation_score', 0):.2f}")
            print(f"   Speculation: {lexicon.get('speculation_score', 0):.2f}")
            
            # Display routing
            ensemble = result.get("ensemble_result", {})
            routing = ensemble.get("routing", {})
            print(f"\n🚨 ROUTING RECOMMENDATION:")
            print(f"   Primary Agency: {routing.get('primary_agency', 'N/A')}")
            print(f"   Priority: {routing.get('priority', 'N/A')}")
            print(f"   Response Time: {routing.get('response_time', 'N/A')}")
            if routing.get("secondary_agencies"):
                print(f"   Secondary: {', '.join(routing['secondary_agencies'])}")
            
            print(f"\n🎯 Final Label: {ensemble.get('final_label', 'N/A')}")
            print(f"📊 Final Score: {ensemble.get('final_score', 0):.2f}")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to server. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        files["audio"].close()


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_client.py <audio_file_path> [location]")
        print("\nExample audio files in your workspace:")
        print("  voice_record/Dataset/fire_eng.wav")
        print("  voice_record/Dataset/accident_eng.wav")
        print("  voice_record/Dataset/medical_eng.wav")
        print("  voice_record/Dataset/police_eng.wav")
        return
    
    audio_path = sys.argv[1]
    location = sys.argv[2] if len(sys.argv) > 2 else "Test Location"
    
    test_audio_file(audio_path, location)


if __name__ == "__main__":
    main()
