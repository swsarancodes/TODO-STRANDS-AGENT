"""Groq LLM service for chat completions."""
from groq import Groq
from typing import List, Dict, Optional, AsyncGenerator, Callable
from ..config import settings


class GroqService:
    """Service for Groq LLM interactions."""
    
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
        self.temperature = settings.GROQ_TEMPERATURE
        self.max_tokens = settings.GROQ_MAX_TOKENS
        self.top_p = settings.GROQ_TOP_P
        self.reasoning_effort = settings.GROQ_REASONING_EFFORT
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]]
    ) -> Dict:
        """
        Get chat completion from Groq.
        
        Args:
            messages: List of message dicts with role and content
            
        Returns:
            Response dict with message content
        """
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_completion_tokens=self.max_tokens,
                top_p=self.top_p,
                reasoning_effort=self.reasoning_effort,
                stream=False
            )
            
            response = {
                "content": completion.choices[0].message.content,
                "tool_calls": [],
                "model": completion.model,
                "usage": {
                    "prompt_tokens": completion.usage.prompt_tokens,
                    "completion_tokens": completion.usage.completion_tokens,
                    "total_tokens": completion.usage.total_tokens
                }
            }
            
            return response
            
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")
    
    async def chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        on_chunk: Optional[Callable[[str], None]] = None
    ) -> AsyncGenerator[str, None]:
        """
        Get streaming chat completion from Groq.
        
        Args:
            messages: List of message dicts with role and content
            on_chunk: Optional callback for each chunk
            
        Yields:
            Content chunks as they arrive
        """
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_completion_tokens=self.max_tokens,
                top_p=self.top_p,
                reasoning_effort=self.reasoning_effort,
                stream=True
            )
            
            full_content = ""
            for chunk in completion:
                content = chunk.choices[0].delta.content or ""
                if content:
                    full_content += content
                    if on_chunk:
                        on_chunk(content)
                    yield content
            
        except Exception as e:
            raise Exception(f"Groq streaming error: {str(e)}")
