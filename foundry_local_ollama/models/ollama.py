"""Pydantic models for the Ollama-compatible API"""

from typing import Any, Optional, Union
from pydantic import BaseModel, Field


class ModelOptions(BaseModel):
    """Ollama model parameter options (maps to OpenAI params where applicable)"""

    model_config = {"extra": "allow"}

    num_keep: Optional[int] = None
    seed: Optional[int] = None
    num_predict: Optional[int] = None
    top_k: Optional[int] = None
    top_p: Optional[float] = None
    min_p: Optional[float] = None
    typical_p: Optional[float] = None
    repeat_last_n: Optional[int] = None
    temperature: Optional[float] = None
    repeat_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    frequency_penalty: Optional[float] = None
    mirostat: Optional[int] = None
    mirostat_tau: Optional[float] = None
    mirostat_eta: Optional[float] = None
    penalize_newline: Optional[bool] = None
    stop: Optional[list[str]] = None
    num_ctx: Optional[int] = None
    num_batch: Optional[int] = None
    num_gpu: Optional[int] = None
    main_gpu: Optional[int] = None
    low_vram: Optional[bool] = None
    vocab_only: Optional[bool] = None
    use_mmap: Optional[bool] = None
    use_mlock: Optional[bool] = None
    num_thread: Optional[int] = None


# --- Generate ---

class GenerateRequest(BaseModel):
    model: str
    prompt: str = ""
    suffix: Optional[str] = None
    images: Optional[list[str]] = None
    think: Optional[bool] = None
    format: Optional[Union[str, dict[str, Any]]] = None
    options: Optional[ModelOptions] = None
    system: Optional[str] = None
    template: Optional[str] = None
    stream: bool = True
    raw: bool = False
    keep_alive: Optional[str] = "5m"
    context: Optional[list[int]] = None


class GenerateResponse(BaseModel):
    model: str
    created_at: str
    response: str = ""
    done: bool
    done_reason: Optional[str] = None
    context: Optional[list[int]] = None
    total_duration: Optional[int] = None
    load_duration: Optional[int] = None
    prompt_eval_count: Optional[int] = None
    prompt_eval_duration: Optional[int] = None
    eval_count: Optional[int] = None
    eval_duration: Optional[int] = None


# --- Chat ---

class OllamaChatMessage(BaseModel):
    role: str
    content: str = ""
    thinking: Optional[str] = None
    images: Optional[list[str]] = None
    tool_calls: Optional[list[dict[str, Any]]] = None
    tool_name: Optional[str] = None


class ChatRequest(BaseModel):
    model: str
    messages: list[OllamaChatMessage]
    tools: Optional[list[dict[str, Any]]] = None
    think: Optional[bool] = None
    format: Optional[Union[str, dict[str, Any]]] = None
    options: Optional[ModelOptions] = None
    stream: bool = True
    keep_alive: Optional[str] = "5m"


class ChatResponse(BaseModel):
    model: str
    created_at: str
    message: OllamaChatMessage
    done: bool
    done_reason: Optional[str] = None
    total_duration: Optional[int] = None
    load_duration: Optional[int] = None
    prompt_eval_count: Optional[int] = None
    prompt_eval_duration: Optional[int] = None
    eval_count: Optional[int] = None
    eval_duration: Optional[int] = None


# --- Model info ---

class ModelDetails(BaseModel):
    parent_model: Optional[str] = None
    format: Optional[str] = None
    family: Optional[str] = None
    families: Optional[list[str]] = None
    parameter_size: Optional[str] = None
    quantization_level: Optional[str] = None


class ModelInfo(BaseModel):
    name: str
    model: str
    modified_at: str
    size: int
    digest: str
    details: ModelDetails = Field(default_factory=ModelDetails)


class TagsResponse(BaseModel):
    models: list[ModelInfo]


# --- Show ---

class ShowRequest(BaseModel):
    model: str
    verbose: bool = False


class ShowResponse(BaseModel):
    modelfile: Optional[str] = None
    parameters: Optional[str] = None
    template: Optional[str] = None
    details: Optional[ModelDetails] = None
    model_info: Optional[dict[str, Any]] = None
    capabilities: Optional[list[str]] = None


# --- Copy / Delete ---

class CopyRequest(BaseModel):
    source: str
    destination: str


class DeleteRequest(BaseModel):
    model: str


# --- Pull / Push ---

class PullRequest(BaseModel):
    model: str
    insecure: bool = False
    stream: bool = True


class PullResponse(BaseModel):
    status: str
    digest: Optional[str] = None
    total: Optional[int] = None
    completed: Optional[int] = None


class PushRequest(BaseModel):
    model: str
    insecure: bool = False
    stream: bool = True


# --- Create ---

class CreateRequest(BaseModel):
    model_config = {"populate_by_name": True}

    model: str
    from_: Optional[str] = Field(None, alias="from")
    files: Optional[dict[str, str]] = None
    adapters: Optional[dict[str, str]] = None
    template: Optional[str] = None
    license: Optional[Union[str, list[str]]] = None
    system: Optional[str] = None
    parameters: Optional[dict[str, Any]] = None
    messages: Optional[list[OllamaChatMessage]] = None
    stream: bool = True
    quantize: Optional[str] = None


# --- Embeddings ---

class EmbedRequest(BaseModel):
    model: str
    input: Union[str, list[str]]
    truncate: bool = True
    options: Optional[ModelOptions] = None
    keep_alive: Optional[str] = "5m"
    dimensions: Optional[int] = None


class EmbedResponse(BaseModel):
    model: str
    embeddings: list[list[float]]
    total_duration: Optional[int] = None
    load_duration: Optional[int] = None
    prompt_eval_count: Optional[int] = None


class EmbeddingsRequest(BaseModel):
    """Deprecated — use EmbedRequest"""

    model: str
    prompt: str
    options: Optional[ModelOptions] = None
    keep_alive: Optional[str] = "5m"


class EmbeddingsResponse(BaseModel):
    """Deprecated — use EmbedResponse"""

    embedding: list[float]


# --- Running models (ps) ---

class RunningModel(BaseModel):
    name: str
    model: str
    size: int
    digest: str
    details: ModelDetails = Field(default_factory=ModelDetails)
    expires_at: str
    size_vram: int = 0


class PSResponse(BaseModel):
    models: list[RunningModel]


# --- Version ---

class VersionResponse(BaseModel):
    version: str
