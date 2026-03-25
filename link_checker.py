import sys
import io
# Force return output in UTF-8 to prevent exceptions on Windows with Emojis
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import argparse
import urllib.parse
import re
import requests
from bs4 import BeautifulSoup
from thefuzz import fuzz

def get_url_words(url):
    """Extracts relevant words from the URL (domain and path) to compare with the title."""
    parsed = urllib.parse.urlparse(url)
    
    netloc = parsed.netloc.replace('www.', '')
    domain_parts = netloc.split('.')[:-1]
    
    path = parsed.path
    path_words = re.sub(r'[^a-zA-Z0-9]', ' ', path).split()
    
    words = domain_parts + path_words
    return ' '.join(words).lower()

def check_link(url):
    """Verifies HTTP status and title coherence with the URL."""
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
        
    print(f"🔍 Verifying: {url}")
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, timeout=10, headers=headers)
        status = response.status_code
        
        if status >= 400:
            print(f"❌ Error: Page returned status code {status} (Not Found or Error).")
            return False
            
        print(f"✅ Status OK: {status}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        title_tag = soup.find('title')
        
        if not title_tag or not title_tag.string:
            print("⚠️ Warning: No <title> tag found on the page.")
            return True
        
        title = title_tag.string.strip()
        print(f"📄 Found Title: '{title}'")
        
        url_words = get_url_words(url)
        title_words = title.lower()
        
        coherence_score = fuzz.token_set_ratio(url_words, title_words)
        
        print(f"🧠 Keywords extracted from URL: '{url_words}'")
        print(f"📊 Coherence Score: {coherence_score}/100")
        
        if coherence_score >= 50:
            print("✅ URL and title have good coherence.")
        elif coherence_score >= 30:
            print("⚠️ Coherence is low. Might not be closely related.")
        else:
            print("❌ No apparent relationship between the URL and the page title.")
            
        return True
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Error. Could not access the URL: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Link Status & Title Coherence Checker")
    parser.add_argument("urls", nargs="*", help="URLs to check (optional)")
    parser.add_argument("-f", "--file", help="Text file with one URL per line")
    
    args = parser.parse_args()
    urls_to_check = []
    
    if args.urls:
        urls_to_check.extend(args.urls)
        
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                urls_to_check.extend([line.strip() for line in f if line.strip()])
        except Exception as e:
            print(f"Error reading file '{args.file}': {e}")
            sys.exit(1)
            
    if not urls_to_check:
        print("--- Interactive Link Checker ---")
        print("Type 'exit' or press Ctrl+C to quit.")
        while True:
            try:
                url = input("\n🌐 Enter a URL: ").strip()
                if url.lower() in ('exit', 'quit'):
                    break
                if url:
                    check_link(url)
            except KeyboardInterrupt:
                print("\nExiting...")
                break
    else:
        for i, url in enumerate(urls_to_check):
            if i > 0:
                print("\n" + "-" * 50 + "\n")
            check_link(url)

if __name__ == "__main__":
    main()
