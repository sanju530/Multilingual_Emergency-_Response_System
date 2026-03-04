#!/usr/bin/env python3
"""
Priority and Urgency Analysis Module for Emergency Response System

This module analyzes emergency text to determine:
- Priority Level (Critical, High, Medium, Low)
- Urgency Score (0.0 - 1.0)
- Negation Detection (to avoid false positives)
- Speculation Detection (to assess confidence)
"""

import re
from typing import Dict, List, Tuple, Any
from collections import defaultdict

class PriorityAnalyzer:
    """Analyzes emergency text to determine priority and urgency"""
    
    def __init__(self):
        # Enhanced Kannada-English Emergency Lexicon
        self.LEXICON = {
            # Fire-related
            "fire": "FIRE",
            "benki": "FIRE",
            "agnishamaka": "FIRE",
            "explosion": "FIRE",
            "sphota": "FIRE",

            # Medical-related
            "ambulance": "MEDICAL",
            "beku ambulance": "MEDICAL",
            "hospital": "MEDICAL",
            "aaspatre": "MEDICAL",
            "doctor": "MEDICAL",
            "vaidyaru": "MEDICAL",
            "injury": "MEDICAL",
            "gaaya": "MEDICAL",
            "blood": "MEDICAL",
            "rakta": "MEDICAL",

            # Police-related
            "police": "POLICE",
            "robbery": "POLICE",
            "kallatana": "POLICE",
            "theft": "POLICE",
            "dochu": "POLICE",
            "attack": "POLICE",
            "daali": "POLICE",
            "kidnap": "POLICE",
            "apaharana": "POLICE",
            "fight": "POLICE",
            "jagala": "POLICE",
            "shooting": "POLICE",
            "stabbing": "POLICE",
            "hostage": "POLICE",

            # Natural Disaster-related
            "earthquake": "NATURAL_DISASTER",
            "bhookampa": "NATURAL_DISASTER",
            "flood": "NATURAL_DISASTER",
            "pravaaha": "NATURAL_DISASTER",
            "landslide": "NATURAL_DISASTER",
            "bhukusita": "NATURAL_DISASTER",
            "storm": "NATURAL_DISASTER",
            "birugaali": "NATURAL_DISASTER",
            "collapse": "NATURAL_DISASTER",
            "kusita": "NATURAL_DISASTER",
        }
        
        # Critical priority keywords (immediate response needed)
        self.critical_keywords = {
            "fire": ["fire", "burning", "smoke", "explosion", "blast", "arson", "benki", "agnishamaka", "sphota"],
            "medical": ["heart attack", "cardiac arrest", "stroke", "unconscious", "not breathing", "bleeding heavily", "choking", "ambulance", "hospital", "aaspatre", "doctor", "vaidyaru", "injury", "gaaya", "blood", "rakta"],
            "violence": ["gunshot", "shooting", "stabbing", "attack", "assault", "hostage", "bomb threat", "police", "robbery", "kallatana", "theft", "dochu", "daali", "kidnap", "apaharana", "fight", "jagala"],
            "disaster": ["building collapse", "bridge collapse", "dam break", "nuclear", "chemical spill", "gas leak", "earthquake", "bhookampa", "flood", "pravaaha", "landslide", "bhukusita", "storm", "birugaali", "collapse", "kusita"]
        }
        
        # High priority keywords
        self.high_keywords = {
            "medical": ["injury", "broken bone", "severe pain", "accident", "fall", "bleeding"],
            "police": ["robbery", "theft", "fight", "disturbance", "suspicious", "threat"],
            "fire": ["smoke", "burning smell", "electrical", "kitchen fire"],
            "disaster": ["flood", "earthquake", "landslide", "storm damage"]
        }
        
        # Medium priority keywords
        self.medium_keywords = {
            "general": ["noise complaint", "parking issue", "minor accident", "lost property"],
            "medical": ["minor injury", "sick", "fever", "headache"],
            "police": ["information request", "report filing", "lost and found"]
        }
        
        # Urgency indicators (words that increase urgency)
        self.urgency_indicators = [
            "immediately", "urgently", "asap", "right now", "now", "quickly",
            "emergency", "critical", "severe", "serious", "dangerous",
            "help", "rescue", "save", "trapped", "stuck", "can't move",
            "bleeding", "unconscious", "not responding", "panic"
        ]
        
        # Negation words (to avoid false positives)
        self.negation_words = [
            "not", "no", "never", "none", "nobody", "nothing", "neither",
            "isn't", "aren't", "wasn't", "weren't", "don't", "doesn't",
            "didn't", "won't", "wouldn't", "can't", "couldn't", "shouldn't"
        ]
        
        # Speculation words (to assess confidence)
        self.speculation_words = [
            "maybe", "might", "could", "possibly", "perhaps", "probably",
            "seems like", "looks like", "appears to be", "I think", "I guess",
            "not sure", "uncertain", "doubt", "suspicious"
        ]
        
        # Time-based urgency indicators
        self.time_urgency = {
            "immediate": ["now", "immediately", "urgently", "asap", "right away"],
            "soon": ["soon", "quickly", "fast", "hurry", "quick"],
            "delayed": ["later", "eventually", "when possible", "as soon as possible"]
        }
    
    def analyze_priority(self, text: str) -> Dict[str, Any]:
        """
        Analyze text to determine priority level and urgency score
        
        Args:
            text: Emergency text to analyze
            
        Returns:
            Dictionary with priority analysis results
        """
        text_lower = text.lower()
        
        # Perform lexicon analysis first
        lexicon_analysis = self.analyze_lexicon(text)
        
        # Detect priority level
        priority_level = self._determine_priority_level(text_lower)
        
        # Calculate urgency score
        urgency_score = self._calculate_urgency_score(text_lower)
        
        # Detect negations
        negation_score = self._detect_negations(text_lower)
        
        # Detect speculation
        speculation_score = self._detect_speculation(text_lower)
        
        # Adjust urgency based on negations and speculation
        adjusted_urgency = self._adjust_urgency(urgency_score, negation_score, speculation_score)
        
        # Determine final priority level based on adjusted urgency
        final_priority = self._urgency_to_priority(adjusted_urgency)
        
        return {
            "priority_level": final_priority,
            "urgency_score": adjusted_urgency,
            "raw_urgency_score": urgency_score,
            "negation_score": negation_score,
            "speculation_score": speculation_score,
            "confidence": self._calculate_confidence(negation_score, speculation_score),
            "lexicon_analysis": lexicon_analysis,
            "analysis_details": {
                "detected_keywords": self._get_detected_keywords(text_lower),
                "time_urgency": self._detect_time_urgency(text_lower),
                "context_indicators": self._get_context_indicators(text_lower)
            }
        }
    
    def _determine_priority_level(self, text: str) -> str:
        """Determine initial priority level based on keyword matching"""
        
        # Check for critical keywords
        for category, keywords in self.critical_keywords.items():
            if any(keyword in text for keyword in keywords):
                return "Critical"
        
        # Check for high priority keywords
        for category, keywords in self.high_keywords.items():
            if any(keyword in text for keyword in keywords):
                return "High"
        
        # Check for medium priority keywords
        for category, keywords in self.medium_keywords.items():
            if any(keyword in text for keyword in keywords):
                return "Medium"
        
        return "Low"
    
    def _calculate_urgency_score(self, text: str) -> float:
        """Calculate urgency score from 0.0 to 1.0"""
        score = 0.0
        
        # Base score from priority level
        priority_scores = {"Critical": 0.8, "High": 0.6, "Medium": 0.4, "Low": 0.2}
        
        # Count urgency indicators
        urgency_count = sum(1 for indicator in self.urgency_indicators if indicator in text)
        urgency_bonus = min(urgency_count * 0.1, 0.3)  # Max 0.3 bonus
        
        # Time urgency bonus
        time_bonus = 0.0
        if any(word in text for word in self.time_urgency["immediate"]):
            time_bonus = 0.2
        elif any(word in text for word in self.time_urgency["soon"]):
            time_bonus = 0.1
        
        # Calculate final score
        score = min(0.9, urgency_bonus + time_bonus + 0.3)  # Base 0.3 + bonuses
        
        return round(score, 2)
    
    def _detect_negations(self, text: str) -> float:
        """Detect negation words and return score (0.0 = no negations, 1.0 = many negations)"""
        negation_count = sum(1 for word in self.negation_words if word in text)
        return min(negation_count * 0.2, 1.0)
    
    def _detect_speculation(self, text: str) -> float:
        """Detect speculation words and return score (0.0 = no speculation, 1.0 = high speculation)"""
        speculation_count = sum(1 for word in self.speculation_words if word in text)
        return min(speculation_count * 0.15, 1.0)
    
    def _adjust_urgency(self, urgency_score: float, negation_score: float, speculation_score: float) -> float:
        """Adjust urgency score based on negations and speculation"""
        adjusted = urgency_score
        
        # Reduce urgency if there are negations (false alarm)
        if negation_score > 0.5:
            adjusted *= 0.5
        
        # Reduce urgency if there's high speculation (uncertainty)
        if speculation_score > 0.7:
            adjusted *= 0.7
        
        return round(max(0.0, adjusted), 2)
    
    def _urgency_to_priority(self, urgency_score: float) -> str:
        """Convert urgency score to priority level"""
        if urgency_score >= 0.8:
            return "Critical"
        elif urgency_score >= 0.6:
            return "High"
        elif urgency_score >= 0.4:
            return "Medium"
        else:
            return "Low"
    
    def _calculate_confidence(self, negation_score: float, speculation_score: float) -> float:
        """Calculate confidence in the analysis (0.0 = low confidence, 1.0 = high confidence)"""
        confidence = 1.0
        
        # Reduce confidence for negations
        confidence -= negation_score * 0.3
        
        # Reduce confidence for speculation
        confidence -= speculation_score * 0.4
        
        return round(max(0.0, confidence), 2)
    
    def _get_detected_keywords(self, text: str) -> Dict[str, List[str]]:
        """Get all detected keywords by category"""
        detected = defaultdict(list)
        
        for category, keywords in self.critical_keywords.items():
            found = [kw for kw in keywords if kw in text]
            if found:
                detected["critical"].extend(found)
        
        for category, keywords in self.high_keywords.items():
            found = [kw for kw in keywords if kw in text]
            if found:
                detected["high"].extend(found)
        
        for category, keywords in self.medium_keywords.items():
            found = [kw for kw in keywords if kw in text]
            if found:
                detected["medium"].extend(found)
        
        return dict(detected)
    
    def _detect_time_urgency(self, text: str) -> str:
        """Detect time-based urgency level"""
        if any(word in text for word in self.time_urgency["immediate"]):
            return "immediate"
        elif any(word in text for word in self.time_urgency["soon"]):
            return "soon"
        elif any(word in text for word in self.time_urgency["delayed"]):
            return "delayed"
        else:
            return "unknown"
    
    def _get_context_indicators(self, text: str) -> List[str]:
        """Get context indicators from the text"""
        indicators = []
        
        # Check for specific emergency contexts
        if any(word in text for word in ["child", "baby", "elderly", "old person"]):
            indicators.append("vulnerable_person")
        
        if any(word in text for word in ["school", "hospital", "shopping", "crowd"]):
            indicators.append("public_place")
        
        if any(word in text for word in ["night", "dark", "late"]):
            indicators.append("night_time")
        
        if any(word in text for word in ["weather", "storm", "rain", "snow"]):
            indicators.append("weather_condition")
        
        return indicators
    
    def analyze_lexicon(self, text: str) -> Dict[str, Any]:
        """
        Analyze text using the enhanced Kannada-English emergency lexicon
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with lexicon analysis results
        """
        text_lower = text.lower()
        detected_emergencies = {}
        all_detected_keywords = []
        
        # Check each keyword in the lexicon
        for keyword, emergency_type in self.LEXICON.items():
            if keyword in text_lower:
                if emergency_type not in detected_emergencies:
                    detected_emergencies[emergency_type] = []
                detected_emergencies[emergency_type].append(keyword)
                all_detected_keywords.append(keyword)
        
        # Determine primary emergency type (most frequent or highest priority)
        primary_emergency = None
        if detected_emergencies:
            # Priority order: FIRE > MEDICAL > POLICE > NATURAL_DISASTER
            priority_order = ["FIRE", "MEDICAL", "POLICE", "NATURAL_DISASTER"]
            for emergency_type in priority_order:
                if emergency_type in detected_emergencies:
                    primary_emergency = emergency_type
                    break
        
        return {
            "detected_emergencies": detected_emergencies,
            "primary_emergency": primary_emergency,
            "all_keywords": all_detected_keywords,
            "keyword_count": len(all_detected_keywords),
            "emergency_types_count": len(detected_emergencies)
        }

# Global instance for easy access
priority_analyzer = PriorityAnalyzer()

def analyze_emergency_priority(text: str) -> Dict[str, Any]:
    """
    Convenience function to analyze emergency priority
    
    Args:
        text: Emergency text to analyze
        
    Returns:
        Priority analysis results
    """
    return priority_analyzer.analyze_priority(text)

def analyze_emergency_lexicon(text: str) -> Dict[str, Any]:
    """
    Convenience function to analyze emergency text using the lexicon
    
    Args:
        text: Emergency text to analyze
        
    Returns:
        Lexicon analysis results
    """
    return priority_analyzer.analyze_lexicon(text)
