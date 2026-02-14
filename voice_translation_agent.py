import speech_recognition as sr
from gtts import gTTS
import pyttsx3
import os
import tempfile
from playsound import playsound
import time
import warnings
warnings.filterwarnings('ignore')

# Import working translation library
try:
    import translators as ts
    TRANSLATION_AVAILABLE = True
except ImportError:
    TRANSLATION_AVAILABLE = False
    print("Warning: translators library not installed. Install with: pip install translators")

class VoiceTranslationAgent:
    def __init__(self, source_lang='auto', target_lang='es'):
        """
        Initialize the Voice Translation Agent
        
        Args:
            source_lang: Source language code (e.g., 'en', 'es', 'fr')
            target_lang: Target language code
        """
        self.recognizer = sr.Recognizer()
        self.source_lang = source_lang
        self.target_lang = target_lang
        
        # Initialize text-to-speech engine
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        self.tts_engine.setProperty('volume', 0.9)
        
        # Available languages for translation
        self.languages = self.get_supported_languages()
        
        # Cache for translations
        self.translation_cache = {}
        
        print(f"Voice Translation Agent initialized")
        print(f"Source: {source_lang} (auto-detect)" if source_lang == 'auto' else f"Source: {source_lang}")
        print(f"Target: {target_lang}")
    
    def get_supported_languages(self):
        """Get all supported languages"""
        languages = {
            'af': 'Afrikaans',
            'sq': 'Albanian',
            'am': 'Amharic',
            'ar': 'Arabic',
            'hy': 'Armenian',
            'az': 'Azerbaijani',
            'eu': 'Basque',
            'be': 'Belarusian',
            'bn': 'Bengali',
            'bs': 'Bosnian',
            'bg': 'Bulgarian',
            'ca': 'Catalan',
            'ceb': 'Cebuano',
            'zh': 'Chinese',
            'zh-CN': 'Chinese Simplified',
            'zh-TW': 'Chinese Traditional',
            'co': 'Corsican',
            'hr': 'Croatian',
            'cs': 'Czech',
            'da': 'Danish',
            'nl': 'Dutch',
            'en': 'English',
            'eo': 'Esperanto',
            'et': 'Estonian',
            'fi': 'Finnish',
            'fr': 'French',
            'fy': 'Frisian',
            'gl': 'Galician',
            'ka': 'Georgian',
            'de': 'German',
            'el': 'Greek',
            'gu': 'Gujarati',
            'ht': 'Haitian Creole',
            'ha': 'Hausa',
            'haw': 'Hawaiian',
            'he': 'Hebrew',
            'hi': 'Hindi',
            'hmn': 'Hmong',
            'hu': 'Hungarian',
            'is': 'Icelandic',
            'ig': 'Igbo',
            'id': 'Indonesian',
            'ga': 'Irish',
            'it': 'Italian',
            'ja': 'Japanese',
            'jw': 'Javanese',
            'kn': 'Kannada',
            'kk': 'Kazakh',
            'km': 'Khmer',
            'ko': 'Korean',
            'ku': 'Kurdish',
            'ky': 'Kyrgyz',
            'lo': 'Lao',
            'la': 'Latin',
            'lv': 'Latvian',
            'lt': 'Lithuanian',
            'lb': 'Luxembourgish',
            'mk': 'Macedonian',
            'mg': 'Malagasy',
            'ms': 'Malay',
            'ml': 'Malayalam',
            'mt': 'Maltese',
            'mi': 'Maori',
            'mr': 'Marathi',
            'mn': 'Mongolian',
            'my': 'Myanmar (Burmese)',
            'ne': 'Nepali',
            'no': 'Norwegian',
            'ny': 'Nyanja (Chichewa)',
            'ps': 'Pashto',
            'fa': 'Persian',
            'pl': 'Polish',
            'pt': 'Portuguese',
            'pa': 'Punjabi',
            'ro': 'Romanian',
            'ru': 'Russian',
            'sm': 'Samoan',
            'gd': 'Scots Gaelic',
            'sr': 'Serbian',
            'st': 'Sesotho',
            'sn': 'Shona',
            'sd': 'Sindhi',
            'si': 'Sinhala (Sinhalese)',
            'sk': 'Slovak',
            'sl': 'Slovenian',
            'so': 'Somali',
            'es': 'Spanish',
            'su': 'Sundanese',
            'sw': 'Swahili',
            'sv': 'Swedish',
            'tl': 'Tagalog (Filipino)',
            'tg': 'Tajik',
            'ta': 'Tamil',
            'tt': 'Tatar',
            'te': 'Telugu',
            'th': 'Thai',
            'tr': 'Turkish',
            'uk': 'Ukrainian',
            'ur': 'Urdu',
            'uz': 'Uzbek',
            'vi': 'Vietnamese',
            'cy': 'Welsh',
            'xh': 'Xhosa',
            'yi': 'Yiddish',
            'yo': 'Yoruba',
            'zu': 'Zulu'
        }
        return languages
    
    def speech_to_text(self):
        """
        Convert speech to text using microphone
        
        Returns:
            Tuple of (detected_language, transcribed_text)
        """
        try:
            with sr.Microphone() as source:
                print("\nAdjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Listening... Speak now!")
                
                # Listen with timeout
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
                print("Processing speech...")
                
                # Use Google Web Speech API
                text = self.recognizer.recognize_google(audio)
                
                # Detect language if auto
                if self.source_lang == 'auto':
                    try:
                        # Simple language detection based on common words
                        if any(word in text.lower() for word in ['hello', 'hi', 'how', 'what', 'where']):
                            detected_lang = 'en'
                        elif any(word in text.lower() for word in ['hola', 'cómo', 'qué', 'dónde']):
                            detected_lang = 'es'
                        elif any(word in text.lower() for word in ['bonjour', 'comment', 'quoi', 'où']):
                            detected_lang = 'fr'
                        else:
                            detected_lang = 'en'  # Default to English
                    except:
                        detected_lang = 'en'
                else:
                    detected_lang = self.source_lang
                
                return detected_lang, text
                
        except sr.UnknownValueError:
            print("Sorry, I could not understand the audio")
            return None, ""
        except sr.RequestError as e:
            print(f"Could not request results from speech recognition service; {e}")
            return None, ""
        except Exception as e:
            print(f"Error in speech recognition: {e}")
            return None, ""
    
    def translate_text(self, text, src_lang='en', dest_lang='es'):
        """
        Translate text from source to destination language
        
        Args:
            text: Text to translate
            src_lang: Source language code
            dest_lang: Destination language code
            
        Returns:
            Translated text
        """
        # Check cache first
        cache_key = f"{src_lang}_{dest_lang}_{text}"
        if cache_key in self.translation_cache:
            return self.translation_cache[cache_key]
        
        if not TRANSLATION_AVAILABLE:
            print("Translation library not available. Using dummy translation.")
            return f"[Translated to {dest_lang}]: {text}"
        
        try:
            # Use translators library with Google Translate
            print(f"Translating from {src_lang} to {dest_lang}...")
            
            # translators library works better with full language names
            if src_lang == 'zh-cn' or src_lang == 'zh-CN':
                src_lang = 'zh'
            if dest_lang == 'zh-cn' or dest_lang == 'zh-CN':
                dest_lang = 'zh'
            
            # Translate using Google (default)
            translated = ts.google(text, from_language=src_lang, to_language=dest_lang)
            
            # Cache the result
            self.translation_cache[cache_key] = translated
            
            return translated
            
        except Exception as e:
            print(f"Translation error: {e}")
            print("Trying alternative translation method...")
            
            # Fallback method using simple word mapping
            return self.fallback_translation(text, src_lang, dest_lang)
    
    def fallback_translation(self, text, src_lang, dest_lang):
        """Simple fallback translation for common phrases"""
        text_lower = text.lower()
        
        # Common phrases dictionary
        common_translations = {
            'en-es': {
                'hello': 'hola',
                'hi': 'hola',
                'how are you': 'cómo estás',
                'good morning': 'buenos días',
                'good afternoon': 'buenas tardes',
                'good evening': 'buenas noches',
                'thank you': 'gracias',
                'please': 'por favor',
                'sorry': 'lo siento',
                'yes': 'sí',
                'no': 'no',
                'goodbye': 'adiós',
                'what is your name': 'cómo te llamas',
                'my name is': 'me llamo',
                'where is': 'dónde está',
                'i need help': 'necesito ayuda'
            },
            'en-fr': {
                'hello': 'bonjour',
                'hi': 'salut',
                'how are you': 'comment allez-vous',
                'good morning': 'bonjour',
                'good afternoon': 'bon après-midi',
                'good evening': 'bonsoir',
                'thank you': 'merci',
                'please': 's\'il vous plaît',
                'sorry': 'désolé',
                'yes': 'oui',
                'no': 'non',
                'goodbye': 'au revoir',
                'what is your name': 'comment vous appelez-vous',
                'my name is': 'je m\'appelle',
                'where is': 'où est',
                'i need help': 'j\'ai besoin d\'aide'
            },
            'en-de': {
                'hello': 'hallo',
                'hi': 'hallo',
                'how are you': 'wie geht es dir',
                'good morning': 'guten morgen',
                'good afternoon': 'guten nachmittag',
                'good evening': 'guten abend',
                'thank you': 'danke',
                'please': 'bitte',
                'sorry': 'entschuldigung',
                'yes': 'ja',
                'no': 'nein',
                'goodbye': 'auf wiedersehen',
                'what is your name': 'wie heißt du',
                'my name is': 'ich heiße',
                'where is': 'wo ist',
                'i need help': 'ich brauche hilfe'
            }
        }
        
        key = f"{src_lang}-{dest_lang}"
        if key in common_translations:
            for phrase, translation in common_translations[key].items():
                if phrase in text_lower:
                    return translation.capitalize() if text[0].isupper() else translation
        
        # If no match found, return original with note
        return f"[Translation to {dest_lang}]: {text}"
    
    def text_to_speech(self, text, lang='en'):
        """
        Convert text to speech and play it
        
        Args:
            text: Text to convert to speech
            lang: Language code
        """
        try:
            print(f"Generating speech in {lang}...")
            
            # Clean language code for gTTS
            if lang == 'zh-cn' or lang == 'zh-CN':
                lang = 'zh'
            
            # Create gTTS object
            tts = gTTS(text=text, lang=lang, slow=False)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
                temp_file = fp.name
                tts.save(temp_file)
            
            # Play the audio
            print("Playing audio...")
            playsound(temp_file)
            
            # Clean up
            os.unlink(temp_file)
            
        except Exception as e:
            print(f"Text-to-speech error: {e}")
            # Fallback to pyttsx3
            self.fallback_tts(text)
    
    def fallback_tts(self, text):
        """Fallback text-to-speech using pyttsx3"""
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            print(f"Fallback TTS also failed: {e}")
            print(f"Text to speak: {text}")
    
    def process_conversation(self):
        """
        Complete conversation processing loop
        """
        print(f"\n{'='*60}")
        print("🎤 VOICE TRANSLATION AGENT 🎤")
        print(f"{'='*60}")
        print(f"🎯 Source Language: {'Auto-detect' if self.source_lang == 'auto' else self.languages.get(self.source_lang, self.source_lang)}")
        print(f"🎯 Target Language: {self.languages.get(self.target_lang, self.target_lang)}")
        print(f"\n📋 Available commands:")
        print("- Press Enter to start listening")
        print("- Type 'exit' to quit")
        print("- Type 'lang' to change languages")
        print("- Type 'list' to see all languages")
        print("- Type 'help' for commands")
        print(f"{'='*60}\n")
        
        conversation_count = 0
        
        while True:
            command = input("\n🎤 Press Enter to speak or type command: ").strip().lower()
            
            if command == 'exit':
                print("\n👋 Goodbye! Thanks for using Voice Translation Agent!")
                break
            elif command == 'lang':
                self.change_languages()
                continue
            elif command == 'help':
                self.show_help()
                continue
            elif command == 'list':
                self.list_languages()
                continue
            
            # Capture speech
            src_lang, original_text = self.speech_to_text()
            
            if original_text:
                conversation_count += 1
                print(f"\n{'─'*60}")
                print(f"💬 CONVERSATION #{conversation_count}")
                print(f"{'─'*60}")
                print(f"🗣️  Original ({src_lang.upper()}): {original_text}")
                
                # Translate
                translated_text = self.translate_text(
                    original_text, 
                    src_lang=src_lang, 
                    dest_lang=self.target_lang
                )
                
                print(f"🌐 Translated ({self.target_lang.upper()}): {translated_text}")
                
                # Speak translation
                print("🔊 Speaking translation...")
                self.text_to_speech(translated_text, lang=self.target_lang)
                
                # Save conversation
                self.save_conversation(original_text, translated_text, src_lang, self.target_lang)
                
                print(f"{'─'*60}")
            else:
                print("⚠️  No speech detected. Please try again.")
    
    def change_languages(self):
        """Change source and target languages"""
        print("\n🔄 Change Languages")
        print(f"Current source: {self.source_lang} ({self.languages.get(self.source_lang, 'auto-detect')})")
        print(f"Current target: {self.target_lang} ({self.languages.get(self.target_lang, 'unknown')})")
        
        src = input("\nEnter source language code (or 'auto' for auto-detect): ").strip().lower()
        if src in self.languages or src == 'auto':
            self.source_lang = src
        else:
            print(f"⚠️  Invalid language code: {src}")
            print("Use 'list' command to see available languages")
            return
        
        tgt = input("Enter target language code: ").strip().lower()
        if tgt in self.languages:
            self.target_lang = tgt
        else:
            print(f"⚠️  Invalid language code: {tgt}")
            print("Use 'list' command to see available languages")
            return
        
        print(f"\n✅ Updated: Source={self.source_lang}, Target={self.target_lang}")
    
    def list_languages(self):
        """List all supported languages"""
        print("\n📚 Supported Languages:")
        print(f"{'─'*40}")
        count = 0
        for code, name in sorted(self.languages.items()):
            print(f"{code:8}: {name}")
            count += 1
            if count % 10 == 0:
                input("\nPress Enter to continue...")
        print(f"\nTotal: {count} languages supported")
    
    def show_help(self):
        """Show help information"""
        help_text = """
        🆘 VOICE TRANSLATION AGENT - HELP 🆘
        ===================================
        
        📋 COMMANDS:
        ------------
        - Press Enter: Start listening (speak for up to 10 seconds)
        - 'exit': Quit the application
        - 'lang': Change source/target languages
        - 'list': Show all supported languages
        - 'help': Show this help message
        
        🌐 LANGUAGE CODES (Common Examples):
        -----------------------------------
        - English: 'en'
        - Spanish: 'es'
        - French: 'fr'
        - German: 'de'
        - Chinese: 'zh'
        - Japanese: 'ja'
        - Korean: 'ko'
        - Hindi: 'hi'
        - Arabic: 'ar'
        - Russian: 'ru'
        - Portuguese: 'pt'
        - Italian: 'it'
        
        💡 TIPS:
        -------
        1. Speak clearly and at a moderate pace
        2. Keep background noise minimal
        3. Use 'auto' for source language to auto-detect
        4. Internet connection is required for translation
        5. First translation might be slower due to API initialization
        
        🔧 TROUBLESHOOTING:
        -------------------
        - No sound? Check your speakers/headphones
        - Can't hear you? Check microphone permissions
        - Translation failed? Check internet connection
        - Slow response? The first call might be slower
        
        📞 SUPPORT:
        -----------
        This tool uses Google Translate API via translators library
        """
        print(help_text)
    
    def save_conversation(self, original, translated, src_lang, tgt_lang):
        """Save conversation to file"""
        try:
            with open("translation_history.txt", "a", encoding="utf-8") as f:
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"\n{'='*60}\n")
                f.write(f"[{timestamp}]\n")
                f.write(f"{'='*60}\n")
                f.write(f"From: {src_lang} ({self.languages.get(src_lang, 'Unknown')})\n")
                f.write(f"Original: {original}\n")
                f.write(f"To: {tgt_lang} ({self.languages.get(tgt_lang, 'Unknown')})\n")
                f.write(f"Translated: {translated}\n")
                f.write(f"{'='*60}\n")
            
            print("💾 Conversation saved to 'translation_history.txt'")
            
        except Exception as e:
            print(f"⚠️  Failed to save conversation: {e}")

def main():
    """Main function to run the Voice Translation Agent"""
    
    print("\n" + "="*60)
    print("🚀 INITIALIZING VOICE TRANSLATION AGENT 🚀")
    print("="*60)
    
    # Check for required libraries
    try:
        import speech_recognition as sr
        import gtts
        import translators as ts
        print("✅ All required libraries are installed")
    except ImportError as e:
        print(f"❌ Missing library: {e}")
        print("\n📦 Please install required packages:")
        print("pip install SpeechRecognition gTTS translators")
        return
    
    # Initialize agent with default languages
    agent = VoiceTranslationAgent(
        source_lang='auto',  # Auto-detect language
        target_lang='es'     # Default translate to Spanish
    )
    
    # Start conversation loop
    agent.process_conversation()

if __name__ == "__main__":
    main()