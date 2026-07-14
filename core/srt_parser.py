import pysrt
import re
import codecs

class SrtManager:
    def __init__(self):
        self.subs = None
        self.filename = ""
        self.plain_texts = []
        self.full_text = ""
        self.line_to_sub_map = []

    def load(self, filename):
        self.filename = filename
        
        # OTO-ÇEVİRİ: UTF-8 without BOM yap
        try:
            with open(filename, 'rb') as f:
                raw = f.read()
            
            # Check for BOM
            if raw.startswith(codecs.BOM_UTF8):
                raw = raw[3:]
                decoded = raw.decode('utf-8')
            else:
                try:
                    decoded = raw.decode('utf-8')
                except UnicodeDecodeError:
                    decoded = raw.decode('iso-8859-9') # Turkish ANSI fallback
                    
            # CRITICAL FIX: Clean up all carriage returns to avoid \r\r\r\n accumulation bug
            decoded = re.sub(r'\r+', '', decoded)
            
            # Dosyayı BOM'suz UTF-8 olarak ez (newline='' ensures no extra \r are added)
            with open(filename, 'w', encoding='utf-8', newline='') as f:
                f.write(decoded)
                
        except Exception as e:
            print(f"Dosya dönüşüm hatası: {e}")

        # Artık güvenle utf-8 okuyabiliriz
        self.subs = pysrt.open(filename, encoding='utf-8')
        self._prepare_text()

    def _prepare_text(self):
        """Builds a plain text version of the entire SRT for Word to analyze."""
        self.plain_texts = []
        self.line_to_sub_map = []
        
        lines = []
        for i, sub in enumerate(self.subs):
            clean_text = re.sub(r'<[^>]+>', '', sub.text)
            clean_text = clean_text.replace('\n', ' ')
            
            # [000042] gibi eşsiz ve MS Word'ün yoksayacağı (rakamsal) bir belirteç ekliyoruz
            marker = f"[{i:06d}] "
            lines.append(marker + clean_text)
            
            self.line_to_sub_map.append(i) 
            self.plain_texts.append(clean_text)
            
        self.full_text = "\n".join(lines)

    def apply_correction(self, sub_index, old_word, new_word):
        """Applies correction to the original subtitle text (preserving HTML)."""
        sub = self.subs[sub_index]
        pattern = r'\b' + re.escape(old_word) + r'\b'
        
        parts = re.split(r'(<[^>]+>)', sub.text)
        replaced = False
        
        for i in range(len(parts)):
            if parts[i].startswith('<') and parts[i].endswith('>'):
                continue # HTML etiketlerini atla
                
            if not replaced:
                if re.search(pattern, parts[i], flags=re.IGNORECASE):
                    parts[i] = re.sub(pattern, new_word, parts[i], count=1, flags=re.IGNORECASE)
                    replaced = True
                elif old_word in parts[i]:
                    parts[i] = parts[i].replace(old_word, new_word, 1)
                    replaced = True
                    
        sub.text = "".join(parts)

    def save(self, filename=None):
        if not filename:
            filename = self.filename
        self.subs.save(filename, encoding='utf-8')
