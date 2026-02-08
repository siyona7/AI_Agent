"""
Synthesizer Module
Combines summaries into one coherent understanding
"""

import asyncio
from typing import List, Dict, Any, Optional
import re
from collections import Counter

class Synthesizer:
    def __init__(self):
        self.synthesis_prompt = """
Please synthesize the following multiple source summaries into a comprehensive, coherent understanding of the topic. Your synthesis should:

1. Integrate information from all sources
2. Identify common themes and patterns
3. Highlight unique insights from different sources
4. Resolve any contradictions
5. Create a unified, well-structured summary
6. Be between 300-500 words

Source Summaries:
{summaries}

Synthesis:
"""
        
        self.insights_prompt = """
Based on the synthesized information from multiple sources, extract the most important key insights. These should be:

1. The most significant findings
2. Actionable insights where applicable
3. Important trends or patterns
4. Critical takeaways
5. Future implications

Synthesized Content:
{synthesis}

Key Insights:
"""
    
    async def synthesize_summaries(self, summarized_sources: List[Dict[str, Any]], use_openai: bool = False, openai_client=None) -> Dict[str, Any]:
        """Synthesize multiple source summaries"""
        if not summarized_sources:
            return {
                "synthesis": "No sources available for synthesis.",
                "key_insights": ["No insights available."],
                "common_themes": [],
                "unique_contributions": []
            }
        
        # Extract summaries and metadata
        summaries = []
        sources_info = []
        
        for source in summarized_sources:
            summary = source.get("summary", "")
            if summary and len(summary) > 50:
                summaries.append(summary)
                sources_info.append({
                    "url": source.get("url", ""),
                    "title": source.get("title", ""),
                    "key_points": source.get("key_points", [])
                })
        
        if not summaries:
            return {
                "synthesis": "No valid summaries available for synthesis.",
                "key_insights": ["No insights available."],
                "common_themes": [],
                "unique_contributions": []
            }
        
        # Perform synthesis
        if use_openai and openai_client:
            synthesis_result = await self._ai_synthesis(summaries, sources_info, openai_client)
        else:
            synthesis_result = self._rule_based_synthesis(summaries, sources_info)
        
        return synthesis_result
    
    async def _ai_synthesis(self, summaries: List[str], sources_info: List[Dict], openai_client) -> Dict[str, Any]:
        """Use AI to synthesize summaries"""
        try:
            # Combine summaries for the prompt
            combined_summaries = "\n\n".join([f"Source {i+1}: {summary}" for i, summary in enumerate(summaries)])
            
            prompt = self.synthesis_prompt.format(summaries=combined_summaries)
            
            response = await openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at synthesizing information from multiple sources to create comprehensive, coherent understanding."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            synthesis = response.choices[0].message.content.strip()
            
            # Extract key insights
            insights_prompt = self.insights_prompt.format(synthesis=synthesis)
            
            insights_response = await openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at extracting the most important insights from synthesized information."},
                    {"role": "user", "content": insights_prompt}
                ],
                max_tokens=400,
                temperature=0.2
            )
            
            insights_text = insights_response.choices[0].message.content.strip()
            key_insights = self._parse_insights(insights_text)
            
            # Analyze themes and contributions
            common_themes = self._extract_common_themes(summaries)
            unique_contributions = self._identify_unique_contributions(summaries, sources_info)
            
            return {
                "synthesis": synthesis,
                "key_insights": key_insights,
                "common_themes": common_themes,
                "unique_contributions": unique_contributions
            }
        
        except Exception as e:
            print(f"Error in AI synthesis: {str(e)}")
            return self._rule_based_synthesis(summaries, sources_info)
    
    def _rule_based_synthesis(self, summaries: List[str], sources_info: List[Dict]) -> Dict[str, Any]:
        """Rule-based synthesis without AI"""
        try:
            # Extract common themes
            common_themes = self._extract_common_themes(summaries)
            
            # Identify unique contributions
            unique_contributions = self._identify_unique_contributions(summaries, sources_info)
            
            # Create synthesis
            synthesis = self._create_synthesis_text(summaries, common_themes, unique_contributions)
            
            # Generate key insights
            key_insights = self._generate_key_insights(summaries, common_themes, unique_contributions)
            
            return {
                "synthesis": synthesis,
                "key_insights": key_insights,
                "common_themes": common_themes,
                "unique_contributions": unique_contributions
            }
        
        except Exception as e:
            print(f"Error in rule-based synthesis: {str(e)}")
            return {
                "synthesis": "Error occurred during synthesis.",
                "key_insights": ["Unable to generate insights due to synthesis error."],
                "common_themes": [],
                "unique_contributions": []
            }
    
    def _extract_common_themes(self, summaries: List[str]) -> List[str]:
        """Extract common themes across summaries"""
        # Simple keyword-based theme extraction
        all_words = []
        for summary in summaries:
            words = re.findall(r'\b\w+\b', summary.lower())
            # Filter out common words
            filtered_words = [word for word in words if len(word) > 3 and word not in 
                            {'the', 'and', 'for', 'are', 'with', 'this', 'that', 'from', 'they', 'have', 'been', 'has', 'had', 'was', 'were', 'will', 'would', 'could', 'should'}]
            all_words.extend(filtered_words)
        
        # Count word frequencies
        word_counts = Counter(all_words)
        
        # Extract top themes
        themes = []
        for word, count in word_counts.most_common(10):
            if count >= 2:  # Must appear in at least 2 summaries
                themes.append(word.capitalize())
        
        return themes[:5]  # Return top 5 themes
    
    def _identify_unique_contributions(self, summaries: List[str], sources_info: List[Dict]) -> List[Dict[str, str]]:
        """Identify unique contributions from each source"""
        unique_contributions = []
        
        for i, (summary, source_info) in enumerate(zip(summaries, sources_info)):
            # Extract key points from this source
            key_points = source_info.get("key_points", [])
            
            if key_points:
                unique_contributions.append({
                    "source": source_info.get("title", f"Source {i+1}"),
                    "url": source_info.get("url", ""),
                    "contribution": key_points[0] if key_points else "No specific contribution identified."
                })
            else:
                # Fallback to first sentence of summary
                sentences = summary.split('. ')
                if sentences:
                    unique_contributions.append({
                        "source": source_info.get("title", f"Source {i+1}"),
                        "url": source_info.get("url", ""),
                        "contribution": sentences[0].strip()
                    })
        
        return unique_contributions
    
    def _create_synthesis_text(self, summaries: List[str], common_themes: List[str], unique_contributions: List[Dict]) -> str:
        """Create clean synthesis text with only main content"""
        synthesis_parts = []
        
        # Extract only the main content from summaries
        for summary in summaries:
            # Clean up the summary - remove analysis text and keep only factual content
            cleaned_content = self._extract_main_content(summary)
            if cleaned_content and len(cleaned_content.strip()) > 50:
                synthesis_parts.append(cleaned_content.strip())
        
        # Combine the cleaned content
        if synthesis_parts:
            return " ".join(synthesis_parts)
        else:
            return "No substantive content found in the analyzed sources."
    
    def _extract_main_content(self, text: str) -> str:
        """Extract only the main factual content, removing analysis and meta-text"""
        # Remove common analysis phrases
        analysis_phrases = [
            "Based on analysis of",
            "According to the sources",
            "The information from various sources converges",
            "Key themes include",
            "The sources indicate",
            "Research shows",
            "Studies suggest",
            "According to research",
            "The data suggests",
            "Analysis reveals",
            "The findings indicate",
            "Sources report",
            "The literature shows",
            "Evidence suggests",
            "Research indicates",
            "Studies have found",
            "According to studies",
            "The research demonstrates",
            "Findings suggest",
            "Analysis of the sources"
        ]
        
        # Split into sentences
        sentences = text.split('. ')
        content_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 15:
                continue
            
            # Skip sentences that contain analysis phrases (not just start with)
            is_analysis = any(phrase.lower() in sentence.lower() for phrase in analysis_phrases)
            
            # Skip sentences with off-topic content
            off_topic_indicators = [
                "cast & crew", "imdbpro", "all topics", "video", "rating", "documentary", "short",
                "rate", "save water", "save life", "your rating", "rate", "documentary", "short"
            ]
            
            is_off_topic = any(indicator.lower() in sentence.lower() for indicator in off_topic_indicators)
            
            # Skip sentences that are too generic or meta
            generic_phrases = [
                "this is", "this was", "these are", "the following", "as mentioned", "as stated",
                "it is important to note", "it should be noted", "it is worth mentioning"
            ]
            
            is_generic = any(phrase.lower() in sentence.lower() for phrase in generic_phrases)
            
            # Keep sentence if it's not analysis, off-topic, or generic
            if not is_analysis and not is_off_topic and not is_generic:
                content_sentences.append(sentence)
        
        return '. '.join(content_sentences) if content_sentences else ""
    
    def _generate_key_insights(self, summaries: List[str], common_themes: List[str], unique_contributions: List[Dict]) -> List[str]:
        """Generate key insights from synthesis"""
        insights = []
        
        # Theme-based insights
        if common_themes:
            insights.append(f"Key themes across sources include {', '.join(common_themes[:3])}, indicating consistent focus areas.")
        
        # Contribution-based insights
        if len(unique_contributions) > 1:
            insights.append(f"Multiple perspectives from {len(unique_contributions)} sources provide a well-rounded view of the topic.")
        
        # Extract specific insights from summaries
        all_sentences = []
        for summary in summaries:
            sentences = summary.split('. ')
            for sentence in sentences:
                sentence = sentence.strip()
                # Look for sentences with indicators of importance
                if any(word in sentence.lower() for word in ['important', 'significant', 'key', 'major', 'critical']) and len(sentence) > 30:
                    all_sentences.append(sentence)
        
        # Add top insights
        for sentence in all_sentences[:3]:
            insights.append(sentence)
        
        # Ensure we have at least 3 insights
        while len(insights) < 3:
            fallback_insights = [
                "Multiple sources confirm the validity of these findings.",
                "The information represents current understanding on this topic.",
                "Further research may provide additional insights."
            ]
            insights.append(fallback_insights[len(insights) - 3])
        
        return insights[:5]  # Return top 5 insights
    
    def _parse_insights(self, insights_text: str) -> List[str]:
        """Parse insights from AI response"""
        insights = []
        
        for line in insights_text.split('\n'):
            line = line.strip()
            if line and (line.startswith('•') or line.startswith('-') or line.startswith('*') or line.startswith(('1', '2', '3', '4', '5'))):
                # Clean the line
                insight = re.sub(r'^[•\-\*\d\.\s]+', '', line).strip()
                if insight and len(insight) > 10:
                    insights.append(insight)
        
        # If no bullet points, split by sentences
        if not insights:
            sentences = insights_text.split('. ')
            for sentence in sentences:
                sentence = sentence.strip()
                if sentence and len(sentence) > 20:
                    insights.append(sentence)
        
        return insights[:5] if insights else ["Unable to extract specific insights."]
