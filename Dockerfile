FROM ghcr.io/coleam00/mcp-crawl4ai-rag:main

# The base image already has the code and dependencies.
# We just need to ensure requirements are met and the port is exposed.
EXPOSE 8000

# The start command is defined in railway.json or here.
# CMD ["python", "src/crawl4ai_mcp.py"]
