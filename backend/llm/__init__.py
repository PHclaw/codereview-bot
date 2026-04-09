"""LLM 接口"""
from config import settings


def get_llm():
    provider = settings.LLM_PROVIDER.lower()
    if provider == "openai":
        from llm.openai_llm import OpenAILLM
        return OpenAILLM()
    elif provider == "anthropic":
        from llm.anthropic_llm import AnthropicLLM
        return AnthropicLLM()
    elif provider == "ollama":
        from llm.ollama_llm import OllamaLLM
        return OllamaLLM()
    return None
