#!/usr/bin/env python3
"""
Notification Module for Emergency Response System
"""

import os
import json
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmergencyNotifier:
    """Handles emergency notifications to various services"""
    
    def __init__(self):
        self.webhook_config = {
            "emergency_services_url": os.getenv("EMERGENCY_SERVICES_WEBHOOK", ""),
            "police_webhook": os.getenv("POLICE_WEBHOOK", ""),
            "fire_webhook": os.getenv("FIRE_WEBHOOK", ""),
            "ambulance_webhook": os.getenv("AMBULANCE_WEBHOOK", ""),
            "disaster_webhook": os.getenv("DISASTER_WEBHOOK", "")
        }
        
        self.emergency_contacts = {
            "police": {"webhook": self.webhook_config["police_webhook"]},
            "fire": {"webhook": self.webhook_config["fire_webhook"]},
            "ambulance": {"webhook": self.webhook_config["ambulance_webhook"]},
            "disaster": {"webhook": self.webhook_config["disaster_webhook"]}
        }
    
    def send_emergency_notification(self, incident_data: Dict[str, Any], 
                                  dispatch_config: Dict[str, Any]) -> Dict[str, Any]:
        """Send emergency notification to appropriate services"""
        
        notification_results = {
            "timestamp": datetime.utcnow().isoformat(),
            "incident_id": incident_data.get("id"),
            "dispatch_id": dispatch_config.get("dispatch_id"),
            "results": {},
            "overall_status": "pending"
        }
        
        # Send notifications to primary agency
        primary_agency = dispatch_config.get("primary_agency", {}).get("agency_key")
        if primary_agency:
            notification_results["results"]["primary_agency"] = self._notify_agency(
                primary_agency, incident_data, dispatch_config
            )
        
        # Send notifications to secondary agencies
        secondary_results = {}
        for agency_config in dispatch_config.get("secondary_agencies", []):
            agency_key = agency_config.get("agency_key")
            if agency_key:
                secondary_results[agency_key] = self._notify_agency(
                    agency_key, incident_data, dispatch_config
                )
        
        if secondary_results:
            notification_results["results"]["secondary_agencies"] = secondary_results
        
        # Determine overall status
        all_results = [notification_results["results"]["primary_agency"]] + list(secondary_results.values())
        if all_results:
            if all(any(r.get("status") == "sent" for r in method_results.values()) for method_results in all_results):
                notification_results["overall_status"] = "success"
            elif any(any(r.get("status") == "failed" for r in method_results.values()) for method_results in all_results):
                notification_results["overall_status"] = "partial_failure"
            else:
                notification_results["overall_status"] = "failed"
        
        return notification_results
    
    def _notify_agency(self, agency_key: str, incident_data: Dict[str, Any], 
                       dispatch_config: Dict[str, Any]) -> Dict[str, Any]:
        """Send notification to a specific agency"""
        
        try:
            result = self._send_webhook_notification(agency_key, incident_data, dispatch_config)
            return {"webhook": result}
            
        except Exception as e:
            logger.error(f"Error sending notification to {agency_key}: {str(e)}")
            return {
                "webhook": {
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
    
    def _send_webhook_notification(self, agency_key: str, incident_data: Dict[str, Any], 
                                  dispatch_config: Dict[str, Any]) -> Dict[str, Any]:
        """Send webhook notification to emergency service"""
        
        agency_contact = self.emergency_contacts.get(agency_key, {})
        webhook_url = agency_contact.get("webhook")
        
        if not webhook_url:
            return {"status": "failed", "error": f"No webhook URL for {agency_key}"}
        
        try:
            # Prepare webhook payload
            payload = {
                "notification_type": "emergency_alert",
                "timestamp": datetime.utcnow().isoformat(),
                "agency": agency_key,
                "incident": incident_data,
                "dispatch": dispatch_config,
                "priority": incident_data.get("priority_level", "Unknown"),
                "urgency_score": incident_data.get("urgency_score", 0.0)
            }
            
            # Send webhook
            response = requests.post(
                webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code in [200, 201, 202]:
                return {
                    "status": "sent",
                    "method": "webhook",
                    "url": webhook_url,
                    "response_code": response.status_code,
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "status": "failed",
                    "method": "webhook",
                    "url": webhook_url,
                    "response_code": response.status_code,
                    "error": f"HTTP {response.status_code}",
                    "timestamp": datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Webhook notification failed: {str(e)}")
            return {
                "status": "failed",
                "method": "webhook",
                "url": webhook_url,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }

# Global instance for easy access
emergency_notifier = EmergencyNotifier()

def send_emergency_notification(incident_data: Dict[str, Any], 
                               dispatch_config: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function to send emergency notification"""
    return emergency_notifier.send_emergency_notification(incident_data, dispatch_config)
