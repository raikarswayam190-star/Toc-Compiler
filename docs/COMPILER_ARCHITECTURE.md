# Compiler architecture

1. `lexer.py` scans characters into position-tracked tokens.
2. `parser.py` performs recursive descent and builds typed AST nodes.
3. `semantic_analyzer.py` creates a symbol table, checks device kinds, declarations, expressions, and ranges.
4. `intermediate_code.py` lowers AST statements to three-address-style tuples with labels and jumps.
5. `optimizer.py` folds constant operations and simplifies known conditional jumps conservatively.
6. `code_generator.py` serializes the optimized stream to structured op/args records.
7. `simulator` interprets the records using an allowlisted operation dispatch; it does not execute generated Python.

The GUI calls the same engine exposed to scripts. Device state resides in `SmartHome`; deterministic scheduler callbacks accept explicit hour/minute inputs, making time behavior reproducible. `AutomationEngine.run(..., at_time=(hour, minute))` triggers matching `AT` blocks. Sensor automations run on sensor updates. The current GUI is a compact editor/compiler studio rather than a full interactive dashboard.
