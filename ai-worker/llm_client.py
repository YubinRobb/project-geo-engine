"""
LLM Client for GEO-Engine AI Worker
Supports both DeepSeek and OpenAI APIs with unified interface
"""

from typing import Dict, List, Optional, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.outputs import LLMResult
import structlog
from config import config

logger = structlog.get_logger(__name__)


class LLMClient:
    """Unified LLM client supporting DeepSeek and OpenAI"""
    
    def __init__(self):
        self.llm_config = config.llm_config
        self.provider = self.llm_config["provider"]
        self._client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the appropriate LLM client based on configuration"""
        try:
            if self.provider == "deepseek":
                # DeepSeek uses OpenAI-compatible API
                self._client = ChatOpenAI(
                    api_key=self.llm_config["api_key"],
                    base_url=self.llm_config["base_url"],
                    model=self.llm_config["model"],
                    temperature=0.7,
                    max_tokens=4096,
                )
                logger.info("Initialized DeepSeek LLM client", model=self.llm_config["model"])
            
            elif self.provider == "openai":
                self._client = ChatOpenAI(
                    api_key=self.llm_config["api_key"],
                    base_url=self.llm_config["base_url"],
                    model=self.llm_config["model"],
                    temperature=0.7,
                    max_tokens=4096,
                )
                logger.info("Initialized OpenAI LLM client", model=self.llm_config["model"])
            
            else:
                raise ValueError(f"Unsupported LLM provider: {self.provider}")
                
        except Exception as e:
            logger.error("Failed to initialize LLM client", error=str(e), provider=self.provider)
            raise
    
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Generate a response from the LLM
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            system_prompt: Optional system prompt to prepend
            temperature: Optional temperature override
            max_tokens: Optional max tokens override
        
        Returns:
            Generated response text
        """
        try:
            # Convert messages to LangChain format
            langchain_messages = []
            
            if system_prompt:
                langchain_messages.append(SystemMessage(content=system_prompt))
            
            for msg in messages:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "system":
                    langchain_messages.append(SystemMessage(content=msg["content"]))
            
            # Update client parameters if overrides provided
            if temperature is not None or max_tokens is not None:
                client_kwargs = {}
                if temperature is not None:
                    client_kwargs["temperature"] = temperature
                if max_tokens is not None:
                    client_kwargs["max_tokens"] = max_tokens
                
                # Create a new client instance with updated parameters
                temp_client = ChatOpenAI(
                    api_key=self.llm_config["api_key"],
                    base_url=self.llm_config["base_url"],
                    model=self.llm_config["model"],
                    **client_kwargs
                )
                response = await temp_client.ainvoke(langchain_messages)
            else:
                response = await self._client.ainvoke(langchain_messages)
            
            logger.info(
                "Generated LLM response",
                provider=self.provider,
                model=self.llm_config["model"],
                message_count=len(messages)
            )
            
            return response.content
            
        except Exception as e:
            logger.error(
                "Failed to generate LLM response",
                error=str(e),
                provider=self.provider,
                model=self.llm_config["model"]
            )
            raise
    
    def generate_response_sync(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Synchronous version of generate_response
        """
        try:
            # Convert messages to LangChain format
            langchain_messages = []
            
            if system_prompt:
                langchain_messages.append(SystemMessage(content=system_prompt))
            
            for msg in messages:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "system":
                    langchain_messages.append(SystemMessage(content=msg["content"]))
            
            # Update client parameters if overrides provided
            if temperature is not None or max_tokens is not None:
                client_kwargs = {}
                if temperature is not None:
                    client_kwargs["temperature"] = temperature
                if max_tokens is not None:
                    client_kwargs["max_tokens"] = max_tokens
                
                # Create a new client instance with updated parameters
                temp_client = ChatOpenAI(
                    api_key=self.llm_config["api_key"],
                    base_url=self.llm_config["base_url"],
                    model=self.llm_config["model"],
                    **client_kwargs
                )
                response = temp_client.invoke(langchain_messages)
            else:
                response = self._client.invoke(langchain_messages)
            
            logger.info(
                "Generated LLM response (sync)",
                provider=self.provider,
                model=self.llm_config["model"],
                message_count=len(messages)
            )
            
            return response.content
            
        except Exception as e:
            logger.error(
                "Failed to generate LLM response (sync)",
                error=str(e),
                provider=self.provider,
                model=self.llm_config["model"]
            )
            raise
    
    @property
    def model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "provider": self.provider,
            "model": self.llm_config["model"],
            "base_url": self.llm_config["base_url"],
        }


# Global LLM client instance
llm_client = LLMClient()
