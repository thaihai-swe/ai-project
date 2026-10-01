"""Ergonomic @tool decorator for converting Python callables to BaseTool instances."""

import inspect
from collections.abc import Callable
from typing import Any, get_type_hints

from pydantic import BaseModel, Field, create_model

from agent_harness.tools.function_tool import FunctionTool


def tool(
    func_or_name: Callable[..., Any] | str | None = None,
    *,
    name: str | None = None,
    description: str | None = None,
    is_mutating: bool = False,
    parameters_schema: type[BaseModel] | None = None,
) -> Any:
    """Decorator to convert a typed Python function into a FunctionTool instance.

    Supports both bare `@tool` and parameterized `@tool(name=..., is_mutating=...)`.
    """
    effective_name = name or (func_or_name if isinstance(func_or_name, str) else None)

    def make_tool(target_func: Callable[..., Any]) -> FunctionTool:
        tool_name = effective_name or target_func.__name__
        tool_description = description or (inspect.getdoc(target_func) or "").strip()

        schema = parameters_schema
        if schema is None:
            sig = inspect.signature(target_func)
            hints = get_type_hints(target_func)
            fields: dict[str, Any] = {}

            for param_name, param in sig.parameters.items():
                if param_name in ("self", "cls"):
                    continue
                param_type = hints.get(param_name, Any)
                if param.default is not inspect.Parameter.empty:
                    fields[param_name] = (param_type, Field(default=param.default))
                else:
                    fields[param_name] = (param_type, Field(...))

            model_name = f"{tool_name.title().replace('_', '')}Input"
            schema = create_model(model_name, **fields)

        return FunctionTool(
            name=tool_name,
            description=tool_description,
            func=target_func,
            parameters_schema=schema,
            is_mutating=is_mutating,
        )

    if callable(func_or_name):
        return make_tool(func_or_name)

    def decorator(fn: Callable[..., Any]) -> FunctionTool:
        return make_tool(fn)

    return decorator
