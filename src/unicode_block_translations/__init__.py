import functools
from importlib import resources

import langcodes

from unicode_block_translations.meta import UNICODE_VERSION, SUPPORTED_LANGUAGES

_TRANSLATIONS_DIR = resources.files(__package__).joinpath('translations')


def _normalize_block_name(name: str) -> str:
    return ''.join(name.lower().replace('-', '').replace('_', '').split())


def _parse_translation(text: str) -> dict[str, str]:
    translation = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue

        parts = line.split(':', 1)
        if len(parts) == 2:
            translation[_normalize_block_name(parts[0].strip())] = parts[1].strip()
    return translation


@functools.cache
def _load_translation(language: str) -> dict[str, str]:
    return _parse_translation(_TRANSLATIONS_DIR.joinpath(f'{language}.txt').read_text('utf-8'))


def translate(
        block_name: str,
        language: str,
        default: str | None = None,
) -> str | None:
    closest_language = langcodes.closest_supported_match(language, SUPPORTED_LANGUAGES)

    if closest_language is None:
        return default

    translation = _load_translation(closest_language)
    return translation.get(_normalize_block_name(block_name), default)
