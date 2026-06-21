"""Tests for Foundry Local client"""

import pytest
from foundry_local_ollama.config import Config, FoundryLocalConfig
from foundry_local_ollama.foundry import FoundryLocalClient


@pytest.fixture
def config():
    """Test configuration"""
    return FoundryLocalConfig(
        api_url="http://localhost:8080",
        timeout=30,
    )


@pytest.fixture
async def client(config):
    """Test client"""
    client = FoundryLocalClient(config)
    await client.start()
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_client_initialization(config):
    """Test client can be initialized"""
    client = FoundryLocalClient(config)
    assert client.base_url == "http://localhost:8080"
    assert client.timeout == 30


@pytest.mark.asyncio
async def test_client_context_manager(config):
    """Test client works as async context manager"""
    async with FoundryLocalClient(config) as client:
        assert client._http_client is not None
