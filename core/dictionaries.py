import geonamescache
import re
import requests
from bs4 import BeautifulSoup
from core.config import settings
try:
    from curl_cffi import requests as curl_requests
except ImportError:
    curl_requests = None

class SmartDictionaries:
    def __init__(self):
        self.whitelist = set()
        import os
        self.user_dict_file = os.path.join(os.path.dirname(__file__), "..", "user_dictionary.txt")
        self.load_geonames()
        self.load_user_dict()
        
    def load_user_dict(self):
        import os
        if os.path.exists(self.user_dict_file):
            with open(self.user_dict_file, "r", encoding="utf-8") as f:
                for line in f:
                    word = line.strip()
                    if word:
                        self.whitelist.add(word.lower())
        
    def load_geonames(self):
        gc = geonamescache.GeonamesCache()
        
        # Add Countries
        countries = gc.get_countries()
        for code, data in countries.items():
            self.whitelist.add(data['name'].lower())
            
        # Add Cities
        cities = gc.get_cities()
        for geoid, data in cities.items():
            self.whitelist.add(data['name'].lower())
            # Some names have variations, adding alternatenames might be too heavy but let's stick to main name
            
        print(f"Geonames loaded. {len(self.whitelist)} locations added.")

    def add_to_whitelist(self, word):
        word_lower = word.lower()
        if word_lower not in self.whitelist:
            self.whitelist.add(word_lower)
            try:
                with open(self.user_dict_file, "a", encoding="utf-8") as f:
                    f.write(word_lower + "\n")
            except Exception as e:
                print("Kullanıcı sözlüğüne yazılamadı:", e)

    def is_whitelisted(self, word):
        return word.lower() in self.whitelist

    def should_ignore_circumflex(self, original_word, suggestions):
        if not settings.ignore_circumflex or not suggestions:
            return False
            
        first_suggestion = suggestions[0]
        # Ignore case for comparison
        w1 = original_word.lower()
        w2 = first_suggestion.lower()
        
        # Replace circumflex letters with normal ones
        replacements = {'â': 'a', 'î': 'i', 'û': 'u', 'ô': 'o'}
        
        for k, v in replacements.items():
            w1 = w1.replace(k, v)
            w2 = w2.replace(k, v)
            
        return w1 == w2

    def fetch_tmdb_characters(self, movie_name, year=""):
        """Fetches character names from TMDB using scraper first, API as fallback."""
        characters = set()
        tmdb_id = None
        is_tv = False
        
        tmdb_lang = "en-US" if settings.target_lang == "en" else "tr-TR"
        
        # --- IMDb ID Resolution via Cinemeta API ---
        if movie_name.lower().startswith("tt") and len(movie_name) >= 7:
            resolved_name = None
            try:
                # Try series first
                r = requests.get(f"https://v3-cinemeta.strem.io/meta/series/{movie_name.lower()}.json", timeout=5)
                if r.status_code == 200 and r.json().get("meta"):
                    resolved_name = r.json()["meta"].get("name")
                else:
                    # Try movie
                    r = requests.get(f"https://v3-cinemeta.strem.io/meta/movie/{movie_name.lower()}.json", timeout=5)
                    if r.status_code == 200 and r.json().get("meta"):
                        resolved_name = r.json()["meta"].get("name")
            except:
                pass
            
            if resolved_name:
                movie_name = resolved_name
        
        # 1. Scrape search page
        search_url = f"https://www.themoviedb.org/search?query={requests.utils.quote(movie_name)}&language={tmdb_lang}"
        res_s = None
        if curl_requests:
            try:
                res_s = curl_requests.get(search_url, impersonate="chrome120", timeout=10)
            except: pass
        if not res_s:
            try:
                res_s = requests.get(search_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            except: pass
            
        if res_s and res_s.status_code == 200:
            soup_s = BeautifulSoup(res_s.content, 'html.parser')
            results_div = soup_s.find('div', class_='search_results')
            if results_div:
                for a in results_div.find_all('a'):
                    href = a.get('href', '')
                    if href and (href.startswith('/movie/') or href.startswith('/tv/')):
                        m = re.search(r'/(movie|tv)/(\d+)', href)
                        if m:
                            is_tv = (m.group(1) == 'tv')
                            tmdb_id = m.group(2)
                            break
                            
        # 2. Scrape cast page
        if tmdb_id:
            media_type = "tv" if is_tv else "movie"
            cast_url = f"https://www.themoviedb.org/{media_type}/{tmdb_id}/cast?language={tmdb_lang}"
            res_c = None
            if curl_requests:
                try: res_c = curl_requests.get(cast_url, impersonate="chrome120", timeout=10)
                except: pass
            if not res_c:
                try: res_c = requests.get(cast_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
                except: pass
                
            if res_c and res_c.status_code == 200:
                soup = BeautifulSoup(res_c.content, 'html.parser')
                
                official_title = movie_name
                title_div = soup.find('div', class_='title')
                if title_div and title_div.find('h2'):
                    h2 = title_div.find('h2')
                    a_tag = h2.find('a')
                    span_tag = h2.find('span', class_='release_date')
                    if a_tag:
                        t_name = a_tag.text.strip()
                        t_year = span_tag.text.strip() if span_tag else ""
                        official_title = f"{t_name} {t_year}".strip()

                # characters are often in spans or p with class 'character'
                chars = soup.find_all(class_='character')
                for c in chars:
                    char_name = c.text.strip()
                    # Names might be like "John Doe / Mr. Smith", split and clean
                    for part in re.split(r'[/,]', char_name):
                        part = part.strip()
                        # Extract first names and last names separately
                        for word in part.split():
                            clean_word = re.sub(r'[^A-Za-zçğıöşüÇĞİÖŞÜ]', '', word)
                            if len(clean_word) > 2:
                                characters.add(clean_word.lower())
                
                if characters:
                    self.whitelist.update(characters)
                    print(f"TMDB Scraper ile {len(characters)} karakter adı eklendi.")
                    return list(characters), official_title, media_type
                    
        # 3. Fallback to API
        api_key = settings.tmdb_api_key
        if not characters and api_key and tmdb_id:
            api_url = f"https://api.themoviedb.org/3/{media_type}/{tmdb_id}/credits?api_key={api_key}&language={tmdb_lang}"
            try:
                res_api = requests.get(api_url, timeout=10).json()
                cast = res_api.get("cast", [])
                for member in cast:
                    char_name = member.get("character", "")
                    for part in re.split(r'[/,]', char_name):
                        for word in part.split():
                            clean_word = re.sub(r'[^A-Za-zçğıöşüÇĞİÖŞÜ]', '', word)
                            if len(clean_word) > 2:
                                characters.add(clean_word.lower())
                if characters:
                    self.whitelist.update(characters)
                    print(f"TMDB API ile {len(characters)} karakter adı eklendi.")
                    return list(characters), movie_name, media_type
            except Exception as e:
                print("TMDB API Hatası:", e)
                
        return [], movie_name, "movie"
