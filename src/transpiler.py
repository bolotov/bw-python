# File: transpiler.py

"""
Python target transpiler and rewriters.

This module contains the PythonTranspiler and RestoreMainRewriter classes
for the Python target backend, enabling bw to transpile Python code
(a no-op in most cases, but with some AST transformations applied).
"""

import ast
from typing import Any, cast

from bw.ast_helpers import create_ast_node
from bw.clike import CommonTranspiler


class RestoreMainRewriter(ast.NodeTransformer):
    """Rewrites Python main guard back to __name__ == '__main__' check.

    The bw pipeline transforms main() functions for language portability.
    This rewriter restores the standard Python
    `if __name__ == '__main__'` idiom.
    """

    def __init__(self, transpiler: Any):
        super().__init__()
        self.transpiler = transpiler

    def meta(self, node: ast.AST) -> Any:
        return self.transpiler.meta(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        meta_node = self.meta(node)
        is_python_main = getattr(meta_node, "python_main", False)

        if is_python_main:
            if_block = cast(
                ast.If,
                create_ast_node(
                    code="if __name__ == '__main__': True", at_node=node
                ),
            )
            if_block.body = node.body
            ast.fix_missing_locations(if_block)
            return if_block
        return node


class PythonTranspiler(CommonTranspiler):
    """Python transpiler backend.

    Since Python is the source language, transpilation to Python is mostly
    a pass-through that applies the AST rewriting rules and then unparses
    back to valid Python code.

    Type mapping is disabled since Python doesn't require explicit type annotations
    in most contexts.
    """

    # Override class attributes for Python (no type mapping needed)
    _type_map = {}
    _container_type_map = {}

    def __init__(self, no_prologue: bool = False):
        super().__init__()
        self._no_prologue = no_prologue

    def visit(self, node: ast.AST | None) -> str:
        if node is None:
            return ""
        return ast.unparse(node)

    def usings(self):
        """Generate Python import statements (if prologue is enabled)."""
        return (
            ""
            if self._no_prologue
            else "\n".join(
                [
                    "from typing import Callable, Dict, List, Set, Optional",
                    "from ctypes import c_int8 as i8, c_int16 as i16, c_int32 as i32, c_int64 as i64",
                    "from ctypes import c_uint8 as u8, c_uint16 as u16, c_uint32 as u32, c_uint64 as u64",
                    "import sys",
                ]
            )
        )

