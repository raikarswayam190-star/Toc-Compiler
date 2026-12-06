# SmartHomeScript language specification

Programs declare one `HOME name { ... }`. Device declarations use `DEVICE name : LIGHT|FAN|DOOR|SENSOR;`. Statements are device actions, `WHEN condition { ... }`, `IF condition { ... } ELSE { ... }`, or `AT HH:MM { ... }`. `TURN` applies to lights/fans; doors use `LOCK` and `UNLOCK`. `SET fan SPEED n` accepts 1–5; `SET light BRIGHTNESS n` accepts 0–100. Sensor properties are `temperature` (number) and `motion` (boolean).

Expressions support numeric arithmetic, comparisons, boolean literals, `AND`, `OR`, `NOT`, and parentheses. `//` and `#` start line comments. Keywords are case-insensitive; user identifiers retain their spelling. Semicolons terminate device declarations and actions.

## Theory of Computation

The EBNF describes a formal language. Lexical analysis partitions source characters into token classes; recursive descent implements the grammar; parsing constructs a syntax tree; semantic analysis adds context-sensitive constraints that syntax alone cannot express. This separates language recognition from interpretation and illustrates compiler construction as an application of formal languages and automata.
