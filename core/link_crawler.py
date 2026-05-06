import asyncio
from typing import List, Dict, Any
from core.scraper_engine import ReconSpider

class LinkCrawler:
    def __init__(self, target_url: str, depth: int = 2, concurrent_requests: int = 5):
        self.target_url = target_url
        self.depth = depth
        self.concurrent_requests = concurrent_requests

    async def run(self) -> Dict[str, Any]:
        spider = ReconSpider(
            start_urls=[self.target_url],
            depth=self.depth,
            concurrent_requests=self.concurrent_requests
        )
        # Using stream() to run the spider asynchronously
        async for _ in spider.stream():
            pass
        
        return spider.get_final_results()
