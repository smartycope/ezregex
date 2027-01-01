import re

import pytest

import ezregex as ez
import ezregex.javascript as ez_js
import ezregex.pcre2 as ez_pcre2
import ezregex.r as ez_r

PYTHON_FLAGS = [
    ('ascii', 'a'),
    ('ignore_case', 'i'),
    ('single_line', 's'),
    ('locale', 'L'),
    ('multiline', 'm'),
    ('unicode', 'u'),
]

JS_FLAGS = [
    ('global', 'g'),
    ('has_indicies', 'd'),
    ('multiline', 'm'),
    ('ignore_case', 'i'),
    ('single_line', 's'),
    ('unicode', 'u'),
    ('sticky', 'y'),
]

PCRE2_FLAGS = [
    ('global', 'g'),
    ('multiline', 'm'),
    ('ignore_case', 'i'),
    ('verbose', 'x'),
    ('single_line', 's'),
    ('lazy', 'U'),
    ('duplicate_groups', 'J'),
    ('noncapturing', 'n'),
]


def test_flag_tables_match_dialects():
    assert dict(PYTHON_FLAGS) == ez.PythonEZRegex._flag_map
    assert dict(JS_FLAGS) == ez_js.JavascriptEZRegex._flag_map
    assert dict(PCRE2_FLAGS) == ez_pcre2.PCRE2EZRegex._flag_map
    assert ez_r.REZRegex._flag_map == {}


@pytest.mark.parametrize('name,code', PYTHON_FLAGS)
def test_python_flag_forms(name, code):
    assert ez.options(name).flags == code
    assert ez.options(name.upper()).flags == code
    assert ez.options(**{name: True}).flags == code
    assert ez.options(**{name.upper(): True}).flags == code
    assert ez.options(name, **{name: False}).flags == ''
    assert (ez.digit + ez.options(name)).flags == {code}
    assert (ez.digit + ez.options(name)).str() == rf'(?{code})\d'
    assert (ez.options(name) + ez.digit).str() == rf'(?{code})\d'


def test_python_ascii_flag_behavior():
    base = ez.word
    with_ascii = ez.word + ez.options('ascii')
    assert base.findall('café') == ['café']
    assert with_ascii.findall('café') == ['caf']


def test_python_ignore_case_flag_behavior():
    base = ez.literal('hello')
    with_flag = ez.literal('hello') + ez.options('ignore_case')
    assert base.search('HELLO') is None
    assert with_flag.search('HELLO').group(0) == 'HELLO'


def test_python_single_line_flag_behavior():
    base = ez.literal('a') + ez.anything + ez.literal('b')
    with_flag = base + ez.options('single_line')
    assert base.search('a\nb') is None
    assert with_flag.search('a\nb').group(0) == 'a\nb'


def test_python_locale_flag_behavior():
    expr = ez.literal('abc') + ez.options('locale')
    assert expr.str() == '(?L)abc'
    compiled = re.compile(expr.str().encode('ascii'))
    assert compiled.flags & re.LOCALE
    assert compiled.search(b'abc').group(0) == b'abc'


def test_python_multiline_flag_behavior():
    base = ez.raw('^') + ez.literal('foo') + ez.raw('$')
    with_flag = base + ez.options('multiline')
    sample = 'bar\nfoo\nbaz'
    assert base.search(sample) is None
    assert with_flag.search(sample).group(0) == 'foo'


def test_python_unicode_flag_behavior():
    with_flag = ez.word + ez.options('unicode')
    assert with_flag.str() == r'(?u)\w+'
    assert with_flag.findall('café') == ['café']


def test_python_combining_and_deduplicating_flags():
    expr = ez.word + ez.options('ignore_case', 'multiline') + ez.options('ignore_case')
    assert expr.flags == {'i', 'm'}
    assert expr.str().startswith('(?')
    assert expr.str().endswith(r')\w+')
    flag_part = expr.str()[2:expr.str().index(')')]
    assert set(flag_part) == {'i', 'm'}
    assert len(flag_part) == 2


def test_python_unknown_flag_raises():
    with pytest.raises(ValueError, match='Unknown flag'):
        ez.options('does_not_exist')


@pytest.mark.parametrize('name,code', JS_FLAGS)
def test_js_flag_forms(name, code):
    assert ez_js.options(name).flags == code
    assert ez_js.options(name.upper()).flags == code
    assert ez_js.options(**{name: True}).flags == code
    assert ez_js.options(**{name.upper(): True}).flags == code
    assert ez_js.options(name, **{name: False}).flags == ''
    assert (ez_js.digit + ez_js.options(name)).flags == {code}
    assert (ez_js.digit + ez_js.options(name)).str() == rf'/\d/{code}'
    assert (ez_js.options(name) + ez_js.digit).str() == rf'/\d/{code}'


def test_js_multiline_rejects_string_anchors():
    with pytest.raises(ValueError, match='multiline'):
        (ez_js.string_starts_with('a') + ez_js.options('multiline')).str()
    with pytest.raises(ValueError, match='multiline'):
        (ez_js.string_ends_with('a') + ez_js.options('multiline')).str()


@pytest.mark.parametrize('name,code', PCRE2_FLAGS)
def test_pcre2_flag_forms(name, code):
    assert ez_pcre2.options(name).flags == code
    assert ez_pcre2.options(name.upper()).flags == code
    assert ez_pcre2.options(**{name: True}).flags == code
    assert ez_pcre2.options(**{name.upper(): True}).flags == code
    assert ez_pcre2.options(name, **{name: False}).flags == ''
    assert (ez_pcre2.digit + ez_pcre2.options(name)).flags == {code}
    assert (ez_pcre2.digit + ez_pcre2.options(name)).str() == rf'(?{code})\d'
    assert (ez_pcre2.options(name) + ez_pcre2.digit).str() == rf'(?{code})\d'


def test_r_has_no_flags():
    assert ez_r.options().flags == ''
    assert (ez_r.digit + ez_r.options()).flags == set()
    assert (ez_r.digit + ez_r.options()).str() == r'\\d'
    with pytest.raises(ValueError, match='Unknown flag'):
        ez_r.options('ignore_case')


def test_flags_cannot_be_mixed_with_replacements():
    with pytest.raises(TypeError):
        ez.rgroup(1) + ez.options('ignore_case')
    with pytest.raises(TypeError):
        ez_js.rgroup(1) + ez_js.options('global')
    with pytest.raises(TypeError):
        ez_pcre2.rgroup(1) + ez_pcre2.options('lazy')
