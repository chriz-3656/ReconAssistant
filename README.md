# NEURO-RECON: AI Shadow Suite

A modular web reconnaissance tool built on top of [Scrapling](https://github.com/D4Vinci/Scrapling) and powered by [Groq AI](https://groq.com/).

## Features

- **Recursive Link Discovery**: Automatically crawl the target domain to a specified depth.
- **JS Endpoint Extraction**: Parse JavaScript files for hidden endpoints and relative paths.
- **Pattern Matching**: Extract emails, URL parameters, and sensitive keywords (API keys, secrets, etc.).
- **AI Vulnerability Analysis**: Use Groq's LLMs (like Llama 3) to prioritize findings into High, Medium, and Low priorities.
- **Colorized Reports**: Clean, colorized terminal output and structured JSON reports.

## Installation

1. Clone this repository (if you haven't already).
2. Install the required dependencies:

```bash
pip install scrapling groq rich pydantic python-dotenv
```

3. (Optional) Set your Groq API key in a `.env` file:

```text
GROQ_API_KEY=your_key_here
```

## Usage

Run the assistant via the CLI:

```bash
python recon_ai/cli.py https://example.com --depth 2 --concurrent 5
```

### Options

- `target`: The URL to start the reconnaissance from.
- `--depth`: How many levels deep to follow links (default: 2).
- `--concurrent`: Number of concurrent requests (default: 5).
- `--api-key`: Your Groq API key (overrides environment variable).

## Architecture

- `core/`: Scrapling Spider implementation and crawler wrapper.
- `extractors/`: Regex-based logic for finding endpoints and patterns.
- `analysis/`: AI integration for data prioritization.
- `output/`: Report generation and formatting.

## Disclaimer

This tool is for educational and authorized security testing purposes only. Never use it on targets you do not have permission to test.
