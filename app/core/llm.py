"""LLM Provider abstraction layer.

Supports DeepSeek, OpenAI, Qwen (阿里通义千问), and Ollama.
DeepSeek / Qwen are fully compatible with the OpenAI SDK.
"""

from __future__ import annotations
from typing import Optional
from openai import OpenAI, Stream
from openai.types.chat import ChatCompletion, ChatCompletionChunk
from app.config import settings


def get_client() -> OpenAI:
    """Get the appropriate OpenAI-compatible client based on config."""
    cfg = settings.active_config

    if settings.provider == "ollama":
        return OpenAI(
            api_key="ollama",
            base_url=cfg["api_base"] + "/v1",
        )

    api_key = cfg["api_key"] or "sk-placeholder"
    return OpenAI(
        api_key=api_key,
        base_url=cfg["api_base"],
    )


def get_model() -> str:
    """Get the active model name."""
    return settings.active_config["model"]


def chat(
    messages: list[dict],
    system_prompt: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    stream: bool = False,
) -> ChatCompletion | Stream[ChatCompletionChunk]:
    """Send a chat completion request to the configured LLM provider.

    Args:
        messages: List of message dicts with 'role' and 'content'.
        system_prompt: Optional system prompt (prepended as system message).
        temperature: Override default temperature.
        max_tokens: Override default max tokens.
        stream: Whether to stream the response.

    Returns:
        ChatCompletion object or Stream.
    """
    client = get_client()
    model = get_model()

    full_messages = []
    if system_prompt:
        full_messages.append({"role": "system", "content": system_prompt})
    full_messages.extend(messages)

    kwargs = {
        "model": model,
        "messages": full_messages,
        "temperature": temperature or settings.temperature,
        "max_tokens": max_tokens or settings.max_tokens,
        "timeout": settings.timeout,
    }

    if stream:
        kwargs["stream"] = True

    return client.chat.completions.create(**kwargs)


def chat_str(
    messages: list[dict],
    system_prompt: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> str:
    """Send a chat request and return the content string directly."""
    response = chat(
        messages=messages,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=False,
    )
    return response.choices[0].message.content or ""


def chat_stream_str(
    messages: list[dict],
    system_prompt: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
):
    """Send a streaming chat request and yield content chunks."""
    stream = chat(
        messages=messages,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta if chunk.choices else None
        if delta and delta.content:
            yield delta.content
