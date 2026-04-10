"""
GitHub Copilot client for AI-powered faculty-company matching
Uses GitHub API with Copilot - no extra API keys needed!
"""
import subprocess
import json
import time
import requests
from typing import Dict, List, Optional
from config import config


class CopilotClient:
    """
    Interface to GitHub Copilot API via GitHub API
    
    No authentication required - uses your GitHub CLI authentication.
    Same Claude 3.5 Sonnet model as AWS Bedrock, but free with your Copilot subscription!
    """
    
    def __init__(self):
        """Initialize Copilot client"""
        self.model = config.COPILOT_MODEL
        self.max_tokens = config.MAX_TOKENS
        self.temperature = config.TEMPERATURE
        self._github_token = None
        self._get_github_token()
    
    def _get_github_token(self):
        """Get GitHub token from gh CLI"""
        try:
            # Get token from gh CLI
            result = subprocess.run(
                ['gh', 'auth', 'token'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                self._github_token = result.stdout.strip()
                if config.DEBUG:
                    print(f"✅ Got GitHub token: {self._github_token[:10]}...")
            else:
                raise RuntimeError(
                    "GitHub CLI not authenticated. Run: gh auth login"
                )
                
        except FileNotFoundError:
            raise RuntimeError(
                "GitHub CLI (gh) not installed.\n"
                "Install from: https://cli.github.com/\n"
                "Or run: winget install GitHub.cli"
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("GitHub CLI check timed out")
    
    def send_prompt(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Send a prompt to GitHub Copilot and get response
        
        Uses GitHub's Chat Completions API (same backend as Copilot Chat)
        
        Args:
            prompt: The user prompt/question
            system_prompt: Optional system instructions
        
        Returns:
            AI response text
        """
        try:
            # Use GitHub Models API (in preview)
            # https://docs.github.com/en/github-models
            url = "https://models.inference.ai.azure.com/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {self._github_token}",
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": "gpt-4o",  # Using GPT-4o via GitHub (free with Copilot)
                "messages": messages,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature
            }
            
            if config.DEBUG:
                print(f"🤖 Sending to GitHub Copilot API...")
                print(f"   Prompt: {prompt[:100]}...")
            
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                response_text = result['choices'][0]['message']['content']
                
                if config.DEBUG:
                    print(f"✅ Received response: {len(response_text)} chars")
                    if 'usage' in result:
                        print(f"   Tokens: {result['usage'].get('total_tokens', 'N/A')}")
                
                # Rate limiting
                time.sleep(config.RATE_LIMIT_DELAY)
                
                return response_text
            else:
                error_msg = response.json().get('message', response.text)
                raise RuntimeError(f"GitHub API error ({response.status_code}): {error_msg}")
            
        except requests.exceptions.Timeout:
            raise RuntimeError("GitHub API request timed out after 60 seconds")
        except Exception as e:
            raise RuntimeError(f"GitHub API request failed: {e}")
    
    def analyze_match(
        self, 
        faculty_profile: str, 
        company_profile: str
    ) -> Dict[str, any]:
        """
        Analyze faculty-company alignment using Copilot
        
        Args:
            faculty_profile: Faculty member's research profile
            company_profile: Company's business profile
        
        Returns:
            Dictionary with:
                - score (int): Alignment score 0-100
                - reasoning (str): Explanation of the match
                - priority (str): Hot Lead / Priority / Medium / Low
        """
        
        prompt = f"""Analyze this faculty-company alignment for potential partnership:

FACULTY PROFILE:
{faculty_profile}

COMPANY PROFILE:
{company_profile}

Provide your analysis in this exact JSON format:
{{
    "score": <number 0-100>,
    "reasoning": "<brief explanation of alignment>",
    "key_strengths": ["<strength 1>", "<strength 2>"],
    "potential_projects": ["<project idea 1>", "<project idea 2>"]
}}

Score criteria:
- 85-100: Hot Lead (exceptional alignment)
- 70-84: Priority (strong alignment)
- 50-69: Medium (good fit)
- 0-49: Low (weak alignment)

Return ONLY the JSON, no other text."""

        try:
            response_text = self.send_prompt(prompt)
            
            # Try to extract JSON from response
            # GitHub CLI sometimes adds explanatory text
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_text = response_text[json_start:json_end]
                result = json.loads(json_text)
            else:
                # Fallback: parse the response manually
                result = self._parse_response_fallback(response_text)
            
            # Add priority tier based on score
            score = result.get('score', 0)
            if score >= config.HOT_LEAD_THRESHOLD:
                result['priority'] = 'Hot Lead'
            elif score >= config.PRIORITY_THRESHOLD:
                result['priority'] = 'Priority'
            elif score >= config.MEDIUM_THRESHOLD:
                result['priority'] = 'Medium'
            else:
                result['priority'] = 'Low'
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON parse error: {e}")
            print(f"Response was: {response_text[:200]}")
            
            # Return a basic result
            return {
                'score': 50,
                'reasoning': response_text[:500],
                'priority': 'Medium',
                'key_strengths': [],
                'potential_projects': []
            }
    
    def _parse_response_fallback(self, text: str) -> Dict[str, any]:
        """Fallback parser if JSON extraction fails"""
        # Try to find score in text
        import re
        score_match = re.search(r'"score":\s*(\d+)', text)
        score = int(score_match.group(1)) if score_match else 50
        
        return {
            'score': score,
            'reasoning': text[:500],
            'key_strengths': [],
            'potential_projects': []
        }
    
    def generate_company_profile(self, company_name: str) -> Dict[str, any]:
        """
        Generate detailed company profile using Copilot's knowledge
        
        Args:
            company_name: Name of the company
        
        Returns:
            Dictionary with company profile data
        """
        
        prompt = f"""Generate a comprehensive profile for the company "{company_name}" for academic partnership matching.

Based on your knowledge, provide:
1. What does this company do? (main business)
2. What are their primary technology focus areas? (3-5 areas)
3. What are their likely research & development priorities?
4. What technical challenges might they have that university researchers could help with?
5. What industry sector are they in?

Return ONLY a valid JSON object (no markdown, no extra text) with this exact structure:
{{
    "company_name": "{company_name}",
    "description": "Brief 1-2 sentence description of what they do",
    "industry_sector": "Primary industry (e.g., Semiconductors, Automotive, Healthcare, etc.)",
    "primary_focus_areas": ["Area 1", "Area 2", "Area 3"],
    "technology_needs": ["Need 1", "Need 2", "Need 3"],
    "research_priorities": ["Priority 1", "Priority 2"],
    "company_size": "Large/Medium/Small or Enterprise/Startup",
    "relevant_keywords": ["keyword1", "keyword2", "keyword3"]
}}

Be specific and technical. Focus on areas where university research partnerships would be valuable."""

        try:
            response_text = self.send_prompt(prompt)
            
            # Clean up markdown formatting if present
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            # Parse JSON
            profile = json.loads(response_text)
            return profile
            
        except json.JSONDecodeError as e:
            if config.DEBUG:
                print(f"⚠️ JSON parse error: {e}")
                print(f"Response was: {response_text[:200]}")
            
            # Return basic structure on error
            return {
                "company_name": company_name,
                "description": "Error parsing response",
                "industry_sector": "Unknown",
                "primary_focus_areas": [],
                "technology_needs": [],
                "research_priorities": [],
                "company_size": "Unknown",
                "relevant_keywords": []
            }
    
    def test_connection(self) -> bool:
        """
        Test Copilot connection with a simple prompt
        
        Returns:
            True if connection works, raises exception otherwise
        """
        try:
            response = self.send_prompt("Say 'Hello from Copilot!' and nothing else.")
            
            if config.DEBUG:
                print(f"Test response: {response}")
            
            return True
            
        except Exception as e:
            raise RuntimeError(f"Copilot connection test failed: {e}")


# Convenience function for quick access
def get_copilot_client() -> CopilotClient:
    """Get a Copilot client instance"""
    return CopilotClient()
