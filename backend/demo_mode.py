"""
Demo mode for testing without API keys
Provides mock search results for testing the system
"""

import asyncio
from typing import List, Dict, Any

class DemoWebSearch:
    """Mock web search for demo purposes"""
    
    def __init__(self):
        self.demo_results = {
            "ozone layer affects humans": [
                {
                    "title": "Ozone Layer Depletion and Human Health Effects",
                    "url": "https://www.epa.gov/ozone-layer-protection",
                    "snippet": "The ozone layer protects Earth from harmful UV radiation. When depleted, it increases UV exposure, causing skin cancer, cataracts, and immune system suppression.",
                    "source": "https://www.epa.gov/ozone-layer-protection"
                },
                {
                    "title": "Health Impacts of Ozone Layer Thinning",
                    "url": "https://www.who.int/uv/health-effects/",
                    "snippet": "Increased UV radiation due to ozone depletion leads to higher rates of skin cancer, eye damage, and weakened immune systems in humans.",
                    "source": "https://www.who.int/uv/health-effects/"
                },
                {
                    "title": "Environmental Effects of Ozone Depletion",
                    "url": "https://www.nasa.gov/mission/ozone/",
                    "snippet": "NASA studies show ozone layer depletion affects human health through increased UV-B radiation, impacting DNA and cellular processes.",
                    "source": "https://www.nasa.gov/mission/ozone/"
                }
            ],
            "climate change": [
                {
                    "title": "Climate Change and Human Health",
                    "url": "https://www.cdc.gov/climatehealth/",
                    "snippet": "Climate change affects human health through extreme weather, air quality, and disease patterns.",
                    "source": "https://www.cdc.gov/climatehealth/"
                }
            ]
        }
    
    async def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Mock search that returns demo results"""
        print(f"🔍 Demo search for: {query}")
        
        # Check if we have demo results for this query
        query_lower = query.lower()
        for key, results in self.demo_results.items():
            if key in query_lower or any(word in query_lower for word in key.split()):
                print(f"✅ Found {len(results)} demo results")
                return results[:num_results]
        
        # Fallback demo results
        fallback_results = [
            {
                "title": f"Research on {query}",
                "url": "https://example.com/research",
                "snippet": f"This is a demo result for the query: {query}. In a real implementation, this would contain actual search results from the web.",
                "source": "https://example.com/research"
            }
        ]
        
        print(f"✅ Using fallback demo results")
        return fallback_results[:num_results]
    
    async def multi_query_search(self, queries: List[str], num_sources: int = 5) -> List[Dict[str, Any]]:
        """Mock multi-query search"""
        all_results = []
        seen_urls = set()
        
        for query in queries:
            results = await self.search(query, 2)
            for result in results:
                if result["url"] not in seen_urls:
                    all_results.append(result)
                    seen_urls.add(result["url"])
            
            if len(all_results) >= num_sources:
                break
        
        return all_results[:num_sources]

# Demo content extractor
class DemoContentExtractor:
    """Mock content extractor for demo"""
    
    async def extract_multiple_contents(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Mock content extraction"""
        contents = []
        
        for url in urls:
            if "epa.gov" in url:
                content = """
                The ozone layer is a region of Earth's stratosphere that absorbs most of the Sun's harmful ultraviolet (UV) radiation. 
                When ozone-depleting substances (ODS) are emitted, they rise to the stratosphere and destroy ozone molecules. 
                This depletion leads to increased UV-B radiation reaching Earth's surface, which causes skin cancer, cataracts, 
                and immune system suppression in humans. The Montreal Protocol has been successful in reducing ODS and allowing 
                the ozone layer to begin recovering.
                """
            elif "who.int" in url:
                content = """
                The World Health Organization reports that UV radiation is the most important environmental factor for skin cancer. 
                Ozone depletion increases UV-B levels by approximately 1-2% for each 1% decrease in ozone. 
                This results in millions of additional cases of skin cancer and cataracts globally. 
                Vulnerable populations include children, outdoor workers, and people with fair skin.
                """
            elif "nasa.gov" in url:
                content = """
                NASA satellite observations have documented ozone layer recovery since the Montreal Protocol implementation. 
                The Antarctic ozone hole is slowly healing, but full recovery is expected by mid-century. 
                Continued monitoring is essential as climate change may affect ozone recovery processes.
                """
            else:
                content = f"This is demo content extracted from {url}. In a real implementation, this would contain the actual webpage content after removing ads, menus, and other irrelevant elements."
            
            contents.append({
                "url": url,
                "content": content.strip(),
                "content_length": len(content)
            })
        
        return contents

async def test_demo_mode():
    """Test the demo mode"""
    print("🎭 Testing Demo Mode")
    print("=" * 30)
    
    # Test search
    searcher = DemoWebSearch()
    extractor = DemoContentExtractor()
    
    query = "ozone layer affects humans"
    results = await searcher.search(query, 3)
    
    print(f"\n📊 Search Results: {len(results)} found")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['title']}")
    
    # Test content extraction
    urls = [r["url"] for r in results]
    contents = await extractor.extract_multiple_contents(urls)
    
    print(f"\n📄 Extracted Contents: {len(contents)} sources")
    for i, content in enumerate(contents, 1):
        print(f"{i}. {content['url']} ({content['content_length']} chars)")
    
    print("\n✅ Demo mode working!")

if __name__ == "__main__":
    asyncio.run(test_demo_mode())
