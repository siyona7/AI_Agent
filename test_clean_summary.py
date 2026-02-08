#!/usr/bin/env python3
"""
Test script to verify clean summary output
"""

import sys
import os
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.append('.')

from synthesizer import Synthesizer

async def test_clean_summary():
    """Test the clean summary functionality"""
    
    # Sample summaries with analysis text and off-topic content
    sample_summaries = [
        {
            "summary": "Based on analysis of multiple sources, key themes include Water, Save, Life. The information from various sources converges on these main points while providing unique perspectives on different aspects of the topic. Cast & crewIMDbProAll topicsSave water Save lifeVideo201212+2mYOUR RATINGRateDocumentaryShort. Ozone layer depletion increases UV radiation.",
            "url": "https://example.com/source1",
            "title": "Source 1",
            "key_points": ["ozone depletion increases UV radiation"]
        },
        {
            "summary": "According to the sources, ozone depletion causes skin cancer and cataracts. Studies suggest that UV radiation affects human health. The research demonstrates that ozone layer protection is important for public health.",
            "url": "https://example.com/source2", 
            "title": "Source 2",
            "key_points": ["skin cancer and cataracts"]
        },
        {
            "summary": "Analysis reveals that the Montreal Protocol has been successful. The findings indicate that ozone layer is recovering. Evidence suggests that continued monitoring is essential.",
            "url": "https://example.com/source3",
            "title": "Source 3", 
            "key_points": ["Montreal Protocol success"]
        }
    ]
    
    synthesizer = Synthesizer()
    
    # Test the clean synthesis
    result = await synthesizer.synthesize_summaries(sample_summaries)
    
    print("🧪 Testing Clean Summary Output")
    print("=" * 50)
    print()
    print("📝 Original Sample Summaries:")
    for i, summary_data in enumerate(sample_summaries, 1):
        print(f"{i}. {summary_data['summary'][:100]}...")
    print()
    
    print("✨ Clean Synthesis Result:")
    synthesis = result.get("synthesis", "")
    print(synthesis)
    print()
    
    # Check if analysis text was removed
    analysis_phrases = ["Based on analysis", "According to the sources", "Analysis reveals", "The findings indicate"]
    has_analysis = any(phrase in synthesis for phrase in analysis_phrases)
    
    # Check if off-topic content was removed
    off_topic_phrases = ["Cast & crew", "IMDbPro", "Video", "Documentary", "Short", "YOUR RATING"]
    has_off_topic = any(phrase in synthesis for phrase in off_topic_phrases)
    
    print("🔍 Quality Check:")
    print(f"  ❌ Contains analysis text: {has_analysis}")
    print(f"  ❌ Contains off-topic content: {has_off_topic}")
    print(f"  ✅ Clean factual content: {not has_analysis and not has_off_topic}")
    
    return not has_analysis and not has_off_topic

if __name__ == "__main__":
    success = asyncio.run(test_clean_summary())
    print(f"\n🎯 Test Result: {'✅ PASSED' if success else '❌ FAILED'}")
