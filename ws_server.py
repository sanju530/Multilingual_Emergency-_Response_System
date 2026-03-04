#!/usr/bin/env python3
"""
FastAPI WebSocket server for Multilingual Emergency Response System

This server integrates with your emergency response pipeline:
- Real Whisper audio transcription
- Emergency classification (fire, flood, medical, police, etc.)
- Priority and urgency analysis
- Intelligent dispatch routing
- Database storage and logging
- Notification integration
- Support for Kannada/English mixed speech
"""

import os
import tempfile
import json
from typing import List, Dict, Any, Optional
import asyncio
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Import emergency response functions
try:
    from app import (
        transcribe_audio, 
        classify_text, 
        analyze_lexicon, 
        build_routing_for_label
    )
    EMERGENCY_FUNCTIONS_AVAILABLE = True
except ImportError:
    EMERGENCY_FUNCTIONS_AVAILABLE = False
    print("⚠️  Emergency functions not available - using mock responses")

# Import new modules
try:
    from models import EmergencyIncident, NotificationLog, create_database, get_session
    from priority_module import analyze_emergency_priority
    from dispatch_module import dispatch_emergency
    from notification_module import send_emergency_notification
    NEW_MODULES_AVAILABLE = True
    print("✅ All new modules loaded successfully")
except ImportError as e:
    NEW_MODULES_AVAILABLE = False
    print(f"⚠️  Some new modules not available: {e}")

app = FastAPI(
    title="Multilingual Emergency Response System", 
    version="2.0.0",
    description="AI-powered emergency response system with real-time processing, priority analysis, and intelligent dispatch"
)

# Allow typical localhost origins; adjust for your deployment as needed
origins: List[str] = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins + ["*"],  # relax for dev; tighten for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database and check system status"""
    if NEW_MODULES_AVAILABLE:
        try:
            create_database()
            print("✅ Database initialized successfully")
        except Exception as e:
            print(f"⚠️  Database initialization failed: {e}")
    else:
        print("⚠️  Database initialization skipped - modules not available")

@app.get("/health")
async def health():
    """Health check endpoint with system status"""
    return JSONResponse({
        "status": "ok",
        "service": "Multilingual Emergency Response System v2.0",
        "emergency_functions": EMERGENCY_FUNCTIONS_AVAILABLE,
        "new_modules": NEW_MODULES_AVAILABLE,
        "database": "available" if NEW_MODULES_AVAILABLE else "unavailable",
        "supported_languages": ["Kannada", "English", "Mixed"],
        "emergency_types": [
            "fire", "police", "ambulance", "natural disaster",
            "medical emergency", "crime", "rescue needed"
        ],
        "capabilities": [
            "Real-time audio processing",
            "Priority and urgency analysis", 
            "Intelligent dispatch routing",
            "Database storage and logging",
            "Notification integration"
        ]
    })

@app.get("/incidents")
async def get_incidents(limit: int = 50, status: Optional[str] = None):
    """Get emergency incidents from database"""
    if not NEW_MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        session = get_session()
        query = session.query(EmergencyIncident)
        
        if status:
            query = query.filter(EmergencyIncident.status == status)
        
        incidents = query.order_by(EmergencyIncident.timestamp.desc()).limit(limit).all()
        
        return {
            "incidents": [incident.to_dict() for incident in incidents],
            "total": len(incidents),
            "status": status or "all"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()

async def process_emergency_audio(audio_data: bytes, location_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Process audio data through the complete emergency response pipeline."""
    
    if not EMERGENCY_FUNCTIONS_AVAILABLE:
        # Mock response for testing
        return {
            "transcript": {
                "original": "Mock transcript - emergency functions not loaded",
                "translated": None,
                "language": "unknown",
                "confidence": 0.0
            },
            "classification": {
                "label": "unknown",
                "score": 0.0
            },
            "priority_analysis": {
                "priority_level": "Medium",
                "urgency_score": 0.5,
                "negation_score": 0.0,
                "speculation_score": 0.0,
                "confidence": 0.8
            },
            "dispatch": {
                    "primary_agency": "General Emergency",
                    "priority": "Medium",
                    "response_time": "As soon as possible",
                    "secondary_agencies": ["Police"]
            }
        }
    
    # Save audio to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        temp_path = tmp.name
        tmp.write(audio_data)
    
    try:
        # Step 1: Audio transcription using Whisper
        transcript = transcribe_audio(temp_path)
        
        # Step 2: Emergency classification using RoBERTa
        classification = classify_text(transcript.get("original", ""))
        
        # Step 3: Lexicon analysis for additional context
        lexicon = analyze_lexicon(transcript.get("original", ""))
        
        # Step 4: Priority and urgency analysis
        priority_analysis = {}
        if NEW_MODULES_AVAILABLE:
            priority_analysis = analyze_emergency_priority(transcript.get("original", ""))
        else:
            # Fallback priority analysis
            priority_analysis = {
                "priority_level": "High" if classification["score"] > 0.7 else "Medium",
                "urgency_score": min(0.9, classification["score"] + 0.2),
                "negation_score": 0.0,
                "speculation_score": 0.0,
                "confidence": 0.8
            }
        
        # Step 5: Intelligent dispatch routing
        dispatch_config = {}
        if NEW_MODULES_AVAILABLE:
            dispatch_config = dispatch_emergency(
                emergency_type=classification["label"],
                priority_level=priority_analysis["priority_level"],
                urgency_score=priority_analysis["urgency_score"],
                location=location_data,
                context={
                    "transcript": transcript.get("original", ""),
                    "language": transcript.get("language", "unknown"),
                    "classification_confidence": classification["score"]
                }
            )
        else:
            # Fallback dispatch
            dispatch_config = build_routing_for_label(classification["label"])
        
        # Step 6: Store incident in database
        incident_id = None
        if NEW_MODULES_AVAILABLE:
            try:
                session = get_session()
                incident = EmergencyIncident(
                    audio_file_path=temp_path,
                    transcript_original=transcript.get("original"),
                    transcript_translated=transcript.get("translated"),
                    language_detected=transcript.get("language"),
                    transcription_confidence=transcript.get("confidence"),
                    emergency_type=classification["label"],
                    classification_confidence=classification["score"],
                    priority_level=priority_analysis["priority_level"],
                    urgency_score=priority_analysis["urgency_score"],
                    negation_score=priority_analysis.get("negation_score"),
                    speculation_score=priority_analysis.get("speculation_score"),
                    latitude=location_data.get("latitude") if location_data else None,
                    longitude=location_data.get("longitude") if location_data else None,
                    location_address=location_data.get("address") if location_data else None,
                    google_maps_url=location_data.get("google_maps_url") if location_data else None,
                    primary_agency=dispatch_config.get("primary_agency", {}).get("name", "Unknown"),
                    secondary_agencies=[a.get("name") for a in dispatch_config.get("secondary_agencies", [])],
                    equipment_needed=dispatch_config.get("primary_agency", {}).get("units", []),
                    response_time=dispatch_config.get("response_time", "Unknown"),
                    status="pending"
                )
                session.add(incident)
                session.commit()
                incident_id = incident.id
                print(f"✅ Incident stored in database with ID: {incident_id}")
            except Exception as e:
                print(f"⚠️  Failed to store incident in database: {e}")
            finally:
                session.close()
        
        # Step 7: Send notifications to emergency services
        notification_results = {}
        if NEW_MODULES_AVAILABLE and incident_id:
            try:
                # Update incident with dispatch info
                session = get_session()
                incident = session.query(EmergencyIncident).filter_by(id=incident_id).first()
                if incident:
                    incident.dispatch_id = dispatch_config.get("dispatch_id")
                    session.commit()
                
                # Send notifications
                notification_results = send_emergency_notification(
                    incident_data={"id": incident_id, **priority_analysis, **classification},
                    dispatch_config=dispatch_config
                )
                
                # Update incident with notification results
                if incident:
                    incident.notifications_sent = notification_results
                    incident.last_notification_sent = datetime.utcnow()
                    session.commit()
                
                print(f"✅ Notifications sent: {notification_results.get('overall_status', 'unknown')}")
                
            except Exception as e:
                print(f"⚠️  Failed to send notifications: {e}")
            finally:
                session.close()
        
        return {
            "incident_id": incident_id,
            "transcript": transcript,
            "classification": classification,
            "priority_analysis": priority_analysis,
            "dispatch": dispatch_config,
            "notifications": notification_results,
            "location": location_data or {},
            "processing_timestamp": datetime.utcnow().isoformat()
        }
        
    finally:
        # Clean up temp file
        try:
            os.remove(temp_path)
        except Exception:
            pass

@app.websocket("/ws/audio")
async def websocket_audio(websocket: WebSocket):
    """WebSocket endpoint for real-time emergency audio processing."""
    
    await websocket.accept()
    # Maintain simple per-connection context (e.g., last provided location)
    client_context: Dict[str, Any] = {"location": None}
    try:
        await websocket.send_json({
            "type": "welcome",
            "message": "Connected to Multilingual Emergency Response System v2.0",
            "capabilities": {
                "audio_processing": True,
                "emergency_classification": EMERGENCY_FUNCTIONS_AVAILABLE,
                "priority_analysis": NEW_MODULES_AVAILABLE,
                "intelligent_dispatch": NEW_MODULES_AVAILABLE,
                "database_storage": NEW_MODULES_AVAILABLE,
                "notification_integration": NEW_MODULES_AVAILABLE,
                "supported_languages": ["Kannada", "English", "Mixed"]
            }
        })

        while True:
            message = await websocket.receive()

            if "text" in message and message["text"] is not None:
                text = message["text"]
                # Try to parse JSON metadata (e.g., location)
                try:
                    payload = json.loads(text)
                    if isinstance(payload, dict) and payload.get("type") == "meta":
                        client_context["location"] = payload.get("location") or None
                        await websocket.send_json({
                            "type": "meta_ack",
                            "received": True,
                            "location_set": client_context["location"] is not None
                        })
                        continue
                except Exception:
                    pass
                
                # Otherwise treat as plain text
                await websocket.send_json({
                    "type": "text_processed",
                    "received": text,
                    "note": "Text processing endpoint - send audio data for full emergency analysis"
                })
                
            elif "bytes" in message and message["bytes"] is not None:
                audio_data = message["bytes"]
                
                await websocket.send_json({
                    "type": "processing_started",
                    "bytes_received": len(audio_data),
                    "message": "Processing audio through emergency response pipeline..."
                })
                
                # Process audio through emergency pipeline
                try:
                    result = await process_emergency_audio(audio_data, client_context.get("location"))
                    await websocket.send_json({
                        "type": "emergency_analysis",
                        "result": result
                    })
                    print(result)
                except Exception as e:
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Error processing audio: {str(e)}"
                    })
                    
            else:
                await websocket.send_json({
                    "type": "noop",
                    "message": "Unhandled frame type"
                })
                
    except WebSocketDisconnect:
        # Client disconnected gracefully
        return
    except Exception as e:
        try:
            await websocket.send_json({
                "type": "error",
                "message": f"Server error: {str(e)}"
            })
        except:
            pass  # Client may have disconnected
        return

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)


