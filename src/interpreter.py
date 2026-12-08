import argparse
import json
from pathlib import Path
from typing import Dict, List

OPCODE_LOAD = 65
OPCODE_READ = 226
OPCODE_WRITE = 125
OPCODE_LT = 206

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

MASK_25_BITS = (1 << 25) - 1
MASK_12_BITS = (1 << 12) - 1
MASK_7_BITS = (1 << 7) - 1

MEMORY_SIZE = 4096

COMMAND_SIZES: Dict[int, int] = {
    OPCODE_LOAD: SIZE_LOAD,
    OPCODE_READ: SIZE_READ,
    OPCODE_WRITE: SIZE_WRITE,
    OPCODE_LT: SIZE_LT,
}


def decode_instruction(raw_bytes: bytes) -> Dict[str, int]:
    """Декодирует байты одной команды в промежуточное представление."""
    opcode = raw_bytes[0]
    val = int.from_bytes(raw_bytes, byteorder="little")

    if opcode == OPCODE_LOAD:
        return {
            "A": opcode,
            "B": (val >> SHIFT_B) & MASK_25_BITS,
            "C": (val >> SHIFT_LOAD_C) & MASK_12_BITS,
        }
    if opcode == OPCODE_READ:
        return {
            "A": opcode,
            "B": (val >> SHIFT_B) & MASK_12_BITS,
            "C": (val >> SHIFT_READ_C) & MASK_7_BITS,
            "D": (val >> SHIFT_READ_D) & MASK_12_BITS,
        }
    if opcode == OPCODE_WRITE:
        return {
            "A": opcode,
            "B": (val >> SHIFT_B) & MASK_12_BITS,
            "C": (val >> SHIFT_WRITE_C) & MASK_12_BITS,
        }
    if opcode == OPCODE_LT:
        return {
            "A": opcode,
            "B": (val >> SHIFT_B) & MASK_12_BITS,
            "C": (val >> SHIFT_LT_C) & MASK_12_BITS,
            "D": (val >> SHIFT_LT_D) & MASK_12_BITS,
        }
    raise ValueError(f"Неизвестный код операции: {opcode}")


def fetch_commands(code_memory: bytes) -> List[Dict[str, int]]:
    """Читает команды из памяти команд и переводит их в список инструкций."""
    instructions: List[Dict[str, int]] = []
    pc = 0
    total_bytes = len(code_memory)

    while pc < total_bytes:
        opcode = code_memory[pc]
        if opcode not in COMMAND_SIZES:
            raise ValueError(f"Некорректный опкод {opcode} по смещению {pc}")

        size = COMMAND_SIZES[opcode]
        if pc + size > total_bytes:
            raise ValueError("Неожиданный конец бинарного файла")

        instr = decode_instruction(code_memory[pc : pc + size])
        instructions.append(instr)
        pc += size

    return instructions


def execute_instruction(instr: Dict[str, int], data_memory: List[int]) -> None:
    """Выполняет одну инструкцию над памятью данных УВМ."""
    opcode = instr["A"]

    if opcode == OPCODE_LOAD:
        data_memory[instr["C"]] = instr["B"]
    elif opcode == OPCODE_READ:
        effective_addr = data_memory[instr["D"]] + instr["C"]
        data_memory[instr["B"]] = data_memory[effective_addr]
    elif opcode == OPCODE_WRITE:
        data_memory[instr["C"]] = data_memory[instr["B"]]
    elif opcode == OPCODE_LT:
        first_addr = data_memory[instr["B"]]
        first_val = data_memory[first_addr]
        second_val = data_memory[instr["D"]]
        result_addr = data_memory[instr["C"]]
        data_memory[result_addr] = int(first_val < second_val)


def run_vm(code_memory: bytes) -> List[int]:
    """Запускает основной цикл интерпретатора с раздельной памятью."""
    data_memory = [0] * MEMORY_SIZE
    instructions = fetch_commands(code_memory)

    for instr in instructions:
        execute_instruction(instr, data_memory)

    return data_memory


def parse_range(range_str: str) -> tuple[int, int]:
    """Разбирает строку диапазона адресов формата 'start:end'."""
    parts = range_str.split(":")
    expected_parts = 2
    if len(parts) != expected_parts:
        raise ValueError("Диапазон должен быть в формате start:end")

    start, end = int(parts[0]), int(parts[1])
    if start < 0 or end >= MEMORY_SIZE or start > end:
        raise ValueError("Некорректные границы диапазона памяти")

    return start, end


def save_memory_dump(
    data_memory: List[int], dump_path: Path, start: int, end: int
) -> None:
    """Сохраняет выбранный диапазон памяти данных в JSON-файл."""
    dump_data = {
        str(addr): data_memory[addr] for addr in range(start, end + 1)
    }
    json_text = json.dumps(dump_data, indent=4, ensure_ascii=False)
    dump_path.write_text(json_text, encoding="utf-8")


def parse_cli_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (Этап 3: операции с памятью)"
    )
    parser.add_argument(
        "binary_path", type=Path, help="Путь к бинарному файлу программы"
    )
    parser.add_argument(
        "dump_path", type=Path, help="Путь к JSON-файлу для дампа памяти"
    )
    parser.add_argument(
        "mem_range",
        type=str,
        help="Диапазон адресов памяти для дампа (например, 10:25)",
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа CLI-приложения интерпретатора."""
    args = parse_cli_args()
    start_addr, end_addr = parse_range(args.mem_range)
    code_memory = args.binary_path.read_bytes()
    data_memory = run_vm(code_memory)
    save_memory_dump(data_memory, args.dump_path, start_addr, end_addr)
    print(f"Выполнение завершено. Дамп сохранен в {args.dump_path}")


if __name__ == "__main__":
    main()
