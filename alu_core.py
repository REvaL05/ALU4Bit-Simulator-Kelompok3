"""Core simulator for a 4-bit ALU.

Architectures:
- baseline: separate ripple adder and ripple subtractor (reference model)
- proposed: shared adder-subtractor using B' = B XOR SUB and Cin = SUB

All operands are unsigned 4-bit values (0..15). Y is 4-bit.
For ADD, C is carry-out. For SUB, C=1 means no borrow and C=0 means borrow.
For AND/OR, C is always 0.
"""
from dataclasses import dataclass
from typing import Dict, List, Tuple

WORD_BITS = 4
MASK = (1 << WORD_BITS) - 1
OPERATIONS = ("ADD", "SUB", "AND", "OR")
OP_CODES = {"ADD": 0b00, "SUB": 0b01, "AND": 0b10, "OR": 0b11}


def _check_inputs(a: int, b: int, operation: str) -> None:
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("Operand A dan B harus berupa bilangan bulat.")
    if not (0 <= a <= MASK) or not (0 <= b <= MASK):
        raise ValueError("Operand A dan B harus berada pada rentang 0 sampai 15.")
    if operation not in OPERATIONS:
        raise ValueError(f"Operasi tidak dikenal: {operation}. Pilih {OPERATIONS}.")


def g_and(x: int, y: int) -> int:
    return (x & y) & 1


def g_or(x: int, y: int) -> int:
    return (x | y) & 1


def g_xor(x: int, y: int) -> int:
    return (x ^ y) & 1


def g_not(x: int) -> int:
    return 1 - (x & 1)


def ripple_carry_adder(a: int, b: int, cin: int = 0) -> Tuple[int, int, List[str]]:
    """4-bit ripple-carry adder built from bit-level Boolean operations."""
    carry = cin & 1
    result = 0
    trace = []
    for i in range(WORD_BITS):
        ai = (a >> i) & 1
        bi = (b >> i) & 1
        propagate = g_xor(ai, bi)
        sum_bit = g_xor(propagate, carry)
        generate = g_and(ai, bi)
        carry_propagate = g_and(propagate, carry)
        carry_out = g_or(generate, carry_propagate)
        result |= (sum_bit << i)
        trace.append(
            f"Bit {i}: A{i}={ai}, B{i}={bi}, P={propagate}, "
            f"Cin={carry}, Sum={sum_bit}, Cout={carry_out}"
        )
        carry = carry_out
    return result & MASK, carry, trace


def ripple_borrow_subtractor(a: int, b: int) -> Tuple[int, int, List[str]]:
    """Separate 4-bit ripple-borrow subtractor for the baseline architecture."""
    borrow = 0
    result = 0
    trace = []
    for i in range(WORD_BITS):
        ai = (a >> i) & 1
        bi = (b >> i) & 1
        propagate = g_xor(ai, bi)
        diff_bit = g_xor(propagate, borrow)
        term1 = g_and(g_not(ai), bi)
        term2 = g_and(g_not(propagate), borrow)
        borrow_out = g_or(term1, term2)
        result |= (diff_bit << i)
        trace.append(
            f"Bit {i}: A{i}={ai}, B{i}={bi}, Bin={borrow}, "
            f"Diff={diff_bit}, Bout={borrow_out}"
        )
        borrow = borrow_out
    return result & MASK, borrow, trace


def mux4_select(values: Dict[str, int], operation: str) -> int:
    """One-hot 4-to-1 output selection matching S1S0 operation mapping."""
    code = OP_CODES[operation]
    selected = 0
    for name, value in values.items():
        mask = MASK if OP_CODES[name] == code else 0
        selected |= (value & mask)
    return selected & MASK


@dataclass
class ALUResult:
    architecture: str
    operation: str
    operation_code: str
    a: int
    b: int
    y: int
    c: int
    trace: List[str]

    @property
    def y_binary(self) -> str:
        return format(self.y, "04b")

    @property
    def a_binary(self) -> str:
        return format(self.a, "04b")

    @property
    def b_binary(self) -> str:
        return format(self.b, "04b")


def simulate_baseline(a: int, b: int, operation: str) -> ALUResult:
    """Baseline: separate adder, subtractor, AND and OR units."""
    _check_inputs(a, b, operation)

    add_y, add_c, add_trace = ripple_carry_adder(a, b, 0)
    sub_y, final_borrow, sub_trace = ripple_borrow_subtractor(a, b)
    and_y = a & b
    or_y = a | b

    values = {"ADD": add_y, "SUB": sub_y, "AND": and_y, "OR": or_y}
    y = mux4_select(values, operation)

    if operation == "ADD":
        c = add_c
    elif operation == "SUB":
        c = 1 - final_borrow  # C=1 means no borrow
    else:
        c = 0

    trace = [
        "Arsitektur: BASELINE (adder dan subtractor terpisah).",
        f"Selector S1S0 = {OP_CODES[operation]:02b} ({operation}).",
        f"Jalur ADD menghasilkan {add_y:04b}, carry={add_c}.",
        f"Jalur SUB menghasilkan {sub_y:04b}, borrow={final_borrow}, no-borrow C={1-final_borrow}.",
        f"Jalur AND menghasilkan {and_y:04b}.",
        f"Jalur OR menghasilkan {or_y:04b}.",
        f"MUX memilih keluaran operasi {operation}: Y={y:04b}.",
    ]
    if operation == "ADD":
        trace.extend(add_trace)
    elif operation == "SUB":
        trace.extend(sub_trace)

    return ALUResult(
        architecture="baseline",
        operation=operation,
        operation_code=format(OP_CODES[operation], "02b"),
        a=a, b=b, y=y, c=c, trace=trace
    )


def simulate_proposed(a: int, b: int, operation: str) -> ALUResult:
    """Proposed: shared adder-subtractor with XOR-controlled B and Cin=SUB."""
    _check_inputs(a, b, operation)

    sub = 1 if operation == "SUB" else 0
    b_modified = b ^ (MASK if sub else 0)
    arithmetic_y, arithmetic_c, arithmetic_trace = ripple_carry_adder(a, b_modified, sub)

    and_y = a & b
    or_y = a | b

    values = {
        "ADD": arithmetic_y,
        "SUB": arithmetic_y,
        "AND": and_y,
        "OR": or_y,
    }
    y = mux4_select(values, operation)

    if operation in ("ADD", "SUB"):
        c = arithmetic_c
    else:
        c = 0

    trace = [
        "Arsitektur: USULAN (satu adder-subtractor bersama).",
        f"Selector S1S0 = {OP_CODES[operation]:02b} ({operation}).",
        f"SUB control = {sub}.",
        f"B' = B XOR SUB-mask = {b_modified:04b}.",
        f"Cin = SUB = {sub}.",
        f"Unit adder bersama menghasilkan {arithmetic_y:04b}, Cout={arithmetic_c}.",
        f"Unit AND menghasilkan {and_y:04b}.",
        f"Unit OR menghasilkan {or_y:04b}.",
        f"MUX memilih keluaran operasi {operation}: Y={y:04b}.",
    ]
    if operation in ("ADD", "SUB"):
        trace.extend(arithmetic_trace)
    if operation == "SUB":
        trace.append("Interpretasi flag SUB: C=1 berarti tidak ada borrow; C=0 berarti terjadi borrow.")

    return ALUResult(
        architecture="proposed",
        operation=operation,
        operation_code=format(OP_CODES[operation], "02b"),
        a=a, b=b, y=y, c=c, trace=trace
    )


def simulate(a: int, b: int, operation: str, architecture: str = "proposed") -> ALUResult:
    if architecture == "proposed":
        return simulate_proposed(a, b, operation)
    if architecture == "baseline":
        return simulate_baseline(a, b, operation)
    raise ValueError("architecture harus 'baseline' atau 'proposed'.")


def expected_result(a: int, b: int, operation: str) -> Tuple[int, int]:
    """Independent arithmetic specification used as the test oracle."""
    _check_inputs(a, b, operation)
    if operation == "ADD":
        total = a + b
        return total & MASK, 1 if total > MASK else 0
    if operation == "SUB":
        difference = a - b
        return difference & MASK, 1 if a >= b else 0
    if operation == "AND":
        return a & b, 0
    return a | b, 0
