"""
AWS Bedrock LLM Client Module
Handles interactions with AWS Bedrock models
"""

import json
import logging
from typing import Dict, Optional
import boto3
from botocore.exceptions import ClientError


class BedrockLLMClient:
    """Client for interacting with AWS Bedrock LLM models"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        bedrock_config = config.get('bedrock', {})
        self.region = bedrock_config.get('region', 'us-east-1')
        self.model_id = bedrock_config.get('primary_model', 'anthropic.claude-3-5-sonnet-20241022-v2:0')
        self.max_tokens = bedrock_config.get('max_tokens', 4096)
        self.temperature = bedrock_config.get('temperature', 0.7)
        self.top_p = bedrock_config.get('top_p', 0.9)
        
        # Initialize Bedrock client
        try:
            self.bedrock_runtime = boto3.client(
                service_name='bedrock-runtime',
                region_name=self.region
            )
            self.logger.info(f"Initialized Bedrock client with model: {self.model_id}")
        except Exception as e:
            self.logger.error(f"Error initializing Bedrock client: {str(e)}")
            raise
    
    def invoke_model(self, prompt: str, system_prompt: Optional[str] = None) -> Optional[str]:
        """
        Invoke the Bedrock model with a prompt
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            
        Returns:
            Model response text or None if error
        """
        try:
            # Prepare the request based on model type
            if 'anthropic.claude' in self.model_id:
                response = self._invoke_claude(prompt, system_prompt)
            elif 'meta.llama' in self.model_id:
                response = self._invoke_llama(prompt, system_prompt)
            elif 'mistral' in self.model_id:
                response = self._invoke_mistral(prompt, system_prompt)
            else:
                self.logger.error(f"Unsupported model: {self.model_id}")
                return None
            
            return response
            
        except ClientError as e:
            self.logger.error(f"AWS Bedrock API error: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"Error invoking model: {str(e)}")
            return None
    
    def _invoke_claude(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Invoke Claude model"""
        messages = [
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": self.max_tokens,
            "messages": messages
        }
        
        # Claude models only support either temperature OR top_p, not both
        # Prefer temperature as it's more commonly used
        if self.temperature is not None:
            body["temperature"] = self.temperature
        elif self.top_p is not None:
            body["top_p"] = self.top_p
        
        if system_prompt:
            body["system"] = system_prompt
        
        response = self.bedrock_runtime.invoke_model(
            modelId=self.model_id,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text']
    
    def _invoke_llama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Invoke Llama model"""
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>\n{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>"
        
        body = {
            "prompt": full_prompt,
            "max_gen_len": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p
        }
        
        response = self.bedrock_runtime.invoke_model(
            modelId=self.model_id,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['generation']
    
    def _invoke_mistral(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Invoke Mistral model"""
        full_prompt = f"<s>[INST] {prompt} [/INST]"
        if system_prompt:
            full_prompt = f"<s>[INST] {system_prompt}\n\n{prompt} [/INST]"
        
        body = {
            "prompt": full_prompt,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p
        }
        
        response = self.bedrock_runtime.invoke_model(
            modelId=self.model_id,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['outputs'][0]['text']
    
    def extract_information(self, prompt: str, sources: str) -> str:
        """
        Extract information from sources based on a prompt
        
        Args:
            prompt: The extraction prompt/question
            sources: The source content to extract from
            
        Returns:
            Extracted information
        """
        system_prompt = self.config.get('prompt_templates', {}).get('system_prompt', '')
        extraction_template = self.config.get('prompt_templates', {}).get('extraction_prompt', '')
        
        # Format the extraction prompt
        full_prompt = extraction_template.format(
            prompt=prompt,
            sources=sources[:30000]  # Limit source length to avoid token limits
        )
        
        self.logger.info(f"Extracting information for prompt: {prompt[:100]}...")
        
        response = self.invoke_model(full_prompt, system_prompt)
        
        if response:
            self.logger.info(f"Successfully extracted information ({len(response)} chars)")
        else:
            self.logger.warning("No response received from model")
            response = "Information not available in provided sources."
        
        return response
    
    def test_connection(self) -> bool:
        """
        Test the Bedrock connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            test_prompt = "Hello, please respond with 'OK' if you can read this."
            response = self.invoke_model(test_prompt)
            
            if response:
                self.logger.info("Bedrock connection test successful")
                return True
            else:
                self.logger.error("Bedrock connection test failed: No response")
                return False
                
        except Exception as e:
            self.logger.error(f"Bedrock connection test failed: {str(e)}")
            return False
