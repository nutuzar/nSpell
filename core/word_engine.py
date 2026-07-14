import win32com.client
import pythoncom
import re

class SpellError:
    def __init__(self, original_word, suggestions, sub_index, context_text):
        self.original_word = original_word
        self.suggestions = suggestions
        self.sub_index = sub_index
        self.context_text = context_text # The 2-line plain text to show to user

class WordEngine:
    def __init__(self):
        self.word_app = None
        self.doc = None

    def start(self):
        pythoncom.CoInitialize() # Needed for COM in threads
        self.word_app = win32com.client.Dispatch("Word.Application")
        self.word_app.Visible = False
        # Optional: Disable grammar check to speed up spelling, or enable it if we want it.
        # The user requested spell & grammar.

    def stop(self):
        if self.doc:
            self.doc.Close(False)
            self.doc = None
        if self.word_app:
            self.word_app.Quit()
            self.word_app = None
        pythoncom.CoUninitialize()

    def analyze_text(self, full_text, srt_manager, dictionaries):
        """
        Loads the text into Word and extracts all errors.
        Applies dictionaries (whitelist, trimmings) before yielding errors.
        """
        if not self.word_app:
            self.start()

        self.doc = self.word_app.Documents.Add()
        self.doc.Content.Text = full_text
        
        from core.config import settings
        lang_id = 1033 if settings.target_lang == "en" else 1055
        self.doc.Content.LanguageID = lang_id

        # Get spelling errors
        spelling_errors = self.doc.SpellingErrors
        
        # LANGUAGE MISMATCH CHECK
        # If more than 30% of the document is flagged as spelling errors, it's almost certainly the wrong language selected.
        # Word counts punctuation as words, so we can be generous.
        total_words = self.doc.Words.Count
        if total_words > 0 and spelling_errors.Count > total_words * 0.3:
            raise Exception(f"Çok fazla imla hatası bulundu ({spelling_errors.Count} hata). Lütfen doğru Hedef Dili (TR/EN) seçtiğinizden emin olun!")
        elif spelling_errors.Count > 2000:
            raise Exception(f"Aşırı fazla imla hatası tespit edildi ({spelling_errors.Count} hata). Lütfen hedef dili kontrol edin.")

        errors = []
        
        # Iterate over errors
        # Note: COM objects iteration can be weird.
        for i in range(1, spelling_errors.Count + 1):
            err = spelling_errors.Item(i)
            word_text = err.Text.strip()
            
            # --- PRE-WORD FILTERS (Dictionaries) ---
            
            # 1. Trimming (Apostrophe cut: Paris'e -> Paris)
            base_word = word_text.split("'")[0].split("’")[0]
            
            # If word is an apostrophe suffix (e.g. "Paris'e" -> word_text="e"), Word flags the suffix.
            # We must recover the prefix to see if the whole word is whitelisted.
            # Start position in Word doc for this error:
            start_pos = err.Start
            text_up_to_err = self.doc.Range(0, start_pos).Text
            
            if text_up_to_err and text_up_to_err[-1] in ["'", "’"]:
                parts = re.split(r'[^a-zA-ZçğıöşüÇĞİÖŞÜ]', text_up_to_err[:-1])
                if parts:
                    prefix_word = parts[-1]
                    if dictionaries.is_whitelisted(prefix_word):
                        continue
            
            # 2. Check Whitelists (Characters & Places)
            if dictionaries.is_whitelisted(base_word):
                continue
            # Get text up to the error to find our bulletproof marker
            start_pos = err.Start
            text_up_to_err = self.doc.Range(0, start_pos).Text
            
            # BULLETPROOF INDEXING:
            # We search backwards for the last marker e.g. [000042]
            markers = re.findall(r'\[(\d{6})\]', text_up_to_err)
            if markers:
                sub_index = int(markers[-1])
            else:
                continue # Marker bulunamazsa bu hatayı atla (çok nadir bir hata durumu)
            
            # Get suggestions from the specific error Range (this forces Word to use the LanguageID of the document!)
            suggs = err.GetSpellingSuggestions()
            suggestions = [s.Name for s in suggs]
            
            # --- POST-WORD FILTERS (Silent Executioners) ---
            
            # 1. Repeated Word Filter
            # If the word immediately preceding this error is exactly the same word,
            # and there's no punctuation or newline between them, we skip it.
            # `text_up_to_err` is the string right before the error.
            if text_up_to_err.strip().lower().endswith(word_text.lower()):
                # Check what is between them. Usually just space.
                # If there's punctuation like . , ! ? or \n, don't skip.
                tail = text_up_to_err[text_up_to_err.lower().rfind(word_text.lower()) + len(word_text):]
                if not any(p in tail for p in ['.', ',', '!', '?', ';', ':', '\r', '\n']):
                    continue
            
            # 2. Circumflex filter
            if dictionaries.should_ignore_circumflex(word_text, suggestions):
                continue
                
            # Context formatting
            context_text = srt_manager.plain_texts[sub_index]
            
            errors.append(SpellError(word_text, suggestions, sub_index, context_text))

        return errors
