import json
import threading
from pathlib import Path
from typing import Dict, Any, Optional


class DynamicLanguageLibrary:
    def __init__(self, lang_dir: Path, default_lang: str = "en", fallback_lang: str = "en"):
        self.lang_dir = Path(lang_dir)
        self.default_lang = default_lang.lower()
        self.fallback_lang = fallback_lang.lower()
        self._active_lang = self.default_lang
        self._packs: Dict[str, Dict[str, str]] = {}
        self._mtimes: Dict[str, float] = {}
        self._lock = threading.RLock()
        self.lang_dir.mkdir(parents=True, exist_ok=True)
        self.discover_and_load()

    def discover_and_load(self) -> Dict[str, int]:
        with self._lock:
            loaded_counts: Dict[str, int] = {}
            for path in sorted(self.lang_dir.glob("*.json")):
                lang_code = path.stem.lower()
                mtime = path.stat().st_mtime
                if lang_code not in self._packs or self._mtimes.get(lang_code) != mtime:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    if not isinstance(data, dict):
                        raise ValueError(f"Language pack {path} must contain a JSON object.")
                    self._packs[lang_code] = {str(k): str(v) for k, v in data.items()}
                    self._mtimes[lang_code] = mtime
                loaded_counts[lang_code] = len(self._packs[lang_code])
            return loaded_counts

    def register_pack(self, lang_code: str, entries: Dict[str, str]) -> None:
        code = lang_code.lower()
        with self._lock:
            merged = dict(self._packs.get(code, {}))
            merged.update({str(k): str(v) for k, v in entries.items()})
            self._packs[code] = merged
            target_file = self.lang_dir / f"{code}.json"
            target_file.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
            self._mtimes[code] = target_file.stat().st_mtime

    def set_language(self, lang_code: str, auto_reload: bool = True) -> str:
        with self._lock:
            if auto_reload:
                self.discover_and_load()
            code = lang_code.lower()
            if code in self._packs:
                self._active_lang = code
            elif self.fallback_lang in self._packs:
                self._active_lang = self.fallback_lang
            return self._active_lang

    @property
    def active_language(self) -> str:
        with self._lock:
            return self._active_lang

    def available_languages(self) -> list[str]:
        with self._lock:
            return sorted(self._packs.keys())

    def get_text(
        self,
        key: str,
        lang: Optional[str] = None,
        auto_reload: bool = True,
        **kwargs: Any,
    ) -> str:
        with self._lock:
            if auto_reload:
                self.discover_and_load()

            target = (lang or self._active_lang).lower()
            template = None

            for candidate in (target, self.fallback_lang):
                pack = self._packs.get(candidate)
                if pack and key in pack:
                    template = pack[key]
                    break

            if template is None:
                template = key

            if kwargs:
                try:
                    return template.format(**kwargs)
                except KeyError:
                    return template
            return template
