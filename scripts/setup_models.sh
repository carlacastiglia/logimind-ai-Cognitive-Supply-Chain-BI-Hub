#!/usr/bin/env bash
set -euo pipefail

echo "Pulling nomic-embed-text en Ollama local..."
ollama pull nomic-embed-text

echo "Pulling llama3.2:1b en Ollama local..."
ollama pull llama3.2:1b

echo "✅ Modelos listos en Ollama local."
