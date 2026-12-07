# Учебный конфигурационный язык — вариант 32

Конфигурационное управление. Транслятор читает стандартный ввод и
выводит TOML в stdout. Ошибки выводятся в stderr, код завершения 1.
Синтаксический анализ выполняется библиотекой Lark (LALR).

## Установка и запуск (Windows)

Требуется Python 3.11 или новее (для tomllib в тестах).

```powershell
python -m pip install -r requirements.txt
Get-Content -Raw -Encoding UTF8 examples/server.conf | python -m src.main
Get-Content -Raw -Encoding UTF8 examples/university.conf | python -m src.main
python -m unittest discover -s tests -v
```

В cmd.exe также можно выполнить `run.bat < examples/server.conf`.
В PowerShell для интерактивного ввода используйте `python -m src.main`,
затем завершите ввод Ctrl+Z и Enter.

## Синтаксис

- Комментарий: `# текст` до конца строки.
- Числа: `0xFF`, `0Xab` (шестнадцатеричные).
- Строки: `"text"`, поддерживаются JSON-экранирования.
- Массивы: `{0x1, "text", {0x2}}`.
- Словари: `dict(name = "text", count = 0xA)`.
- Имена: только строчные латинские буквы.
- Константы: `var count 0xA`, до итогового значения.
- Префиксные выражения: `^[+ count 1]`, `^[- count 0x2]`,
  `^[len "abc"]`, `^[ord "A"]`.

## Принятые решения

Методичка не определяет корневую структуру TOML для массива или числа,
поэтому такие значения записываются под ключом `value`. Словарь на
верхнем уровне преобразуется в обычные пары TOML, вложенные словари —
во встроенные таблицы. Константы не включаются в выходной документ.
Десятичные числа разрешены только внутри выражений, как в примере
методички. `len` принимает строки, массивы и словари; `ord` — один
символ Unicode. Повторные ключи и константы считаются ошибками.
Разрешены пустые коллекции и завершающая запятая.

## Функции и файлы

- `src/grammar.lark`: правила синтаксического анализа.
- `src/parser.py`: `parse` строит дерево и вызывает Evaluator;
  `start` возвращает итоговое значение, `declaration` сохраняет константу,
  `number`, `decimal`, `string` преобразуют литералы;
  `array`, `pair`, `dictionary` формируют коллекции;
  `expression`, `reference` возвращают результат выражения и константу;
  `add`, `subtract`, `length`, `ordinal` выполняют операции;
  `integers` проверяет типы операндов.
- `src/main.py`: `literal` сериализует значение в TOML, `translate`
  формирует документ, `main` управляет вводом, выводом и ошибками.
- `tests/test_parser.py`: автоматические тесты.
- `run.bat`: запуск транслятора в Windows.
- `requirements.txt`: версия зависимости Lark.

## Примеры

`examples/server.conf` — настройки сервера. Результат:

```toml
port = 8081
hosts = ["localhost", "example.org"]
count = 2
limits = { workers = 4 }
```

`examples/university.conf` — настройки университета. Результат:

```toml
name = "University"
available = 90
code = 65
rooms = [{ number = 1 }, { number = 2 }]
```
