# Deep Link Analyzer (Anti-Bot)

A deep-crawling Python application designed to verify HTTP status codes and semantic coherence between a URL and its page title across a domain, seamlessly bypassing enterprise-level Bot Protection Firewalls (WAFs).

## Features
- **Deep Web Crawling**: Provide a single root URL, and the App automatically parses up to 50 internal sub-pages.
- **Smart DOM Extraction**: Automatically purges repetitive structural elements from the DOM (`<header>`, `<footer>`, `<nav>`) to prevent analyzing irrelevant or duplicate links.
- **WAF & Bot Bypass Engine**: Uses Playwright via an invisible Chrome backend (`headless=True`) to seamlessly avoid 403 Forbidden blocks from modern Cloudflare, Datadome, or Akamai protected systems.
- **Semantic Coherence Checking**: Extracts URL keywords and contrasts them with the HTML `<title>` tag via fuzzy logic (`thefuzz`) to spot disingenuous or broken URL redirect architectures.
- **Comprehensive Problem Summary**: Groups failed or low-coherence links into an easy-to-read "Blacklist" summary at the payload's conclusion, showing both the HTTP/Coherence error and the Link's original UI tag (Label).

## Requirements
The project relies on the following standard python libraries:
```text
requests
beautifulsoup4
thefuzz
playwright
```

## Installation
Ensure you have Python 3.7+ installed.

1. Install standard dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Install the Playwright chromium browser binaries:
   ```bash
   playwright install chromium
   ```

## Usage
### 1. Graphical User Interface (GUI)
Launch the dark mode scanning application:
```bash
python link_gui.py
```
- Paste the URL in the text box.
- Press **Start Deep Crawl**. 
- Follow the live hacker-style console logs!

### 2. Standalone Terminal Checker
For simplified (non-Playwright) standard HTTP validation tasks:
```bash
# Check multiple links from the prompt:
python link_checker.py https://python.org https://github.com

# Check a list of links located in a text file:
python link_checker.py -f links.txt

# Or simply start Interactive Mode:
python link_checker.py
```
