"""
Web Search Module
Performs real web search using Tavily API or SerpAPI
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
import aiohttp
import json

class WebSearch:
    def __init__(self, api_key: str = None, provider: str = "tavily"):
        self.api_key = api_key or os.getenv("TAVILY_API_KEY") or os.getenv("SERPAPI_KEY")
        self.provider = provider.lower()
        self.base_urls = {
            "tavily": "https://api.tavily.com/search",
            "serpapi": "https://serpapi.com/search"
        }
    
    async def search_tavily(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Search using Tavily API"""
        if not self.api_key:
            raise ValueError("Tavily API key is required")
        
        url = self.base_urls["tavily"]
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "query": query,
            "search_depth": "basic",
            "include_answer": False,
            "include_raw_content": False,
            "max_results": num_results,
            "include_domains": None,
            "exclude_domains": None
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []
                        
                        for result in data.get("results", []):
                            results.append({
                                "title": result.get("title", ""),
                                "url": result.get("url", ""),
                                "snippet": result.get("content", ""),
                                "source": result.get("url", "")
                            })
                        
                        return results
                    else:
                        error_text = await response.text()
                        raise Exception(f"Tavily API error: {response.status} - {error_text}")
        
        except Exception as e:
            print(f"Error in Tavily search: {str(e)}")
            return []
    
    async def search_serpapi(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Search using SerpAPI"""
        if not self.api_key:
            raise ValueError("SerpAPI key is required")
        
        url = self.base_urls["serpapi"]
        params = {
            "api_key": self.api_key,
            "engine": "google",
            "q": query,
            "num": num_results,
            "hl": "en",
            "gl": "us"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []
                        
                        for result in data.get("organic_results", []):
                            results.append({
                                "title": result.get("title", ""),
                                "url": result.get("link", ""),
                                "snippet": result.get("snippet", ""),
                                "source": result.get("link", "")
                            })
                        
                        return results
                    else:
                        error_text = await response.text()
                        raise Exception(f"SerpAPI error: {response.status} - {error_text}")
        
        except Exception as e:
            print(f"Error in SerpAPI search: {str(e)}")
            return []
    
    async def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Main search function that routes to the appropriate provider"""
        try:
            if self.provider == "tavily":
                return await self.search_tavily(query, num_results)
            elif self.provider == "serpapi":
                return await self.search_serpapi(query, num_results)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        
        except Exception as e:
            print(f"Search error with {self.provider}: {str(e)}")
            
            # Provide more specific error messages
            if "401" in str(e) or "Unauthorized" in str(e):
                raise Exception(f"Invalid API key for {self.provider}. Please check your API configuration.")
            elif "429" in str(e) or "quota" in str(e).lower():
                raise Exception(f"API quota exceeded for {self.provider}. Please check your billing or try again later.")
            elif "timeout" in str(e).lower():
                raise Exception(f"Request timeout. Please check your internet connection and try again.")
            else:
                # Fallback to alternative provider if available
                if self.provider == "tavily" and os.getenv("SERPAPI_KEY"):
                    print(f"Falling back to SerpAPI...")
                    self.provider = "serpapi"
                    self.api_key = os.getenv("SERPAPI_KEY")
                    return await self.search(query, num_results)
                elif self.provider == "serpapi" and os.getenv("TAVILY_API_KEY"):
                    print(f"Falling back to Tavily...")
                    self.provider = "tavily"
                    self.api_key = os.getenv("TAVILY_API_KEY")
                    return await self.search(query, num_results)
                else:
                    raise Exception(f"Search failed: {str(e)}. No fallback provider available.")
    
    async def multi_query_search(self, queries: List[str], num_sources: int = 5) -> List[Dict[str, Any]]:
        """Search multiple queries and combine results"""
        all_results = []
        seen_urls = set()
        
        # Distribute results across queries
        results_per_query = max(1, num_sources // len(queries))
        
        for query in queries:
            results = await self.search(query, results_per_query)
            
            for result in results:
                if result["url"] not in seen_urls:
                    all_results.append(result)
                    seen_urls.add(result["url"])
            
            # Stop if we have enough results
            if len(all_results) >= num_sources:
                break
        
        return all_results[:num_sources]
    
    def _get_demo_results(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Get demo results for testing"""
        query_lower = query.lower()
        
        # Demo results for common queries
        demo_data = {
            "ozone layer": [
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
                },
                {
                    "title": "Montreal Protocol Success in Ozone Recovery",
                    "url": "https://www.unep.org/ozone/montreal-protocol",
                    "snippet": "The Montreal Protocol has successfully reduced ozone-depleting substances, allowing the ozone layer to begin recovering.",
                    "source": "https://www.unep.org/ozone/montreal-protocol"
                },
                {
                    "title": "UV Radiation and Skin Cancer Prevention",
                    "url": "https://www.skincancer.org/uv-radiation/",
                    "snippet": "Increased UV radiation from ozone depletion requires enhanced sun protection measures to prevent skin cancer.",
                    "source": "https://www.skincancer.org/uv-radiation/"
                }
            ],
            "climate change": [
                {
                    "title": "Climate Change and Human Health",
                    "url": "https://www.cdc.gov/climatehealth/",
                    "snippet": "Climate change affects human health through extreme weather, air quality, and disease patterns.",
                    "source": "https://www.cdc.gov/climatehealth/"
                },
                {
                    "title": "IPCC Report on Climate Change Impacts",
                    "url": "https://www.ipcc.ch/report/ar6/",
                    "snippet": "The latest IPCC report details comprehensive impacts of climate change on human health and ecosystems.",
                    "source": "https://www.ipcc.ch/report/ar6/"
                }
            ],
            "renewable energy": [
                {
                    "title": "Renewable Energy Developments in 2024",
                    "url": "https://www.irena.org/publications/",
                    "snippet": "IRENA reports record growth in renewable energy capacity, with solar and wind leading the expansion.",
                    "source": "https://www.irena.org/publications/"
                }
            ]
        }
        
        # Find matching demo results
        results = []
        for key, data in demo_data.items():
            if key in query_lower:
                results.extend(data)
                break
        
        # If no specific demo data, create generic results
        if not results:
            for i in range(min(num_results, 3)):
                results.append({
                    "title": f"Research on {query.title()} - Study {i+1}",
                    "url": f"https://example.com/research-{i+1}",
                    "snippet": f"This is a comprehensive research article about {query}, covering key aspects and latest findings in the field.",
                    "source": f"https://example.com/research-{i+1}"
                })
        
        return results[:num_results]
    
    def validate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and filter search results"""
        valid_results = []
        
        for result in results:
            # Check required fields
            if not all(key in result for key in ["title", "url", "snippet"]):
                continue
            
            # Check URL validity and fix common issues
            url = result["url"]
            if not url.startswith(("http://", "https://")):
                # Try to fix URL
                if url.startswith("//"):
                    url = "https:" + url
                elif url.startswith("/"):
                    url = "https://example.com" + url
                else:
                    url = "https://" + url
                result["url"] = url
            
            # Check for redirects and 404 issues
            if self._is_valid_url(url):
                # Check if URL might be a redirect
                final_url = self._resolve_redirects(url)
                if final_url and final_url != url:
                    result["url"] = final_url
                    result["original_url"] = url  # Keep original for reference
                
                # Check for common spam/bad domains
                bad_domains = ["ads.", "spam.", "fake.", "test.", "redirect."]
                if not any(bad in url.lower() for bad in bad_domains):
                    # Check content length
                    snippet = result.get("snippet", "")
                    if len(snippet) >= 50:
                        valid_results.append(result)
            else:
                print(f"Filtered invalid URL: {url}")
        
        return valid_results
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return bool(parsed.netloc and parsed.scheme)
        except:
            return False
    
    def _resolve_redirects(self, url: str) -> str:
        """Resolve potential redirects (simplified version)"""
        # In a real implementation, this would follow redirects
        # For now, just clean up common redirect patterns
        if "redirect" in url.lower() or "r." in url.lower():
            return None  # Skip obvious redirects
        
        # Remove common tracking parameters
        if "?" in url:
            base_url = url.split("?")[0]
            # Remove common redirect paths
            if any(path in base_url.lower() for path in ["/redirect", "/r/", "/goto", "/jump"]):
                return None
        
        return url
