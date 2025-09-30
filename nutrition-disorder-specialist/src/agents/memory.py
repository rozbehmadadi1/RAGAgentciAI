"""
Memory management for the Nutrition Disorder Specialist Bot.
"""

import logging
from typing import List, Dict, Any, Optional
from mem0 import MemoryClient

logger = logging.getLogger(__name__)

class ConversationMemory:
    """Memory management system for storing and retrieving conversations."""
    
    def __init__(self, mem0_api_key: str):
        """
        Initialize the memory system.
        
        Args:
            mem0_api_key: Mem0 API key
        """
        self.memory_client = MemoryClient(api_key=mem0_api_key)
    
    def get_relevant_history(self, user_id: str, query: str, limit: int = 3) -> str:
        """
        Retrieve relevant conversation history for a user.
        
        Args:
            user_id: Unique user identifier
            query: Current query to find relevant history
            limit: Maximum number of interactions to retrieve
            
        Returns:
            Formatted conversation history
        """
        try:
            logger.info(f"Searching for history for user {user_id}")
            
            past_interactions = self.memory_client.search(
                query=query,
                user_id=user_id,
                limit=limit
            )
            
            if not past_interactions:
                return "No relevant past conversations found."
            
            # Format the interactions
            formatted_history = []
            for interaction in past_interactions:
                if isinstance(interaction, dict) and 'text' in interaction:
                    formatted_history.append(interaction['text'])
                elif isinstance(interaction, str):
                    formatted_history.append(interaction)
            
            return "\n---\n".join(formatted_history)
            
        except Exception as e:
            logger.error(f"Error retrieving memory: {e}")
            return f"Could not retrieve memory: {e}"
    
    def store_interaction(self, user_id: str, message: str, response: str) -> bool:
        """
        Store a new interaction in memory.
        
        Args:
            user_id: Unique user identifier
            message: User's message
            response: Bot's response
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Storing interaction for user {user_id}")
            
            # Format the conversation
            conversation = [
                {"role": "user", "content": message},
                {"role": "assistant", "content": response}
            ]
            
            # Store in memory
            self.memory_client.add(conversation, user_id=user_id)
            
            logger.info(f"Successfully stored interaction for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing interaction: {e}")
            return False
    
    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """
        Get user profile information from memory.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            User profile dictionary
        """
        try:
            # This would depend on how you structure user profiles in Mem0
            # For now, returning a basic structure
            return {
                "user_id": user_id,
                "interaction_count": 0,  # Would be calculated from stored data
                "preferences": {},
                "last_interaction": None
            }
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return {"user_id": user_id, "error": str(e)}
    
    def update_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """
        Update user profile information.
        
        Args:
            user_id: Unique user identifier
            profile_data: Profile data to update
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # This would depend on your Mem0 implementation
            # For now, just logging the attempt
            logger.info(f"Updating profile for user {user_id}: {profile_data}")
            return True
        except Exception as e:
            logger.error(f"Error updating user profile: {e}")
            return False
    
    def clear_user_history(self, user_id: str) -> bool:
        """
        Clear all history for a specific user.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Clearing history for user {user_id}")
            
            # This would depend on your Mem0 implementation
            # For now, just logging the attempt
            return True
        except Exception as e:
            logger.error(f"Error clearing user history: {e}")
            return False
    
    def get_all_users(self) -> List[str]:
        """
        Get list of all users who have interacted with the system.
        
        Returns:
            List of user IDs
        """
        try:
            # This would depend on your Mem0 implementation
            # For now, returning empty list
            return []
        except Exception as e:
            logger.error(f"Error getting all users: {e}")
            return []
    
    def get_interaction_stats(self, user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get interaction statistics.
        
        Args:
            user_id: Optional user ID to get stats for specific user
            
        Returns:
            Statistics dictionary
        """
        try:
            # This would depend on your Mem0 implementation
            # For now, returning basic stats
            return {
                "total_interactions": 0,
                "unique_users": 0,
                "user_specific_interactions": 0 if user_id else None
            }
        except Exception as e:
            logger.error(f"Error getting interaction stats: {e}")
            return {"error": str(e)}

def create_memory_client(mem0_api_key: str) -> ConversationMemory:
    """
    Create a memory client instance.
    
    Args:
        mem0_api_key: Mem0 API key
        
    Returns:
        ConversationMemory instance
    """
    return ConversationMemory(mem0_api_key)

