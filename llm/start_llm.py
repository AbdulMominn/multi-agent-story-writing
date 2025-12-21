import subprocess
import time
import warnings

import requests

def start_ollama_model(model_name="ministral-3:8b"):
    ensure_ollama_running()
    ensure_ollama_model_installed(model_name)

def ensure_ollama_running():
    try:
        # Try contacting the api
        requests.get("http://localhost:11434/api/tags", timeout=2)
        print("Ollama is running.")
        return
    except requests.exceptions.ConnectionError:
        print("Ollama is not running. Starting it now...")

    # Start the ollama service
    subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # Wait a bit to start
    for _ in range(10):
        try:
            requests.get(f"http://localhost:11434/api/tags", timeout=2)
            print("Ollama service started.")
            return
        except requests.exceptions.ConnectionError:
            time.sleep(1)
    warnings.warn("Failed to start ollama on port 11434.")

def ensure_ollama_model_installed(model_name: str):
    # Get the models list
    try:
        resp = requests.get("http://localhost:11434/api/tags")
        resp.raise_for_status()
        models = resp.json().get("models", [])
    except requests.RequestException:
        warnings.warn(f"Failed to connect to Ollama api. Please make sure the model '{model_name}' is installed and running.")
        return

    # Check if the model is installed
    installed = any(model_name.lower() == (m.get("model") or m.get("name") or "").lower()
                    for m in models)

    if not installed:
        print(f"Model '{model_name}' is not installed. Pulling from Ollama...'")

        try:
            subprocess.run(["ollama", "pull", model_name], check=True)
            print(f"Model '{model_name}' installed.")
        except subprocess.CalledProcessError:
            warnings.warn(f"Failed to pull model '{model_name}'.")
    else:
        print(f"Model '{model_name}' is already installed.")