# Parser conventions

For the recursive-descent parser in `parser.py`. The grammar lives in `docs/spec.md`; keep the two in lockstep.

## One method per grammar rule

Each grammar production is its own `Parser` method, named after the rule in snake_case (`functionDecl` → `function_decl`, `logicOr` → `logic_or`). A method contains only its rule's productions and delegates to the methods of the rules it references; the only non-rule methods are shared token mechanics (`expect`, `error`, `match`, `check`, `advance`, …). A rule's loop belongs inside the rule's own method — no helper methods for rule fragments.

## Syntax errors describe what token was found

Raise token-mismatch diagnostics through `self.error(token, message)` — directly or via `self.expect(...)` — so the message ends with `found '<lexeme>'` (or `but reached end of file` at EOF). Never raise `SlopSyntaxError` yourself for an "expected X" mismatch; direct raises are reserved for checks with no single expected token, such as `duplicate parameter name`.
