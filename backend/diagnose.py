#!/usr/bin/env python3
"""
Diagnostic script to check API setup and test search functionality
"""

import os
import asyncio
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.append('.')

from query_processor import QueryProcessor
from web_search import WebSearch

async def diagnose_system():
    """Diagnose system configuration and test basic functionality"""
    
    print("🔍 Autonomous Web Research Agent - System Diagnosis")
    print("=" * 50)
    
    # Check environment variables
    print("\n📋 Environment Variables:")
    tavily_key = os.getenv("TAVILY_API_KEY")
    serpapi_key = os.getenv("SERPAPI_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    # Check for demo keys
    is_demo_tavily = tavily_key == "demo_tavily_key_for_testing"
    is_demo_serpapi = serpapi_key == "demo_serpapi_key_for_testing"
    is_demo_openai = openai_key == "demo_openai_key_for_testing"
    
    print(f"  TAVILY_API_KEY: {'✅ Demo Mode' if is_demo_tavily else '✅ Set' if tavily_key else '❌ Missing'}")
    print(f"  SERPAPI_KEY: {'✅ Demo Mode' if is_demo_serpapi else '✅ Set' if serpapi_key else '❌ Missing'}")
    print(f"  OPENAI_API_KEY: {'✅ Demo Mode' if is_demo_openai else '✅ Set' if openai_key else '❌ Missing'}")
    
    has_search_key = tavily_key or serpapi_key
    if not has_search_key:
        print("\n❌ ERROR: No search API key found!")
        print("Please set either TAVILY_API_KEY or SERPAPI_KEY in your .env file")
        return False
    
    if not openai_key:
        print("\n⚠️  WARNING: OPENAI_API_KEY not set")
        print("Summarization will use fallback methods")
    
    # Test query processing
    print("\n🧠 Testing Query Processing:")
    processor = QueryProcessor()
    test_query = "ozone layer affect on humans"
    
    try:
        processed = processor.process_query(test_query)
        print(f"  Original: {processed['original_query']}")
        print(f"  Refined: {processed['refined_query']}")
        print(f"  Keywords: {processed['keywords']}")
        print(f"  Expanded queries: {len(processed['expanded_queries'])} generated")
        for i, query in enumerate(processed['expanded_queries'][:3], 1):
            print(f"    {i}. {query}")
        print("  ✅ Query processing works")
    except Exception as e:
        print(f"  ❌ Query processing failed: {e}")
        return False
    
    # Test web search
    print("\n🌐 Testing Web Search:")
    search_provider = "tavily" if tavily_key else "serpapi"
    searcher = WebSearch(provider=search_provider)
    
    try:
        print(f"  Testing with {search_provider} API...")
        results = await searcher.search(test_query, 3)
        
        if results:
            print(f"  ✅ Found {len(results)} results")
            for i, result in enumerate(results[:2], 1):
                print(f"    {i}. {result.get('title', 'No title')[:50]}...")
                print(f"       URL: {result.get('url', 'No URL')}")
        else:
            print("  ❌ No results found")
            print("  This could be due to:")
            print("    - Invalid API key")
            print("    - API quota exceeded")
            print("    - Network issues")
            print("    - Query too specific")
            return False
            
    except Exception as e:
        print(f"  ❌ Search failed: {e}")
        return False
    
    print("\n✅ System diagnosis complete!")
    print("If all tests passed, the system should work correctly.")
    return True

if __name__ == "__main__":
    asyncio.run(diagnose_system())
