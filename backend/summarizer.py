"""
Summarizer Module
Uses OpenAI GPT to summarize each source
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
import openai
from openai import AsyncOpenAI

class Summarizer:
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        if self.api_key:
            try:
                self.client = AsyncOpenAI(api_key=self.api_key)
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}")
                self.client = None
        else:
            self.client = None
        
        self.summarization_prompt = """
Please summarize the following web content accurately and concisely. Focus on the main points, key findings, and important details. The summary should be:

1. Factual and based only on the provided content
2. Well-structured and easy to read
3. Between 150-300 words
4. Include the most important information

Content to summarize:
{content}

Summary:
"""
        
        self.key_points_prompt = """
Extract the key insights and main points from the following content. Return them as a bulleted list with each point being concise and informative.

Content:
{content}

Key Insights:
"""
    
    async def summarize_content(self, content: str, source_url: str = "") -> Optional[str]:
        """Summarize a single piece of content"""
        if not self.client:
            print("OpenAI client not initialized - missing API key")
            return None
        
        if not content or len(content.strip()) < 100:
            return "Content too short to summarize effectively."
        
        try:
            # Truncate content if too long (approximate token limit)
            max_content_length = 8000  # Conservative estimate
            if len(content) > max_content_length:
                content = content[:max_content_length] + "..."
            
            prompt = self.summarization_prompt.format(content=content)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert content summarizer. Your task is to create accurate, concise summaries of web content while preserving the most important information."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            summary = response.choices[0].message.content.strip()
            
            if summary and len(summary) > 50:
                return summary
            else:
                print(f"Generated summary too short for {source_url}")
                return self._fallback_summary(content)
        
        except Exception as e:
            print(f"Error summarizing content from {source_url}: {str(e)}")
            return self._fallback_summary(content)
    
    async def extract_key_points(self, content: str, source_url: str = "") -> List[str]:
        """Extract key points from content"""
        if not self.client:
            print("OpenAI client not initialized - missing API key")
            return self._fallback_key_points(content)
        
        if not content or len(content.strip()) < 100:
            return ["Content too short to extract meaningful points."]
        
        try:
            # Truncate content if needed
            max_content_length = 6000
            if len(content) > max_content_length:
                content = content[:max_content_length] + "..."
            
            prompt = self.key_points_prompt.format(content=content)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at extracting key insights from content. Return concise, informative bullet points."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.2
            )
            
            key_points_text = response.choices[0].message.content.strip()
            
            # Parse bullet points
            key_points = []
            for line in key_points_text.split('\n'):
                line = line.strip()
                if line and (line.startswith('•') or line.startswith('-') or line.startswith('*')):
                    # Remove bullet character and clean
                    point = line.lstrip('•-*').strip()
                    if point and len(point) > 10:
                        key_points.append(point)
            
            # If no bullet points found, split by newlines
            if not key_points:
                for line in key_points_text.split('\n'):
                    line = line.strip()
                    if line and len(line) > 10:
                        key_points.append(line)
            
            return key_points[:5] if key_points else self._fallback_key_points(content)
        
        except Exception as e:
            print(f"Error extracting key points from {source_url}: {str(e)}")
            return self._fallback_key_points(content)
    
    async def summarize_multiple_sources(self, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Summarize multiple sources concurrently"""
        if not self.client:
            print("OpenAI client not initialized - using fallback summaries")
            return self._fallback_multiple_summaries(sources)
        
        tasks = []
        for source in sources:
            task = self._summarize_single_source(source)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        processed_sources = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"Error processing source {i}: {str(result)}")
                # Use fallback
                processed_sources.append(self._fallback_single_summary(sources[i]))
            else:
                processed_sources.append(result)
        
        return processed_sources
    
    async def _summarize_single_source(self, source: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize a single source"""
        content = source.get("content", "")
        url = source.get("url", "")
        title = source.get("title", "")
        
        summary = await self.summarize_content(content, url)
        key_points = await self.extract_key_points(content, url)
        
        return {
            "url": url,
            "title": title,
            "summary": summary,
            "key_points": key_points,
            "content_length": len(content)
        }
    
    def _fallback_summary(self, content: str) -> str:
        """Fallback summary when AI fails"""
        if not content:
            return "No content available for summarization."
        
        # Simple extractive summary - take first few sentences
        sentences = content.split('. ')
        summary_sentences = sentences[:3]
        summary = '. '.join(summary_sentences)
        
        if len(summary) > 500:
            summary = summary[:500].rsplit(' ', 1)[0] + '...'
        
        return summary.strip() + '.' if not summary.endswith('.') else summary.strip()
    
    def _fallback_key_points(self, content: str) -> List[str]:
        """Fallback key points when AI fails"""
        if not content:
            return ["No content available for analysis."]
        
        # Simple extractive key points - find sentences with important keywords
        sentences = content.split('. ')
        key_points = []
        
        # Look for sentences with indicators of importance
        importance_indicators = ['important', 'significant', 'key', 'main', 'primary', 'major', 'crucial', 'essential']
        
        for sentence in sentences[:10]:  # Check first 10 sentences
            sentence = sentence.strip()
            if len(sentence) > 50 and any(indicator in sentence.lower() for indicator in importance_indicators):
                key_points.append(sentence)
                if len(key_points) >= 3:
                    break
        
        # If no important sentences found, take first few substantive sentences
        if not key_points:
            for sentence in sentences[:5]:
                sentence = sentence.strip()
                if len(sentence) > 50:
                    key_points.append(sentence)
        
        return key_points[:3] if key_points else ["Unable to extract key points from content."]
    
    def _fallback_multiple_summaries(self, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Fallback for multiple sources when AI fails"""
        processed_sources = []
        
        for source in sources:
            processed_sources.append(self._fallback_single_summary(source))
        
        return processed_sources
    
    def _fallback_single_summary(self, source: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback summary for single source"""
        content = source.get("content", "")
        url = source.get("url", "")
        title = source.get("title", "")
        
        summary = self._fallback_summary(content)
        key_points = self._fallback_key_points(content)
        
        return {
            "url": url,
            "title": title,
            "summary": summary,
            "key_points": key_points,
            "content_length": len(content)
        }
