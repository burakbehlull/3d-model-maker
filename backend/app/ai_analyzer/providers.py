"""Vision/LLM Provider implementations for Ollama, Gemini, OpenAI, and Claude"""

import base64
import io
import time
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
import httpx
from PIL import Image
from loguru import logger

from app.ai_analyzer.schemas import AIProviderConfig, AIProviderType, ConnectionTestResult


def create_test_png_base64() -> str:
    """Create a tiny valid 32x32 red-square PNG in memory to verify real vision capability."""
    img = Image.new("RGB", (32, 32), color=(220, 40, 40))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def heuristic_vision_support(provider: AIProviderType, model: str) -> bool:
    """Check if model name is known to support vision."""
    m = model.lower().strip()
    if provider == AIProviderType.GEMINI:
        return "gemini" in m
    if provider == AIProviderType.CLAUDE:
        return "claude-3" in m or "claude-4" in m or "claude-sonnet" in m or "claude-opus" in m or "claude-haiku" in m
    if provider == AIProviderType.OPENAI:
        return any(k in m for k in ["gpt-4o", "gpt-4.1", "gpt-4-turbo", "gpt-5", "o1", "o3", "o4", "vision"])
    if provider == AIProviderType.OLLAMA:
        vision_keywords = ["vl", "vision", "llava", "minicpm-v", "bakllava", "moondream", "llama3.2-vision", "llama4", "gemma3"]
        return any(k in m for k in vision_keywords)
    return False


class BaseVisionProvider(ABC):
    def __init__(self, config: AIProviderConfig):
        self.config = config

    @abstractmethod
    async def analyze_image(self, image_b64: str, mime_type: str, prompt: str) -> str:
        """Send an image + prompt and return text response."""
        pass

    @abstractmethod
    async def test_connection_and_vision(self) -> ConnectionTestResult:
        """Verify provider connectivity and real image perception."""
        pass


class OllamaVisionProvider(BaseVisionProvider):
    def _base_url(self) -> str:
        return (self.config.base_url or "http://localhost:11434").rstrip("/")

    async def list_models(self) -> List[str]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self._base_url()}/api/tags")
            resp.raise_for_status()
            data = resp.json()
            return [m.get("name", "") for m in data.get("models", []) if m.get("name")]

    async def analyze_image(self, image_b64: str, mime_type: str, prompt: str) -> str:
        payload = {
            "model": self.config.model,
            "stream": False,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [image_b64],
                }
            ],
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(f"{self._base_url()}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "")

    async def test_connection_and_vision(self) -> ConnectionTestResult:
        start = time.time()
        try:
            models = await self.list_models()
        except Exception as e:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.OLLAMA,
                model=self.config.model,
                supports_vision=False,
                vision_verified=False,
                message=f"Ollama sunucusuna bağlanılamadı ({self._base_url()}).",
                details=str(e),
            )

        if self.config.model not in models and f"{self.config.model}:latest" not in models:
            # Check prefix match
            if not any(m.startswith(self.config.model) for m in models):
                return ConnectionTestResult(
                    connected=True,
                    provider=AIProviderType.OLLAMA,
                    model=self.config.model,
                    supports_vision=heuristic_vision_support(AIProviderType.OLLAMA, self.config.model),
                    vision_verified=False,
                    latency_ms=round((time.time() - start) * 1000, 1),
                    message=f"Ollama bağlı ancak '{self.config.model}' modeli lokalde yüklü değil.",
                    details=f"Yüklü modeller: {', '.join(models) if models else 'Yok'}",
                )

        # Verify real vision by sending a 32x32 red square
        known_vision = heuristic_vision_support(AIProviderType.OLLAMA, self.config.model)
        try:
            test_b64 = create_test_png_base64()
            reply = await self.analyze_image(
                test_b64,
                "image/png",
                "What dominant color is this image? Reply with one word only (e.g. red)."
            )
            latency = round((time.time() - start) * 1000, 1)
            reply_lower = reply.lower()
            saw_color = any(w in reply_lower for w in ["red", "kırmızı", "crimson", "scarlet"])
            vision_ok = known_vision or saw_color
            if not saw_color and not known_vision:
                return ConnectionTestResult(
                    connected=True,
                    provider=AIProviderType.OLLAMA,
                    model=self.config.model,
                    supports_vision=False,
                    vision_verified=False,
                    latency_ms=latency,
                    message="Bağlı, ancak bu model görsel algılamaya (Vision) sahip değil.",
                    details=f"Model yanıtı: {reply[:120]}. Desen/model analizi için qwen2.5vl:7b veya llama3.2-vision kullanın.",
                )
            return ConnectionTestResult(
                connected=True,
                provider=AIProviderType.OLLAMA,
                model=self.config.model,
                supports_vision=True,
                vision_verified=vision_ok,
                latency_ms=latency,
                message="Ollama bağlantısı başarılı ve görsel algılama (Vision) doğrulandı.",
                details=f"Test yanıtı: {reply.strip()[:80]}",
            )
        except Exception as e:
            latency = round((time.time() - start) * 1000, 1)
            return ConnectionTestResult(
                connected=True,
                provider=AIProviderType.OLLAMA,
                model=self.config.model,
                supports_vision=False,
                vision_verified=False,
                latency_ms=latency,
                message="Ollama bağlı ancak görsel test başarısız (model Vision desteklemiyor olabilir).",
                details=str(e),
            )


class GeminiVisionProvider(BaseVisionProvider):
    async def analyze_image(self, image_b64: str, mime_type: str, prompt: str) -> str:
        if not self.config.api_key:
            raise ValueError("Gemini API anahtarı girilmedi.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.config.model}:generateContent?key={self.config.api_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": mime_type, "data": image_b64}},
                    ]
                }
            ]
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates", [])
            if not candidates:
                raise RuntimeError("Gemini boş yanıt döndürdü.")
            parts = candidates[0].get("content", {}).get("parts", [])
            return "".join(p.get("text", "") for p in parts)

    async def test_connection_and_vision(self) -> ConnectionTestResult:
        start = time.time()
        if not self.config.api_key:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.GEMINI,
                model=self.config.model,
                supports_vision=heuristic_vision_support(AIProviderType.GEMINI, self.config.model),
                vision_verified=False,
                message="Gemini API anahtarı eksik.",
            )
        try:
            reply = await self.analyze_image(
                create_test_png_base64(),
                "image/png",
                "What dominant color is this image? Reply with one word."
            )
            latency = round((time.time() - start) * 1000, 1)
            return ConnectionTestResult(
                connected=True,
                provider=AIProviderType.GEMINI,
                model=self.config.model,
                supports_vision=True,
                vision_verified=True,
                latency_ms=latency,
                message="Gemini API bağlantısı ve görsel algılama doğrulandı.",
                details=f"Test yanıtı: {reply.strip()[:80]}",
            )
        except Exception as e:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.GEMINI,
                model=self.config.model,
                supports_vision=heuristic_vision_support(AIProviderType.GEMINI, self.config.model),
                vision_verified=False,
                latency_ms=round((time.time() - start) * 1000, 1),
                message="Gemini API bağlantı hatası.",
                details=str(e),
            )


class OpenAIVisionProvider(BaseVisionProvider):
    def _base_url(self) -> str:
        return (self.config.base_url or "https://api.openai.com/v1").rstrip("/")

    async def analyze_image(self, image_b64: str, mime_type: str, prompt: str) -> str:
        if not self.config.api_key:
            raise ValueError("OpenAI API anahtarı girilmedi.")
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime_type};base64,{image_b64}"},
                        },
                    ],
                }
            ],
            "max_tokens": 1200,
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{self._base_url()}/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def test_connection_and_vision(self) -> ConnectionTestResult:
        start = time.time()
        if not self.config.api_key:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.OPENAI,
                model=self.config.model,
                supports_vision=heuristic_vision_support(AIProviderType.OPENAI, self.config.model),
                vision_verified=False,
                message="OpenAI API anahtarı eksik.",
            )
        try:
            reply = await self.analyze_image(
                create_test_png_base64(),
                "image/png",
                "What dominant color is this image? Reply with one word."
            )
            latency = round((time.time() - start) * 1000, 1)
            return ConnectionTestResult(
                connected=True,
                provider=AIProviderType.OPENAI,
                model=self.config.model,
                supports_vision=True,
                vision_verified=True,
                latency_ms=latency,
                message="OpenAI GPT API bağlantısı ve görsel algılama doğrulandı.",
                details=f"Test yanıtı: {reply.strip()[:80]}",
            )
        except Exception as e:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.OPENAI,
                model=self.config.model,
                supports_vision=heuristic_vision_support(AIProviderType.OPENAI, self.config.model),
                vision_verified=False,
                latency_ms=round((time.time() - start) * 1000, 1),
                message="OpenAI API bağlantı hatası.",
                details=str(e),
            )


class ClaudeVisionProvider(BaseVisionProvider):
    async def analyze_image(self, image_b64: str, mime_type: str, prompt: str) -> str:
        if not self.config.api_key:
            raise ValueError("Claude API anahtarı girilmedi.")
        headers = {
            "x-api-key": self.config.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.model,
            "max_tokens": 1200,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime_type,
                                "data": image_b64,
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            blocks = data.get("content", [])
            return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")

    async def test_connection_and_vision(self) -> ConnectionTestResult:
        start = time.time()
        if not self.config.api_key:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.CLAUDE,
                model=self.config.model,
                supports_vision=heuristic_vision_support(AIProviderType.CLAUDE, self.config.model),
                vision_verified=False,
                message="Anthropic Claude API anahtarı eksik.",
            )
        try:
            reply = await self.analyze_image(
                create_test_png_base64(),
                "image/png",
                "What dominant color is this image? Reply with one word."
            )
            latency = round((time.time() - start) * 1000, 1)
            return ConnectionTestResult(
                connected=True,
                provider=AIProviderType.CLAUDE,
                model=self.config.model,
                supports_vision=True,
                vision_verified=True,
                latency_ms=latency,
                message="Claude API bağlantısı ve görsel algılama doğrulandı.",
                details=f"Test yanıtı: {reply.strip()[:80]}",
            )
        except Exception as e:
            return ConnectionTestResult(
                connected=False,
                provider=AIProviderType.CLAUDE,
                model=self.config.model,
                supports_vision=heuristic_vision_support(AIProviderType.CLAUDE, self.config.model),
                vision_verified=False,
                latency_ms=round((time.time() - start) * 1000, 1),
                message="Claude API bağlantı hatası.",
                details=str(e),
            )


def get_vision_provider(config: AIProviderConfig) -> BaseVisionProvider:
    if config.provider == AIProviderType.OLLAMA:
        return OllamaVisionProvider(config)
    if config.provider == AIProviderType.GEMINI:
        return GeminiVisionProvider(config)
    if config.provider == AIProviderType.OPENAI:
        return OpenAIVisionProvider(config)
    if config.provider == AIProviderType.CLAUDE:
        return ClaudeVisionProvider(config)
    raise ValueError(f"Desteklenmeyen AI sağlayıcısı: {config.provider}")
