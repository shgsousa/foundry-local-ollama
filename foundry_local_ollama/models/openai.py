"""OpenAI-compatible API data models"""

from typing import Any, Literal, Optional, Union
from pydantic import BaseModel, Field


# Chat Completion Models
class ChatMessage(BaseModel):
    """Chat message"""

    role: Literal["system", "user", "assistant", "function"]
    content: str
    name: Optional[str] = None
    function_call: Optional[dict[str, Any]] = None


class ChatCompletionRequest(BaseModel):
    """Chat completion request"""

    model: str
    messages: list[ChatMessage]
    temperature: Optional[float] = Field(default=1.0, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(default=1.0, ge=0.0, le=1.0)
    n: Optional[int] = Field(default=1, ge=1)
    stream: Optional[bool] = False
    stop: Optional[Union[str, list[str]]] = None
    max_tokens: Optional[int] = None
    presence_penalty: Optional[float] = Field(default=0.0, ge=-2.0, le=2.0)
    frequency_penalty: Optional[float] = Field(default=0.0, ge=-2.0, le=2.0)
    logit_bias: Optional[dict[str, float]] = None
    user: Optional[str] = None


class ChatCompletionChoice(BaseModel):
    """Chat completion choice"""

    index: int
    message: ChatMessage
    finish_reason: Optional[str] = None


class ChatCompletionChunk(BaseModel):
    """Streaming chat completion chunk"""

    index: int
    delta: dict[str, Any]
    finish_reason: Optional[str] = None


class Usage(BaseModel):
    """Token usage information"""

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    """Chat completion response"""

    id: str
    object: Literal["chat.completion"] = "chat.completion"
    created: int
    model: str
    choices: list[ChatCompletionChoice]
    usage: Usage


class ChatCompletionStreamResponse(BaseModel):
    """Streaming chat completion response"""

    id: str
    object: Literal["chat.completion.chunk"] = "chat.completion.chunk"
    created: int
    model: str
    choices: list[ChatCompletionChunk]


# Text Completion Models
class CompletionRequest(BaseModel):
    """Text completion request"""

    model: str
    prompt: Union[str, list[str]]
    temperature: Optional[float] = Field(default=1.0, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(default=1.0, ge=0.0, le=1.0)
    n: Optional[int] = Field(default=1, ge=1)
    stream: Optional[bool] = False
    stop: Optional[Union[str, list[str]]] = None
    max_tokens: Optional[int] = None
    presence_penalty: Optional[float] = Field(default=0.0, ge=-2.0, le=2.0)
    frequency_penalty: Optional[float] = Field(default=0.0, ge=-2.0, le=2.0)
    logit_bias: Optional[dict[str, float]] = None
    user: Optional[str] = None


class CompletionChoice(BaseModel):
    """Completion choice"""

    index: int
    text: str
    finish_reason: Optional[str] = None


class CompletionResponse(BaseModel):
    """Completion response"""

    id: str
    object: Literal["text_completion"] = "text_completion"
    created: int
    model: str
    choices: list[CompletionChoice]
    usage: Usage


# Model Models
class Model(BaseModel):
    """Model information"""

    id: str
    object: Literal["model"] = "model"
    created: int
    owned_by: str = "foundry-local"
    permission: list[dict[str, Any]] = Field(default_factory=list)
    root: Optional[str] = None
    parent: Optional[str] = None


class ModelList(BaseModel):
    """List of models"""

    object: Literal["list"] = "list"
    data: list[Model]


# Embedding Models
class EmbeddingRequest(BaseModel):
    """Embedding request"""

    model: str
    input: Union[str, list[str]]
    user: Optional[str] = None


class EmbeddingData(BaseModel):
    """Embedding data"""

    object: Literal["embedding"] = "embedding"
    index: int
    embedding: list[float]


class EmbeddingResponse(BaseModel):
    """Embedding response"""

    object: Literal["list"] = "list"
    data: list[EmbeddingData]
    model: str
    usage: Usage


# Error Models
class ErrorDetail(BaseModel):
    """Error detail"""

    message: str
    type: str
    param: Optional[str] = None
    code: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response"""

    error: ErrorDetail
