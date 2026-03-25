import tkinter as tk
from tkinter import ttk
import urllib.parse
import re
import threading
from bs4 import BeautifulSoup
from thefuzz import fuzz
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

def get_url_words(url):
    parsed = urllib.parse.urlparse(url)
    netloc = parsed.netloc.replace('www.', '')
    domain_parts = netloc.split('.')[:-1]
    path = parsed.path
    path_words = re.sub(r'[^a-zA-Z0-9]', ' ', path).split()
    words = domain_parts + path_words
    return ' '.join(words).lower()

def evaluate_coherence(url, title):
    url_words = get_url_words(url)
    title_words = title.strip().lower()
    coherence_score = fuzz.token_set_ratio(url_words, title_words)
    
    if coherence_score >= 50:
        verdict = "✅ The link and title show good coherence."
    elif coherence_score >= 30:
        verdict = "⚠️ Coherence is low. Might not be directly related."
    else:
        verdict = "❌ No apparent relationship between the URL and the page title."
        
    return {
        "url_words": url_words,
        "coherence": coherence_score,
        "verdict": verdict,
        "title": title.strip()
    }

class LinkCheckerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Deep Anti-Bot Link Checker (Playwright Engine)")
        self.root.geometry("850x700")
        self.root.configure(bg="#f4f4f4")
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background="#f4f4f4")
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TLabel", background="#f4f4f4", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), foreground="#333333")
        
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        lbl_title = ttk.Label(main_frame, text="🛡️ Deep Link Analyzer (Playwright)", style="Header.TLabel")
        lbl_title.pack(pady=(0, 20))
        
        frame_input = ttk.Frame(main_frame)
        frame_input.pack(fill=tk.X, pady=(0, 10))
        
        lbl_url = ttk.Label(frame_input, text="Protected URL:")
        lbl_url.pack(side=tk.LEFT, padx=(0, 10))
        
        self.entry_url = ttk.Entry(frame_input, width=55, font=("Segoe UI", 10))
        self.entry_url.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry_url.bind("<Return>", lambda event: self.start_analysis())
        
        self.btn_verify = ttk.Button(frame_input, text="Start Deep Crawl", command=self.start_analysis)
        self.btn_verify.pack(side=tk.LEFT, padx=(10, 0))
        
        lbl_info = ttk.Label(main_frame, text="Using a real Chrome engine to bypass WAF & Interstitials (Max. 50 subpages).", foreground="#777777", font=("Segoe UI", 9))
        lbl_info.pack(anchor=tk.W, pady=(0, 10))
        
        self.text_result = tk.Text(main_frame, height=22, font=("Consolas", 11), bg="#1e1e1e", fg="#d4d4d4", state=tk.DISABLED, relief=tk.FLAT, padx=10, pady=10)
        self.text_result.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(self.text_result, command=self.text_result.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_result.config(yscrollcommand=scrollbar.set)

    def format_report(self, text, color=None, bold=False):
        self.text_result.config(state=tk.NORMAL)
        tags = ()
        if color or bold:
            tag_name = f"style_{str(color).replace('#', '')}_{bold}"
            kwargs = {}
            if color: kwargs['foreground'] = color
            if bold: kwargs['font'] = ("Consolas", 11, "bold")
            self.text_result.tag_config(tag_name, **kwargs)
            tags = (tag_name,)
            
        self.text_result.insert(tk.END, text + "\n", tags)
        self.text_result.config(state=tk.DISABLED)
        self.text_result.see(tk.END)

    def start_analysis(self):
        url = self.entry_url.get().strip()
        if not url: return
            
        self.btn_verify.config(state=tk.DISABLED, text="Analyzing...")
        self.text_result.config(state=tk.NORMAL)
        self.text_result.delete(1.0, tk.END)
        self.text_result.config(state=tk.DISABLED)
        
        self.format_report(f"⏳ Booting Background Chrome Browser...", color="#9cdcfe")
        
        thread = threading.Thread(target=self.run_analysis_thread, args=(url,))
        thread.daemon = True
        thread.start()

    def run_analysis_thread(self, url):
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        domain = urllib.parse.urlparse(url).netloc
            
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1280, 'height': 720}
                )
                page = context.new_page()
                
                self.root.after(0, self.format_report, f"📡 Navigating to: {url}", "#dcdcaa")
                
                try:
                    response = page.goto(url, wait_until="domcontentloaded", timeout=20000)
                    status = response.status if response else 200
                    
                    if status >= 400:
                        self.root.after(0, self.show_main_results, {"url": url, "error": f"HTTP Status code {status}", "status": status})
                        return
                        
                    title = page.title()
                    content = page.content()
                    
                    if not title:
                        self.root.after(0, self.show_main_results, {"url": url, "error": "Page has no title", "status": status})
                        return
                        
                    eval_data = evaluate_coherence(url, title)
                    main_result = {
                        "url": url, "error": None, "status": status,
                        "title": eval_data["title"], "url_words": eval_data["url_words"],
                        "coherence": eval_data["coherence"], "verdict": eval_data["verdict"]
                    }
                    self.root.after(0, self.show_main_results, main_result)
                    
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    # EXCLUDE HEADERS, FOOTERS AND NAVS
                    # 1. Remove standard HTML5 tags
                    for el in soup(['header', 'footer', 'nav']):
                        el.extract()
                        
                    # 2. Remove elements by ID or Class
                    for el in soup.find_all(lambda tag: tag.has_attr('id') and any(w in tag['id'].lower() for w in ['header', 'footer', 'nav'])):
                        el.extract()
                    for el in soup.find_all(lambda tag: tag.has_attr('class') and any(w in ' '.join(tag['class']).lower() for w in ['header', 'footer', 'nav'])):
                        el.extract()
                        
                    internal_links = {}
                    
                    for a in soup.find_all('a', href=True):
                        href = a['href']
                        full_url = urllib.parse.urljoin(url, href)
                        parsed = urllib.parse.urlparse(full_url)
                        clean_url = urllib.parse.urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', '', ''))
                        
                        if parsed.netloc == domain and clean_url != url and clean_url.startswith(('http://', 'https://')):
                            if not any(clean_url.endswith(ext) for ext in ['.png', '.jpg', '.pdf', '.css', '.js', '.zip', '.mp4']):
                                if clean_url not in internal_links:
                                    link_text = a.get_text(strip=True)
                                    if not link_text and a.get('title'):
                                        link_text = a.get('title')
                                    internal_links[clean_url] = link_text if link_text else "No text"
                                
                    internal_links_list = list(internal_links.items())[:50]
                    
                    if not internal_links_list:
                        self.root.after(0, self.format_report, "\n⚠️ No valid internal links found in the DOM.", "#ce9178")
                        return
                        
                    self.root.after(0, self.format_report, f"\n🔎 Extracted {len(internal_links_list)} valid subpages. Navigating to each...", "#4ec9b0", True)
                    
                    problematic_links = []
                    
                    for i, (link, label) in enumerate(internal_links_list, 1):
                        self.root.after(0, self.format_report, f"\n[{i}/{len(internal_links_list)}] Analyzing: '{label}' -> {link}", "#808080")
                        
                        try:
                            sub_page = context.new_page()
                            sub_response = sub_page.goto(link, wait_until="domcontentloaded", timeout=15000)
                            sub_status = sub_response.status if sub_response else 200
                            
                            if sub_status >= 400:
                                link_res = {"error": f"HTTP {sub_status}"}
                            else:
                                sub_title = sub_page.title()
                                if sub_title:
                                    sub_eval = evaluate_coherence(link, sub_title)
                                    link_res = {
                                        "error": None, "title": sub_eval["title"],
                                        "coherence": sub_eval["coherence"], "verdict": sub_eval["verdict"]
                                    }
                                else:
                                    link_res = {"error": "No title"}
                                    
                            sub_page.close()
                            
                        except PlaywrightTimeoutError:
                            link_res = {"error": "Timeout after 15s"}
                            sub_page.close()
                        except Exception as e:
                            link_res = {"error": f"Load failure: {e}"}
                            
                        self.root.after(0, self.show_internal_result, link_res)
                        
                        is_error = bool(link_res.get("error"))
                        coh = link_res.get("coherence")
                        is_low_coh = (coh is not None and isinstance(coh, (int, float)) and coh < 50)
                        
                        if is_error or is_low_coh:
                            problematic_links.append({"url": link, "label": label, "result": link_res})
                            
                    if problematic_links:
                        self.root.after(0, self.format_report, "\n⚠️ --- SUMMARY OF PROBLEMATIC LINKS --- ⚠️", "#d7ba7d", True)
                        for prob in problematic_links:
                            prob_url = prob["url"]
                            prob_label = prob["label"]
                            res = prob["result"]
                            
                            display_text = f"'{prob_label}' -> {prob_url}"
                            
                            if res.get("error"):
                                self.root.after(0, self.format_report, f"❌ {display_text}\n   Reason: {res['error']}", "#f44336")
                            else:
                                self.root.after(0, self.format_report, f"⚠️ {display_text}\n   Reason: Low Coherence ({res['coherence']}/100)", "#d7ba7d")
                                
                except Exception as e:
                    self.root.after(0, self.show_main_results, {"url": url, "error": f"Browser crash: {e}", "status": None})
                    
                finally:
                    browser.close()
                    
        except Exception as e:
            self.root.after(0, self.format_report, f"\n❌ Fatal Error. Please check Playwright installation: {e}", "#f44336", True)
            
        finally:
            self.root.after(0, self.format_report, "\n========= ANALYSIS COMPLETE =========", "#569cd6", True)
            self.root.after(0, self.finish_analysis)

    def show_main_results(self, result):
        self.format_report("================ BASE REPORT ================", bold=True)
        self.format_report(f"🔗 Domain: {result['url']}", color="#9cdcfe")
        
        if result["error"]:
            self.format_report(f"❌ ERROR:   {result['error']}", color="#f44336", bold=True)
        else:
            self.format_report(f"✅ Status:    {result['status']} OK", color="#4ec9b0")
            self.format_report(f"📄 Title:     '{result['title']}'")
            self.format_report(f"🧠 KeyWords:  '{result['url_words']}'")
            
            color_verdict = "#4ec9b0" if result['coherence'] >= 50 else ("#d7ba7d" if result['coherence'] >= 30 else "#f44336")
            self.format_report(f"📊 Relation:  {result['coherence']}/100 -> {result['verdict']}", color=color_verdict)

    def show_internal_result(self, result):
        if result["error"]:
            self.format_report(f"  ❌ Error: {result['error']}", color="#f44336")
        else:
            color_score = "#4ec9b0" if result['coherence'] >= 50 else ("#d7ba7d" if result['coherence'] >= 30 else "#f44336")
            self.format_report(f"  📄 '{result['title']}'", color="#d4d4d4")
            self.format_report(f"  📊 Coherence: {result['coherence']}/100 - {result['verdict']}", color=color_score)
            
    def finish_analysis(self):
        self.btn_verify.config(state=tk.NORMAL, text="Start Deep Crawl")

if __name__ == "__main__":
    root = tk.Tk()
    app = LinkCheckerGUI(root)
    root.mainloop()
