#!/usr/bin/env python3
"""
Emergency Dispatch Module for Emergency Response System
"""

import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

class EmergencyDispatcher:
    """Intelligently dispatches emergency incidents to appropriate agencies"""
    
    def __init__(self):
        # Agency definitions with capabilities and response times
        self.agencies = {
            "police": {
                "name": "Police Department",
                "capabilities": ["crime", "assault", "robbery", "theft", "kidnapping", "hostage"],
                "response_time": "Immediate",
                "priority": "High",
                "units": ["Patrol cars", "SWAT team", "K9 unit", "Investigation team"],
                "contact_methods": ["radio", "phone", "mobile_app"],
                "escalation_threshold": 0.7
            },
            "fire": {
                "name": "Fire Department",
                "capabilities": ["fire", "smoke", "explosion", "burning", "electrical_fire"],
                "response_time": "Immediate",
                "priority": "High",
                "units": ["Fire trucks", "Rescue units", "Hazmat team", "Ladder trucks"],
                "contact_methods": ["radio", "phone", "mobile_app"],
                "escalation_threshold": 0.6
            },
            "ambulance": {
                "name": "Ambulance/EMS",
                "capabilities": ["medical_emergency", "injury", "illness", "heart_attack"],
                "response_time": "Immediate",
                "priority": "High",
                "units": ["Ambulance", "Paramedic team", "Medical supplies", "Defibrillator"],
                "contact_methods": ["radio", "phone", "mobile_app"],
                "escalation_threshold": 0.5
            },
            "disaster": {
                "name": "Disaster Response Team",
                "capabilities": ["natural_disaster", "flood", "earthquake", "landslide", "tsunami"],
                "response_time": "Immediate",
                "priority": "High",
                "units": ["Rescue vehicles", "Coordination team", "Emergency supplies", "Communication"],
                "contact_methods": ["radio", "phone", "mobile_app", "satellite"],
                "escalation_threshold": 0.8
            }
        }
        
        # Emergency type to agency mapping
        self.emergency_mapping = {
            "fire": ["fire"],
            "medical": ["ambulance"],
            "police": ["police"],
            "crime": ["police"],
            "assault": ["police", "ambulance"],
            "robbery": ["police"],
            "kidnapping": ["police"],
            "flood": ["disaster", "fire", "ambulance"],
            "earthquake": ["disaster", "fire", "ambulance"],
            "landslide": ["disaster", "fire", "ambulance"],
            "building_collapse": ["fire", "disaster", "ambulance"],
            "traffic_accident": ["police", "ambulance", "fire"]
        }
        
        # Priority-based response configurations
        self.priority_configs = {
            "Critical": {
                "response_time": "Immediate",
                "units_multiplier": 2,
                "escalation": True,
                "notification_level": "all_agencies"
            },
            "High": {
                "response_time": "Immediate",
                "units_multiplier": 1.5,
                "escalation": True,
                "notification_level": "primary_plus_secondary"
            },
            "Medium": {
                "response_time": "As soon as possible",
                "units_multiplier": 1,
                "escalation": False,
                "notification_level": "primary_agency"
            },
            "Low": {
                "response_time": "When available",
                "units_multiplier": 1,
                "escalation": False,
                "notification_level": "primary_agency"
            }
        }
    
    def dispatch_emergency(self, emergency_type: str, priority_level: str, urgency_score: float, location: Optional[Dict[str, Any]] = None, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Dispatch emergency to appropriate agencies"""
        
        # Determine primary and secondary agencies
        primary_agency, secondary_agencies = self._determine_agencies(emergency_type)
        
        # Get priority configuration
        priority_config = self.priority_configs.get(priority_level, self.priority_configs["Medium"])
        
        # Build dispatch configuration
        dispatch_config = {
            "timestamp": datetime.utcnow().isoformat(),
            "emergency_type": emergency_type,
            "priority_level": priority_level,
            "urgency_score": urgency_score,
            "response_time": priority_config["response_time"],
            "primary_agency": self._build_agency_config(primary_agency, priority_config, urgency_score),
            "secondary_agencies": [
                self._build_agency_config(agency, priority_config, urgency_score)
                for agency in secondary_agencies
            ],
            "escalation_required": priority_config["escalation"],
            "notification_level": priority_config["notification_level"],
            "location": location or {},
            "context": context or {},
            "dispatch_id": self._generate_dispatch_id(),
            "status": "dispatched"
        }
        
        return dispatch_config
    
    def _determine_agencies(self, emergency_type: str) -> tuple:
        """Determine primary and secondary agencies for emergency type"""
        emergency_lower = emergency_type.lower()
        
        # Find matching agencies
        matching_agencies = []
        for emergency_key, agencies in self.emergency_mapping.items():
            if emergency_key in emergency_lower:
                matching_agencies.extend(agencies)
        
        # If no direct match, use intelligent routing
        if not matching_agencies:
            matching_agencies = self._intelligent_routing(emergency_lower)
        
        # Remove duplicates and ensure we have agencies
        matching_agencies = list(set(matching_agencies))
        if not matching_agencies:
            matching_agencies = ["police"]  # Default fallback
        
        # Primary agency is the first one
        primary_agency = matching_agencies[0]
        secondary_agencies = matching_agencies[1:] if len(matching_agencies) > 1 else []
        
        return primary_agency, secondary_agencies
    
    def _intelligent_routing(self, emergency_text: str) -> List[str]:
        """Intelligent routing when no direct mapping exists"""
        agencies = []
        
        # Analyze text for keywords
        if any(word in emergency_text for word in ["help", "rescue", "trapped", "stuck"]):
            agencies.extend(["fire", "ambulance"])
        
        if any(word in emergency_text for word in ["noise", "disturbance", "suspicious"]):
            agencies.append("police")
        
        if any(word in emergency_text for word in ["accident", "crash", "collision"]):
            agencies.extend(["police", "ambulance", "fire"])
        
        # Default to police if no clear indication
        if not agencies:
            agencies.append("police")
        
        return agencies
    
    def _build_agency_config(self, agency_key: str, priority_config: Dict, urgency_score: float) -> Dict[str, Any]:
        """Build configuration for a specific agency"""
        agency = self.agencies.get(agency_key, {})
        
        # Determine number of units based on priority and urgency
        base_units = len(agency.get("units", []))
        units_multiplier = priority_config.get("units_multiplier", 1)
        units_needed = max(1, int(base_units * units_multiplier))
        
        # Select units based on priority
        selected_units = agency.get("units", [])[:units_needed]
        
        return {
            "agency_key": agency_key,
            "name": agency.get("name", "Unknown Agency"),
            "response_time": agency.get("response_time", "Unknown"),
            "priority": agency.get("priority", "Medium"),
            "units": selected_units,
            "contact_methods": agency.get("contact_methods", []),
            "escalation_threshold": agency.get("escalation_threshold", 0.5),
            "escalation_required": urgency_score >= agency.get("escalation_threshold", 0.5),
            "estimated_arrival": self._estimate_arrival_time(agency_key, urgency_score),
            "status": "dispatched"
        }
    
    def _estimate_arrival_time(self, agency_key: str, urgency_score: float) -> str:
        """Estimate arrival time based on agency and urgency"""
        base_times = {
            "police": 5,      # 5 minutes base
            "fire": 7,        # 7 minutes base
            "ambulance": 8,   # 8 minutes base
            "disaster": 15,   # 15 minutes base
        }
        
        base_time = base_times.get(agency_key, 10)
        
        # Adjust based on urgency
        if urgency_score >= 0.8:
            adjustment = 0.5  # 50% faster for high urgency
        elif urgency_score >= 0.6:
            adjustment = 0.8  # 20% faster for medium urgency
        else:
            adjustment = 1.0  # Normal time for low urgency
        
        estimated_minutes = max(2, int(base_time * adjustment))
        return f"{estimated_minutes} minutes"
    
    def _generate_dispatch_id(self) -> str:
        """Generate unique dispatch ID"""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        import random
        random_suffix = random.randint(1000, 9999)
        return f"DISP_{timestamp}_{random_suffix}"

# Global instance for easy access
emergency_dispatcher = EmergencyDispatcher()

def dispatch_emergency(emergency_type: str, priority_level: str, urgency_score: float, location: Optional[Dict[str, Any]] = None, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Convenience function to dispatch emergency"""
    return emergency_dispatcher.dispatch_emergency(emergency_type, priority_level, urgency_score, location, context)
