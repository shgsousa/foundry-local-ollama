"""Foundry Local client for model inference"""

import asyncio
import logging
import time
from typing import Any, AsyncGenerator, Optional

import httpx

from foundry_local_ollama.config import FoundryLocalConfig
from foundry_local_ollama.models.openai import Model

logger = logging.getLogger(__name__)


class FoundryLocalClient:
    """Client for Microsoft Foundry Local API"""

    def __init__(self, config: FoundryLocalConfig):
        self.config = config
        self.base_url = config.api_url.rstrip("/")
        self.timeout = config.timeout
        self._http_client: Optional[httpx.AsyncClient] = None
        self._models_cache: list[Model] = []
        self._models_cache_time: float = 0
        self._cache_lock = asyncio.Lock()

    async def __aenter__(self) -> "FoundryLocalClient":
        await self.start()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def start(self) -> None:
        """Initialize the HTTP client"""
        self._http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(self.timeout),
            limits=httpx.Limits(max_keepalive_connections=10, max_connections=20),
        )
        logger.info(f"Foundry Local client initialized: {self.base_url}")

    async def close(self) -> None:
        """Close the HTTP client"""
        if self._http_client:
            await self._http_client.aclose()
            logger.info("Foundry Local client closed")

    async def get_models(self, force_refresh: bool = False) -> list[Model]:
        """
        Get available models from Foundry Local
        
        This method caches the model list and refreshes it based on the
        configured refresh interval.
        """
        current_time = time.time()
        cache_age = current_time - self._models_cache_time

        if (
            not force_refresh
            and self._models_cache
            and cache_age < self.config.models_refresh_interval
        ):
            return self._models_cache

        async with self._cache_lock:
            # Double-check in case another coroutine refreshed while we waited
            cache_age = time.time() - self._models_cache_time
            if (
                not force_refresh
                and self._models_cache
                and cache_age < self.config.models_refresh_interval
            ):
                return self._models_cache

            try:
                models = await self._fetch_models()
                self._models_cache = models
                self._models_cache_time = time.time()
                logger.info(f"Refreshed model cache: {len(models)} models available")
                return models
            except Exception as e:
                logger.error(f"Failed to fetch models from Foundry Local: {e}")
                # Return cached models if available
                if self._models_cache:
                    logger.warning("Returning stale model cache")
                    return self._models_cache
                raise

    async def _fetch_models(self) -> list[Model]:
        """Fetch models from Foundry Local using SDK"""
        from foundry_local_ollama.utils.server import get_all_models_sdk
        
        try:
            # Use SDK to get models
            models_data = get_all_models_sdk()
            
            if not models_data:
                logger.warning("No models returned from Foundry SDK, trying HTTP API")
                return await self._fetch_models_http()
            
            # Convert to Model objects
            models = []
            for model_data in models_data:
                models.append(
                    Model(
                        id=model_data["id"],
                        created=model_data.get("created_at", int(time.time())),
                        owned_by=model_data.get("owned_by", "foundry-local"),
                        parent=model_data.get("alias"),  # Use alias as parent
                    )
                )
            
            logger.info(f"Found {len(models)} models from Foundry SDK")
            return models

        except Exception as e:
            logger.error(f"Error fetching models from Foundry SDK: {e}")
            # Fallback to HTTP API
            logger.info("Falling back to HTTP API for model list")
            return await self._fetch_models_http()
    
    async def _fetch_models_http(self) -> list[Model]:
        """Fetch models from Foundry Local HTTP API (fallback)"""
        if not self._http_client:
            raise RuntimeError("Client not initialized. Call start() first.")

        try:
            response = await self._http_client.get(f"{self.base_url}/v1/models")
            response.raise_for_status()
            data = response.json()

            # Parse response and convert to OpenAI Model format
            models = []
            
            # Handle different response formats
            if isinstance(data, dict):
                # OpenAI format: {"data": [...], "object": "list"}
                if "data" in data:
                    model_list = data["data"]
                # Alternative format: {"models": [...]}
                elif "models" in data:
                    model_list = data["models"]
                else:
                    logger.warning(f"Unexpected model list format (missing 'data' or 'models' key): {list(data.keys())}")
                    return []
            elif isinstance(data, list):
                # Direct list format
                model_list = data
            else:
                logger.warning(f"Unexpected model list format (not dict or list): {type(data)}")
                return []

            for model_data in model_list:
                if isinstance(model_data, str):
                    # Simple string ID
                    model_id = model_data
                    created = int(time.time())
                    owned_by = "foundry-local"
                    parent = None
                elif isinstance(model_data, dict):
                    # Full model object
                    model_id = model_data.get("id") or model_data.get("name")
                    if not model_id:
                        logger.warning(f"Skipping model with no id: {model_data}")
                        continue
                    created = model_data.get("created", int(time.time()))
                    owned_by = model_data.get("owned_by", "foundry-local")
                    parent = model_data.get("parent")  # Extract alias/parent name
                else:
                    logger.warning(f"Skipping invalid model entry: {model_data}")
                    continue

                models.append(
                    Model(
                        id=model_id,
                        created=created,
                        owned_by=owned_by,
                        parent=parent,  # Store the alias
                    )
                )

            return models

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching models: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Error fetching models: {e}")
            raise

    async def chat_completion(
        self, model: str, messages: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        """
        Send a chat completion request to Foundry Local
        
        Args:
            model: Model ID
            messages: List of chat messages
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        """
        if not self._http_client:
            raise RuntimeError("Client not initialized. Call start() first.")

        # Build request payload for Foundry Local
        # Adjust this structure based on actual Foundry Local API
        payload = {
            "model": model,
            "messages": messages,
            **{k: v for k, v in kwargs.items() if v is not None},
        }

        try:
            response = await self._http_client.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error in chat completion: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Error in chat completion: {e}")
            raise

    async def chat_completion_stream(
        self, model: str, messages: list[dict[str, Any]], **kwargs: Any
    ) -> AsyncGenerator[dict[str, Any], None]:
        """
        Send a streaming chat completion request to Foundry Local
        
        Args:
            model: Model ID
            messages: List of chat messages
            **kwargs: Additional parameters
        """
        if not self._http_client:
            raise RuntimeError("Client not initialized. Call start() first.")

        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            **{k: v for k, v in kwargs.items() if v is not None},
        }

        try:
            async with self._http_client.stream(
                "POST",
                f"{self.base_url}/v1/chat/completions",
                json=payload,
            ) as response:
                response.raise_for_status()

                async for line in response.aiter_lines():
                    if not line.strip():
                        continue

                    # Handle SSE format
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break

                        try:
                            import json
                            yield json.loads(data)
                        except json.JSONDecodeError:
                            logger.warning(f"Failed to parse SSE data: {data}")
                            continue

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error in streaming chat: {e.response.status_code}")
            raise
        except Exception as e:
            logger.error(f"Error in streaming chat: {e}")
            raise

    async def completion(
        self, model: str, prompt: str | list[str], **kwargs: Any
    ) -> dict[str, Any]:
        """
        Send a text completion request to Foundry Local
        
        Args:
            model: Model ID
            prompt: Text prompt(s)
            **kwargs: Additional parameters
        """
        if not self._http_client:
            raise RuntimeError("Client not initialized. Call start() first.")

        payload = {
            "model": model,
            "prompt": prompt,
            **{k: v for k, v in kwargs.items() if v is not None},
        }

        try:
            response = await self._http_client.post(
                f"{self.base_url}/v1/completions",
                json=payload,
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error in completion: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Error in completion: {e}")
            raise

    async def embeddings(
        self, model: str, input_text: str | list[str], **kwargs: Any
    ) -> dict[str, Any]:
        """
        Generate embeddings using Foundry Local
        
        Args:
            model: Model ID
            input_text: Text to embed
            **kwargs: Additional parameters
        """
        if not self._http_client:
            raise RuntimeError("Client not initialized. Call start() first.")

        payload = {
            "model": model,
            "input": input_text,
            **{k: v for k, v in kwargs.items() if v is not None},
        }

        try:
            response = await self._http_client.post(
                f"{self.base_url}/v1/embeddings",
                json=payload,
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error in embeddings: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Error in embeddings: {e}")
            raise
