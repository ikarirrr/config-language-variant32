"""Command-line configuration translator."""
import json
import sys
from lark.exceptions import LarkError
from src.parser import parse


def literal(value):
    """Serialize supported values as TOML literals."""
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False).replace('\x7f', '\\u007f')
    if isinstance(value, int):
        return str(value)
    if isinstance(value, list):
        return '[' + ', '.join(map(literal, value)) + ']'
    entries = (f'{key} = {literal(item)}' for key, item in value.items())
    return '{ ' + ', '.join(entries) + ' }'


def translate(source):
    """Translate source to a TOML document."""
    value = parse(source)
    if not isinstance(value, dict):
        value = {'value': value}
    return ''.join(f'{key} = {literal(item)}\n'
                   for key, item in value.items())


def main():
    """Read stdin, write stdout, and report errors to stderr."""
    try:
        print(translate(sys.stdin.read()), end='')
    except (LarkError, ValueError, TypeError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
