"""
Query Processor Module
Expands and refines user queries for better search coverage
"""

import re
from typing import List, Dict, Any

class QueryProcessor:
    def __init__(self):
        self.query_expansions = {
            "latest": ["recent", "new", "current", "up-to-date", "modern"],
            "developments": ["advances", "progress", "innovations", "breakthroughs", "trends"],
            "research": ["studies", "analysis", "investigation", "findings", "reports"],
            "technology": ["tech", "advances", "innovations", "solutions", "tools"],
            "news": ["updates", "headlines", "current events", "reports", "information"],
            "impact": ["effects", "consequences", "influence", "results", "outcomes"],
            "benefits": ["advantages", "pros", "positives", "strengths", "gains"],
            "challenges": ["problems", "issues", "obstacles", "difficulties", "limitations"],
            "future": ["upcoming", "next", "prospective", "coming", "tomorrow"]
        }
    
    def expand_query(self, query: str) -> List[str]:
        """Generate multiple query variations for better search coverage"""
        expanded_queries = [query]
        
        # Extract key terms and create variations
        words = query.lower().split()
        
        # Replace key terms with synonyms
        for word in words:
            if word in self.query_expansions:
                for synonym in self.query_expansions[word]:
                    variant = query.lower().replace(word, synonym)
                    if variant not in expanded_queries:
                        expanded_queries.append(variant)
        
        # Add question-based variations
        if not query.endswith("?"):
            expanded_queries.append(f"What is {query}?")
            expanded_queries.append(f"How does {query} work?")
            expanded_queries.append(f"Why is {query} important?")
        
        # Add fallback queries for common patterns
        if "affect" in query.lower():
            # Fix grammar and add alternatives
            fixed_query = query.replace("affect", "affects")
            if fixed_query not in expanded_queries:
                expanded_queries.append(fixed_query)
            expanded_queries.append(f"effects of {query.replace('affect', '').strip()}")
            expanded_queries.append(f"impact of {query.replace('affect', '').strip()}")
        
        # Add broader search terms
        if "ozone layer" in query.lower():
            expanded_queries.append("ozone depletion health effects")
            expanded_queries.append("uv radiation human health")
            expanded_queries.append("atmospheric ozone protection")
        
        return expanded_queries[:5]  # Limit to 5 variations
    
    def refine_query(self, query: str) -> str:
        """Clean and optimize the original query"""
        # Remove extra whitespace
        query = re.sub(r'\s+', ' ', query.strip())
        
        # Remove common filler words
        filler_words = ["the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for"]
        words = query.split()
        important_words = [word for word in words if word.lower() not in filler_words]
        
        # Keep some context but focus on key terms
        if len(important_words) > 10:
            important_words = important_words[:10]
        
        refined_query = " ".join(important_words)
        
        return refined_query if refined_query else query
    
    def extract_keywords(self, query: str) -> List[str]:
        """Extract main keywords from the query"""
        # Simple keyword extraction - remove common words and get important terms
        query_lower = query.lower()
        
        # Remove punctuation
        query_lower = re.sub(r'[^\w\s]', ' ', query_lower)
        
        # Split and filter
        words = query_lower.split()
        filler_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", 
                       "of", "with", "by", "is", "are", "was", "were", "what", "how", "why", 
                       "when", "where", "who", "which", "that", "this", "these", "those"}
        
        keywords = [word for word in words if word not in filler_words and len(word) > 2]
        
        return keywords
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Main processing function"""
        refined_query = self.refine_query(query)
        expanded_queries = self.expand_query(refined_query)
        keywords = self.extract_keywords(refined_query)
        
        return {
            "original_query": query,
            "refined_query": refined_query,
            "expanded_queries": expanded_queries,
            "keywords": keywords
        }
