import re
from typing import Set, Dict, List, Any

class PatternExtractor:
    # Common regex patterns for recon
    EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    # Simple parameter extraction from URLs or text
    PARAM_PATTERN = r'(?:\?|&)([^=#&\s]+)=([^#&\s]*)'
    # Sensitive keyword patterns
    SENSITIVE_KEYWORDS = [
        "api_key", "apikey", "secret", "password", "token", "auth", "bearer",
        "aws_access_key_id", "aws_secret_access_key", "database_url", "db_url"
    ]
    
    # API / Endpoint patterns often found in HTML attributes or scripts
    API_HINT_PATTERN = r'(?:"|' + "'" + r')((?:/api/|/v1/|/v2/|/graphql|/rest/)[^"\'\s<>#]+)(?:"|' + "'" + r')'

    @staticmethod
    def extract_emails(text: str) -> Set[str]:
        return set(re.findall(PatternExtractor.EMAIL_PATTERN, text))

    @staticmethod
    def extract_parameters(text: str) -> List[Dict[str, str]]:
        matches = re.findall(PatternExtractor.PARAM_PATTERN, text)
        return [{"key": m[0], "value": m[1]} for m in matches]

    @staticmethod
    def find_sensitive_patterns(text: str) -> List[str]:
        found = []
        for keyword in PatternExtractor.SENSITIVE_KEYWORDS:
            if re.search(rf'{keyword}\s*[:=]\s*["\']?([^"\'\s,;]+)["\']?', text, re.IGNORECASE):
                found.append(keyword)
        return found

    @staticmethod
    def find_api_hints(text: str) -> Set[str]:
        return set(re.findall(PatternExtractor.API_HINT_PATTERN, text))

    @staticmethod
    def extract_forms(response) -> List[Dict[str, Any]]:
        """Extracts form information from a Scrapling response object."""
        forms = []
        for form in response.css('form'):
            form_data = {
                "action": form.css('::attr(action)').get(''),
                "method": form.css('::attr(method)').get('GET').upper(),
                "inputs": []
            }
            
            for input_tag in form.css('input, textarea, select'):
                input_info = {
                    "name": input_tag.css('::attr(name)').get(''),
                    "type": input_tag.css('::attr(type)').get('text'),
                    "placeholder": input_tag.css('::attr(placeholder)').get(''),
                    "id": input_tag.css('::attr(id)').get('')
                }
                form_data["inputs"].append(input_info)
            
            forms.append(form_data)
        return forms
