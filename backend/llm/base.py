"""LLM 基类"""
from abc import ABC, abstractmethod


class BaseLLM(ABC):
    @abstractmethod
    async def review(self, prompt: str) -> str:
        """返回审查结果的文本"""
        ...
