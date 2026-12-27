import json
import urllib.request

URL = "http://127.0.0.1:8080/v1/chat/completions"

payload = {
    "model": "gemma-4-26b-a4b",
    "messages": [
        {
            "role": "user",
            "content": "In two sentences, explain why running an LLM inside a container improves security.",
        }
    ],
    "max_tokens": 1024,
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(
    URL,
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST",
)

with urllib.request.urlopen(req, timeout=60) as response:
    result = json.loads(response.read().decode("utf-8"))

choice = result["choices"][0]
print("Finish reason:", choice["finish_reason"])
print("Response:\n" + choice["message"]["content"])
print(f"Speed: {result['timings']['predicted_per_second']:.2f} tokens/sec")
