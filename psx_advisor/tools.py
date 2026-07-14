import asyncio

from dotenv import load_dotenv
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams, StdioConnectionParams
from mcp import stdio_server, StdioServerParameters
# from google.adk.tools import tool
import os
import requests


load_dotenv()


# http_connection = StreamableHTTPConnectionParams(url="http://127.0.0.1:8000/mcp")
# stdio_connection = StdioConnectionParams()

server_config = StdioServerParameters(
    command="node",
    args=["/home/rizwanriaz/Desktop/PSXAdvisor/psx-mcp-claude/index.js"],
    # env={**os.environ}  # Optional: forwards active terminal environment strings
)

def extract_page_text(url: str) -> str:
    """
    Extracts clean text and markdown data tables from a specific website link.
    Use this if a search snippet is truncated with '...' and you need the full data.
    Args:
        url: The exact link to read (e.g., 'https://sarmaaya.pk/stocks/SYS').
    """
    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        return "Error: SERPER_API_KEY environment variable is missing."

    # Using Serper's dedicated markdown extraction endpoint
    scrape_url = "https://scrape.serper.dev"
    headers = {
        'X-API-KEY': api_key,
        'Content-Type': 'application/json'
    }
    payload = {"url": url}

    try:
        response = requests.post(scrape_url, json=payload, headers=headers, timeout=10)
        # Serper returns a clean "text" key containing pure markdown strings
        page_data = response.json()
        clean_markdown = page_data.get("text", "")

        if not clean_markdown:
            return "Could not extract readable text from this webpage."

        # Protect your context: slice the result to just the first 2,500 characters
        # This gives the LLM the main financial summary tables without extra fluff
        return clean_markdown[:2500]

    except Exception as e:
        return f"Scraping link failed: {str(e)}"

def web_search_tool(query: str) -> str:
    """
    Searches the live web via Google to fetch real-time financial news,
    macroeconomic updates, macro data, stock valuations (P/E, PEG ratios),
    or company announcements that are missing from local stock tools.
    Args:
        query: The raw search string to look up on Google (e.g., 'SYS dividend history 2026' or 'PSX IT sector average PE ratio').
    """
    print(query)
    api_key = os.getenv("SERPER_API_KEY")
    print(api_key)

    if not api_key:
        return "Error: SERPER_API_KEY environment variable is not configured."
    url = "https://google.serper.dev/search"
    # Notice we pass the dynamic query and filter results to Pakistan for accuracy
    params = {
        "q": query,
        "gl": "pk",
        "apiKey": api_key
    }

    try:
        response = requests.get(url, params=params)
        print(response)
        data = response.json()

        snippets = []
        if "organic" in data:
            for result in data["organic"]:
                snippets.append(
                    f"Title: {result.get('title')}\nSource: {result.get('link')}\nSnippet: {result.get('snippet')}\n")
        print("\n---\n".join(snippets) if snippets else "No relevant web results found.")
        return "\n---\n".join(snippets) if snippets else "No relevant web results found."
    except Exception as e:
        return f"Web search failed: {str(e)}"




# psx_tools_rev_bukhari = McpToolset(connection_params=http_connection)
stdio_connection = StdioConnectionParams(server_params=server_config)

psx_tools = McpToolset(connection_params=stdio_connection)

# async def main():
#     # Initialize connection parameters
#
#     print("🔄 Fetching tools from local MCP server...")
#     # Await and capture the returned tools
#     tools = await psx_tools_rev_bukhari.get_tools()
#
#     print(f"✅ Successfully found {len(tools)} tools!")
#     for tool in tools:
#         # Assuming the tool object has a name attribute or representation
#         print(f" - Tool Name: {getattr(tool, 'name', tool)}")


if __name__ == "__main__":
    # asyncio.run(main())
    web_search_tool("What is latest systems limited peg ratio psx?")
