from mcp.server.fastmcp import FastMCP
from supabase import create_client, Client
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("Supabase RAG Search")

# Initialize Clients
supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY")
)

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@mcp.tool()
def search_equipment(query: str, limit: int = 5) -> str:
    """
    Search for equipment in the database using hybrid/vector search.
    Args:
        query: The search query (e.g. "switch with 48 ports")
        limit: Number of results to return (default 5)
    Returns:
        A formatted string with search results.
    """
    try:
        # 1. Generate Embedding
        response = openai_client.embeddings.create(
            input=query,
            model="text-embedding-3-small"
        )
        embedding = response.data[0].embedding

        # 2. Call Supabase RPC (match_equipment)
        # Note: 'match_equipment' signature generally matches (embedding, match_threshold, match_count, min_content_length, ...)
        # We will try the standard signature found in documentation/previous files
        params = {
            "query_embedding": embedding,
            "match_threshold": 0.3, # Lower threshold to get more candidates
            "match_count": limit
        }
        
        # Check if we need to pass filter
        # params["filter"] = {} 

        result = supabase.rpc("match_equipment", params).execute()

        if not result.data:
            return "No matching equipment found."

        # 3. Format Output
        formatted_results = []
        for item in result.data:
            # Adjust fields based on your actual table (content, metadata, etc.)
            content = item.get("content") or item.get("description") or str(item)
            metadata = item.get("metadata", {})
            model = metadata.get("model") if isinstance(metadata, dict) else "Unknown"
            
            formatted_results.append(f"Model: {model}\nContent: {content}\n---")

        return "\n".join(formatted_results)

    except Exception as e:
        return f"Error executing search: {str(e)}"

if __name__ == "__main__":
    mcp.run()
