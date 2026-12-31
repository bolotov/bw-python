"""
Python target language backend for bw.

Defines the `settings()` function that returns a configured LanguageSettings
object used for transpiling Python code to Python (mostly a pass-through with
AST transformations applied).

This target exists to enable consistent handling of Python within the bw
architecture, matching the pattern used for other language backends.
"""

import os
from typing import Mapping

from bw.config import Config
from bw.language import LanguageSettings
from bw.rewriters.inferred_ann_assign import InferredAnnAssignRewriter
from .transpiler import PythonTranspiler, RestoreMainRewriter


def settings(
    config: Config | None = None, env: Mapping[str, str] = os.environ
) -> LanguageSettings:
    """
    Configure Python backend with formatter, rewriters, etc.

    Args:
        config: Program configuration with transpilation settings.
                If None, uses defaults.
        env: Environment mapping (unused for Python backend)

    Returns:
        LanguageSettings configured for Python code generation.
    """
    no_prologue = config.no_prologue if config else False

    transpiler = PythonTranspiler(no_prologue)

    return LanguageSettings(
        transpiler=transpiler,
        ext="._py",
        display_name="Python",
        indent="    ",
        lang_id="python",  # ensures consistent key in registry
        formatter=("black",),
        rewriters=(RestoreMainRewriter(transpiler),),
        transformers=(),
        # Python target uses generic type inference and built-in AST passes
        post_rewriters=(InferredAnnAssignRewriter(transpiler),),
    )
