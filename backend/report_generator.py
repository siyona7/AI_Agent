"""
Report Generator Module
Generates final output with:
- Summary of Findings
- Key Insights (bulleted list)  
- References (clickable links)
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

class ReportGenerator:
    def __init__(self):
        self.report_template = """
# Research Report

**Generated:** {timestamp}
**Query:** {query}

---

## Summary of Findings

{summary}

---

## Key Insights

{key_insights}

---

## References

{references}

---

*This report was generated automatically by the Autonomous Web Research Agent.*
"""
    
    def generate_report(self, 
                       query: str, 
                       synthesis_result: Dict[str, Any], 
                       original_sources: List[Dict[str, Any]], 
                       session_id: str = None) -> Dict[str, Any]:
        """Generate the final structured report"""
        
        # Generate session ID if not provided
        if not session_id:
            session_id = str(uuid.uuid4())
        
        # Extract synthesis components
        synthesis = synthesis_result.get("synthesis", "")
        key_insights = synthesis_result.get("key_insights", [])
        
        # Generate summary of findings
        summary = self._generate_summary_of_findings(synthesis, original_sources)
        
        # Format key insights
        formatted_insights = self._format_key_insights(key_insights)
        
        # Generate references
        references = self._generate_references(original_sources)
        
        # Create report content
        report_content = self.report_template.format(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
            query=query,
            summary=summary,
            key_insights=formatted_insights,
            references=references
        )
        
        return {
            "session_id": session_id,
            "query": query,
            "summary": summary,
            "key_insights": key_insights,
            "references": [source.get("url", "") for source in original_sources if source.get("url")],
            "report_content": report_content,
            "sources_count": len(original_sources),
            "generated_at": datetime.now().isoformat()
        }
    
    def _generate_summary_of_findings(self, synthesis: str, original_sources: List[Dict[str, Any]]) -> str:
        """Generate the summary of findings section with clean content only"""
        if not synthesis:
            return "Unable to generate a comprehensive summary due to insufficient source information."
        
        # Clean up synthesis - remove any remaining analysis text
        summary = synthesis.strip()
        
        # Remove any "Based on" or similar prefixes if they exist
        prefixes_to_remove = [
            "Based on analysis of",
            "According to analysis",
            "Based on the analysis",
            "According to the sources",
            "Based on the sources"
        ]
        
        for prefix in prefixes_to_remove:
            if summary.startswith(prefix):
                summary = summary[len(prefix):].strip()
                # Remove any leading punctuation
                summary = summary.lstrip(':,.- ')
        
        # Add raw data insights
        raw_data_insights = self._extract_raw_data_insights(original_sources)
        if raw_data_insights:
            summary += f"\n\n{raw_data_insights}"
        
        # Ensure proper formatting
        if not summary.endswith('.'):
            summary += '.'
        
        return summary
    
    def _extract_raw_data_insights(self, sources: List[Dict[str, Any]]) -> str:
        """Extract clean source information"""
        insights = []
        
        for i, source in enumerate(sources[:3], 1):  # Limit to top 3 sources
            title = source.get("title", "")
            url = source.get("url", "")
            
            # Extract domain for credibility
            domain = ""
            try:
                from urllib.parse import urlparse
                parsed = urlparse(url)
                domain = parsed.netloc.replace("www.", "")
            except:
                domain = "Unknown Source"
            
            insights.append(f"Source {i}: {title} ({domain})")
        
        return "\n".join(insights) if insights else ""
    
    def _format_key_insights(self, key_insights: List[str]) -> str:
        """Format key insights as bullet points"""
        if not key_insights:
            return "- No specific insights were identified from the sources."
        
        formatted_insights = []
        for insight in key_insights:
            insight = insight.strip()
            if insight:
                # Ensure bullet point format
                if not insight.startswith('-'):
                    insight = f"- {insight}"
                formatted_insights.append(insight)
        
        return '\n'.join(formatted_insights)
    
    def _generate_references(self, original_sources: List[Dict[str, Any]]) -> str:
        """Generate clickable references section"""
        if not original_sources:
            return "No references available."
        
        references = []
        for i, source in enumerate(original_sources, 1):
            url = source.get("url", "")
            title = source.get("title", f"Source {i}")
            
            if url:
                references.append(f"{i}. **[{title}]({url})**")
            else:
                references.append(f"{i}. {title}")
        
        return '\n'.join(references)
    
    def generate_json_response(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate the JSON response for the API"""
        return {
            "summary": report_data.get("summary", ""),
            "key_insights": report_data.get("key_insights", []),
            "references": report_data.get("references", [])
        }
    
    def validate_report(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the generated report"""
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Check required fields
        required_fields = ["summary", "key_insights", "references"]
        for field in required_fields:
            if field not in report_data or not report_data[field]:
                validation_result["errors"].append(f"Missing or empty field: {field}")
                validation_result["is_valid"] = False
        
        # Check content quality
        summary = report_data.get("summary", "")
        if len(summary) < 100:
            validation_result["warnings"].append("Summary is quite short and may lack sufficient detail")
        
        key_insights = report_data.get("key_insights", [])
        if len(key_insights) < 3:
            validation_result["warnings"].append("Few key insights identified - consider more diverse sources")
        
        references = report_data.get("references", [])
        if len(references) < 2:
            validation_result["warnings"].append("Limited number of references may affect comprehensiveness")
        
        # Check URL validity
        invalid_urls = []
        for url in references:
            if not url.startswith(('http://', 'https://')):
                invalid_urls.append(url)
        
        if invalid_urls:
            validation_result["warnings"].append(f"Found {len(invalid_urls)} potentially invalid URLs")
        
        return validation_result
    
    def enhance_report(self, report_data: Dict[str, Any], synthesis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance report with additional metadata"""
        enhanced_report = report_data.copy()
        
        # Add synthesis metadata
        enhanced_report["synthesis_metadata"] = {
            "common_themes": synthesis_result.get("common_themes", []),
            "unique_contributions": synthesis_result.get("unique_contributions", []),
            "sources_analyzed": len(synthesis_result.get("unique_contributions", []))
        }
        
        # Add quality metrics
        summary_length = len(report_data.get("summary", ""))
        insights_count = len(report_data.get("key_insights", []))
        references_count = len(report_data.get("references", []))
        
        enhanced_report["quality_metrics"] = {
            "summary_length": summary_length,
            "insights_count": insights_count,
            "references_count": references_count,
            "overall_quality": self._calculate_quality_score(summary_length, insights_count, references_count)
        }
        
        return enhanced_report
    
    def _calculate_quality_score(self, summary_length: int, insights_count: int, references_count: int) -> str:
        """Calculate a simple quality score for the report"""
        score = 0
        
        # Summary quality (30 points)
        if summary_length > 200:
            score += 30
        elif summary_length > 100:
            score += 20
        elif summary_length > 50:
            score += 10
        
        # Insights quality (40 points)
        if insights_count >= 5:
            score += 40
        elif insights_count >= 3:
            score += 30
        elif insights_count >= 1:
            score += 20
        
        # References quality (30 points)
        if references_count >= 5:
            score += 30
        elif references_count >= 3:
            score += 20
        elif references_count >= 1:
            score += 10
        
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Poor"
    
    def create_error_report(self, query: str, error_message: str, session_id: str = None) -> Dict[str, Any]:
        """Create an error report when processing fails"""
        if not session_id:
            session_id = str(uuid.uuid4())
        
        return {
            "session_id": session_id,
            "query": query,
            "summary": f"Error: Unable to generate research report. {error_message}",
            "key_insights": [
                "Research processing encountered an error.",
                "Please try again with a different query or check API configurations.",
                f"Error details: {error_message}"
            ],
            "references": [],
            "report_content": f"# Error Report\n\nUnable to process research query: {query}\n\nError: {error_message}",
            "sources_count": 0,
            "generated_at": datetime.now().isoformat(),
            "error": True,
            "error_message": error_message
        }
