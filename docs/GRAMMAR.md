# EBNF grammar

```ebnf
program       = "HOME", identifier, "{", { statement }, "}" ;
statement     = device | action | when | if | schedule ;
device        = "DEVICE", identifier, ":", device_type, ";" ;
device_type   = "LIGHT" | "FAN" | "DOOR" | "SENSOR" ;
action        = "TURN", identifier, ("ON"|"OFF"), ";"
              | ("LOCK"|"UNLOCK"), identifier, ";"
              | "SET", identifier, ("SPEED"|"BRIGHTNESS"), expression, ";" ;
when          = "WHEN", expression, block ;
if            = "IF", expression, block, ["ELSE", block] ;
schedule      = "AT", integer, ":", integer, block ;
block         = "{", { statement }, "}" ;
expression    = or_expr ;
or_expr       = and_expr, { "OR", and_expr } ;
and_expr      = compare, { "AND", compare } ;
compare       = sum, [ ("=="|"!="|"<"|">"|"<="|">="), sum ] ;
sum           = product, { ("+"|"-"), product } ;
product       = unary, { ("*"|"/"), unary } ;
unary         = ["NOT"|"-"], primary ;
primary       = number | boolean | identifier, [".", identifier] | "(", expression, ")" ;
boolean       = "TRUE" | "FALSE" ;
identifier    = letter, { letter | digit | "_" } ;
```

Precedence, low to high: OR, AND, comparison, addition/subtraction, multiplication/division, unary. Line comments begin with `//` or `#`.
