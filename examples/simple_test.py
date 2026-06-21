"""Simple test script using requests library"""

import requests
import json


def test_health():
    """Test health endpoint"""
    print("Testing /health endpoint...")
    response = requests.get("http://localhost:11545/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()


def test_list_models():
    """Test listing models"""
    print("Testing /v1/models endpoint...")
    response = requests.get("http://localhost:11545/v1/models")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {len(data['data'])} models:")
    for model in data["data"]:
        print(f"  - {model['id']}")
    print()
    return data["data"]


def test_chat_completion(model_id):
    """Test chat completion"""
    print(f"Testing chat completion with model: {model_id}...")
    response = requests.post(
        "http://localhost:11545/v1/chat/completions",
        json={
            "model": model_id,
            "messages": [
                {"role": "user", "content": "Hello! What is 2+2?"}
            ],
            "temperature": 0.7,
            "max_tokens": 100,
        },
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {data['choices'][0]['message']['content']}")
        print(f"Usage: {data['usage']}")
    else:
        print(f"Error: {response.text}")
    print()


def test_chat_completion_streaming(model_id):
    """Test streaming chat completion"""
    print(f"Testing streaming chat completion with model: {model_id}...")
    response = requests.post(
        "http://localhost:11545/v1/chat/completions",
        json={
            "model": model_id,
            "messages": [
                {"role": "user", "content": "Count from 1 to 3."}
            ],
            "stream": True,
            "max_tokens": 50,
        },
        stream=True,
    )

    print(f"Status: {response.status_code}")
    print("Streaming response: ", end="", flush=True)

    for line in response.iter_lines():
        if line:
            line_str = line.decode("utf-8")
            if line_str.startswith("data: "):
                data_str = line_str[6:]
                if data_str == "[DONE]":
                    break
                try:
                    chunk = json.loads(data_str)
                    if chunk["choices"][0]["delta"].get("content"):
                        print(chunk["choices"][0]["delta"]["content"], end="", flush=True)
                except json.JSONDecodeError:
                    pass
    print("\n")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Foundry Local Ollama - Simple Tests")
    print("=" * 60)
    print()

    try:
        # Test health
        test_health()

        # Test models
        models = test_list_models()

        if models:
            model_id = models[0]["id"]

            # Test chat completion
            test_chat_completion(model_id)

            # Test streaming
            test_chat_completion_streaming(model_id)
        else:
            print("No models available to test with.")

        print("=" * 60)
        print("Tests completed!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to server at http://localhost:11545")
        print("Make sure the server is running: python main.py")
    except Exception as e:
        print(f"ERROR: {e}")


if __name__ == "__main__":
    main()
