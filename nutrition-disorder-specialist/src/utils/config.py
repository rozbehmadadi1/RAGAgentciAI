"""
Configuration management utilities for the Nutrition Disorder Specialist Bot.
"""

import os
import json
from typing import Dict, Any
from dotenv import load_dotenv

def load_dotenv_file():
    """Load environment variables from .env file if it exists."""
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)

def load_config() -> Dict[str, Any]:
    """
    Load configuration from config.json file.
    
    Returns:
        Dict containing configuration settings
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        json.JSONDecodeError: If config file is malformed
    """
    # Load environment variables first
    load_dotenv_file()
    
    # Get project root directory
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    config_path = os.path.join(project_root, 'config', 'config.json')
    
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at {config_path}")
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Invalid JSON in config file: {e}")

def get_api_keys() -> Dict[str, str]:
    """
    Get API keys from environment variables.
    
    Returns:
        Dict containing API keys
        
    Raises:
        ValueError: If required API keys are missing
    """
    required_keys = {
        'OPENAI_API_KEY': os.getenv('OPENAI_API_KEY'),
        'OPENAI_API_BASE': os.getenv('OPENAI_API_BASE'),
        'GROQ_API_KEY': os.getenv('GROQ_API_KEY'),
        'MEM0_API_KEY': os.getenv('MEM0_API_KEY')
    }
    
    missing_keys = [key for key, value in required_keys.items() if not value]
    
    if missing_keys:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_keys)}")
    
    return required_keys

def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate configuration settings.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if valid, False otherwise
    """
    required_fields = ['API_KEY', 'OPENAI_API_BASE', 'MODEL']
    
    for field in required_fields:
        if field not in config:
            return False
    
    return True

def create_config_template():
    """Create a configuration template file."""
    template = {
        "API_KEY": "your_openai_api_key_here",
        "OPENAI_API_BASE": "your_openai_base_url_here",
        "MODEL": "gpt-4o-mini",
        "TEMPERATURE": 0,
        "EMBEDDING_MODEL": "text-embedding-ada-002",
        "MAX_TOKENS": 1000,
        "CHUNK_SIZE": 1000,
        "CHUNK_OVERLAP": 200
    }
    
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    template_path = os.path.join(project_root, 'config', 'config_template.json')
    
    os.makedirs(os.path.dirname(template_path), exist_ok=True)
    
    with open(template_path, 'w') as f:
        json.dump(template, f, indent=2)
    
    print(f"Configuration template created at {template_path}")

