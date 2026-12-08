@echo off
python src/main.py tests/test_spec.asm output.bin --test
python src/main.py tests/test_copy.asm copy.bin
python src/interpreter.py copy.bin dump.json 10:23
python src/main.py tests/test_lt.asm lt.bin
python src/interpreter.py lt.bin dump.json 200:202
type dump.json
