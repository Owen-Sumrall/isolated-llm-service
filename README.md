# Isolated Local LLM Inference Service

A containerized, headless OpenAI-compatible inference API serving an open-weight model (**Unsloth Gemma 4 26B-A4B**) locally on Ubuntu using `llama.cpp` (Vulkan) and Docker Compose.

Built as a foundational AI Infrastructure and Forward Deployed Engineering (FDE) deployment with baseline isolation controls prior to Step 2 network/auth hardening.

## Architecture & Security Boundaries

- **Runtime Isolation:** Runs `ghcr.io/ggml-org/llama.cpp:server-vulkan` inside an isolated Docker container (`gemma4-inference`) with `--no-ui` (API-only, no web frontend).
- **Loopback-Only Binding:** Port `8080` is bound strictly to `127.0.0.1:8080`, preventing exposure on the local network or internet.
- **Least-Privilege GPU Passthrough:** Only `/dev/dri/renderD128` (discrete AMD RX 9070 XT) and host `render` group permissions are passed to the container; the integrated GPU and all other host devices remain hidden.
- **Read-Only Model Mount:** The quantized `.gguf` weight file is mounted directly as `:ro` (read-only), preventing the container from modifying weights or accessing other models in the local cache.

> **Security Note:** API key authentication, TLS, and reverse-proxy hardening are intentionally deferred to Step 2.

## Host Environment & Measured Utilization

- **OS:** Ubuntu Linux (Docker Engine + Compose)
- **GPU:** AMD Radeon RX 9070 XT (`15.92 GiB` VRAM, Vulkan `radv` backend)
- **System RAM:** `29.93 GiB`
- **Model:** `gemma-4-26B-A4B-it-UD-IQ3_XXS.gguf` (`11 GiB`, context length `8192`, `-ngl 99`)

Measured at idle after model load (`docker stats --no-stream` & `amdgpu` sysfs):

| Metric | Measured Value |
| :--- | :--- |
| **GPU VRAM Used** | `11.89 GiB / 15.92 GiB` (~74.7%) |
| **Container Memory (incl. `mmap` file cache)** | `10.92 GiB / 29.93 GiB` (36.50%) |
| **Idle CPU Utilization** | `0.00%` |
| **Generation Speed (`test_api.py`)** | `143.28 tokens/sec` |

## Repository Files

- `compose.yaml` — Declarative Docker Compose configuration for the inference container.
- `test_api.py` — Zero-dependency Python verification script using `urllib.request` and `json`.
- `README.md` — Architecture, hardware metrics, and operational runbook.

## Quickstart

Update the volume path in `compose.yaml` to point to your local `.gguf` file and match your host `render` group ID (`getent group render | cut -d: -f3`), then start the service:

~~~bash
sudo docker compose up -d
sudo docker compose ps
~~~

Inspect startup logs:

~~~bash
sudo docker compose logs -f
~~~

## Verification

### Option 1: Python Smoke Test (Standard Library Only)

~~~bash
python3 test_api.py
~~~

Verified output:

~~~text
Finish reason: stop
Response:
Running an LLM in a container provides process isolation, creating a sandbox that prevents a compromised model from directly accessing or attacking the underlying host system. Furthermore, containers allow for granular control over network exposure and resource allocation, which minimizes the attack surface and limits the potential scope of a security breach.
Speed: 143.28 tokens/sec
~~~

### Option 2: `curl` Request

~~~bash
curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma-4-26b-a4b",
    "messages": [
      {"role": "user", "content": "In two sentences, explain why running an LLM inside a container improves security."}
    ],
    "max_tokens": 1024
  }' | python3 -m json.tool
~~~
