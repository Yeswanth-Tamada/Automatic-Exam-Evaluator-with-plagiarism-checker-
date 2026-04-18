import requests

# OpenRouter API settings
API_KEY = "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"
MODEL = "deepseek/deepseek-chat"
BASE_URL = "https://openrouter.ai/api/v1"
TIMEOUT = 300

def test_openrouter():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Hello, how are you?"}],
        "max_tokens": 50,
        "temperature": 0.7,
    }

    try:
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        print("Response:", data["choices"][0]["message"]["content"])
    except requests.exceptions.RequestException as e:
        print("Error:", e)

if __name__ == "__main__":
    test_openrouter()