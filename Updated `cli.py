# Assume this is the path to the file: foundry_local_ollama/cli.py

from foundry_local_ollama import manager  # Adjust import as needed

def get_foundry_manager():
    """Initialize and return the Foundry SDK manager."""
    return manager.FoundryManager()  # Replace with actual class name if different

# Rest of the file (context around line 580)
def pull(model_id):
    try:
        manager = get_foundry_manager()  # Now this should work
        model_info = manager.get_model_info(model_id)  # Example usage
        print(f"Downloading model: {model_id}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    pull("qwen2.5-0.5b")
