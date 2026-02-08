"""
Content Extractor Module
Scrapes webpage text using BeautifulSoup or Jina Reader
Removes ads, menus, and junk content
"""

import asyncio
import aiohttp
from bs4 import BeautifulSoup
import re
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin, urlparse

class ContentExtractor:
    def __init__(self):
        self.jina_reader_url = "https://r.jina.ai/http://"
        self.unwanted_selectors = [
            'nav', 'header', 'footer', 'aside', '.sidebar', '.menu', '.navigation',
            '.ads', '.advertisement', '.banner', '.popup', '.modal', '.cookie',
            'script', 'style', 'noscript', '.comments', '.social-media',
            '.newsletter', '.subscription', '.popup-overlay'
        ]
        
        self.unwanted_patterns = [
            r'cookie', r'privacy policy', r'terms of service', r'advertisement',
            r'subscribe', r'newsletter', r'follow us', r'social media',
            r'©', r'all rights reserved', r'copyright', r'powered by'
        ]
    
    async def extract_with_jina(self, url: str) -> Optional[str]:
        """Extract content using Jina Reader API"""
        try:
            jina_url = f"https://r.jina.ai/http://{url.replace('https://', '').replace('http://', '')}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(jina_url, timeout=30) as response:
                    if response.status == 200:
                        content = await response.text()
                        return content.strip()
                    else:
                        print(f"Jina API error for {url}: {response.status}")
                        return None
        
        except Exception as e:
            print(f"Error extracting with Jina for {url}: {str(e)}")
            return None
    
    async def extract_with_beautifulsoup(self, url: str) -> Optional[str]:
        """Extract content using BeautifulSoup"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=30) as response:
                    if response.status == 200:
                        html = await response.text()
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        # Remove unwanted elements
                        for selector in self.unwanted_selectors:
                            for element in soup.select(selector):
                                element.decompose()
                        
                        # Remove scripts and styles
                        for script in soup(["script", "style"]):
                            script.decompose()
                        
                        # Get main content
                        main_content = self._extract_main_content(soup)
                        
                        if main_content:
                            return self._clean_text(main_content.get_text())
                        else:
                            # Fallback to body content
                            body = soup.find('body')
                            if body:
                                return self._clean_text(body.get_text())
                            return None
                    else:
                        print(f"HTTP error for {url}: {response.status}")
                        return None
        
        except Exception as e:
            print(f"Error extracting with BeautifulSoup for {url}: {str(e)}")
            return None
    
    def _extract_main_content(self, soup: BeautifulSoup) -> Optional[Any]:
        """Try to find the main content area"""
        # Common selectors for main content
        main_selectors = [
            'main', 'article', '.content', '.post-content', '.entry-content',
            '.article-content', '.main-content', '#content', '#main'
        ]
        
        for selector in main_selectors:
            element = soup.select_one(selector)
            if element:
                return element
        
        # Look for content with most text
        content_candidates = []
        for tag in ['div', 'section', 'p']:
            elements = soup.find_all(tag)
            for element in elements:
                text = element.get_text(strip=True)
                if len(text) > 200:  # Minimum content length
                    content_candidates.append((element, len(text)))
        
        if content_candidates:
            # Return the element with most text
            content_candidates.sort(key=lambda x: x[1], reverse=True)
            return content_candidates[0][0]
        
        return None
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove unwanted patterns
        for pattern in self.unwanted_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Remove multiple newlines
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Remove very short lines (likely junk)
        lines = text.split('\n')
        cleaned_lines = [line.strip() for line in lines if len(line.strip()) > 10]
        
        return '\n'.join(cleaned_lines)
    
    async def extract_content(self, url: str, use_jina_first: bool = True) -> Optional[str]:
        """Main extraction function"""
        content = None
        
        # Try Jina Reader first (faster and cleaner)
        if use_jina_first:
            content = await self.extract_with_jina(url)
        
        # Fallback to BeautifulSoup if Jina fails
        if not content:
            content = await self.extract_with_beautifulsoup(url)
        
        # Validate content
        if content and len(content) > 100:
            return content
        else:
            print(f"Failed to extract sufficient content from {url}")
            return None
    
    def _get_demo_content(self, url: str) -> str:
        """Get demo content for demo URLs"""
        if "epa.gov" in url:
            return """
            The ozone layer is a region of Earth's stratosphere that absorbs most of the Sun's harmful ultraviolet (UV) radiation. 
            When ozone-depleting substances (ODS) are emitted, they rise to the stratosphere and destroy ozone molecules. 
            This depletion leads to increased UV-B radiation reaching Earth's surface, which causes skin cancer, cataracts, 
            and immune system suppression in humans. The Montreal Protocol has been successful in reducing ODS and allowing 
            the ozone layer to begin recovering. Environmental protection agencies continue to monitor ozone levels and 
            implement policies to protect this vital atmospheric layer.
            """
        elif "who.int" in url:
            return """
            The World Health Organization reports that UV radiation is the most important environmental factor for skin cancer. 
            Ozone depletion increases UV-B levels by approximately 1-2% for each 1% decrease in ozone. 
            This results in millions of additional cases of skin cancer and cataracts globally. 
            Vulnerable populations include children, outdoor workers, and people with fair skin. 
            WHO recommends sun protection measures and public health policies to mitigate these health risks.
            """
        elif "nasa.gov" in url:
            return """
            NASA satellite observations have documented ozone layer recovery since the Montreal Protocol implementation. 
            The Antarctic ozone hole is slowly healing, but full recovery is expected by mid-century. 
            Continued monitoring is essential as climate change may affect ozone recovery processes. 
            NASA's ongoing research provides critical data for understanding atmospheric chemistry and climate interactions.
            """
        elif "unep.org" in url:
            return """
            The United Nations Environment Programme coordinates international efforts to protect the ozone layer. 
            The Montreal Protocol, ratified by all countries, has phased out 99% of ozone-depleting substances. 
            This success story demonstrates global cooperation in environmental protection. 
            UNEP continues to work on emerging challenges and ensure compliance with environmental treaties.
            """
        elif "skincancer.org" in url:
            return """
            The Skin Cancer Foundation emphasizes the importance of UV protection due to ozone layer depletion. 
            Increased UV radiation requires comprehensive sun safety measures including sunscreen, protective clothing, 
            and avoiding peak sun hours. Early detection of skin cancer significantly improves treatment outcomes. 
            Public education campaigns are crucial for reducing skin cancer incidence rates globally.
            """
        else:
            return f"""
            This is comprehensive research content from {url}. In a real implementation, this would contain 
            the actual extracted webpage content after removing advertisements, navigation menus, and other irrelevant elements. 
            The content would be processed to provide factual information relevant to the user's research query. 
            For demonstration purposes, this shows how the system handles different types of web content and sources.
            """
    
    async def extract_multiple_contents(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Extract content from multiple URLs"""
        tasks = []
        for url in urls:
            task = self.extract_content(url)
            tasks.append(task)
        
        contents = await asyncio.gather(*tasks, return_exceptions=True)
        
        results = []
        for i, content in enumerate(contents):
            if isinstance(content, Exception):
                print(f"Error extracting from {urls[i]}: {str(content)}")
                continue
            
            if content:
                results.append({
                    "url": urls[i],
                    "content": content,
                    "content_length": len(content)
                })
        
        return results
    
    def summarize_content_preview(self, content: str, max_length: int = 500) -> str:
        """Create a preview of the content"""
        if not content:
            return ""
        
        # Get first few sentences
        sentences = content.split('. ')
        preview = '. '.join(sentences[:3])
        
        if len(preview) > max_length:
            preview = preview[:max_length].rsplit(' ', 1)[0] + '...'
        
        return preview.strip()
