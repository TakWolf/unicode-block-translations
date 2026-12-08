from unittest.mock import Mock, call

import pytest
from pytest import MonkeyPatch

import unicode_block_translations


def test_unicode_version() -> None:
    assert unicode_block_translations.UNICODE_VERSION == '18.0.0'


@pytest.mark.parametrize(
    ('block_name', 'zh_cn_name', 'zh_hk_name', 'zh_tw_name'),
    [
        ('Basic Latin', '基本拉丁字母', '基本拉丁字母', '基本拉丁字母'),
        ('Lao', '老挝文', '老撾文', '寮文'),
        ('Georgian', '格鲁吉亚字母', '格魯吉亞字母', '喬治亞字母'),
        ('Optical Character Recognition', '光学字符识别', '光學字符辨識', '光學字元辨識'),
        ('High Surrogates', '高位代理项', '高代理區', '高代理區'),
        ('Playing Cards', '纸牌', '紙牌', '紙牌'),
        ('Cyrillic Extended-A', '西里尔字母扩充-A', '西里爾字母擴充-A', '西里爾字母擴充-A'),
        ('Arabic Extended-A', '阿拉伯文扩充-A', '阿拉伯文擴充-A', '阿拉伯文擴充-A'),
        ('Myanmar Extended-A', '缅甸文扩充-A', '緬甸文擴充-A', '緬甸文擴充-A'),
        ('Tangut Components', '西夏文构件', '西夏文構件', '西夏文構件'),
        ('Linear A', '线形文字 A', '線形文字 A', '線形文字 A'),
    ],
)
def test_translate(block_name: str, zh_cn_name: str, zh_hk_name: str, zh_tw_name: str) -> None:
    assert unicode_block_translations.translate(block_name, 'en') == block_name
    assert unicode_block_translations.translate(block_name, 'zh') == zh_cn_name
    assert unicode_block_translations.translate(block_name, 'zh-cn') == zh_cn_name
    assert unicode_block_translations.translate(block_name, 'zh-hk') == zh_hk_name
    assert unicode_block_translations.translate(block_name, 'zh-tw') == zh_tw_name


@pytest.mark.parametrize(
    ('block_name', 'canonical_name'),
    [
        ('basic latin', 'Basic Latin'),
        ('BasicLatin', 'Basic Latin'),
        ('Basic  Latin', 'Basic Latin'),
        ('Basic\tLatin', 'Basic Latin'),
        ('Basic\r\nLatin', 'Basic Latin'),
        ('Basic\u00a0Latin', 'Basic Latin'),
        (' \tBASIC_-  latin\n', 'Basic Latin'),
        ('CyrillicExtendedA', 'Cyrillic Extended-A'),
        ('Cyrillic Extended A', 'Cyrillic Extended-A'),
        ('cyrillic_extended_a', 'Cyrillic Extended-A'),
        ('CYRILLIC--EXTENDED__A', 'Cyrillic Extended-A'),
        ('\tCyrillic_ -Extended\n-A ', 'Cyrillic Extended-A'),
    ],
)
@pytest.mark.parametrize(
    'language',
    [
        'en',
        'zh-CN',
        'zh-HK',
        'zh-TW',
    ],
)
def test_translate_name_normalization(block_name: str, canonical_name: str, language: str) -> None:
    expected = unicode_block_translations.translate(canonical_name, language)
    assert expected is not None
    assert unicode_block_translations.translate(block_name, language) == expected


@pytest.mark.parametrize(
    'block_name',
    [
        '',
        ' \t\r\n-_',
        'Basic.Latin',
        'Basic Latin Extra',
    ],
)
def test_unknown_normalized_name(block_name: str) -> None:
    assert unicode_block_translations.translate(block_name, 'zh') is None
    assert unicode_block_translations.translate(block_name, 'zh', 'Default Block Name') == 'Default Block Name'


def test_no_translation() -> None:
    assert unicode_block_translations.translate('Not A Block Name', 'en') is None
    assert unicode_block_translations.translate('Not A Block Name', 'en', 'Default Block Name') == 'Default Block Name'

    assert unicode_block_translations.translate('Basic Latin', 'no-language') is None
    assert unicode_block_translations.translate('Basic Latin', 'no-language', 'Default Block Name') == 'Default Block Name'


def test_translation_cache(monkeypatch: MonkeyPatch) -> None:
    translations_dir = Mock(wraps=unicode_block_translations._TRANSLATIONS_DIR)
    monkeypatch.setattr(unicode_block_translations, '_TRANSLATIONS_DIR', translations_dir)
    unicode_block_translations._load_translation.cache_clear()
    try:
        assert unicode_block_translations.translate('BasicLatin', 'zh') == '基本拉丁字母'
        assert unicode_block_translations.translate('Lao', 'zh-cn') == '老挝文'
        assert unicode_block_translations.translate('Basic Latin', 'zh-Hans') == '基本拉丁字母'
        translations_dir.joinpath.assert_called_once_with('zh-CN.txt')

        assert unicode_block_translations.translate('Lao', 'en-US') == 'Lao'
        assert unicode_block_translations.translate('Lao', 'en-GB') == 'Lao'
        assert unicode_block_translations.translate('Lao', 'zh-HK') == '老撾文'
        assert unicode_block_translations.translate('Lao', 'zh-TW') == '寮文'
        assert unicode_block_translations.translate('Not A Block Name', 'zh', 'first') == 'first'
        assert unicode_block_translations.translate('Not A Block Name', 'zh', 'second') == 'second'
        assert unicode_block_translations.translate('Basic Latin', 'no-language', 'default') == 'default'
        assert translations_dir.joinpath.call_args_list == [
            call('zh-CN.txt'),
            call('en.txt'),
            call('zh-HK.txt'),
            call('zh-TW.txt'),
        ]
    finally:
        unicode_block_translations._load_translation.cache_clear()
