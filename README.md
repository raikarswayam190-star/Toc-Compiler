# SmartHomeScript

SmartHomeScript is a small domain-specific language, compiler, and simulated smart-home control studio. It demonstrates how a formal language is tokenized, parsed, checked, translated, optimized, and interpreted without connecting to physical devices.

## Start

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process Bypass -Force
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Run checks with `python -m pytest tests/ -v`. The GUI uses CustomTkinter and includes a live simulator dashboard, phase-by-phase compiler visualization, AST and symbol table views, before/after optimization output, and a guided demonstration with syntax and semantic error cases. The compiler can also be used from Python with `CompilerEngine().compile(source)` or `.compile_and_run(source)`.

## Language example

```text
HOME House {
  DEVICE room : SENSOR;
  DEVICE lamp : LIGHT;
  WHEN room.temperature > 28 {
    TURN lamp ON;
  }
}
```

See [language specification](docs/LANGUAGE_SPECIFICATION.md), [grammar](docs/GRAMMAR.md), and [architecture](docs/COMPILER_ARCHITECTURE.md). The project is a Theory of Computation demonstration: its grammar defines a formal language, the lexer/parser recognize its syntax, and the AST represents valid derivations for later semantic interpretation.

## Current scope

The simulator is in-memory and safe; generated instructions are structured data and are never passed to Python `eval` or `exec`. Scheduled blocks are represented in the instruction stream; applications call the deterministic scheduler separately to trigger scheduled work. The desktop layout provides source editing and compiler output; file open/save and compile/run/reset work. Sensor-triggered `WHEN` rules are reevaluated after sensor updates.
