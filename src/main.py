import argparse
from pathlib import Path
from typing import Dict, List

OPCODE_LOAD = 65
OPCODE_READ = 226
OPCODE_WRITE = 125
OPCODE_LT = 206

ARGS_THREE_FIELDS = 2
ARGS_FOUR_FIELDS = 3

OPCODES: Dict[str, tuple[int, int]] = {
    "LOAD": (OPCODE_LOAD, ARGS_THREE_FIELDS),
    "READ": (OPCODE_READ, ARGS_FOUR_FIELDS),
    "WRITE": (OPCODE_WRITE, ARGS_THREE_FIELDS),
    "LT": (OPCODE_LT, ARGS_FOUR_FIELDS),
}


def parse_line(line: str, line_num: int) -> Dict[str, int] | None:
    """Разбирает одну строку исходного кода в промежуточное представление."""
    clean_line = line.split(";")[0].strip()
    if not clean_line:
        return None

    parts = clean_line.replace(",", " ").split()
    mnemonic = parts[0].upper()

    if mnemonic not in OPCODES:
        raise ValueError(f"Строка {line_num}: неизвестная команда '{mnemonic}'")

    opcode, expected_args = OPCODES[mnemonic]
    raw_args = parts[1:]

    if len(raw_args) != expected_args:
        raise ValueError(
            f"Строка {line_num}: ожидалось аргументов: {expected_args}"
        )

    args = [int(arg, 0) for arg in raw_args]
    instruction = {"A": opcode, "B": args[0], "C": args[1]}

    if expected_args == ARGS_FOUR_FIELDS:
        instruction["D"] = args[2]

    return instruction


def assemble(source_text: str) -> List[Dict[str, int]]:
    """Транслирует текст программы в список промежуточных инструкций."""
    ir_program: List[Dict[str, int]] = []
    for line_num, line in enumerate(source_text.splitlines(), start=1):
        instruction = parse_line(line, line_num)
        if instruction is not None:
            ir_program.append(instruction)
    return ir_program


def format_ir(ir_program: List[Dict[str, int]]) -> str:
    """Форматирует промежуточное представление для режима тестирования."""
    lines = []
    for instr in ir_program:
        fields = ", ".join(f"{key}={val}" for key, val in instr.items())
        lines.append(f"({fields})")
    return "\n".join(lines)


def parse_cli_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Этап 1: промежуточное представление)"
    )
    parser.add_argument(
        "input_path", type=Path, help="Путь к исходному файлу (.asm)"
    )
    parser.add_argument(
        "output_path", type=Path, help="Путь к выходному двоичному файлу"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования (вывод полей и значений)",
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа CLI-приложения ассемблера."""
    args = parse_cli_args()
    source_code = args.input_path.read_text(encoding="utf-8")
    ir_program = assemble(source_code)

    if args.test:
        print(format_ir(ir_program))

    args.output_path.write_bytes(b"")


if __name__ == "__main__":
    main()
