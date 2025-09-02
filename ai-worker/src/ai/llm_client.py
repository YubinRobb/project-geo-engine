"""
DeepSeek LLM Client for Imprintly AI Worker
Provides a unified interface for DeepSeek API calls
"""

from typing import Dict, Any, List, Optional
import structlog
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from src.core.config import worker_settings

logger = structlog.get_logger()

class DeepSeekClient:
    """Client for interacting with DeepSeek API via LangChain"""
    
    def __init__(self):
        """Initialize the DeepSeek client"""
        self.llm = ChatOpenAI(
            model=worker_settings.deepseek_model,
            temperature=worker_settings.deepseek_temperature,
            max_tokens=worker_settings.deepseek_max_tokens,
            openai_api_key=worker_settings.deepseek_api_key,
            openai_api_base=worker_settings.deepseek_base_url,
        )
        
        logger.info(
            "DeepSeek client initialized",
            model=worker_settings.deepseek_model,
            base_url=worker_settings.deepseek_base_url,
            temperature=worker_settings.deepseek_temperature,
            max_tokens=worker_settings.deepseek_max_tokens
        )
    
    async def generate_content(
        self, 
        system_prompt: str, 
        user_prompt: str,
        **kwargs
    ) -> str:
        """
        Generate content using DeepSeek API
        
        Args:
            system_prompt: System message to set context
            user_prompt: User message with the request
            **kwargs: Additional parameters for the LLM
            
        Returns:
            Generated content as string
        """
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            logger.debug(
                "Generating content with DeepSeek",
                system_prompt_length=len(system_prompt),
                user_prompt_length=len(user_prompt)
            )
            
            # Generate response
            response = await self.llm.agenerate([messages])
            content = response.generations[0][0].text.strip()
            
            logger.info(
                "Content generated successfully",
                response_length=len(content),
                model=worker_settings.deepseek_model
            )
            
            return content
            
        except Exception as e:
            logger.error(
                "Failed to generate content",
                error=str(e),
                model=worker_settings.deepseek_model
            )
            raise
    
    async def generate_article_draft(
        self,
        project_name: str,
        content_pillars: List[str],
        article_title: str,
        target_audience: Optional[str] = None,
        brand_voice: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate an article draft using DeepSeek
        
        Args:
            project_name: Name of the project
            content_pillars: List of content pillars
            article_title: Title of the article to generate
            target_audience: Target audience description
            brand_voice: Brand voice guidelines
            
        Returns:
            Dictionary containing the generated article data
        """
        
        # Build system prompt
        system_prompt = f"""You are an expert content writer specializing in creating high-quality, SEO-optimized articles for the project "{project_name}".

Content Pillars: {', '.join(content_pillars)}
Target Audience: {target_audience or 'General audience'}
Brand Voice: {brand_voice or 'Professional and informative'}

Your task is to create comprehensive, well-structured articles that:
1. Address the specific topic in the title
2. Align with the content pillars
3. Speak to the target audience
4. Maintain the specified brand voice
5. Are optimized for search engines and AI models (GEO)
6. Include practical insights and actionable information

Format your response as a complete article in Markdown format with:
- Clear headings and subheadings
- Well-structured paragraphs
- Bullet points or numbered lists where appropriate
- A natural, engaging writing style"""

        # Build user prompt
        user_prompt = f"""Write a comprehensive article with the title: "{article_title}"

The article should be approximately 800-1200 words and cover the topic thoroughly while staying relevant to our content pillars and target audience.

Please ensure the article:
- Has a compelling introduction that hooks the reader
- Covers the topic comprehensively with multiple sections
- Includes practical examples or case studies where relevant
- Ends with a strong conclusion that summarizes key points
- Uses natural language that would perform well in AI search results

Title: {article_title}"""

        try:
            # Generate the article content
            content = await self.generate_content(system_prompt, user_prompt)
            
            # Extract basic metadata (in a real implementation, you might use more sophisticated parsing)
            word_count = len(content.split())
            
            # Create meta description (first 150 characters of content, cleaned up)
            meta_description = content.replace('#', '').replace('*', '')[:150].strip()
            if len(meta_description) == 150:
                meta_description = meta_description.rsplit(' ', 1)[0] + '...'
            
            return {
                'title': article_title,
                'content': content,
                'meta_description': meta_description,
                'word_count': word_count,
                'pillar': content_pillars[0] if content_pillars else 'General',
                'generated_with': worker_settings.deepseek_model
            }
            
        except Exception as e:
            logger.error(
                "Failed to generate article draft",
                article_title=article_title,
                error=str(e)
            )
            raise
    
    async def revise_article(
        self,
        original_content: str,
        revision_feedback: str,
        article_title: str,
        content_pillars: List[str]
    ) -> str:
        """
        Revise an article based on user feedback
        
        Args:
            original_content: The original article content
            revision_feedback: User feedback for revision
            article_title: Title of the article
            content_pillars: List of content pillars
            
        Returns:
            Revised article content
        """
        
        system_prompt = f"""You are an expert content editor. Your task is to revise articles based on specific feedback while maintaining quality and coherence.

Content Pillars: {', '.join(content_pillars)}
Article Title: {article_title}

Guidelines for revision:
1. Address all points mentioned in the feedback
2. Maintain the overall structure and flow
3. Keep the content aligned with the content pillars
4. Ensure the revised content is well-written and engaging
5. Preserve any good elements from the original content
6. Make improvements beyond just addressing the feedback"""

        user_prompt = f"""Please revise the following article based on the feedback provided:

ORIGINAL ARTICLE:
{original_content}

REVISION FEEDBACK:
{revision_feedback}

Please provide the complete revised article in Markdown format, incorporating the feedback while maintaining high quality and readability."""

        try:
            revised_content = await self.generate_content(system_prompt, user_prompt)
            
            logger.info(
                "Article revised successfully",
                article_title=article_title,
                original_length=len(original_content),
                revised_length=len(revised_content)
            )
            
            return revised_content
            
        except Exception as e:
            logger.error(
                "Failed to revise article",
                article_title=article_title,
                error=str(e)
            )
            raise

# Global client instance
deepseek_client = DeepSeekClient()
