@echo off
echo Stage 1-2: Specification Bytecode
python src/main.py tests/test_spec.asm output.bin --test

echo Stage 3: Array Copy
python src/main.py tests/test_copy.asm copy.bin
python src/interpreter.py copy.bin dump.json 10:23
type dump.json

echo Stage 4: ALU LT Test 
python src/main.py tests/test_lt.asm lt.bin
python src/interpreter.py lt.bin dump.json 200:202
type dump.json

echo Stage 5: Main Task (Vector len 7 < 98) 
python src/main.py tests/task_vector.asm task.bin
python src/interpreter.py task.bin dump.json 10:16
type dump.json

echo Stage 5: Example 1 (All < 98) 
python src/main.py tests/example_1.asm ex1.bin
python src/interpreter.py ex1.bin dump.json 20:26
type dump.json

echo Stage 5: Example 2 (All >= 98) 
python src/main.py tests/example_2.asm ex2.bin
python src/interpreter.py ex2.bin dump.json 30:36
type dump.json

echo Stage 5: Example 3 (Boundary 97, 98, 99) 
python src/main.py tests/example_3.asm ex3.bin
python src/interpreter.py ex3.bin dump.json 40:46
type dump.json
