"""
Main RAG agent for the Nutrition Disorder Specialist Bot.
"""

import logging
from typing import Dict, Any
from utils.guardrails import SafetyGuard
from agents.memory import ConversationMemory
from agents.workflow import NutritionWorkflow

logger = logging.getLogger(__name__)

class NutritionBot:
    """Main orchestrator class for the nutrition disorder specialist chatbot."""
    
    def __init__(self, workflow: NutritionWorkflow, config: Dict[str, Any]):
        """
        Initialize the nutrition bot.
        
        Args:
            workflow: LangGraph workflow instance
            config: Configuration dictionary
        """
        self.workflow = workflow
        self.config = config
        
        # Initialize components
        self.safety_guard = self._create_safety_guard()
        self.memory = self._create_memory_client()
        
        logger.info("Nutrition bot initialized successfully")
    
    def _create_safety_guard(self) -> SafetyGuard:
        """Create safety guard instance."""
        try:
            from utils.guardrails import create_safety_guard
            groq_api_key = self.config.get("GROQ_API_KEY")
            if not groq_api_key:
                logger.warning("No Groq API key found, safety guard disabled")
                return None
            return create_safety_guard(groq_api_key)
        except Exception as e:
            logger.error(f"Failed to create safety guard: {e}")
            return None
    
    def _create_memory_client(self) -> ConversationMemory:
        """Create memory client instance."""
        try:
            from agents.memory import create_memory_client
            mem0_api_key = self.config.get("MEM0_API_KEY")
            if not mem0_api_key:
                logger.warning("No Mem0 API key found, memory disabled")
                return None
            return create_memory_client(mem0_api_key)
        except Exception as e:
            logger.error(f"Failed to create memory client: {e}")
            return None
    
    def handle_customer_query(self, user_id: str, query: str) -> str:
        """
        Process a customer query with full safety and memory integration.
        
        Args:
            user_id: Unique user identifier
            query: User's query
            
        Returns:
            Bot's response
        """
        try:
            logger.info(f"Processing query from user {user_id}: {query[:100]}...")
            
            # Step 1: Safety check
            if self.safety_guard:
                is_safe, reason = self.safety_guard.validate_query(query)
                if not is_safe:
                    logger.warning(f"Query failed safety check: {reason}")
                    return f"I'm sorry, I cannot process that request. {reason}"
            
            # Step 2: Get relevant history
            chat_history = ""
            if self.memory:
                chat_history = self.memory.get_relevant_history(user_id, query)
            
            # Step 3: Prepare workflow inputs
            initial_state = {
                "query": query,
                "chat_history": chat_history,
                "groundedness_loop_count": 0,
                "precision_loop_count": 0,
                "feedback": "",
                "query_feedback": "",
                "loop_max_iter": self.config.get("MAX_ITERATIONS", 2)
            }
            
            # Step 4: Run workflow
            logger.info("Running workflow...")
            final_state = self.workflow.invoke(initial_state)
            
            # Step 5: Extract response
            response = final_state.get("response")
            if hasattr(response, 'content'):
                final_response = response.content
            else:
                final_response = str(response)
            
            # Step 6: Store interaction in memory
            if self.memory:
                self.memory.store_interaction(user_id, query, final_response)
            
            logger.info("Query processed successfully")
            return final_response
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return f"I apologize, but I encountered an error while processing your request. Please try again."
    
    def get_user_history(self, user_id: str) -> str:
        """
        Get conversation history for a user.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            Formatted conversation history
        """
        if not self.memory:
            return "Memory system not available"
        
        try:
            return self.memory.get_relevant_history(user_id, "", limit=10)
        except Exception as e:
            logger.error(f"Error getting user history: {e}")
            return f"Error retrieving history: {e}"
    
    def clear_user_history(self, user_id: str) -> bool:
        """
        Clear conversation history for a user.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            True if successful, False otherwise
        """
        if not self.memory:
            return False
        
        try:
            return self.memory.clear_user_history(user_id)
        except Exception as e:
            logger.error(f"Error clearing user history: {e}")
            return False
    
    def get_bot_stats(self) -> Dict[str, Any]:
        """
        Get bot statistics.
        
        Returns:
            Statistics dictionary
        """
        try:
            stats = {
                "safety_guard_enabled": self.safety_guard is not None,
                "memory_enabled": self.memory is not None,
                "workflow_compiled": self.workflow is not None
            }
            
            if self.memory:
                memory_stats = self.memory.get_interaction_stats()
                stats.update(memory_stats)
            
            return stats
        except Exception as e:
            logger.error(f"Error getting bot stats: {e}")
            return {"error": str(e)}
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform a health check on all components.
        
        Returns:
            Health status dictionary
        """
        health_status = {
            "overall_status": "healthy",
            "components": {}
        }
        
        try:
            # Check workflow
            if self.workflow:
                health_status["components"]["workflow"] = "healthy"
            else:
                health_status["components"]["workflow"] = "unhealthy"
                health_status["overall_status"] = "unhealthy"
            
            # Check safety guard
            if self.safety_guard:
                health_status["components"]["safety_guard"] = "healthy"
            else:
                health_status["components"]["safety_guard"] = "disabled"
            
            # Check memory
            if self.memory:
                health_status["components"]["memory"] = "healthy"
            else:
                health_status["components"]["memory"] = "disabled"
            
            return health_status
            
        except Exception as e:
            logger.error(f"Error in health check: {e}")
            return {
                "overall_status": "unhealthy",
                "error": str(e)
            }

