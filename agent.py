import requests
import time
import json
from models_config import MODELS

class LLMAgent:
    """
    Agent class that wraps an LLM model with conversation history management.
    """
    
    def __init__(self, model_name):
        """
        Initialize the agent with a model.
        
        Args:
            model_name (str): Name of the model from models_config.py
        """
        if model_name not in MODELS:
            raise ValueError(f"Model '{model_name}' not found in configuration")
        
        self.model_name = model_name
        self.config = MODELS[model_name]
        self.conversation_history = []
        self.provider = self.config['provider']
    
    def query(self, user_message, max_retries=3):
        """
        Send a query to the LLM and get a response.
        Maintains conversation history.
        
        Args:
            user_message (str): The user's message
            max_retries (int): Maximum number of retry attempts
            
        Returns:
            str: The model's response
        """
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": user_message})
        
        for attempt in range(max_retries):
            try:
                if self.provider == "openai":
                    response = self._query_openai()
                elif self.provider == "claude":
                    response = self._query_claude()
                elif self.provider == "openrouter":
                    response = self._query_openrouter()
                elif self.provider == "deepseek":
                    response = self._query_deepseek()
                else:
                    raise ValueError(f"Unknown provider: {self.provider}")
                
                # Add assistant response to history
                self.conversation_history.append({"role": "assistant", "content": response})
                return response
                
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    raise
    
    def _query_openai(self):
        """Query OpenAI API"""
        headers = {
            "Authorization": f"Bearer {self.config['api_key']}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.config['model_name'],
            "messages": self.conversation_history,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{self.config['base_url']}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    
    def _query_claude(self):
        """Query Claude (Anthropic) API"""
        headers = {
            "x-api-key": self.config['api_key'],
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        # Claude uses a different message format - no system role in messages
        messages = [msg for msg in self.conversation_history]
        
        data = {
            "model": self.config['model_name'],
            "messages": messages,
            "max_tokens": 2048,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{self.config['base_url']}/messages",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        return response.json()['content'][0]['text']
    
    def _query_openrouter(self):
        """Query OpenRouter API"""
        headers = {
            "Authorization": f"Bearer {self.config['api_key']}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.config['model_name'],
            "messages": self.conversation_history,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{self.config['base_url']}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    
    def _query_deepseek(self):
        """Query DeepSeek API"""
        headers = {
            "Authorization": f"Bearer {self.config['api_key']}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.config['model_name'],
            "messages": self.conversation_history,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{self.config['base_url']}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    
    def reset_conversation(self):
        """Clear conversation history for a new experiment"""
        self.conversation_history = []
    
    def get_conversation_history(self):
        """Get the full conversation history"""
        return self.conversation_history.copy()

