import re
from typing import Set
from urllib.parse import urljoin

class JSEndpointExtractor:
    # Regex for finding relative and absolute paths in JS files
    # This is a basic pattern, can be improved
    ENDPOINT_PATTERN = r'["\']((?:/|\.\./|\./)[^"\'\s<>#]+|https?://[^"\'\s<>#]+)["\']'

    @staticmethod
    def extract_endpoints(js_content: str, base_url: str = "") -> Set[str]:
        endpoints = set()
        matches = re.findall(JSEndpointExtractor.ENDPOINT_PATTERN, js_content)
        
        for match in matches:
            # Filter out common false positives like file extensions that aren't usually endpoints
            if any(match.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.css', '.svg', '.woff', '.woff2']):
                continue
            
            if match.startswith('http'):
                endpoints.add(match)
            elif base_url:
                endpoints.add(urljoin(base_url, match))
            else:
                endpoints.add(match)
                
        return endpoints
