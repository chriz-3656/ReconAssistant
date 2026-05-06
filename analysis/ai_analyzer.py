import os
import json
from typing import Dict, Any, List
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

class AIAnalyzer:
    AI_PROMPT_TEMPLATE = """
Analyze the following web reconnaissance data collected from a target domain.
Identify sensitive endpoints, possible vulnerabilities (such as IDOR, SSRF, XSS, exposed APIs, hardcoded credentials, or sensitive information leaks),
and rank findings into High, Medium, and Low priority.

IMPORTANT: Pay special attention to:
1. HTML Forms: Look for insecure methods (GET for sensitive data), lack of CSRF tokens, or XSS vectors in input fields.
2. API Routes: Analyze discovered API hints and endpoints for potential unauthenticated access or parameter tampering.
3. Sensitive Patterns: Check if keywords like 'secret' appear in JS files or form hidden fields.

Ignore common noise like public libraries, standard fonts, or generic stylesheets.
Return ONLY a valid, minified JSON object with the structure defined below.

Data to analyze:
{data}

Expected JSON structure:
{{
    "high_priority": [{{ "finding": "string", "reason": "string", "location": "string" }}],
    "medium_priority": [{{ "finding": "string", "reason": "string", "location": "string" }}],
    "low_priority": [{{ "finding": "string", "reason": "string", "location": "string" }}],
    "summary": "string"
}}
"""

    STRATEGY_PROMPT = """
Based on the reconnaissance data provided (including HTML forms and discovered API endpoints), act as an autonomous penetration testing orchestrator.
Analyze the findings and provide a step-by-step 'Autonomous Attack Surface Strategy'.
Suggest specific deep-dive actions, endpoints to fuzz, form inputs to test for XSS/SQLi, and manual verification steps.
Return the strategy in a professional, structured format.

Data:
{data}
"""

    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        if not GROQ_AVAILABLE:
            self.client = None
            return
        self.client = Groq(api_key=api_key)
        self.model = model

    def analyze(self, recon_data: Dict[str, Any]) -> Dict[str, Any]:
        if not self.client:
            return {"error": "Groq SDK not installed."}
        
        # Truncate large data for context window safety
        data_str = json.dumps(recon_data, indent=2)[:8000]
        prompt = self.AI_PROMPT_TEMPLATE.format(data=data_str)
        
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a senior security researcher specializing in Web AppSec and API security. Return ONLY JSON."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                response_format={"type": "json_object"}
            )
            return json.loads(completion.choices[0].message.content)
        except Exception as e:
            return {"error": str(e)}

    def generate_strategy(self, recon_data: Dict[str, Any]) -> str:
        if not self.client:
            return "AI Analysis unavailable."
            
        data_str = json.dumps(recon_data, indent=2)[:8000]
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are an autonomous Red Team orchestrator and bug bounty expert."},
                    {"role": "user", "content": self.STRATEGY_PROMPT.format(data=data_str)}
                ],
                model=self.model
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Strategy generation failed: {str(e)}"

    def chat(self, recon_data: Dict[str, Any], user_msg: str, history: List[Dict[str, str]]) -> str:
        if not self.client:
            return "Neural Chat unavailable."
            
        context = f"Context (Recon Data): {json.dumps(recon_data)[:4000]}..."
        system_msg = {
            "role": "system", 
            "content": f"You are the NEURO-RECON Shadow AI. You are helping a researcher interrogate reconnaissance data including forms, inputs, and API endpoints.\n{context}"
        }
        
        messages = [system_msg] + history + [{"role": "user", "content": user_msg}]
        
        try:
            completion = self.client.chat.completions.create(
                messages=messages,
                model=self.model
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Neural link error: {str(e)}"
