from typing import Dict, List


QUESTION_BANK: List[Dict] = [
    {
        "id": "Q101",
        "skill_id": "linear_distributive",
        "difficulty": "Foundational",
        "prompt_latex": r"\text{Expand and simplify: } 3(2x + 5) - 4",
        "expected_expr": "6*x + 11",
        "signatures": {
            "6*x + 1": {
                "code": "DIST_PARTIAL",
                "title": "Incomplete Distribution",
                "feedback": "You multiplied 3 by 2x, but forgot to distribute 3 to the constant +5.",
                "hint": "Remember: a(b + c) = ab + ac. Multiply 3 by BOTH 2x and 5 first.",
            },
            "6*x + 19": {
                "code": "SIGN_SUBTRACTION",
                "title": "Sign Inversion Error",
                "feedback": "You expanded 3(2x + 5) = 6x + 15 properly, but added 4 instead of subtracting 4.",
                "hint": "Compute 15 - 4 carefully while preserving the minus sign.",
            },
        },
    },
    {
        "id": "Q102",
        "skill_id": "linear_distributive",
        "difficulty": "Intermediate",
        "prompt_latex": r"\text{Expand and simplify: } -2(3x - 4) + x",
        "expected_expr": "-5*x + 8",
        "signatures": {
            "-5*x - 8": {
                "code": "NEG_DIST_SIGN",
                "title": "Double-Negative Distribution Error",
                "feedback": "Multiplying -2 by -4 yields +8, not -8.",
                "hint": "Track negative signs: (-2) × (-4) = +8.",
            },
            "-7*x + 8": {
                "code": "LIKE_TERMS_SIGN",
                "title": "Like-Terms Combination Error",
                "feedback": "You distributed -2(3x - 4) = -6x + 8 correctly, but subtracted x instead of adding +x.",
                "hint": "Combine -6x + 1x = -5x.",
            },
        },
    },
    {
        "id": "Q201",
        "skill_id": "quadratic_factoring",
        "difficulty": "Foundational",
        "prompt_latex": r"\text{Expand completely: } (x + 4)^2",
        "expected_expr": "x**2 + 8*x + 16",
        "signatures": {
            "x**2 + 16": {
                "code": "FRESHMAN_DREAM",
                "title": "Missing Middle Cross-Term (a+b)² ≠ a²+b²",
                "feedback": "Squaring a binomial produces a middle 2ab term. (x + 4)² = (x + 4)(x + 4).",
                "hint": "Use (a + b)² = a² + 2ab + b², where 2ab = 2(x)(4) = 8x.",
            },
            "x**2 + 4*x + 16": {
                "code": "CROSS_TERM_FACTOR2",
                "title": "Omitted Factor of 2 in Cross-Term",
                "feedback": "You included x·4, but forgot to double the cross-term (2ab).",
                "hint": "Both outer (4x) and inner (4x) products add together to make 8x.",
            },
        },
    },
    {
        "id": "Q202",
        "skill_id": "quadratic_factoring",
        "difficulty": "Intermediate",
        "prompt_latex": r"\text{Expand and simplify: } (2x - 3)(x + 5)",
        "expected_expr": "2*x**2 + 7*x - 15",
        "signatures": {
            "2*x**2 - 15": {
                "code": "FOIL_NO_OUTER_INNER",
                "title": "Omitted Outer & Inner Products",
                "feedback": "You only multiplied First (2x·x) and Last (-3·5) terms.",
                "hint": "Apply full FOIL: First + Outer (10x) + Inner (-3x) + Last.",
            },
            "2*x**2 + 13*x - 15": {
                "code": "INNER_SIGN_FLIP",
                "title": "Inner Term Sign Error",
                "feedback": "You added 10x + 3x instead of 10x - 3x.",
                "hint": "The inner product is (-3)(x) = -3x.",
            },
        },
    },
    {
        "id": "Q301",
        "skill_id": "calculus_power_chain",
        "difficulty": "Foundational",
        "prompt_latex": r"\text{Find the derivative: } \frac{d}{dx}\left(4x^3 - 5x + 9\right)",
        "expected_expr": "12*x**2 - 5",
        "signatures": {
            "12*x**2 - 5 + 9": {
                "code": "CONST_DERIV_NONZERO",
                "title": "Non-Zero Derivative of a Constant",
                "feedback": "The derivative of a standalone constant (+9) is 0, not 9.",
                "hint": "Constants have zero rate of change: d/dx(9) = 0.",
            },
            "4*x**2 - 5": {
                "code": "POWER_NO_COEFF",
                "title": "Power Rule Exponent Drop Error",
                "feedback": "You reduced the exponent from 3 to 2, but forgot to multiply by the old exponent 3.",
                "hint": "d/dx(a·xⁿ) = a·n·xⁿ⁻¹ → 4·3·x² = 12x².",
            },
        },
    },
    {
        "id": "Q302",
        "skill_id": "calculus_power_chain",
        "difficulty": "Advanced",
        "prompt_latex": r"\text{Find the derivative: } \frac{d}{dx}\left((3x + 1)^4\right)",
        "expected_expr": "12*(3*x + 1)**3",
        "signatures": {
            "4*(3*x + 1)**3": {
                "code": "CHAIN_RULE_OMITTED",
                "title": "Omitted Inner Derivative (Chain Rule)",
                "feedback": "You differentiated the outer power 4(...)³, but forgot to multiply by d/dx(3x + 1) = 3.",
                "hint": "Chain Rule: d/dx[f(g(x))] = f'(g(x)) · g'(x). Multiply by 3.",
            }
        },
    },
]