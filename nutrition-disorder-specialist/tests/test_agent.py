"""
Tests for the Nutrition Disorder Specialist Bot.
"""

import unittest
from unittest.mock import Mock, patch
import sys
import os

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agents.rag_agent import NutritionBot
from agents.workflow import NutritionWorkflow
from utils.config import load_config

class TestNutritionBot(unittest.TestCase):
    """Test cases for the NutritionBot class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_config = {
            "API_KEY": "test_api_key",
            "OPENAI_API_BASE": "https://api.openai.com/v1",
            "MODEL": "gpt-4o-mini",
            "TEMPERATURE": 0,
            "EMBEDDING_MODEL": "text-embedding-ada-002",
            "MAX_ITERATIONS": 2
        }
        
        self.mock_workflow = Mock()
        self.mock_workflow.invoke.return_value = {
            "response": Mock(content="Test response")
        }
    
    @patch('agents.rag_agent.SafetyGuard')
    @patch('agents.rag_agent.ConversationMemory')
    def test_nutrition_bot_init(self, mock_memory, mock_guard):
        """Test NutritionBot initialization."""
        bot = NutritionBot(self.mock_workflow, self.mock_config)
        
        self.assertEqual(bot.workflow, self.mock_workflow)
        self.assertEqual(bot.config, self.mock_config)
    
    @patch('agents.rag_agent.SafetyGuard')
    @patch('agents.rag_agent.ConversationMemory')
    def test_handle_customer_query_success(self, mock_memory, mock_guard):
        """Test successful query handling."""
        # Setup mocks
        mock_guard_instance = Mock()
        mock_guard_instance.validate_query.return_value = (True, "Valid query")
        mock_guard.return_value = mock_guard_instance
        
        mock_memory_instance = Mock()
        mock_memory_instance.get_relevant_history.return_value = "Test history"
        mock_memory_instance.store_interaction.return_value = True
        mock_memory.return_value = mock_memory_instance
        
        # Create bot and test
        bot = NutritionBot(self.mock_workflow, self.mock_config)
        response = bot.handle_customer_query("test_user", "What is scurvy?")
        
        self.assertEqual(response, "Test response")
        self.mock_workflow.invoke.assert_called_once()
    
    @patch('agents.rag_agent.SafetyGuard')
    @patch('agents.rag_agent.ConversationMemory')
    def test_handle_customer_query_safety_failure(self, mock_memory, mock_guard):
        """Test query handling with safety check failure."""
        # Setup mocks
        mock_guard_instance = Mock()
        mock_guard_instance.validate_query.return_value = (False, "Unsafe query")
        mock_guard.return_value = mock_guard_instance
        
        # Create bot and test
        bot = NutritionBot(self.mock_workflow, self.mock_config)
        response = bot.handle_customer_query("test_user", "Inappropriate query")
        
        self.assertIn("I'm sorry, I cannot process that request", response)
        self.mock_workflow.invoke.assert_not_called()
    
    @patch('agents.rag_agent.SafetyGuard')
    @patch('agents.rag_agent.ConversationMemory')
    def test_handle_customer_query_error(self, mock_memory, mock_guard):
        """Test query handling with error."""
        # Setup mocks
        mock_guard_instance = Mock()
        mock_guard_instance.validate_query.return_value = (True, "Valid query")
        mock_guard.return_value = mock_guard_instance
        
        self.mock_workflow.invoke.side_effect = Exception("Test error")
        
        # Create bot and test
        bot = NutritionBot(self.mock_workflow, self.mock_config)
        response = bot.handle_customer_query("test_user", "What is scurvy?")
        
        self.assertIn("I apologize, but I encountered an error", response)

class TestNutritionWorkflow(unittest.TestCase):
    """Test cases for the NutritionWorkflow class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_config = {
            "API_KEY": "test_api_key",
            "OPENAI_API_BASE": "https://api.openai.com/v1",
            "MODEL": "gpt-4o-mini",
            "TEMPERATURE": 0,
            "EMBEDDING_MODEL": "text-embedding-ada-002"
        }
    
    @patch('agents.workflow.Chroma')
    @patch('agents.workflow.OpenAIEmbeddings')
    @patch('agents.workflow.ChatOpenAI')
    def test_workflow_creation(self, mock_llm, mock_embeddings, mock_chroma):
        """Test workflow creation."""
        workflow = NutritionWorkflow(self.mock_config)
        
        self.assertIsNotNone(workflow.llm)
        self.assertIsNotNone(workflow.embedding_model)
        self.assertIsNotNone(workflow.vector_store)
        self.assertIsNotNone(workflow.workflow)

class TestConfig(unittest.TestCase):
    """Test cases for configuration utilities."""
    
    def test_load_config_missing_file(self):
        """Test loading config with missing file."""
        with self.assertRaises(FileNotFoundError):
            load_config()

if __name__ == '__main__':
    unittest.main()

