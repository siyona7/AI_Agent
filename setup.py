#!/usr/bin/env python3
"""
Setup script for Autonomous Web Research Agent
Helps users configure API keys and test the system
"""

import os
import sys
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("🚀 Autonomous Web Research Agent - Setup")
    print("=" * 50)
    print()

def get_api_key(service_name, url):
    """Get API key from user input"""
    print(f"🔑 {service_name} API Key Setup")
    print(f"   Get your API key from: {url}")
    print()
    api_key = input(f"   Enter your {service_name} API key (or press Enter to skip): ").strip()
    return api_key

def setup_environment():
    """Set up environment variables"""
    print_banner()
    
    print("This setup will help you configure the required API keys.")
    print("You need at least ONE search API key (Tavily or SerpAPI).")
    print("OpenAI API key is recommended for better summarization.")
    print()
    
    # Get API keys
    tavily_key = get_api_key("Tavily", "https://tavily.com/")
    print()
    
    serpapi_key = get_api_key("SerpAPI", "https://serpapi.com/")
    print()
    
    openai_key = get_api_key("OpenAI", "https://platform.openai.com/")
    print()
    
    # Validate at least one search key
    if not tavily_key and not serpapi_key:
        print("❌ ERROR: You must provide at least one search API key!")
        print("   Please provide either Tavily or SerpAPI key.")
        return False
    
    # Create .env file
    env_path = Path("backend/.env")
    env_content = []
    
    if tavily_key:
        env_content.append(f"TAVILY_API_KEY={tavily_key}")
        print("✅ Tavily API key configured")
    
    if serpapi_key:
        env_content.append(f"SERPAPI_KEY={serpapi_key}")
        print("✅ SerpAPI key configured")
    
    if openai_key:
        env_content.append(f"OPENAI_API_KEY={openai_key}")
        print("✅ OpenAI API key configured")
    else:
        print("⚠️  OpenAI API key not provided (will use fallback summarization)")
    
    # Write .env file
    try:
        with open(env_path, 'w') as f:
            f.write("# API Keys for External Services\n")
            f.write("# Get these keys from respective service providers\n\n")
            f.write("\n".join(env_content))
            f.write("\n\n# Server Configuration\n")
            f.write("HOST=0.0.0.0\n")
            f.write("PORT=8000\n")
            f.write("\n# CORS Settings (for production)\n")
            f.write("ALLOWED_ORIGINS=http://localhost:3000\n")
        
        print(f"\n✅ Configuration saved to {env_path}")
        return True
        
    except Exception as e:
        print(f"\n❌ Failed to save configuration: {e}")
        return False

def show_next_steps():
    """Show next steps after setup"""
    print("\n🎉 Setup Complete!")
    print("\n📋 Next Steps:")
    print("1. Start the backend server:")
    print("   cd backend")
    print("   pip install -r requirements.txt")
    print("   uvicorn main:app --reload")
    print()
    print("2. Start the frontend:")
    print("   cd frontend")
    print("   npm install")
    print("   npm start")
    print()
    print("3. Open your browser to:")
    print("   http://localhost:3000")
    print()
    print("📚 For troubleshooting, run:")
    print("   python backend/diagnose.py")
    print()
    print("🎭 To test without API keys (demo mode):")
    print("   python backend/demo_mode.py")

def main():
    """Main setup function"""
    try:
        success = setup_environment()
        if success:
            show_next_steps()
        else:
            print("\n❌ Setup failed. Please try again.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
