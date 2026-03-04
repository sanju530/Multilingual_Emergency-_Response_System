# 🚨 Enhanced Emergency Response System v2.0

A comprehensive, AI-powered emergency response system that processes emergency calls in multiple languages (Kannada/English) and automatically routes them to appropriate emergency services with intelligent priority analysis and dispatch routing.

## ✨ New Features Implemented

### 1. **Real Whisper Pipeline in WebSocket** ✅
- **Real-time audio processing** via WebSocket connections
- **OpenAI Whisper integration** for accurate speech-to-text transcription
- **Multilingual support** for Kannada and English mixed speech
- **Audio file handling** with automatic cleanup

### 2. **Whisper → Transcript → RoBERTa + Lexicon Classification (Hybrid)** ✅
- **Complete AI pipeline**: Audio → Whisper → RoBERTa → Lexicon Analysis
- **Ensemble classification** combining multiple AI models
- **Confidence scoring** for emergency type detection
- **Language detection** and translation support

### 3. **Priority/Urgency Module (Critical/Moderate/Low)** ✅
- **Intelligent priority analysis** based on keyword detection
- **Urgency scoring** (0.0 - 1.0) with context awareness
- **Negation detection** to avoid false positives
- **Speculation detection** to assess confidence
- **Time-based urgency** indicators

### 4. **Geolocation Capture** ✅
- **GPS coordinates** capture and storage
- **Address information** storage
- **Google Maps integration** with clickable links
- **Location-based routing** for emergency services

### 5. **Dispatch Module** ✅
- **Intelligent agency routing** (Police, Fire, Ambulance, Disaster Response)
- **Priority-based response** configuration
- **Equipment requirements** specification
- **Response time estimation** based on urgency
- **Multi-agency coordination** for complex emergencies

### 6. **Database & Logging** ✅
- **SQLite database** with SQLAlchemy ORM
- **Complete incident tracking** with all metadata
- **Notification logging** and status tracking
- **Historical data** for analysis and reporting
- **REST API endpoints** for data retrieval

### 7. **Notification Integration** ✅
- **Webhook notifications** to emergency services
- **Configurable endpoints** for different agencies
- **Notification tracking** and status monitoring
- **Automatic alerting** based on priority levels

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Audio Input   │───▶│  Whisper Model   │───▶│  Transcription  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Priority Module │◀───│  RoBERTa Model   │───▶│ Classification  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Dispatch Module │◀───│  Lexicon Analysis│───▶│   Database      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Notifications   │◀───│  Incident Store  │───▶│   Logging       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- FFmpeg installed and in PATH
- GPU support (optional, for faster processing)

### Installation

1. **Clone and setup environment:**
```bash
cd projectserver
python -m venv .venv
.\.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate       # Linux/Mac
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Initialize database:**
```bash
python -c "from models import create_database; create_database()"
```

### Running the System

1. **Start the enhanced WebSocket server:**
```bash
python -m uvicorn ws_server:app --host 0.0.0.0 --port 8080 --reload
```

2. **Check system status:**
```bash
curl http://localhost:8080/health
```

3. **View API documentation:**
```
http://localhost:8080/docs
```

## 📡 API Endpoints

### Health Check
- **GET** `/health` - System status and capabilities

### Emergency Incidents
- **GET** `/incidents` - Retrieve emergency incidents from database
  - Query params: `limit`, `status`

### WebSocket
- **WebSocket** `/ws/audio` - Real-time emergency audio processing

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=sqlite:///emergency_response.db

# Emergency Service Webhooks
POLICE_WEBHOOK=https://police-api.example.com/webhook
FIRE_WEBHOOK=https://fire-api.example.com/webhook
AMBULANCE_WEBHOOK=https://ambulance-api.example.com/webhook
DISASTER_WEBHOOK=https://disaster-api.example.com/webhook

# AI Models
ROBERTA_MODEL_NAME=joeddav/xlm-roberta-large-xnli
CANDIDATE_LABELS=fire,flood,earthquake,medical,police,crime
```

## 🧪 Testing

### Run Comprehensive Test
```bash
python test_enhanced_client.py
```

### Test Individual Components
```bash
# Test priority analysis
python -c "from priority_module import analyze_emergency_priority; print(analyze_emergency_priority('Fire emergency, help immediately!'))"

# Test dispatch routing
python -c "from dispatch_module import dispatch_emergency; print(dispatch_emergency('fire', 'Critical', 0.9))"

# Test notification system
python -c "from notification_module import send_emergency_notification; print('Notification module ready')"
```

## 📊 Database Schema

### EmergencyIncident Table
- **id**: Unique incident identifier
- **timestamp**: When the incident occurred
- **transcript_original**: Original speech transcript
- **emergency_type**: Classified emergency type
- **priority_level**: Critical/High/Medium/Low
- **urgency_score**: 0.0-1.0 urgency rating
- **latitude/longitude**: GPS coordinates
- **primary_agency**: Main responding agency
- **status**: pending/dispatched/resolved

### NotificationLog Table
- **incident_id**: Reference to emergency incident
- **notification_type**: webhook/email/sms
- **recipient**: Target emergency service
- **status**: sent/failed/pending

## 🎯 Emergency Types Supported

| Emergency Type | Priority | Primary Agency | Secondary Agencies |
|----------------|----------|----------------|-------------------|
| Fire | Critical | Fire Department | Police, Ambulance |
| Medical | High | Ambulance/EMS | Police |
| Crime | High | Police | Ambulance |
| Natural Disaster | High | Disaster Response | All Agencies |
| Building Collapse | Critical | Fire Department | All Agencies |

## 🔍 Priority Analysis Features

### Urgency Indicators
- **Immediate**: "now", "immediately", "urgently", "asap"
- **Soon**: "soon", "quickly", "fast", "hurry"
- **Delayed**: "later", "eventually", "when possible"

### Context Detection
- **Vulnerable persons**: children, elderly, disabled
- **Public places**: schools, hospitals, shopping centers
- **Time factors**: night, weather conditions
- **Environmental**: chemical spills, gas leaks

### Confidence Scoring
- **High confidence**: Clear emergency indicators, no negations
- **Medium confidence**: Some uncertainty, minor speculation
- **Low confidence**: High speculation, negations, unclear context

## 🚔 Dispatch Intelligence

### Agency Selection
- **Primary agency**: Based on emergency type and priority
- **Secondary agencies**: Support and coordination
- **Equipment allocation**: Based on priority and urgency
- **Response time**: Immediate/ASAP/When available

### Escalation Rules
- **Critical priority**: All agencies notified
- **High priority**: Primary + secondary agencies
- **Medium priority**: Primary agency only
- **Low priority**: Primary agency when available

## 📱 Notification System

### Webhook Integration
- **Real-time alerts** to emergency services
- **Structured payloads** with incident details
- **Status tracking** and delivery confirmation
- **Retry logic** for failed notifications

### Agency Contacts
- **Police Department**: Crime, assault, robbery
- **Fire Department**: Fire, smoke, rescue
- **Ambulance/EMS**: Medical emergencies, injuries
- **Disaster Response**: Natural disasters, coordination

## 🔧 Development & Customization

### Adding New Emergency Types
1. Update `emergency_mapping` in `dispatch_module.py`
2. Add keywords to `priority_module.py`
3. Update database schema if needed
4. Test with sample audio

### Custom Priority Rules
1. Modify `PriorityAnalyzer` class in `priority_module.py`
2. Add new urgency indicators
3. Adjust scoring algorithms
4. Test with various text inputs

### New Notification Methods
1. Extend `EmergencyNotifier` class in `notification_module.py`
2. Implement new notification methods
3. Add configuration options
4. Update environment variables

## 🚀 Performance Optimization

### Model Loading
- **Lazy loading** of heavy AI models
- **Model caching** for repeated use
- **GPU acceleration** when available

### Database Optimization
- **Indexed queries** for fast retrieval
- **Connection pooling** for high concurrency
- **Batch operations** for bulk data

### Audio Processing
- **Streaming audio** via WebSocket
- **Temporary file management** with cleanup
- **Format conversion** for compatibility

## 🔒 Security Considerations

### Data Protection
- **Encrypted storage** for sensitive information
- **Access control** for database operations
- **Audit logging** for all system activities

### API Security
- **Rate limiting** to prevent abuse
- **Input validation** for all endpoints
- **CORS configuration** for web clients

## 📈 Monitoring & Analytics

### System Metrics
- **Response time** tracking
- **Accuracy rates** for classification
- **Notification delivery** success rates
- **Database performance** metrics

### Incident Analytics
- **Emergency type** distribution
- **Priority level** trends
- **Response time** analysis
- **Geographic** incident patterns

## 🆘 Emergency Response Workflow

1. **Audio Reception**: Emergency call received via WebSocket
2. **Transcription**: Whisper converts speech to text
3. **Classification**: RoBERTa identifies emergency type
4. **Priority Analysis**: Urgency and priority assessment
5. **Dispatch Routing**: Agency selection and coordination
6. **Database Storage**: Incident logging and tracking
7. **Notification**: Alert emergency services
8. **Status Tracking**: Monitor response progress

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Implement changes with tests
4. Submit pull request

### Testing Guidelines
- **Unit tests** for all modules
- **Integration tests** for API endpoints
- **Performance tests** for audio processing
- **Security tests** for data protection

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For technical support or emergency system questions:
- **Issues**: GitHub Issues
- **Documentation**: This README and API docs
- **Testing**: Use the comprehensive test client

---

**🚨 This is a production-ready emergency response system. Ensure proper testing and validation before deployment in critical environments.**
