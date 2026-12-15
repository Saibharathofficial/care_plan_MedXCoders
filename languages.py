"""Registry of supported Indian and international languages for prescription translation and ElevenLabs TTS."""

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class LanguageConfig:
    code: str
    name: str
    native_name: str
    script_hint: str
    group: str  # "indian" | "international"
    elevenlabs_model: str
    pass_language_code: bool


SUPPORTED_LANGUAGES: list[LanguageConfig] = [
    # Major Indian languages
    LanguageConfig("ta", "Tamil", "தமிழ்", "Tamil script", "indian", "eleven_multilingual_v2", False),
    LanguageConfig("hi", "Hindi", "हिन्दी", "Devanagari script", "indian", "eleven_multilingual_v2", False),
    LanguageConfig("te", "Telugu", "తెలుగు", "Telugu script", "indian", "eleven_v3", True),
    LanguageConfig("kn", "Kannada", "ಕನ್ನಡ", "Kannada script", "indian", "eleven_v3", True),
    LanguageConfig("ml", "Malayalam", "മലയാളം", "Malayalam script", "indian", "eleven_v3", True),
    LanguageConfig("bn", "Bengali", "বাংলা", "Bengali script", "indian", "eleven_v3", True),
    LanguageConfig("mr", "Marathi", "मराठी", "Devanagari script", "indian", "eleven_v3", True),
    LanguageConfig("gu", "Gujarati", "ગુજરાતી", "Gujarati script", "indian", "eleven_v3", True),
    LanguageConfig("pa", "Punjabi", "ਪੰਜਾਬੀ", "Gurmukhi script", "indian", "eleven_v3", True),
    LanguageConfig("ur", "Urdu", "اردو", "Perso-Arabic Urdu script", "indian", "eleven_v3", True),
    LanguageConfig("as", "Assamese", "অসমীয়া", "Assamese script", "indian", "eleven_v3", True),
    # Major international languages
    LanguageConfig("en", "English", "English", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("es", "Spanish", "Español", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("fr", "French", "Français", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("ar", "Arabic", "العربية", "Arabic script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("zh", "Mandarin Chinese", "中文", "Simplified Chinese characters", "international", "eleven_multilingual_v2", False),
    LanguageConfig("pt", "Portuguese", "Português", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("de", "German", "Deutsch", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("ja", "Japanese", "日本語", "Japanese (hiragana/kanji)", "international", "eleven_multilingual_v2", False),
    LanguageConfig("ko", "Korean", "한국어", "Hangul script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("it", "Italian", "Italiano", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("ru", "Russian", "Русский", "Cyrillic script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("id", "Indonesian", "Bahasa Indonesia", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("ms", "Malay", "Bahasa Melayu", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("tr", "Turkish", "Türkçe", "Latin script", "international", "eleven_multilingual_v2", False),
    LanguageConfig("vi", "Vietnamese", "Tiếng Việt", "Latin script with diacritics", "international", "eleven_flash_v2_5", True),
]

DEFAULT_LANGUAGE_CODE = "ta"

_BY_CODE = {lang.code.lower(): lang for lang in SUPPORTED_LANGUAGES}
_BY_NAME = {lang.name.lower(): lang for lang in SUPPORTED_LANGUAGES}


def get_language(language: str | None) -> LanguageConfig:
    """Resolve an ISO code or English language name to a LanguageConfig, falling back to Tamil."""
    if not language:
        return _BY_CODE[DEFAULT_LANGUAGE_CODE]
    key = language.strip().lower()
    if key in _BY_CODE:
        return _BY_CODE[key]
    if key in _BY_NAME:
        return _BY_NAME[key]
    return _BY_CODE[DEFAULT_LANGUAGE_CODE]


def list_languages_payload() -> list[dict]:
    """Return serializable language metadata for frontend selectors."""
    return [asdict(lang) for lang in SUPPORTED_LANGUAGES]
