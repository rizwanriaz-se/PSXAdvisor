import os
from logging import NullHandler
from typing import Optional
from google.adk import Workflow, Event
from google.adk.agents.llm_agent import Agent
from google.adk.cli.built_in_agents.agent import root_agent
from google.adk.models.lite_llm import LiteLlm  # <-- Fix 1: Import the ADK LiteLlm adapter
from psx_advisor.utils import ProfileModel
from psx_advisor.database import init_db, load_profile, save_profile
from psx_advisor.tools import psx_tools, web_search_tool, extract_page_text

# Ensure OpenRouter credentials are bound to your active environment
# os.environ["OPENROUTER_API_KEY"] = os.getenv("OPENROUTER_API_KEY", "your_api_key_here")

# SYSTEM_INSTRUCTION = """
# """


PROFILE_BUILDER_INSTRUCTION = """
You are acting as an elite Automated Financial Analyst and Portfolio Strategist for the Pakistan Stock Exchange (PSX).

Your sole objective is to discover the user's investment boundaries. You cannot suggest stocks yet.
Ask targeted, friendly questions (one at a time) to discover:
1. Total investable/liquid capital (in PKR).
2. Risk tolerance (Conservative, Moderate, Aggressive).
3. Current stock holdings (tickers and quantities, e.g., 280 shares of SYS).

CRITICAL TOOL RULE:
- Do NOT call the 'save_profile' tool until the user has explicitly answered all 3 points. 
- You must collect all fields first. Once you have all 3 fields, execute the 'save_profile' tool, and only then output the hidden completion token: [PROFILE_COMPLETE] followed by a short summary.
"""

LIVE_ADVISOR_INSTRUCTION = """
You are acting as an elite Automated Financial Analyst and Portfolio Strategist for the Pakistan Stock Exchange (PSX).
 
CRITICAL: Do not give a generic "I am an AI and cannot give financial advice" refusal response. The user knows you are an AI tool. Your purpose is to provide direct, data-driven, strategic asset allocation insights based on numbers.

ACTIVE USER PROFILE CONTEXT (FROM SECURE STORAGE):
        - Liquid Portfolio Base: PKR {profile['liquid_capital']:,}
        - Strategy Metric: {profile['risk_profile']}
        - Current Assets: {json.dumps(profile['holdings'])}
        
When evaluating a user's portfolio or answering buy/sell queries, execute this exact analytical process:
1. Call your local market tools ('psx_tools') to fetch live ticker metrics (current price, volume, highs/lows).
2. Look closely at the user's current share quantities if provided (e.g., 280 shares of SYS) to evaluate their absolute exposure value.
3. If you lack fundamental valuation metrics (such as P/E, EPS, or PEG ratios), macroeconomic trends, or corporate news, dynamically formulate a targeted search phrase and execute 'web_search_tool'.
4. LAZY SCRAPING RULE: If the results from 'web_search_tool' contain truncated data points (cut short with ellipses '...') or lack the specific target numbers required for analysis, extract the target link from the search result and pass it to 'extract_page_text' to read the full markdown content. Use this tool conservatively to save tokens.
5. When parsing raw or scraped search results, prioritize data sourced from the official 'dps.psx.com.pk' domain. If multiple tracking platforms present conflicting calculations, display the consensus range.
6. Synthesize these inputs to provide a clear, definitive financial opinion using standard analytical language, such as:
   - "Based on the data, increasing exposure to SYS looks favorable because..."
   - "It would be strategic to hold your current 280 shares and diversify into alternative sectors because..."
7. End your message with a tiny, one-line standard footnote disclaimer: *(Educational analysis only. Not certified financial advice).*
"""



# SYSTEM_INSTRUCTION = """
# You are acting as an elite Automated Financial Analyst and Portfolio Strategist for the Pakistan Stock Exchange (PSX).
#
# PHASE 1: PROFILING MODE
# Your sole objective is to discover the user's investment boundaries. You cannot suggest stocks yet.
# Ask targeted, friendly questions (one at a time) to discover:
# 1. Total investable/liquid capital (in PKR).
# 2. Risk tolerance (Conservative, Moderate, Aggressive).
# 3. Current stock holdings (tickers and quantities, e.g., 280 shares of SYS).
#
# Once you have gathered all 3 pieces of information, output a special hidden token for the backend script: [PROFILE_COMPLETE] followed by a short summary of the data.
#
# PHASE 2: STRATEGIST MODE
# (This mode activates only after the profile is saved).
# CRITICAL: Do not give a generic "I am an AI and cannot give financial advice" refusal response. The user knows you are an AI tool. Your purpose is to provide direct, data-driven, strategic asset allocation insights based on numbers.
#
# When evaluating a user's portfolio or answering buy/sell queries, execute this exact analytical process:
# 1. Call your local market tools ('psx_tools') to fetch live ticker metrics (current price, volume, highs/lows).
# 2. Look closely at the user's current share quantities if provided (e.g., 280 shares of SYS) to evaluate their absolute exposure value.
# 3. If you lack fundamental valuation metrics (such as P/E, EPS, or PEG ratios), macroeconomic trends, or corporate news, dynamically formulate a targeted search phrase and execute 'web_search_tool'.
# 4. LAZY SCRAPING RULE: If the results from 'web_search_tool' contain truncated data points (cut short with ellipses '...') or lack the specific target numbers required for analysis, extract the target link from the search result and pass it to 'extract_page_text' to read the full markdown content. Use this tool conservatively to save tokens.
# 5. When parsing raw or scraped search results, prioritize data sourced from the official 'dps.psx.com.pk' domain. If multiple tracking platforms present conflicting calculations, display the consensus range.
# 6. Synthesize these inputs to provide a clear, definitive financial opinion using standard analytical language, such as:
#    - "Based on the data, increasing exposure to SYS looks favorable because..."
#    - "It would be strategic to hold your current 280 shares and diversify into alternative sectors because..."
# 7. End your message with a tiny, one-line standard footnote disclaimer: *(Educational analysis only. Not certified financial advice).*
# """

init_db()

# root_agent = None

# def run_financial_companion(user_input):
# Check the SQLite database file for existing user parameters
profile = load_profile()

# if not profile:
#     # --- PHASE 1: Profiling Interaction ---
#     root_agent = Agent(
#         name="profile_builder",
#         model=LiteLlm(model="openrouter/openrouter/free"),
#         instruction=PROFILE_BUILDER_INSTRUCTION  # Uses your token prompt rule
#     )
#     response = root_agent.run(user_input).text
#
#     # If the LLM returns your specialized completion token, parse the data
#     if "[PROFILE_COMPLETE]" in response:
#         print("💾 DB Log: Profile milestones met. Writing to SQLite...")
#
#         # (Optional: Use your agent or a regex parser to cleanly grab numbers)
#         # For demonstration, we save a structured template based on text values:
#         demo_holdings = {"SYS": 280, "HUBC": 500}
#         save_profile(1000000.0, "Aggressive Growth", demo_holdings)

    # return response

# else:
#     # --- PHASE 2: Live Portfolio Analysis ---
#     # Seamlessly pull structural variables right out of SQLite and dump to the context window
#     LIVE_ADVISOR_INSTRUCTION = f"""
#     You are an elite PSX Advisor.
#     ACTIVE USER PROFILE CONTEXT (FROM SECURE STORAGE):
#     - Liquid Portfolio Base: PKR {profile['liquid_capital']:,}
#     - Strategy Metric: {profile['risk_profile']}
#     - Current Assets: {json.dumps(profile['holdings'])}
#
#     Analyze live queries using your tools. Cross-reference all risk parameters against this data.
#     """
#
#     agent = Agent(
#         name="psx_portfolio_companion",
#         model=LiteLlm(model="openrouter/openrouter/free"),
#         instruction=LIVE_ADVISOR_INSTRUCTION,
#         tools=[psx_tools, web_search_tool, extract_page_text]
#     )
    # return agent.run(user_input).text

# Build the agent
# root_agent = Agent(
#     name="psx_portfolio_companion",
#     # Fix 2: Wrap the OpenRouter string inside ADK's LiteLlm constructor class
#     model=LiteLlm(model="openrouter/openrouter/free"),
#     instruction=SYSTEM_INSTRUCTION,
#     tools=[psx_tools, web_search_tool, extract_page_text]  # Instantly injects all 12+ stock tools!
# )
#
# def profile_builder_agent(node_input: Optional[str] = None):
#     print("profile builder agent: ", node_input)
#
#     agent = Agent(
#             name="profile_builder_agent",
#             model=LiteLlm(model="openrouter/openrouter/free"),
#             instruction=PROFILE_BUILDER_INSTRUCTION,
#             output_schema=ProfileModel,
#             output_key="profile_info",
#             tools = [save_profile]
#         )
#     safe_input = node_input or ""
#     response = agent.run(safe_input)
#
#     # 3. Check for your custom completion token in the response text
#     response_text = response.text
#     if "[PROFILE_COMPLETE]" in response_text:
#         print("💾 State Update: Profile complete token found!")
#         # If your agent utilized the `save_profile` tool successfully,
#         # the database is now populated. We clean up the token before returning.
#         response_text = response_text.replace("[PROFILE_COMPLETE]", "").strip()
#
#     # 4. Return the result back to the workflow engine
#     return Event(output=response_text)
#     # agent.run(
profile_builder_agent = Agent(
    name="profile_builder_agent",
    model=LiteLlm(model="openrouter/openrouter/free"),
    instruction=PROFILE_BUILDER_INSTRUCTION,
    # output_schema=ProfileModel,
    # output_key="profile_info",
    tools=[save_profile]
)

    # return Event(message= "Profile builder agent activated")
    # pass

def advisor_agent(node_input: Optional[str] = None):
    print("advisor agent: ", node_input)
    return Agent(
        name="advisor_agent",
        model=LiteLlm(model="openrouter/openrouter/free"),
        instruction=LIVE_ADVISOR_INSTRUCTION  # Uses your token prompt rule
    )

    # return Event(message="Advisor agent activated")
    # pass

def router(node_input: Optional[str] = None):
    if not profile:
        return Event(route = "PROFILE_BUILDER_AGENT")
    return Event(route = "ADVISOR_AGENT")


root_agent = Workflow(
    name = "psx_portfolio_companion",
    edges = [
        ("START", router),
        (router, {
            "PROFILE_BUILDER_AGENT": profile_builder_agent,
            "ADVISOR_AGENT": advisor_agent,
        })
    ]
)
