"""OpenAI client wrapper with retries and error handling."""

from collections.abc import Sequence
from typing import TypeVar

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel

from communication_health.config import get_logger, settings

logger = get_logger(__name__)

T = TypeVar("T", bound=BaseModel)

# Global client instance
_client: OpenAI | None = None


def get_client() -> OpenAI:
    """
    Get or create the OpenAI client instance.
    
    Returns:
        OpenAI client
    """
    global _client
    
    if _client is None:
        settings.validate()
        _client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=settings.LLM_TIMEOUT_SECONDS,
            max_retries=settings.LLM_MAX_RETRIES,
        )
        logger.info("Initialized OpenAI client")
    
    return _client


def chat_completion(
    messages: Sequence[ChatCompletionMessageParam],
    model: str,
    temperature: float = 0.7,
    max_tokens: int | None = None,
    **kwargs,
) -> str:
    """
    Simple chat completion call.
    
    Args:
        messages: Sequence of chat message payloads
        model: Model name to use
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        **kwargs: Additional arguments for the API
        
    Returns:
        Response text
    """
    client = get_client()
    
    logger.debug(f"Chat completion request to {model}")
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        **kwargs,
    )
    
    content = response.choices[0].message.content
    return content or ""


def structured_completion(
    messages: Sequence[ChatCompletionMessageParam],
    model: str,
    response_format: type[T],
    temperature: float = 0.7,
    **kwargs,
) -> T:
    """
    Structured chat completion using OpenAI's structured outputs.
    
    Args:
        messages: Sequence of chat message payloads
        model: Model name to use
        response_format: Pydantic model class for the response
        temperature: Sampling temperature
        **kwargs: Additional arguments for the API
        
    Returns:
        Parsed Pydantic model instance
    """
    client = get_client()
    
    logger.debug(f"Structured completion request to {model} with format {response_format.__name__}")
    
    completion = client.beta.chat.completions.parse(
        model=model,
        messages=messages,
        response_format=response_format,
        temperature=temperature,
        **kwargs,
    )
    
    parsed = completion.choices[0].message.parsed
    
    if parsed is None:
        raise ValueError("Failed to parse structured response")
    
    return parsed
