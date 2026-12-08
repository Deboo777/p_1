@echo off
python src/main.py tests/test_spec.asm output.bin --test
python src/main.py tests/test_copy.asm copy.bin
python src/interpreter.py copy.bin dump.json 10:23
type dump.json
