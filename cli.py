import argparse
import asyncio
import os
import sys
from dotenv import load_dotenv

# Ensure the parent directory is in the path so we can import recon_ai and scrapling
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import ReconAssistant

async def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Bug Bounty Recon Assistant powered by Scrapling and Groq AI")
    parser.add_argument("target", help="Target URL (e.g., https://example.com)")
    parser.add_argument("--depth", type=int, default=2, help="Crawl depth (default: 2)")
    parser.add_argument("--concurrent", type=int, default=5, help="Concurrent requests (default: 5)")
    parser.add_argument("--api-key", help="Groq API Key (or set GROQ_API_KEY env var)")
    
    args = parser.parse_args()
    
    api_key = args.api_key or os.getenv("GROQ_API_KEY")
    
    assistant = ReconAssistant(
        target_url=args.target,
        groq_api_key=api_key,
        depth=args.depth,
        concurrent=args.concurrent
    )
    
    await assistant.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] Reconnaissance interrupted by user.")
        sys.exit(1)
