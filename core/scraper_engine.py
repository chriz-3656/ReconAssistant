import asyncio
from typing import List, Dict, Any, Set, Optional
from urllib.parse import urlparse

from scrapling.spiders import Spider, Request, Response
from extractors.js_endpoint_extractor import JSEndpointExtractor
from extractors.pattern_extractor import PatternExtractor

class ReconSpider(Spider):
    name = "recon_spider"

    def __init__(self, start_urls: List[str], depth: int = 2, concurrent_requests: int = 5, *args, **kwargs):
        self.concurrent_requests = concurrent_requests
        super().__init__(*args, **kwargs)
        self.start_urls = start_urls
        self.max_depth = depth
        self.results = {
            "urls": set(),
            "js_files": set(),
            "endpoints": set(),
            "emails": set(),
            "sensitive_patterns": set(),
            "parameters": [],
            "forms": [],
            "api_hints": set()
        }
        self.allowed_domains = {urlparse(url).netloc for url in start_urls}

    async def parse(self, response: Response):
        current_depth = response.request.meta.get("depth", 0)
        self.results["urls"].add(response.url)

        # 1. Extract patterns from HTML
        text_content = response.text
        self.results["emails"].update(PatternExtractor.extract_emails(text_content))
        self.results["sensitive_patterns"].update(PatternExtractor.find_sensitive_patterns(text_content))
        self.results["parameters"].extend(PatternExtractor.extract_parameters(response.url))
        self.results["parameters"].extend(PatternExtractor.extract_parameters(text_content))
        
        # 2. Extract Forms & Input fields
        forms = PatternExtractor.extract_forms(response)
        for form in forms:
            # Resolve relative action URLs
            if form["action"]:
                form["action"] = response.urljoin(form["action"])
            self.results["forms"].append(form)

        # 3. Extract API hints from HTML attributes/scripts
        self.results["api_hints"].update(PatternExtractor.find_api_hints(text_content))

        # 4. Extract JS files
        js_srcs = response.css('script[src]::attr(src)').getall()
        for src in js_srcs:
            js_url = response.urljoin(src)
            if js_url not in self.results["js_files"]:
                self.results["js_files"].add(js_url)
                yield Request(js_url, callback=self.parse_js, meta={"depth": current_depth})

        # 5. Follow links if depth allows
        if current_depth < self.max_depth:
            links = response.css('a::attr(href)').getall()
            for link in links:
                next_url = response.urljoin(link)
                if self.is_allowed(next_url):
                    yield response.follow(next_url, callback=self.parse, meta={"depth": current_depth + 1})

    async def parse_js(self, response: Response):
        # Extract endpoints from JS content
        js_content = response.text
        endpoints = JSEndpointExtractor.extract_endpoints(js_content, base_url=response.url)
        self.results["endpoints"].update(endpoints)
        
        # Also check for sensitive patterns and API hints in JS
        self.results["sensitive_patterns"].update(PatternExtractor.find_sensitive_patterns(js_content))
        self.results["api_hints"].update(PatternExtractor.find_api_hints(js_content))
        
        yield None

    def is_allowed(self, url: str) -> bool:
        parsed_url = urlparse(url)
        return parsed_url.netloc in self.allowed_domains

    def get_final_results(self) -> Dict[str, Any]:
        return {
            "urls": list(self.results["urls"]),
            "js_files": list(self.results["js_files"]),
            "endpoints": list(self.results["endpoints"]),
            "api_hints": list(self.results["api_hints"]),
            "emails": list(self.results["emails"]),
            "sensitive_patterns": list(self.results["sensitive_patterns"]),
            "parameters": self.results["parameters"],
            "forms": self.results["forms"]
        }
