#!/usr/bin/env python3
"""Harness CI custom plugin: a calculator.

Harness maps Plugin step settings to PLUGIN_* env vars:
  settings.operation → PLUGIN_OPERATION
  settings.values    → PLUGIN_VALUES   (comma-separated numbers)

Results are exported as Harness output variables by appending KEY=value lines
to the file at $DRONE_OUTPUT. Later steps read them with
<+steps.STEP_ID.output.outputVariables.RESULT>.
"""

from __future__ import annotations

import os
import sys
from functools import reduce
from operator import mul, truediv


SUPPORTED = ("add", "subtract", "multiply", "divide")


def parse_values(raw: str) -> list[float]:
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if not parts:
        raise ValueError("values must be a comma-separated list of numbers")
    try:
        return [float(p) for p in parts]
    except ValueError as exc:
        raise ValueError(f"could not parse numbers from values={raw!r}") from exc


def compute(operation: str, numbers: list[float]) -> float:
    op = operation.lower().strip()
    if op == "add":
        return sum(numbers)
    if op == "subtract":
        result = numbers[0]
        for n in numbers[1:]:
            result -= n
        return result
    if op == "multiply":
        return float(reduce(mul, numbers, 1))
    if op == "divide":
        if any(n == 0 for n in numbers[1:]):
            raise ZeroDivisionError("cannot divide by zero")
        return float(reduce(truediv, numbers))
    raise ValueError(
        f"unsupported operation {operation!r}; expected one of: {', '.join(SUPPORTED)}"
    )


def format_number(n: float) -> str:
    if n.is_integer():
        return str(int(n))
    return str(n)


def write_output_variables(variables: dict[str, str]) -> None:
    """Append KEY=value lines to the Harness output file ($DRONE_OUTPUT)."""
    output_path = os.environ.get("DRONE_OUTPUT")
    if not output_path:
        print("DRONE_OUTPUT is not set — skipping output variables (local run?)")
        return

    with open(output_path, "a", encoding="utf-8") as fh:
        for key, value in variables.items():
            fh.write(f"{key}={value}\n")

    print(f"Wrote output variables to {output_path}:")
    for key, value in variables.items():
        print(f"  {key}={value}")


def main() -> int:
    operation = os.environ.get("PLUGIN_OPERATION", "").strip()
    values_raw = os.environ.get("PLUGIN_VALUES", "").strip()

    print("=== Custom calculator plugin ===")
    print(f"PLUGIN_OPERATION = {operation or '<unset>'}")
    print(f"PLUGIN_VALUES    = {values_raw or '<unset>'}")

    if not operation:
        print("ERROR: settings.operation is required (add, subtract, multiply, divide)", file=sys.stderr)
        return 1
    if not values_raw:
        print("ERROR: settings.values is required (comma-separated numbers)", file=sys.stderr)
        return 1

    try:
        numbers = parse_values(values_raw)
        result = compute(operation, numbers)
    except (ValueError, ZeroDivisionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Output variable values avoid commas — they are unsupported on some
    # self-managed VM build infrastructures.
    numbers_display = " ".join(format_number(n) for n in numbers)
    result_display = format_number(result)
    message = (
        f"I am going to {operation} for the following numbers: {numbers_display} "
        f"and final value is {result_display}"
    )
    print(message)

    write_output_variables(
        {
            "OPERATION": operation,
            "VALUES": numbers_display,
            "RESULT": result_display,
            "MESSAGE": message,
        }
    )

    print("=== plugin completed ok ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
