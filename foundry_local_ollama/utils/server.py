"""Utility functions for server management using Foundry Local SDK"""

import logging
import re
import traceback
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

# Lazy import of Foundry SDK to avoid import errors if not installed
_foundry_manager = None


def get_foundry_manager():
    """Get or create Foundry Local Manager instance"""
    global _foundry_manager
    if _foundry_manager is None:
        try:
            import foundry_local_sdk as sdk
            
            # 1. Boot up the global configuration instance
            config = sdk.Configuration(
                app_name="foundry_local_ollama",
                log_level="warning"  # Keep Foundry SDK quiet
            )
            sdk.FoundryLocalManager.initialize(config)
            _foundry_manager = sdk.FoundryLocalManager.instance
            
            # 2. CRITICAL STEP: Discover and bind local hardware Execution Providers (EPs)
            logger.info("Scanning system for NPU/GPU Execution Providers...")
            # This forces the core DLL to scan for Qualcomm QNN/DirectML system-wide drivers
            _foundry_manager.download_and_register_eps()
            logger.info("Execution Providers registered successfully")
            
        except ImportError:
            logger.error("foundry-local-sdk not installed. Install with: pip install foundry-local-sdk")
            return None
        except Exception as e:
            logger.error(f"Failed to initialize Foundry Local Manager: {e}")
            return None
    return _foundry_manager


def format_size_mb(size_mb: Optional[float]) -> str:
    """Format size in MB to human-readable format"""
    if size_mb is None:
        return "N/A"
    
    if size_mb < 1024:
        return f"{size_mb:.0f} MB"
    else:
        size_gb = size_mb / 1024
        return f"{size_gb:.1f} GB"


def check_server_running(host: str = "http://127.0.0.1:11545", timeout: int = 2) -> bool:
    """Check if the flollama server is running"""
    try:
        response = httpx.get(f"{host}/health", timeout=timeout)
        return response.status_code == 200
    except Exception:
        return False


def check_foundry_running(host: str = "http://localhost:11454", timeout: int = 2) -> bool:
    """Check if Foundry Local is running"""
    try:
        response = httpx.get(f"{host}/v1/models", timeout=timeout)
        return response.status_code == 200
    except Exception:
        return False


def get_foundry_status() -> Optional[dict]:
    """Get Foundry server status using SDK
    
    Returns:
        Dict with status info including 'ready' and 'url', or None
    """
    manager = get_foundry_manager()
    if not manager:
        return None
    
    try:
        # Try to list models to check if service is ready
        models = manager.catalog.list_models()
        
        # If we can list models, Foundry is running
        # The SDK handles the connection internally
        return {
            "ready": True,
            "state": "Ready",
            "url": "http://127.0.0.1:11454",  # Default Foundry Local URL
        }
    except Exception as e:
        logger.debug(f"Foundry status check failed: {e}")
        return None


def get_model_info_sdk(model_id: str) -> Optional[dict]:
    """Get detailed model info from Foundry using SDK
    
    Args:
        model_id: Model ID or alias
        
    Returns:
        Dict with model info including file_size_mb, or None if not found
    """
    manager = get_foundry_manager()
    if not manager:
        return None
    
    try:
        # Try to get model by alias first
        try:
            model = manager.catalog.get_model(model_id)
        except:
            # If alias doesn't work, try to find by full ID
            all_models = manager.catalog.list_models()
            model = None
            for m in all_models:
                if m.id == model_id:
                    model = m
                    break
            
            if not model:
                return None
        
        # Extract relevant info from model object
        # Get cached status from HTTP API (SDK is unreliable)
        cached_ids = _get_cached_model_ids_from_http()
        base_id = _get_base_model_id(model.id)
        is_cached = base_id in cached_ids
        
        # Get loaded status from SDK
        try:
            loaded_models = manager.catalog.get_loaded_models()
            loaded_ids = {m.id for m in loaded_models}
            is_loaded = model.id in loaded_ids
        except:
            is_loaded = False
        
        info = {
            "alias": model.alias,
            "id": model.id,
            "display_name": model.info.display_name,
            "file_size_mb": model.info.file_size_mb,
            "context_length": model.context_length,
            "is_cached": is_cached,
            "is_loaded": is_loaded,
            "capabilities": model.capabilities,
            "model_type": model.info.model_type or "Chat",
            "provider_type": model.info.provider_type,
        }
        
        # Try to get device from model info
        if hasattr(model.info, 'device'):
            info["device"] = model.info.device
            
        # Add optional fields if available
        if hasattr(model, 'supports_tool_calling'):
            info["supports_tool_calling"] = model.supports_tool_calling
        if hasattr(model, 'input_modalities'):
            info["input_modalities"] = model.input_modalities
        if hasattr(model, 'output_modalities'):
            info["output_modalities"] = model.output_modalities
            
        return info
        
    except Exception as e:
        logger.debug(f"Failed to get model info for {model_id}: {e}")
        return None


def get_all_models_sdk() -> list:
    """Get all models from Foundry using SDK
    
    After calling download_and_register_eps(), the SDK properly exposes
    device information at the model level.
    
    Note: The SDK's is_cached property is unreliable. We use the HTTP API
    to determine which models are actually cached.
    
    Returns:
        List of model info dicts with all metadata
    """
    manager = get_foundry_manager()
    if not manager:
        return []
    
    try:
        # Get SDK models for full metadata
        models = manager.catalog.list_models()
        
        # Get cached model IDs from HTTP API (more reliable than SDK)
        cached_ids = _get_cached_model_ids_from_http()
        logger.debug(f"Found {len(cached_ids)} cached models from HTTP API")
        
        # Get loaded models from SDK (this might work better)
        try:
            loaded_models = manager.catalog.get_loaded_models()
            loaded_ids = {m.id for m in loaded_models}
            logger.debug(f"Found {len(loaded_ids)} loaded models from SDK")
        except Exception as e:
            logger.debug(f"Could not get loaded models: {e}")
            loaded_ids = set()
        
        model_list = []
        for model in models:
            # Get the task (Chat, Multimodal, Speech, Embedding) not model_type (ONNX)
            task = getattr(model.info, 'task', None) or model.info.model_type or "Chat"
            
            # Extract device from runtime (now available after download_and_register_eps())
            device = _extract_device_from_runtime(model)
            if not device:
                device = "CPU"  # Default to CPU if not determined
            
            # Determine cache status from HTTP API (SDK is unreliable)
            # SDK IDs have version suffix like "model-name:1", HTTP API doesn't
            # So we need to match by base ID (without version)
            base_id = _get_base_model_id(model.id)
            is_cached = base_id in cached_ids
            is_loaded = model.id in loaded_ids
            
            model_info = {
                "alias": model.alias,
                "id": model.id,
                "display_name": model.info.display_name,
                "file_size_mb": model.info.file_size_mb,
                "context_length": model.context_length,
                "is_cached": is_cached,
                "is_loaded": is_loaded,
                "created_at": model.info.created_at_unix if hasattr(model.info, 'created_at_unix') else None,
                "owned_by": model.info.publisher or "foundry-local",
                "model_type": task,
                "provider_type": model.info.provider_type,
                "device": device,
            }
            
            # Add capabilities
            if hasattr(model, 'capabilities') and model.capabilities:
                model_info["capabilities"] = model.capabilities
            
            # Add tool calling support
            if hasattr(model, 'supports_tool_calling'):
                model_info["supports_tool_calling"] = model.supports_tool_calling
            
            model_list.append(model_info)
        
        return model_list
        
    except Exception as e:
        logger.error(f"Failed to get models from Foundry SDK: {e}")
        traceback.print_exc()
        return []


def _get_base_model_id(model_id: str) -> str:
    """Get base model ID without version suffix
    
    SDK returns IDs like "model-name:1", HTTP API returns "model-name"
    
    Args:
        model_id: Full model ID (e.g., "phi-3-mini-4k-instruct-qnn-npu:4")
        
    Returns:
        Base ID without version (e.g., "phi-3-mini-4k-instruct-qnn-npu")
    """
    # Remove version suffix like ":1", ":2", etc.
    if ':' in model_id:
        return model_id.rsplit(':', 1)[0]
    return model_id


def _get_cached_model_ids_from_http(base_url: str = "http://localhost:11454") -> set:
    """Get cached model IDs from Foundry HTTP API
    
    The HTTP API only returns models that are actually cached/downloaded,
    so if a model appears in the HTTP response, it's cached.
    
    Returns:
        Set of cached model IDs
    """
    try:
        response = httpx.get(f"{base_url}/v1/models", timeout=2.0)
        if response.status_code != 200:
            logger.debug(f"HTTP API returned {response.status_code}, assuming no cached models")
            return set()
        
        data = response.json()
        
        # Extract model IDs from response
        if isinstance(data, dict) and "data" in data:
            models = data["data"]
            cached_ids = {m["id"] for m in models if isinstance(m, dict) and "id" in m}
            logger.debug(f"HTTP API returned {len(cached_ids)} cached models")
            return cached_ids
        
        logger.debug("HTTP API response format unexpected")
        return set()
        
    except httpx.ConnectError:
        logger.debug(f"Could not connect to Foundry HTTP API at {base_url}")
        return set()
    except Exception as e:
        logger.debug(f"Error getting cached models from HTTP API: {e}")
        return set()


def _extract_device_from_runtime(model) -> str:
    """Extract device from model's runtime (available after download_and_register_eps())"""
    try:
        if hasattr(model, 'info') and hasattr(model.info, 'runtime') and model.info.runtime:
            runtime = model.info.runtime
            if hasattr(runtime, 'device_type'):
                device_type = runtime.device_type
                device_str = str(device_type).upper()
                # The device_type enum might be like DeviceType.GPU, DeviceType.NPU, etc.
                if 'GPU' in device_str or 'DIRECTML' in device_str:
                    return 'GPU'
                elif 'NPU' in device_str or 'QNN' in device_str:
                    return 'NPU'
                elif 'CPU' in device_str:
                    return 'CPU'
    except Exception as e:
        logger.debug(f"Failed to extract device from runtime: {e}")
    
    return None


def extract_size_from_name(model_name: str) -> Optional[str]:
    """Extract approximate size from model name
    
    Examples:
        'qwen2.5-0.5b' -> '0.5B'
        'deepseek-r1-7b' -> '7B'
        'gpt-oss-20b' -> '20B'
    """
    # Look for pattern like "7b", "0.5b", "20b" in the name
    match = re.search(r'(\d+\.?\d*)b', model_name.lower())
    if match:
        size = match.group(1)
        return f"{size}B"
    return None


# Keep these for backward compatibility, but they're less important now
def find_foundry_executable() -> Optional[str]:
    """Find the foundry executable (deprecated - use SDK instead)"""
    logger.warning("find_foundry_executable is deprecated - use Foundry SDK instead")
    return None


def start_foundry_server(port: Optional[int] = None, wait: bool = True, timeout: int = 30) -> Optional[dict]:
    """Start Foundry Local server (deprecated - Foundry SDK manages this)
    
    The Foundry SDK automatically manages the server connection.
    """
    logger.info("Foundry Local SDK manages server automatically")
    return get_foundry_status()


def auto_start_servers(auto_start_foundry: bool = True) -> Optional[dict]:
    """Auto-start Foundry server if not running
    
    Returns:
        Foundry status dict if running/started, None otherwise
    """
    # Check if Foundry is running
    status = get_foundry_status()
    if status and status.get('ready'):
        return status
    
    # With SDK, we can't manually start the service
    # User needs to start it with: foundry server start
    logger.warning("Foundry Local is not running. Start it with: foundry server start")
    return None


# Alias for backward compatibility
get_model_info = get_model_info_sdk
