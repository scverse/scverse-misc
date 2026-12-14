from __future__ import annotations

import sys
from textwrap import indent
from typing import TYPE_CHECKING, LiteralString, cast

if sys.version_info >= (3, 13):
    from warnings import deprecated as _deprecated
else:
    from typing_extensions import deprecated as _deprecated

if TYPE_CHECKING:
    from types import FunctionType

    from scverse_misc import Deprecation

__all__ = ["deprecated", "_deprecated"]


class deprecated(_deprecated):
    """Decorator to indicate that a class, function, or overload is deprecated.

    Wraps :func:`warnings.deprecated`. If the scverse_misc Sphinx extension is enabled, the function's documentation will
    include a deprecation notice.

    Args:
        msg: The deprecation message.
        category: The category of the warning that will be emitted at runtime.
        stacklevel: The stack level of the warning. Unlike :class:`~scverse_misc.deprecated_arg`,
            this can’t be worked out automatically: :func:`warnings.deprecated` emits the warning
            itself with a fixed level, so any decorator stacked on top of this one has to be
            counted here by hand. See https://github.com/python/cpython/issues/156929.

    Examples:
        >>> from scverse_misc import Deprecation, deprecated
        >>> @deprecated(Deprecation("0.2", "Use bar() instead."))
        ... def foo(baz):
        ...     pass

    .. seealso::
       :ref:`example-deprecating-a-function`, :ref:`example-settings-class`
    """

    message: Deprecation  # ty: ignore[incompatible-attribute-override]

    def __init__(
        self,
        msg: Deprecation | LiteralString,  # type checkers see `Deprecation(…)` as `LiteralString`
        *,
        category: type[Warning] = FutureWarning,
        stacklevel: int = 1,
    ) -> None:
        from . import _check_deprecation

        super().__init__(cast("LiteralString", _check_deprecation(msg)), category=category, stacklevel=stacklevel)

    def __call__[F](self, func: F) -> F:
        from . import Deprecation

        if TYPE_CHECKING:
            assert isinstance(func, FunctionType)
        kind = "class" if isinstance(func, type) else "function" if func.__name__ == func.__qualname__ else "method"
        warnmsg = f"The {kind} {func.__name__} is deprecated and will be removed in the future"
        if len(self.message):
            warnmsg += f". {self.message}" if self.message.count("\n") == 0 else f":\n{indent(self.message, 4 * ' ')}"
        else:
            warnmsg += "."
        newmsg = cast("Deprecation", Deprecation(self.message.version_deprecated, warnmsg))  # ty: ignore[invalid-argument-type]  # wants LiteralString for type checkers
        newmsg._docmsg = str(self.message)
        self.message = newmsg
        return super().__call__(func)
