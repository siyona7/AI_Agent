#!/usr/bin/env python3
"""
Quick script to add real API keys
"""

import os
from pathlib import Path

def update_env_file():
    """Update .env file with real API keys"""
    env_path = Path("backend/.env")
    
    print("🔑 Add Your Real API Keys")
    print("=" * 40)
    print()
    
    # Get current content
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Get user's API keys
    print("Enter your actual API keys (press Enter to keep current):")
    print()
    
    tavily_key = input("Tavily API Key: ").strip()
    serpapi_key = input("SerpAPI Key: ").strip()
    openai_key = input("OpenAI API Key: ").strip()
    
    # Update content
    if tavily_key:
        content = content.replace("TAVILY_API_KEY=demo_tavily_key_for_testing", f"TAVILY_API_KEY={tavily_key}")
        print("✅ Tavily key updated")
    
    if serpapi_key:
        content = content.replace("SERPAPI_KEY=demo_serpapi_key_for_testing", f"SERPAPI_KEY={serpapi_key}")
        print("✅ SerpAPI key updated")
    
    if openai_key:
        content = content.replace("OPENAI_API_KEY=demo_openai_key_for_testing", f"OPENAI_API_KEY={openai_key}")
        print("✅ OpenAI key updated")
    
    # Write back to file
    with open(env_path, 'w') as f:
        f.write(content)
    
    print()
    print("🎉 API keys updated successfully!")
    print()
    print("📋 Next Steps:")
    print("1. Restart backend server")
    print("2. Test with real search queries")
    print("3. Enjoy full functionality!")
    
    # Show what's configured
    print()
    print("📊 Current Configuration:")
    print(f"  Tavily: {'✅ Set' if tavily_key else 'Demo'}")
    print(f"  SerpAPI: {'✅ Set' if serpapi_key else 'Demo'}")
    print(f"  OpenAI: {'✅ Set' if openai_key else 'Demo'}")

if __name__ == "__main__":
    update_env_file()
