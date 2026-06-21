"""Main entry point"""

import logging
import sys
from pathlib import Path

import uvicorn

from foundry_local_ollama.api import create_app
from foundry_local_ollama.config import load_config


def setup_logging(level: str = "INFO") -> None:
    """Setup logging configuration"""
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def main() -> None:
    """Main entry point"""
    # Load configuration
    config = load_config()

    # Setup logging
    setup_logging(config.logging.level)
    logger = logging.getLogger(__name__)

    logger.info("Starting Foundry Local Ollama...")
    logger.info(f"Server: {config.server.host}:{config.server.port}")
    logger.info(f"Foundry Local: {config.foundry_local.api_url}")

    # Create FastAPI app
    app = create_app(config)

    # Run server
    uvicorn.run(
        app,
        host=config.server.host,
        port=config.server.port,
        log_level=config.logging.level.lower(),
    )


if __name__ == "__main__":
    main()
