from dataclasses import dataclass, asdict
from typing import Dict


@dataclass
class SkillState:
    skill_id: str
    skill_name: str
    p_mastery: float = 0.25   # P(L_0): Initial probability student knows the skill
    p_transit: float = 0.15   # P(T): Probability of learning after an attempt
    p_slip: float = 0.10      # P(S): Probability of mistake despite mastery
    p_guess: float = 0.20     # P(G): Probability of lucky guess without mastery
    attempts: int = 0
    correct_count: int = 0

    def to_dict(self) -> Dict:
        data = asdict(self)
        data["p_mastery"] = round(self.p_mastery, 4)
        data["is_mastered"] = self.p_mastery >= 0.90
        return data


class BayesianKnowledgeTracer:
    """
    Implements standard Corbett & Anderson Bayesian Knowledge Tracing (BKT)
    to dynamically estimate student concept mastery after each interaction.
    """

    def __init__(self):
        self.skills: Dict[str, SkillState] = {
            "linear_distributive": SkillState(
                skill_id="linear_distributive",
                skill_name="Distributive Property & Linear Expansion",
                p_mastery=0.30,
                p_transit=0.18,
                p_slip=0.08,
                p_guess=0.15,
            ),
            "quadratic_factoring": SkillState(
                skill_id="quadratic_factoring",
                skill_name="Quadratic Expansion & Identities",
                p_mastery=0.20,
                p_transit=0.15,
                p_slip=0.10,
                p_guess=0.12,
            ),
            "calculus_power_chain": SkillState(
                skill_id="calculus_power_chain",
                skill_name="Derivatives: Power & Chain Rule",
                p_mastery=0.22,
                p_transit=0.16,
                p_slip=0.09,
                p_guess=0.10,
            ),
        }

    def update_mastery(self, skill_id: str, is_correct: bool) -> SkillState:
        if skill_id not in self.skills:
            raise ValueError(f"Unknown skill_id: {skill_id}")

        s = self.skills[skill_id]
        s.attempts += 1
        if is_correct:
            s.correct_count += 1

        # Step 1: Compute posterior P(L_n | Observation) via Bayes' Theorem
        if is_correct:
            numerator = s.p_mastery * (1.0 - s.p_slip)
            denominator = numerator + (1.0 - s.p_mastery) * s.p_guess
        else:
            numerator = s.p_mastery * s.p_slip
            denominator = numerator + (1.0 - s.p_mastery) * (1.0 - s.p_guess)

        p_learned_given_obs = numerator / max(denominator, 1e-9)

        # Step 2: Account for learning transition P(T) on this opportunity
        s.p_mastery = p_learned_given_obs + (1.0 - p_learned_given_obs) * s.p_transit
        s.p_mastery = min(max(s.p_mastery, 0.01), 0.999)

        return s

    def recommend_next_skill(self) -> str:
        """Selects the unmastered skill with the lowest current mastery probability."""
        unmastered = [s for s in self.skills.values() if s.p_mastery < 0.90]
        target_pool = unmastered if unmastered else list(self.skills.values())
        lowest = min(target_pool, key=lambda x: x.p_mastery)
        return lowest.skill_id

    def get_all_states(self) -> Dict[str, Dict]:
        return {k: v.to_dict() for k, v in self.skills.items()}