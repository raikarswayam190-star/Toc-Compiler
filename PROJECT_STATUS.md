# Project status

Implemented: lexer, parser, AST, symbol table, semantic validation, IR, constant folding, structured code generation, smart-home simulator, sensor-triggered WHEN rules, deterministic scheduler utility, CustomTkinter editor, file open/save, compile/run/reset, examples, documentation, and pytest suite.

Language: HOME/DEVICE, LIGHT/FAN/DOOR/SENSOR, TURN, LOCK/UNLOCK, SET SPEED/BRIGHTNESS, WHEN, IF/ELSE, AT, arithmetic/comparison/boolean expressions, comments, and semicolons.

Implemented `AT` execution through deterministic `at_time=(hour, minute)` input. The interactive dashboard exposes two lights, fan, door, temperature sensor, and motion sensor backed by the shared simulator. Device controls append to execution history; sensor updates reevaluate compiled WHEN rules; running source refreshes dashboard state. The UI now has a polished dark theme, active sidebar navigation, pipeline visualization, AST/symbol viewers, side-by-side IR, and a guided demonstration with syntax/semantic error examples. `pytest.ini` disables only pytest's optional filesystem cache plugin to avoid Windows cache permission warnings.

Final verification: all 16 tests passed; all five valid examples compile and all six invalid examples are rejected; `pip check`, `compileall`, GUI navigation/pipeline/demo/error/dashboard smoke checks passed. The GUI was launched and verified running (PID 38304). Compile and run execute synchronously for these small demonstration programs.

Startup: `Set-ExecutionPolicy -Scope Process Bypass -Force`; `.\.venv\Scripts\Activate.ps1`; `python main.py`. Tests: `python -m pytest tests/ -v`.
