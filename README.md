# Python Transpiler for band-wagon

Python pass-through backend (applies AST transforms and unparses to Python).

## Entry-Point & Script Strategy
- **Pattern C (Module Main)**: Restores `if __name__ == '__main__':` guards
  via `RestoreMainRewriter`.

## LanguageTraits Configuration
- `static_separator`: `"."`
- `import_separator`: `"."`

## Build & Tooling
- Runtime: `python3`
- Formatter: `black`
