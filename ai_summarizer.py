"""
AI Summarizer Module
Uses Groq (Llama 3.3 70B) via LangChain to generate comprehensive report sections and insights.
"""

from langchain_groq import ChatGroq
import logging
from typing import Dict, Any, Optional
import json
import re

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AISummarizer:
    """
    A class to generate AI-powered summaries and insights using Groq LLMs.
    
    Features:
    - Generate executive summaries
    - Extract key insights
    - Provide recommendations
    - Identify risks
    - Generate references
    - Support multiple languages and tones
    """
    
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        """
        Initialize the AISummarizer.    
        
        Args:
            api_key (str): OpenAI API key
            model (str): OpenAI model to use
        """
        print(api_key)
        self.api_key = "xai-Oo81i5fDcn5ZJpaydhPtVetZ2f8s411QJY2IdC4CKB8o1fXgSVRpa4GqqvdA4Qb8rsNboHVL7yo2h2NE"
        self.model = model
        self._llm = ChatGroq(model=self.model, api_key=self.api_key, temperature=0.2)
        logger.info("AISummarizer initialized (Groq)")
    
    def generate_report_sections(self, content: str, natural_query: str = None) -> Dict[str, str]:
        """
        Generate all report sections using AI.
        
        Args:
            content (str): Combined content from documents and web
            tone (str): Report tone (Formal, Casual, Technical)
            language (str): Report language
            natural_query (str): Natural language query if provided
            
        Returns:
            Dict[str, str]: Dictionary containing all report sections
        """
        try:
            logger.info(f"Generating report sections with Groq {self.model}")
            
            # Truncate content if too long (OpenAI has token limits)
            max_content_length = 12000  # Approximate token limit
            if len(content) > max_content_length:
                content = content[:max_content_length] + "..."
                logger.warning("Content truncated due to length limits")
            
            # Generate all sections
            sections = {}
            
            # Executive Summary
            sections['executive_summary'] = self._generate_executive_summary(
                content, natural_query
            )
            
            # Key Insights
            sections['key_insights'] = self._generate_key_insights(
                content
            )
            
            # Recommendations
            sections['recommendations'] = self._generate_recommendations(
                content
            )
            
            # Risks
            sections['risks'] = self._generate_risks(
                content
            )
            
            # References
            sections['references'] = self._generate_references(
                content
            )
            
            logger.info("All report sections generated successfully")
            return sections
            
        except Exception as e:
            logger.error(f"Error generating report sections: {str(e)}")
            return self._get_error_sections(str(e))
    
    def _generate_executive_summary(self, content: str, natural_query: str = None) -> str:
        """Generate executive summary section."""
        try:
            prompt = self._build_prompt(
                section="executive summary",
                content=content,
                language="English",
                natural_query=natural_query,
                additional_instructions="""
                Create a comprehensive executive summary that:
                1. Provides a high-level overview of the main topics
                2. Highlights the most important findings
                3. Includes key statistics or data points if available
                4. Is concise but informative (3-4 paragraphs)
                5. Serves as a standalone summary for busy executives
                """
            )
            
            response = self._call_model(prompt)
            return self._clean_response(response)
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {str(e)}")
            return f"Error generating executive summary: {str(e)}"
    
    def _generate_key_insights(self, content: str) -> str:
        """Generate key insights section."""
        try:
            prompt = self._build_prompt(
                section="key insights",
                content=content,
                language="English",
                additional_instructions="""
                Extract and present the key insights in a structured format:
                1. Identify 5-7 most important insights
                2. Support each insight with evidence from the content
                3. Use bullet points or numbered lists for clarity
                4. Focus on actionable and meaningful findings
                5. Include both quantitative and qualitative insights
                """
            )
            
            response = self._call_model(prompt)
            return self._clean_response(response)
            
        except Exception as e:
            logger.error(f"Error generating key insights: {str(e)}")
            return f"Error generating key insights: {str(e)}"
    
    def _generate_recommendations(self, content: str) -> str:
        """Generate recommendations section."""
        try:
            prompt = self._build_prompt(
                section="recommendations",
                content=content,
                language="English",
                additional_instructions="""
                Provide actionable recommendations based on the content:
                1. Generate 4-6 specific, actionable recommendations
                2. Prioritize recommendations by importance/urgency
                3. Include implementation considerations
                4. Consider both short-term and long-term actions
                5. Make recommendations practical and achievable
                """
            )
            
            response = self._call_model(prompt)
            return self._clean_response(response)
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return f"Error generating recommendations: {str(e)}"
    
    def _generate_risks(self, content: str) -> str:
        """Generate risks section."""
        try:
            prompt = self._build_prompt(
                section="risks",
                content=content,
                language="English",
                additional_instructions="""
                Identify and analyze potential risks:
                1. Identify 3-5 key risks or challenges
                2. Assess the likelihood and impact of each risk
                3. Suggest mitigation strategies
                4. Consider both internal and external risks
                5. Be specific and evidence-based
                """
            )
            
            response = self._call_model(prompt)
            return self._clean_response(response)
            
        except Exception as e:
            logger.error(f"Error generating risks: {str(e)}")
            return f"Error generating risks: {str(e)}"
    
    def _generate_references(self, content: str) -> str:
        """Generate references section."""
        try:
            prompt = self._build_prompt(
                section="references",
                content=content,
                language="English",
                additional_instructions="""
                Create a references section that:
                1. Lists all sources mentioned in the content
                2. Includes web sources, documents, and data sources
                3. Formats references properly (APA or MLA style)
                4. Ensures all sources are credible and relevant
                5. Includes publication dates when available
                """
            )
            
            response = self._call_model(prompt)
            return self._clean_response(response)
            
        except Exception as e:
            logger.error(f"Error generating references: {str(e)}")
            return f"Error generating references: {str(e)}"
    
    def _build_prompt(self, section: str, content: str, 
                     language: str, natural_query: str = None, 
                     additional_instructions: str = "") -> str:
        """Build a comprehensive prompt for the LLM."""
        
        # Language instructions
        language_instructions = {
            "English": "Write in clear, professional English.",
            "Spanish": "Escribe en español claro y profesional.",
            "French": "Écrivez en français clair et professionnel.",
            "German": "Schreiben Sie in klarem, professionellem Deutsch."
        }
        
        prompt = f"""
        You are an expert business analyst and report writer. Generate a {section} section for a comprehensive business report.
        
        LANGUAGE: {language_instructions.get(language, language_instructions['English'])}
        
        CONTENT TO ANALYZE:
        {content}
        
        {f"USER QUERY: {natural_query}" if natural_query else ""}
        
        {additional_instructions}
        
        Please generate a well-structured, informative {section} that provides value to business stakeholders.
        Make sure the content is relevant, accurate, and actionable.
        """
        
        return prompt

    def _call_model(self, prompt: str, max_tokens: int = 1000) -> str:
        """Call Groq LLM via LangChain."""
        try:
            response = self._llm.invoke(prompt)
            text = getattr(response, 'content', '') or str(response)
            return text.strip()
        except Exception as e:
            logger.error(f"Groq API error: {str(e)}")
            raise e
    
    def _clean_response(self, response: str) -> str:
        """Clean and format the AI response."""
        if not response:
            return "No content generated."
        
        # Remove any unwanted formatting
        response = response.strip()
        
        # Ensure proper paragraph breaks
        response = re.sub(r'\n\s*\n', '\n\n', response)
        
        return response
    
    def _get_error_sections(self, error_message: str) -> Dict[str, str]:
        """Return error sections when generation fails."""
        return {
            'executive_summary': f"Error generating executive summary: {error_message}",
            'key_insights': f"Error generating key insights: {error_message}",
            'recommendations': f"Error generating recommendations: {error_message}",
            'risks': f"Error generating risks: {error_message}",
            'references': f"Error generating references: {error_message}"
        }
    
    def generate_custom_analysis(self, content: str, analysis_type: str, 
                               language: str = "English") -> str:
        """
        Generate custom analysis based on specific requirements.
        
        Args:
            content (str): Content to analyze
            analysis_type (str): Type of analysis (e.g., "market_trends", "financial_analysis")
            tone (str): Report tone
            language (str): Report language
            
        Returns:
            str: Generated analysis
        """
        try:
            analysis_prompts = {
                "market_trends": "Analyze market trends, growth patterns, and industry developments.",
                "financial_analysis": "Perform financial analysis including ratios, trends, and performance metrics.",
                "competitive_analysis": "Analyze competitive landscape, market positioning, and strategic advantages.",
                "risk_assessment": "Conduct comprehensive risk assessment and mitigation strategies.",
                "swot_analysis": "Perform SWOT analysis (Strengths, Weaknesses, Opportunities, Threats)."
            }
            
            if analysis_type not in analysis_prompts:
                return f"Unsupported analysis type: {analysis_type}"
            
            prompt = self._build_prompt(
                section=f"custom {analysis_type} analysis",
                content=content,
                language=language,
                additional_instructions=analysis_prompts[analysis_type]
            )
            
            response = self._call_model(prompt, max_tokens=1500)
            return self._clean_response(response)
            
        except Exception as e:
            logger.error(f"Error generating custom analysis: {str(e)}")
            return f"Error generating custom analysis: {str(e)}"
    
    def get_analysis_summary(self, sections: Dict[str, str]) -> Dict[str, Any]:
        """
        Generate a summary of the analysis results.
        
        Args:
            sections (Dict[str, str]): Generated report sections
            
        Returns:
            Dict[str, Any]: Analysis summary
        """
        summary = {
            'sections_generated': len(sections),
            'total_words': sum(len(section.split()) for section in sections.values()),
            'sections_with_content': sum(1 for section in sections.values() if section.strip()),
            'has_errors': any('Error generating' in section for section in sections.values())
        }
        
        return summary
