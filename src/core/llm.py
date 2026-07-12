"""
LLM initialization utility supporting multiple providers.
"""

from typing import Union
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from .config import get_settings


def get_llm() -> Union[ChatOpenAI, ChatGroq]:
    """
    Get LLM instance based on provider configuration.
    
    Returns:
        ChatOpenAI or ChatGroq instance based on llm_provider setting
        
    Raises:
        ValueError: If provider is not supported or required API key is missing
    """
    settings = get_settings()
    provider = settings.llm_provider.lower()
    
    if provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("openai_api_key is required when llm_provider is 'openai'")
        return ChatOpenAI(
            model=settings.openai_model,
            temperature=settings.llm_temperature,
            api_key=settings.openai_api_key,
        )
    
    elif provider == "groq":
        if not settings.groq_api_key:
            raise ValueError("groq_api_key is required when llm_provider is 'groq'")
        return ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
        )
    
    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            f"Supported providers: 'openai', 'groq'"
        )
