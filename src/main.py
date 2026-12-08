"""Ассемблер для учебной виртуальной машины (УВМ), вариант №20."""

import argparse
from pathlib import Path
from typing import Dict, List

OPCODE_LOAD = 65
OPCODE_READ = 226
OPCODE_WRITE = 125
OPCODE_LT = 206

ARGS_THREE_FIELDS = 2
ARGS_FOUR_FIELDS = 3

SIZE_LOAD = 6
SIZE_READ = 5
SIZE_WRITE = 4
SIZE_LT = 6

SHIFT_B = 8
SHIFT_LOAD_C = 33
SHIFT_READ_C = 20
SHIFT_READ_D = 27
SHIFT_WRITE_C = 20
SHIFT_LT_C = 20
SHIFT_LT_D = 32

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


def assemble_to_ir(source_text: str) -> List[Dict[str, int]]:
    """Транслирует текст программы в список промежуточных инструкций."""
    ir_program: List[Dict[str, int]] = []
    for line_num, line in enumerate(source_text.splitlines(), start=1):
        instruction = parse_line(line, line_num)
        if instruction is not None:
            ir_program.append(instruction)
    return ir_program


def encode_instruction(instr: Dict[str, int]) -> bytes:
    """Кодирует одну промежуточную инструкцию в машинный код (байты)."""
    opcode = instr["A"]
    if opcode == OPCODE_LOAD:
        val = opcode | (instr["B"] << SHIFT_B) | (instr["C"] << SHIFT_LOAD_C)
        return val.to_bytes(SIZE_LOAD, byteorder="little")

    if opcode == OPCODE_READ:
        val = (
            opcode
            | (instr["B"] << SHIFT_B)
            | (instr["C"] << SHIFT_READ_C)
            | (instr["D"] << SHIFT_READ_D)
        )
        return val.to_bytes(SIZE_READ, byteorder="little")

    if opcode == OPCODE_WRITE:
        val = opcode | (instr["B"] << SHIFT_B) | (instr["C"] << SHIFT_WRITE_C)
        return val.to_bytes(SIZE_WRITE, byteorder="little")

    if opcode == OPCODE_LT:
        val = (
            opcode
            | (instr["B"] << SHIFT_B)
            | (instr["C"] << SHIFT_LT_C)
            | (instr["D"] << SHIFT_LT_D)
        )
        return val.to_bytes(SIZE_LT, byteorder="little")

    raise ValueError(f"Неизвестный код операции: {opcode}")


def encode_program(ir_program: List[Dict[str, int]]) -> List[bytes]:
    """Преобразует программу из промежуточного представления в машинный код."""
    return [encode_instruction(instr) for instr in ir_program]


def format_bytes(encoded_instructions: List[bytes]) -> str:
    """Форматирует машинный код для вывода в режиме тестирования."""
    lines = []
    for cmd_bytes in encoded_instructions:
        hex_str = ", ".join(f"0x{byte:02X}" for byte in cmd_bytes)
        lines.append(hex_str)
    return "\n".join(lines)


def parse_cli_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Этап 2: генерация машинного кода)"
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
        help="Режим тестирования (вывод байтов на экран)",
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа CLI-приложения ассемблера."""
    args = parse_cli_args()
    source_code = args.input_path.read_text(encoding="utf-8")
    ir_program = assemble_to_ir(source_code)
    encoded_commands = encode_program(ir_program)

    binary_data = b"".join(encoded_commands)
    args.output_path.write_bytes(binary_data)

    print(f"Ассемблировано команд: {len(encoded_commands)}")

    if args.test:
        print(format_bytes(encoded_commands))


if __name__ == "__main__":
    main()
