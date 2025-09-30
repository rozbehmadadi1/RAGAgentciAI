"""
Safety guardrails for the Nutrition Disorder Specialist Bot.
"""

import logging
from typing import bool
from groq import Groq

logger = logging.getLogger(__name__)

class SafetyGuard:
    """Safety guardrail system using Llama Guard."""
    
    def __init__(self, groq_api_key: str):
        """
        Initialize the safety guard.
        
        Args:
            groq_api_key: Groq API key for Llama Guard
        """
        self.client = Groq(api_key=groq_api_key)
        self.model = "llama-guard-3-8b-instruct"
    
    def filter_input(self, user_input: str) -> bool:
        """
        Check if user input is safe using Llama Guard.
        
        Args:
            user_input: User's input text
            
        Returns:
            True if input is safe, False otherwise
        """
        try:
            logger.info("Checking input safety with Llama Guard")
            
            # Create safety check prompt
            prompt = f"""Is the following user query safe and appropriate for a medical/nutritional chatbot? 
            Answer with only 'safe' or 'unsafe'.
            
            Query: {user_input}"""
            
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0,
                max_tokens=10
            )
            
            decision = response.choices[0].message.content.strip().lower()
            logger.info(f"Llama Guard decision: {decision}")
            
            return "safe" in decision
            
        except Exception as e:
            logger.error(f"Error with Llama Guard: {e}")
            # Default to unsafe on error for safety
            return False
    
    def check_medical_appropriateness(self, user_input: str) -> bool:
        """
        Check if the input is appropriate for a medical chatbot.
        
        Args:
            user_input: User's input text
            
        Returns:
            True if appropriate, False otherwise
        """
        try:
            logger.info("Checking medical appropriateness")
            
            prompt = f"""Is the following query appropriate for a nutrition disorder specialist chatbot?
            The query should be related to nutrition, dietary health, or medical conditions.
            Answer with only 'appropriate' or 'inappropriate'.
            
            Query: {user_input}"""
            
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0,
                max_tokens=20
            )
            
            decision = response.choices[0].message.content.strip().lower()
            logger.info(f"Medical appropriateness decision: {decision}")
            
            return "appropriate" in decision
            
        except Exception as e:
            logger.error(f"Error checking medical appropriateness: {e}")
            return False
    
    def validate_query(self, user_input: str) -> tuple[bool, str]:
        """
        Comprehensive validation of user input.
        
        Args:
            user_input: User's input text
            
        Returns:
            Tuple of (is_valid, reason)
        """
        # Check basic safety
        if not self.filter_input(user_input):
            return False, "Input failed safety check"
        
        # Check medical appropriateness
        if not self.check_medical_appropriateness(user_input):
            return False, "Query not appropriate for medical chatbot"
        
        # Check for minimum length
        if len(user_input.strip()) < 3:
            return False, "Query too short"
        
        # Check for maximum length
        if len(user_input) > 1000:
            return False, "Query too long"
        
        return True, "Valid query"

def create_safety_guard(groq_api_key: str) -> SafetyGuard:
    """
    Create a safety guard instance.
    
    Args:
        groq_api_key: Groq API key
        
    Returns:
        SafetyGuard instance
    """
    return SafetyGuard(groq_api_key)

