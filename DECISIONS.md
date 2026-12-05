# Decisions

One entry per technical choice: what we chose, why, and what we rejected.

## 1. Python 3.11, plain functions, no framework
- **Why:** anyone can read it without learning a framework first.
- **Rejected:** LangChain and other agent frameworks. They add layers this pipeline doesn't need.

## 2. Images through the ComfyUI HTTP API
- **Why:** ComfyUI already runs reliably on the RX 9070 XT under Windows ROCm. The HTTP API is three calls: queue, poll, download.
- **Rejected:** diffusers. It needs a separate PyTorch ROCm install on Windows that isn't working on this machine yet.

## 3. Image model: Flux2 Klein Turbo (GGUF)
- **Why:** it already runs locally (~67 s per still), fits in 16 GB VRAM, and accepts reference images, which we need for character consistency.
- **Rejected:** SDXL. Lower prompt adherence, and consistency would need extra adapters.

## 4. Planner LLM: Ollama or Claude, chosen with one flag
- **Why:** Ollama keeps the free pipeline at $0 and fully local. Claude shows how much a stronger planner adds.
- **Rejected:** one hard-coded provider. We couldn't measure the difference.

## 5. One pydantic model for the storyboard
- **Why:** it checks the LLM's JSON in one place, and its JSON schema is passed to both Ollama and Claude for structured output.
- **Rejected:** hand-written JSON checks. More code, more bugs.

## 6. The paid side is run by hand, results copied into `benchmark/`
- **Why:** the paid service is reached through an MCP tool, not a Python API, and every paid call needs a person to approve the spend.
- **Rejected:** automating paid calls. It would spend money without a check.

## 7. Metrics: CLIP score + CLIP image similarity + blind human rating
- **Why:** one model covers both prompt fit and character consistency. A blind human rating covers what metrics miss.
- **Rejected:** a separate face-recognition model. Extra dependency for a small gain.

## 8. Tests only for pure logic
- **Why:** schema, prompt building and workflow filling are where bugs hide. GPU output is checked by eye.
- **Rejected:** GPU tests in CI. No GPU there.

## 9. No copies of the paid service's workflows or prompts
- **Why:** everything here is written from scratch. We compare against the service; we don't reproduce its material.
