"""Tests for syntax, evaluation and TOML output."""
import unittest
import tomllib
from pathlib import Path
from lark.exceptions import LarkError
from src.main import translate
from src.parser import parse


class ParserTests(unittest.TestCase):
    """Cover the language constructs and invalid input."""

    def test_numbers(self):
        """Check numbers."""
        self.assertEqual(parse('{0xFF, 0Xab}'), [255, 171])

    def test_string(self):
        """Check string."""
        self.assertEqual(parse('"hello # world"'), 'hello # world')

    def test_comment(self):
        """Check comment."""
        self.assertEqual(parse('# comment\n0x1'), 1)

    def test_nested(self):
        """Check nested."""
        self.assertEqual(parse('dict(a = {dict(b = 0x2), {0x3}})'),
                         {'a': [{'b': 2}, [3]]})

    def test_empty(self):
        """Check empty."""
        self.assertEqual(parse('dict(a = {}, b = dict())'),
                         {'a': [], 'b': {}})

    def test_add(self):
        """Check add."""
        self.assertEqual(parse('var a 0xA ^[+ a 1]'), 11)

    def test_subtract(self):
        """Check subtract."""
        self.assertEqual(parse('^[- 0xA 0xB]'), -1)

    def test_length(self):
        """Check length."""
        self.assertEqual(parse('var a {0x1, 0x2} ^[len a]'), 2)

    def test_ordinal(self):
        """Check ordinal."""
        self.assertEqual(parse('^[ord "A"]'), 65)

    def test_nested_expression(self):
        """Check nested expression."""
        self.assertEqual(parse('^[+ ^[- 0xA 1] 1]'), 10)

    def test_invalid(self):
        """Check invalid."""
        for source in ('0xG', '12', 'dict(A = 0x1)', '{0x1 0x2}',
                       '^[+ missing 1]', '^[ord "AB"]', '^[len 0x1]',
                       'var a 0x1 var a 0x2 0x3', 'dict(a=0x1,a=0x2)'):
            with self.subTest(source=source):
                with self.assertRaises(LarkError):
                    parse(source)

    def test_examples(self):
        """Check examples."""
        for path in Path('examples').glob('*.conf'):
            with self.subTest(path=path):
                source = path.read_text(encoding='utf-8')
                self.assertEqual(tomllib.loads(translate(source)),
                                 parse(source))

    def test_scalar_output(self):
        """Check scalar output."""
        self.assertEqual(tomllib.loads(translate('0xA')), {'value': 10})
