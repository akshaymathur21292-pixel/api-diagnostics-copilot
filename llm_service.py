
import os
import requests


OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434"
)

MODEL_NAME = os.getenv(
    "LLM_MODEL",
    "qwen3:8b"
)


def generate_response(prompt):

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.2,
            "num_ctx": 4096,
            "num_predict": 1024
        }
    }

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    result = response.json()

    return {
        "answer": result["response"],
        "model": result["model"],
        "input_tokens": result.get(
            "prompt_eval_count", 0
        ),
        "output_tokens": result.get(
            "eval_count", 0
        ),
        "latency_seconds": round(
            result.get("total_duration", 0) / 1e9,
            2
        )
    }


if __name__ == "__main__":

    result = generate_response(
        "Explain webhook idempotency in three sentences."
    )

    for key, value in result.items():
        print(f"{key}: {value}")
