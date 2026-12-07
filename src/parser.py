"""Parse the configuration language and evaluate constants."""
import json
from pathlib import Path
from lark import Lark, Transformer

GRAMMAR = Path(__file__).with_name('grammar.lark')
PARSER = Lark(GRAMMAR.read_text(encoding='utf-8'), parser='lalr',
              maybe_placeholders=False)


class Evaluator(Transformer):
    """Evaluate a parsed configuration in declaration order."""

    def __init__(self):
        """Create an independent constant environment."""
        super().__init__()
        self.constants = {}

    def start(self, items):
        """Return the final configuration value."""
        return items[-1]

    def declaration(self, items):
        """Register a unique constant."""
        name, value = items
        if name in self.constants:
            raise ValueError(f'Повторная константа: {name}')
        self.constants[name] = value

    def number(self, items):
        """Decode a hexadecimal integer."""
        return int(items[0], 16)

    def decimal(self, items):
        """Decode a decimal expression operand."""
        return int(items[0])

    def string(self, items):
        """Decode a quoted string."""
        return json.loads(items[0])

    def array(self, items):
        """Collect array elements."""
        return items

    def pair(self, items):
        """Return a dictionary entry."""
        return str(items[0]), items[1]

    def dictionary(self, items):
        """Build a dictionary, rejecting duplicate keys."""
        result = {}
        for name, value in items:
            if name in result:
                raise ValueError(f'Повторный ключ: {name}')
            result[name] = value
        return result

    def expression(self, items):
        """Return the evaluated expression."""
        return items[0]

    def reference(self, items):
        """Resolve a previously declared constant."""
        name = items[0]
        if name not in self.constants:
            raise ValueError(f'Неизвестная константа: {name}')
        return self.constants[name]

    def add(self, items):
        """Add two integer operands."""
        left, right = integers(items)
        return left + right

    def subtract(self, items):
        """Subtract the second integer from the first."""
        left, right = integers(items)
        return left - right

    def length(self, items):
        """Return the length of a string, array or dictionary."""
        value = items[0]
        if not isinstance(value, (str, list, dict)):
            raise ValueError('len требует строку, массив или словарь')
        return len(value)

    def ordinal(self, items):
        """Return the Unicode code point of one character."""
        value = items[0]
        if not isinstance(value, str):
            raise ValueError('ord требует строку из одного символа')
        return ord(value)


def integers(items):
    """Validate numeric operands."""
    if not all(isinstance(item, int) for item in items):
        raise ValueError('Арифметика требует числа')
    return items


def parse(source):
    """Parse and evaluate source text."""
    return Evaluator().transform(PARSER.parse(source))
