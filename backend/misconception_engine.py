from dataclasses import dataclass
from typing import Dict, Optional
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)


TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

X = sp.Symbol("x")


@dataclass
class DiagnosisResult:
    is_correct: bool
    normalized_student_expr: str
    misconception_code: str
    misconception_title: str
    diagnostic_feedback: str
    remediation_hint: str


class SymbolicMisconceptionEngine:
    """
    Uses Computer Algebra (SymPy) to verify symbolic equivalence and classify
    exact mathematical misconceptions when a student submits an incorrect expression.
    """

    @staticmethod
    def parse_math(raw_input: str) -> Optional[sp.Expr]:
        cleaned = raw_input.strip().replace("^", "**")
        if not cleaned:
            return None
        try:
            return parse_expr(cleaned, local_dict={"x": X}, transformations=TRANSFORMATIONS)
        except Exception:
            return None

    def evaluate(
        self,
        student_input: str,
        expected_expr_str: str,
        misconception_signatures: Dict[str, Dict[str, str]],
    ) -> DiagnosisResult:
        student_expr = self.parse_math(student_input)
        expected_expr = self.parse_math(expected_expr_str)

        if student_expr is None:
            return DiagnosisResult(
                is_correct=False,
                normalized_student_expr=student_input,
                misconception_code="SYNTAX_INVALID",
                misconception_title="Unparseable Mathematical Expression",
                diagnostic_feedback="Your input could not be parsed as a valid algebraic expression.",
                remediation_hint="Use standard notation such as 3x + 6 or x^2 + 4x + 4.",
            )

        # Check exact symbolic equivalence: simplify(student - expected) == 0
        diff = sp.simplify(student_expr - expected_expr)
        if diff == 0:
            return DiagnosisResult(
                is_correct=True,
                normalized_student_expr=str(student_expr).replace("**", "^"),
                misconception_code="NONE",
                misconception_title="Conceptually Verified",
                diagnostic_feedback="Exact symbolic match! Your algebraic structure is sound.",
                remediation_hint="Ready for the next adaptive challenge.",
            )

        # Check known misconception signatures symbolically
        for signature_expr_str, meta in misconception_signatures.items():
            sig_expr = self.parse_math(signature_expr_str)
            if sig_expr is not None and sp.simplify(student_expr - sig_expr) == 0:
                return DiagnosisResult(
                    is_correct=False,
                    normalized_student_expr=str(student_expr).replace("**", "^"),
                    misconception_code=meta["code"],
                    misconception_title=meta["title"],
                    diagnostic_feedback=meta["feedback"],
                    remediation_hint=meta["hint"],
                )

        # Fallback: Arithmetic or structural slip not matching primary signature
        return DiagnosisResult(
            is_correct=False,
            normalized_student_expr=str(student_expr).replace("**", "^"),
            misconception_code="UNCLASSIFIED_SLIP",
            misconception_title="Algebraic / Coefficient Mismatch",
            diagnostic_feedback=(
                f"Your expression ({str(student_expr).replace('**', '^')}) is not equivalent "
                "to the target form. Double-check term signs and coefficients."
            ),
            remediation_hint="Expand or differentiate each term step-by-step before combining like terms.",
        )