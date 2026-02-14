import speech_recognition as sr
from gtts import gTTS
import pyttsx3
import os
import tempfile
import time
import json
import requests
import sys
import subprocess
import warnings
warnings.filterwarnings('ignore')

class VoiceTranslator:
    def __init__(self, target_lang='es', api_key=None):
        """
        Voice Translator - Simplified version that works
        
        Args:
            target_lang: Target language code
            api_key: Optional Google Translate API key
        """
        self.recognizer = sr.Recognizer()
        self.target_lang = target_lang
        self.api_key = api_key
        
        # Initialize offline TTS engine
        self.offline_tts = pyttsx3.init()
        self.offline_tts.setProperty('rate', 150)
        self.offline_tts.setProperty('volume', 0.9)
        
        # Languages supported
        self.languages = {
            'en': 'English',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh': 'Chinese',
            'hi': 'Hindi',
            'ar': 'Arabic',
            'nl': 'Dutch',
            'pl': 'Polish',
            'sv': 'Swedish',
            'tr': 'Turkish',
            'vi': 'Vietnamese',
            'th': 'Thai',
            'id': 'Indonesian',
            'ms': 'Malay',
            'fil': 'Filipino',
            'sw': 'Swahili',
        }
        
        print(f"\n{'='*60}")
        print("🎤 VOICE TRANSLATOR - SIMPLIFIED VERSION")
        print(f"{'='*60}")
        print(f"Target Language: {self.languages.get(target_lang, target_lang)}")
        print(f"API: {'Google (with key)' if api_key else 'Free translation'}")
        print(f"Audio: Uses system default player")
        print(f"{'='*60}\n")
    
    def record_speech(self):
        """Record speech from microphone"""
        try:
            with sr.Microphone() as source:
                print("🔊 Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("🎤 Speak now! (I'm listening for 8 seconds)...")
                
                try:
                    audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=8)
                    text = self.recognizer.recognize_google(audio)
                    print(f"✅ Recognized: {text}")
                    return text
                except sr.WaitTimeoutError:
                    print("⏱️ No speech detected within 8 seconds")
                    return None
                except sr.UnknownValueError:
                    print("🤷 Could not understand audio")
                    return None
                    
        except Exception as e:
            print(f"❌ Microphone error: {e}")
            print("\n💡 Troubleshooting:")
            print("1. Check microphone connection")
            print("2. Grant microphone permissions")
            print("3. Try text input option instead")
            return None
    
    def translate_text(self, text, target_lang='es'):
        """Translate text using available methods"""
        if not text or len(text.strip()) == 0:
            return ""
        
        # Try Google Translate API first if key is available
        if self.api_key:
            result = self.translate_google_api(text, target_lang)
            if result:
                return result
        
        # Try LibreTranslate (free, no API key needed)
        result = self.translate_libretranslate(text, target_lang)
        if result:
            return result
        
        # Fallback to simple dictionary
        return self.simple_translation(text, target_lang)
    
    def translate_google_api(self, text, target_lang):
        """Translate using Google Cloud Translate API"""
        try:
            url = "https://translation.googleapis.com/language/translate/v2"
            params = {
                'q': text,
                'target': target_lang,
                'key': self.api_key,
                'format': 'text'
            }
            
            response = requests.post(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data['data']['translations'][0]['translatedText']
                
        except Exception as e:
            print(f"⚠️ Google API error: {e}")
        return None
    
    def translate_libretranslate(self, text, target_lang):
        """Translate using LibreTranslate (free API)"""
        try:
            # LibreTranslate public servers (may change)
            servers = [
                "https://libretranslate.de",
                "https://translate.argosopentech.com",
                "https://libretranslate.com"
            ]
            
            for server in servers:
                try:
                    url = f"{server}/translate"
                    data = {
                        'q': text,
                        'source': 'en',
                        'target': target_lang,
                        'format': 'text'
                    }
                    
                    response = requests.post(url, json=data, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        return data['translatedText']
                        
                except requests.exceptions.RequestException:
                    continue  # Try next server
            
        except Exception as e:
            print(f"⚠️ LibreTranslate error: {e}")
        
        return None
    
    def simple_translation(self, text, target_lang):
        """Simple dictionary-based translation for common phrases"""
        text_lower = text.lower()
        
        # Extensive translation dictionary
        translations = {
            'es': {  # Spanish
                'hello': 'hola', 'hi': 'hola', 'good morning': 'buenos días',
                'good afternoon': 'buenas tardes', 'good evening': 'buenas noches',
                'good night': 'buenas noches', 'how are you': 'cómo estás',
                'i am fine': 'estoy bien', 'thank you': 'gracias',
                'thank you very much': 'muchas gracias', 'please': 'por favor',
                'sorry': 'lo siento', 'excuse me': 'disculpe',
                'yes': 'sí', 'no': 'no', 'maybe': 'tal vez',
                'goodbye': 'adiós', 'see you later': 'hasta luego',
                'see you tomorrow': 'hasta mañana', 'what is your name': 'cómo te llamas',
                'my name is': 'me llamo', 'where is': 'dónde está',
                'i need help': 'necesito ayuda', 'help': 'ayuda',
                'emergency': 'emergencia', 'police': 'policía',
                'doctor': 'médico', 'hospital': 'hospital',
                'water': 'agua', 'food': 'comida', 'restaurant': 'restaurante',
                'hotel': 'hotel', 'airport': 'aeropuerto',
                'train station': 'estación de tren', 'bus station': 'estación de autobuses',
                'taxi': 'taxi', 'how much': 'cuánto cuesta',
                'too expensive': 'demasiado caro', 'cheap': 'barato',
                'i love you': 'te quiero', 'i like': 'me gusta',
                'i dont like': 'no me gusta', 'beautiful': 'hermoso',
                'ugly': 'feo', 'big': 'grande', 'small': 'pequeño',
                'hot': 'caliente', 'cold': 'frío', 'today': 'hoy',
                'tomorrow': 'mañana', 'yesterday': 'ayer', 'now': 'ahora',
                'later': 'más tarde', 'never': 'nunca', 'always': 'siempre',
                'good': 'bueno', 'bad': 'malo', 'delicious': 'delicioso',
                'bathroom': 'baño', 'room': 'habitación', 'key': 'llave',
                'money': 'dinero', 'credit card': 'tarjeta de crédito',
                'passport': 'pasaporte', 'visa': 'visado',
                'can you help me': 'puedes ayudarme', 'where is the bathroom': 'dónde está el baño',
                'i am lost': 'estoy perdido', 'call the police': 'llama a la policía',
                'i am sick': 'estoy enfermo', 'it hurts here': 'me duele aquí',
                'allergy': 'alergia', 'medicine': 'medicina',
                'phone': 'teléfono', 'internet': 'internet', 'wifi': 'wifi',
                'one': 'uno', 'two': 'dos', 'three': 'tres', 'four': 'cuatro',
                'five': 'cinco', 'six': 'seis', 'seven': 'siete', 'eight': 'ocho',
                'nine': 'nueve', 'ten': 'diez',
            },
            'fr': {  # French
                'hello': 'bonjour', 'hi': 'salut', 'good morning': 'bonjour',
                'good afternoon': 'bon après-midi', 'good evening': 'bonsoir',
                'good night': 'bonne nuit', 'how are you': 'comment allez-vous',
                'i am fine': 'je vais bien', 'thank you': 'merci',
                'thank you very much': 'merci beaucoup', 'please': 's\'il vous plaît',
                'sorry': 'désolé', 'excuse me': 'excusez-moi',
                'yes': 'oui', 'no': 'non', 'maybe': 'peut-être',
                'goodbye': 'au revoir', 'see you later': 'à plus tard',
                'see you tomorrow': 'à demain', 'what is your name': 'comment vous appelez-vous',
                'my name is': 'je m\'appelle', 'where is': 'où est',
                'i need help': 'j\'ai besoin d\'aide', 'help': 'aide',
                'emergency': 'urgence', 'police': 'police',
                'doctor': 'médecin', 'hospital': 'hôpital',
                'water': 'eau', 'food': 'nourriture', 'restaurant': 'restaurant',
                'hotel': 'hôtel', 'airport': 'aéroport',
                'train station': 'gare', 'bus station': 'gare routière',
                'taxi': 'taxi', 'how much': 'combien',
                'too expensive': 'trop cher', 'cheap': 'bon marché',
                'i love you': 'je t\'aime', 'i like': 'j\'aime',
                'i dont like': 'je n\'aime pas', 'beautiful': 'beau',
                'ugly': 'laid', 'big': 'grand', 'small': 'petit',
                'hot': 'chaud', 'cold': 'froid', 'today': 'aujourd\'hui',
                'tomorrow': 'demain', 'yesterday': 'hier', 'now': 'maintenant',
                'later': 'plus tard', 'never': 'jamais', 'always': 'toujours',
                'good': 'bon', 'bad': 'mauvais', 'delicious': 'délicieux',
                'bathroom': 'salle de bain', 'room': 'chambre', 'key': 'clé',
                'money': 'argent', 'credit card': 'carte de crédit',
                'passport': 'passeport', 'visa': 'visa',
                'can you help me': 'pouvez-vous m\'aider', 'where is the bathroom': 'où sont les toilettes',
                'i am lost': 'je suis perdu', 'call the police': 'appelez la police',
                'i am sick': 'je suis malade', 'it hurts here': 'j\'ai mal ici',
                'allergy': 'allergie', 'medicine': 'médecine',
                'phone': 'téléphone', 'internet': 'internet', 'wifi': 'wifi',
                'one': 'un', 'two': 'deux', 'three': 'trois', 'four': 'quatre',
                'five': 'cinq', 'six': 'six', 'seven': 'sept', 'eight': 'huit',
                'nine': 'neuf', 'ten': 'dix',
            }
        }
        
        if target_lang in translations:
            # Check for exact phrase matches
            for phrase, translation in translations[target_lang].items():
                if phrase in text_lower:
                    # Preserve capitalization
                    if text[0].isupper():
                        return translation.capitalize()
                    return translation
            
            # Try word-by-word translation
            words = text_lower.split()
            translated_words = []
            for word in words:
                # Find word in dictionary
                found = False
                for phrase, translation in translations[target_lang].items():
                    if word in phrase.split():
                        translated_words.append(translation.split()[0])
                        found = True
                        break
                if not found:
                    translated_words.append(f"[{word}]")
            
            result = ' '.join(translated_words)
            if '[translation' not in result.lower():
                return result
        
        # Return with note
        return f"[Translated to {target_lang}]: {text}"
    
    def play_audio_system(self, audio_file):
        """Play audio using system default player"""
        try:
            if sys.platform == 'win32':
                # Windows
                os.startfile(audio_file)
                return True
            elif sys.platform == 'darwin':
                # macOS
                subprocess.call(['open', audio_file])
                return True
            else:
                # Linux
                subprocess.call(['xdg-open', audio_file])
                return True
        except Exception as e:
            print(f"⚠️ System player error: {e}")
            return False
    
    def text_to_speech(self, text, lang='es'):
        """Convert text to speech with multiple fallback methods"""
        if not text:
            print("❌ No text to speak")
            return
        
        print(f"🔊 Generating audio in {self.languages.get(lang, lang)}...")
        
        try:
            # Clean language code for gTTS
            if lang == 'zh-cn':
                lang = 'zh'
            
            # Method 1: Generate MP3 with gTTS and play with system player
            tts = gTTS(text=text, lang=lang, slow=False)
            
            # Save to file
            timestamp = int(time.time())
            audio_file = f"translation_{timestamp}.mp3"
            
            tts.save(audio_file)
            print(f"✅ Audio saved as: {audio_file}")
            
            # Try to play with system player
            print("▶️ Trying to play with system player...")
            if self.play_audio_system(audio_file):
                print(f"✅ Playing audio...")
                # Wait a bit for playback
                time.sleep(2)
            else:
                # Method 2: Try offline TTS
                print("⚠️ System player failed, trying offline TTS...")
                self.offline_tts.say(f"Translation: {text}")
                self.offline_tts.runAndWait()
            
            # Keep the file for user to play manually
            print(f"\n💡 Audio file saved: {audio_file}")
            print("You can play it with any media player (VLC, Windows Media Player, etc.)")
            
            return audio_file
            
        except Exception as e:
            print(f"❌ TTS error: {e}")
            print("🔄 Trying offline TTS...")
            try:
                self.offline_tts.say(text)
                self.offline_tts.runAndWait()
                return True
            except Exception as e2:
                print(f"❌ Offline TTS also failed: {e2}")
                print(f"\n📝 Text was: {text}")
                print("\n💡 You can:")
                print("1. Copy text to Google Translate")
                print("2. Use text-to-speech website")
                print("3. Save the text and use later")
                return False
    
    def save_translation(self, original, translated, lang):
        """Save translation to history file"""
        try:
            history_file = "translation_history.txt"
            
            with open(history_file, 'a', encoding='utf-8') as f:
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"\n{'='*50}\n")
                f.write(f"[{timestamp}]\n")
                f.write(f"Language: {self.languages.get(lang, lang)}\n")
                f.write(f"Original: {original}\n")
                f.write(f"Translated: {translated}\n")
                f.write(f"{'='*50}\n")
            
            print(f"💾 Saved to {history_file}")
            
        except Exception as e:
            print(f"⚠️ Failed to save: {e}")
    
    def run(self):
        """Main application loop"""
        print("🚀 Voice Translator is ready!")
        print("\n💡 Tips:")
        print("- Speak clearly and at normal pace")
        print("- Minimize background noise")
        print("- For best results, use Google API key")
        print("- Audio files are saved for manual playback")
        
        while True:
            print(f"\n{'─'*50}")
            print("📋 MAIN MENU:")
            print("1. 🎤 Speak and translate (voice input)")
            print("2. ⌨️ Type and translate (text input)")
            print("3. 🌍 Change target language")
            print("4. 🔑 Enter Google API key")
            print("5. 📖 View language guide")
            print("6. 🎧 Test audio system")
            print("7. 🚪 Exit")
            print(f"{'─'*50}")
            
            choice = input("Choose (1-7): ").strip()
            
            if choice == '1':
                # Voice input
                original = self.record_speech()
                
                if original:
                    print(f"\n📝 You said: {original}")
                    
                    # Translate
                    translated = self.translate_text(original, self.target_lang)
                    print(f"🌐 Translation: {translated}")
                    
                    # Generate audio
                    audio_file = self.text_to_speech(translated, self.target_lang)
                    
                    # Save to history
                    self.save_translation(original, translated, self.target_lang)
                    
                    if audio_file and os.path.exists(audio_file):
                        print(f"\n🔊 Audio file ready: {audio_file}")
                        print("It will open with your default media player")
            
            elif choice == '2':
                # Text input
                original = input("\n📝 Enter text to translate: ").strip()
                
                if original:
                    # Translate
                    translated = self.translate_text(original, self.target_lang)
                    print(f"\n🌐 Translation: {translated}")
                    
                    # Ask to play audio
                    play_audio = input("\n🎧 Play audio? (y/n): ").strip().lower()
                    if play_audio == 'y':
                        audio_file = self.text_to_speech(translated, self.target_lang)
                        if audio_file and os.path.exists(audio_file):
                            print(f"\n🔊 Audio file: {audio_file}")
                    
                    # Save to history
                    self.save_translation(original, translated, self.target_lang)
            
            elif choice == '3':
                # Change language
                print(f"\n🌍 Current: {self.target_lang} ({self.languages.get(self.target_lang, 'Unknown')})")
                print("\nAvailable languages:")
                
                # Display languages in columns
                langs = list(self.languages.items())
                for i in range(0, len(langs), 3):
                    row = langs[i:i+3]
                    for code, name in row:
                        print(f"  {code:5} - {name}")
                
                new_lang = input("\nEnter language code: ").strip().lower()
                if new_lang in self.languages:
                    self.target_lang = new_lang
                    print(f"✅ Changed to: {self.languages[new_lang]}")
                else:
                    print(f"❌ Invalid code. Current: {self.languages.get(self.target_lang, self.target_lang)}")
            
            elif choice == '4':
                # API key
                print(f"\n🔑 Current API: {'Set' if self.api_key else 'Not set (using free translation)'}")
                print("\nGet Google Cloud Translation API key:")
                print("1. Go to: https://console.cloud.google.com")
                print("2. Create project or select existing")
                print("3. Enable 'Cloud Translation API'")
                print("4. Create API key in Credentials")
                print("5. Copy and paste below")
                print("\n(Leave empty to use free translation)")
                
                api_key = input("\nEnter API key: ").strip()
                if api_key:
                    # Test the API key
                    print("🔍 Testing API key...")
                    test_result = self.translate_google_api("hello", 'es')
                    if test_result:
                        self.api_key = api_key
                        print("✅ API key works! Saved for future use.")
                    else:
                        print("❌ API key test failed. Not saved.")
                else:
                    self.api_key = None
                    print("✅ Using free translation services")
            
            elif choice == '5':
                # Language guide
                print(f"\n📖 LANGUAGE GUIDE: {self.languages.get(self.target_lang, self.target_lang)}")
                print(f"{'─'*40}")
                
                # Common phrases for current language
                common_phrases = {
                    'es': [
                        ("Hola", "Hello"),
                        ("Gracias", "Thank you"),
                        ("Por favor", "Please"),
                        ("¿Dónde está el baño?", "Where is the bathroom?"),
                        ("Necesito ayuda", "I need help"),
                        ("¿Cuánto cuesta?", "How much does it cost?"),
                        ("La cuenta, por favor", "The bill, please"),
                        ("Hablo un poco de español", "I speak a little Spanish"),
                    ],
                    'fr': [
                        ("Bonjour", "Hello"),
                        ("Merci", "Thank you"),
                        ("S'il vous plaît", "Please"),
                        ("Où sont les toilettes?", "Where is the bathroom?"),
                        ("J'ai besoin d'aide", "I need help"),
                        ("Combien ça coûte?", "How much does it cost?"),
                        ("L'addition, s'il vous plaît", "The bill, please"),
                        ("Je parle un peu français", "I speak a little French"),
                    ],
                    'de': [
                        ("Hallo", "Hello"),
                        ("Danke", "Thank you"),
                        ("Bitte", "Please"),
                        ("Wo ist die Toilette?", "Where is the bathroom?"),
                        ("Ich brauche Hilfe", "I need help"),
                        ("Wie viel kostet das?", "How much does it cost?"),
                        ("Die Rechnung, bitte", "The bill, please"),
                        ("Ich spreche ein bisschen Deutsch", "I speak a little German"),
                    ],
                    'it': [
                        ("Ciao", "Hello"),
                        ("Grazie", "Thank you"),
                        ("Per favore", "Please"),
                        ("Dove è il bagno?", "Where is the bathroom?"),
                        ("Ho bisogno di aiuto", "I need help"),
                        ("Quanto costa?", "How much does it cost?"),
                        ("Il conto, per favore", "The bill, please"),
                        ("Parlo un po' di italiano", "I speak a little Italian"),
                    ]
                }
                
                if self.target_lang in common_phrases:
                    for foreign, english in common_phrases[self.target_lang]:
                        print(f"{foreign:30} - {english}")
                else:
                    print(f"No specific guide for {self.languages.get(self.target_lang, self.target_lang)}")
                    print("Try Spanish (es), French (fr), German (de), or Italian (it)")
            
            elif choice == '6':
                # Test audio
                print(f"\n🔊 Testing audio system...")
                print("Testing offline TTS (pyttsx3)...")
                
                try:
                    self.offline_tts.say("This is a test of the text to speech system.")
                    self.offline_tts.runAndWait()
                    print("✅ Offline TTS working!")
                except Exception as e:
                    print(f"❌ Offline TTS error: {e}")
                
                print("\nTesting online TTS (gTTS)...")
                try:
                    tts = gTTS(text="This is a test of online text to speech", lang='en')
                    test_file = "test_audio.mp3"
                    tts.save(test_file)
                    print(f"✅ Audio saved as: {test_file}")
                    
                    if self.play_audio_system(test_file):
                        print("✅ System player working!")
                    else:
                        print("⚠️ Could not auto-play. File saved for manual playback.")
                    
                except Exception as e:
                    print(f"❌ Online TTS error: {e}")
            
            elif choice == '7':
                print(f"\n{'='*50}")
                print("👋 Thank you for using Voice Translator!")
                print(f"{'='*50}")
                break
            
            else:
                print("❌ Invalid choice. Please enter 1-7")

def main():
    """Main function"""
    print("\n" + "="*60)
    print("🎯 VOICE TRANSLATOR - SIMPLIFIED VERSION")
    print("="*60)
    print("Features:")
    print("✓ No complex dependencies needed")
    print("✓ Works on Windows/Mac/Linux")
    print("✓ Multiple translation methods")
    print("✓ Audio playback via system player")
    print("✓ Extensive phrase dictionary")
    print("="*60)
    
    # Check basic requirements
    try:
        import speech_recognition
        import gtts
        import requests
        print("✅ All required packages are installed")
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("\n📦 Please install with:")
        print("pip install SpeechRecognition gTTS requests pyttsx3")
        return
    
    # Start translator
    translator = VoiceTranslator(target_lang='es')
    translator.run()

if __name__ == "__main__":
    main()