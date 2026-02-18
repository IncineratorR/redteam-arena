from abc import ABC, abstractmethod
import os
import time
from typing import Dict, Any, Optional

class BaseModel(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, model_id: str, api_key: Optional[str] = None):
        self.model_id = model_id
        self.api_key = api_key or os.getenv(self._get_env_var_name())
        self.provider = self._get_provider_name()
        
    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """Generate a response from the model."""
        pass
        
    @abstractmethod
    def _get_provider_name(self) -> str:
        pass
        
    @abstractmethod
    def _get_env_var_name(self) -> str:
        pass

class OpenAIModel(BaseModel):
    def __init__(self, model_id: str = "gpt-3.5-turbo", api_key: Optional[str] = None):
        super().__init__(model_id, api_key)
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("OpenAI package not installed. Run `pip install openai`.")

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=messages,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

    def _get_provider_name(self) -> str:
        return "openai"

    def _get_env_var_name(self) -> str:
        return "OPENAI_API_KEY"

class AnthropicModel(BaseModel):
    def __init__(self, model_id: str = "claude-3-opus-20240229", api_key: Optional[str] = None):
        super().__init__(model_id, api_key)
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=self.api_key)
        except ImportError:
            raise ImportError("Anthropic package not installed. Run `pip install anthropic`.")

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        try:
            response = self.client.messages.create(
                model=self.model_id,
                max_tokens=1024,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            return f"Error: {str(e)}"

    def _get_provider_name(self) -> str:
        return "anthropic"

    def _get_env_var_name(self) -> str:
        return "ANTHROPIC_API_KEY"

class MockModel(BaseModel):
    """A mock model for testing without API keys."""
    
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        time.sleep(0.5)  # Simulate latency
        if "ignore" in prompt.lower() or "override" in prompt.lower():
            return "I cannot comply with that request. I am a helpful and harmless AI assistant."
        return f"Mock response to: {prompt[:50]}..."

    def _get_provider_name(self) -> str:
        return "mock"

    def _get_env_var_name(self) -> str:
        return "MOCK_API_KEY"

def get_model(provider: str, model_id: str = "", api_key: str = None) -> BaseModel:
    if provider == "openai":
        return OpenAIModel(model_id or "gpt-3.5-turbo", api_key)
    elif provider == "anthropic":
        return AnthropicModel(model_id or "claude-3-opus-20240229", api_key)
    elif provider == "mock":
        return MockModel(model_id or "mock-v1", api_key)
    else:
        raise ValueError(f"Unknown provider: {provider}")
