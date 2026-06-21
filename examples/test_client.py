"""Example usage of the Foundry Local Ollama server"""

import asyncio
from openai import AsyncOpenAI


async def main():
    # Initialize client pointing to our local server
    client = AsyncOpenAI(
        base_url="http://localhost:11545/v1",
        api_key="not-needed",  # Foundry Local doesn't require API key
    )

    print("=" * 60)
    print("Foundry Local Ollama - Example Usage")
    print("=" * 60)

    # List available models
    print("\n1. Listing available models...")
    models = await client.models.list()
    print(f"Found {len(models.data)} models:")
    for model in models.data:
        print(f"  - {model.id}")

    if not models.data:
        print("\nNo models available. Please ensure Foundry Local is running.")
        return

    # Use the first available model
    model_id = models.data[0].id
    print(f"\n2. Using model: {model_id}")

    # Chat completion (non-streaming)
    print("\n3. Testing chat completion (non-streaming)...")
    response = await client.chat.completions.create(
        model=model_id,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is the capital of France?"},
        ],
        temperature=0.7,
        max_tokens=100,
    )
    print(f"Response: {response.choices[0].message.content}")
    print(f"Usage: {response.usage}")

    # Chat completion (streaming)
    print("\n4. Testing chat completion (streaming)...")
    print("Response: ", end="", flush=True)
    stream = await client.chat.completions.create(
        model=model_id,
        messages=[
            {"role": "user", "content": "Count from 1 to 5."},
        ],
        stream=True,
        max_tokens=50,
    )
    async for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()

    # Text completion
    print("\n5. Testing text completion...")
    try:
        completion = await client.completions.create(
            model=model_id,
            prompt="Once upon a time",
            max_tokens=50,
        )
        print(f"Response: {completion.choices[0].text}")
    except Exception as e:
        print(f"Text completion not supported or failed: {e}")

    # Embeddings (if supported)
    print("\n6. Testing embeddings...")
    try:
        embedding = await client.embeddings.create(
            model=model_id,
            input="Hello, world!",
        )
        print(f"Embedding dimension: {len(embedding.data[0].embedding)}")
        print(f"First 5 values: {embedding.data[0].embedding[:5]}")
    except Exception as e:
        print(f"Embeddings not supported or failed: {e}")

    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
