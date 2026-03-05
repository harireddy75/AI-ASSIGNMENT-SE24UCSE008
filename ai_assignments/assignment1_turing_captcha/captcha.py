"""
CAPTCHA System Simulation
=========================
Implements a text-based CAPTCHA pipeline demonstrating the architecture:
    Challenge Engine --> User Input --> Verification Service --> Pass/Fail Token

Three challenge types are included:
    1. Math CAPTCHA       – simple arithmetic
    2. Distorted text     – character noise (console simulation)
    3. Logic puzzle       – common-sense question (bot fails heuristically)
"""

import random
import string
import hashlib
import time
import json
from datetime import datetime, timedelta


# ---------------------------------------------------------------------------
# Challenge Engine
# ---------------------------------------------------------------------------

class ChallengeEngine:
    """Generates CAPTCHA challenges of different types."""

    def math_challenge(self) -> dict:
        a, b = random.randint(1, 20), random.randint(1, 20)
        op = random.choice(["+", "-", "*"])
        answer = eval(f"{a}{op}{b}")
        return {
            "type": "math",
            "prompt": f"What is {a} {op} {b}?",
            "answer": str(answer)
        }

    def text_challenge(self) -> dict:
        chars = random.choices(string.ascii_uppercase + string.digits, k=6)
        code = "".join(chars)
        # Simulate distortion with dashes interspersed (console representation)
        displayed = " - ".join(chars)
        return {
            "type": "text",
            "prompt": f"Type the characters shown (ignore dashes): [ {displayed} ]",
            "answer": code
        }

    def logic_challenge(self) -> dict:
        questions = [
            {"q": "Which of these is a fruit? (apple / hammer / cloud)", "a": "apple"},
            {"q": "What color is the sky on a clear day? (blue / green / red)", "a": "blue"},
            {"q": "How many legs does a cat have? (4 / 8 / 2)", "a": "4"},
        ]
        chosen = random.choice(questions)
        return {
            "type": "logic",
            "prompt": chosen["q"],
            "answer": chosen["a"]
        }

    def generate(self, challenge_type: str = "random") -> dict:
        generators = {
            "math": self.math_challenge,
            "text": self.text_challenge,
            "logic": self.logic_challenge,
        }
        if challenge_type == "random":
            challenge_type = random.choice(list(generators.keys()))
        challenge = generators[challenge_type]()
        challenge["issued_at"] = datetime.now().isoformat()
        challenge["ttl_seconds"] = 60
        return challenge


# ---------------------------------------------------------------------------
# Timing Analyser (honeypot heuristics)
# ---------------------------------------------------------------------------

class TimingAnalyser:
    """Flags suspiciously fast responses (likely bots)."""

    MIN_HUMAN_SECONDS = 2.0

    def check(self, elapsed: float) -> dict:
        suspicious = elapsed < self.MIN_HUMAN_SECONDS
        return {
            "elapsed_seconds": round(elapsed, 2),
            "suspicious_speed": suspicious,
            "note": "Response too fast — possible bot." if suspicious else "Timing looks human."
        }


# ---------------------------------------------------------------------------
# Verification Service
# ---------------------------------------------------------------------------

class VerificationService:
    """Validates user response and issues a short-lived token on success."""

    def __init__(self):
        self.timing = TimingAnalyser()
        self.attempts = {}  # ip -> attempt count (simulated)

    def _issue_token(self, identity: str) -> dict:
        payload = f"{identity}:{datetime.now().isoformat()}"
        token = hashlib.sha256(payload.encode()).hexdigest()[:32]
        expires = (datetime.now() + timedelta(minutes=10)).isoformat()
        return {"token": token, "expires": expires, "type": "JWT-simulated"}

    def verify(self, challenge: dict, user_answer: str, elapsed: float, identity: str = "user") -> dict:
        timing_result = self.timing.check(elapsed)

        # Check TTL
        issued = datetime.fromisoformat(challenge["issued_at"])
        if (datetime.now() - issued).seconds > challenge["ttl_seconds"]:
            return {"passed": False, "reason": "Challenge expired.", "timing": timing_result}

        # Check answer (case-insensitive)
        correct = user_answer.strip().lower() == challenge["answer"].strip().lower()

        if timing_result["suspicious_speed"]:
            return {"passed": False, "reason": "Response too fast (bot detected).", "timing": timing_result}

        if not correct:
            return {"passed": False, "reason": "Wrong answer.", "timing": timing_result}

        token = self._issue_token(identity)
        return {"passed": True, "reason": "Verified.", "timing": timing_result, "token": token}


# ---------------------------------------------------------------------------
# Main simulation
# ---------------------------------------------------------------------------

def run_captcha(challenge_type: str = "random", simulate_bot: bool = False):
    print("\n" + "="*60)
    print("           CAPTCHA SYSTEM SIMULATION")
    print("="*60)

    engine = ChallengeEngine()
    verifier = VerificationService()

    challenge = engine.generate(challenge_type)
    print(f"\n  Challenge type : {challenge['type'].upper()}")
    print(f"  {challenge['prompt']}\n")

    start = time.time()

    if simulate_bot:
        # Bot answers instantly and possibly wrong
        user_answer = challenge["answer"] if random.random() > 0.3 else "wrong"
        print(f"  [BOT] Answering instantly: '{user_answer}'")
    else:
        user_answer = input("  Your answer: ").strip()

    elapsed = time.time() - start

    result = verifier.verify(challenge, user_answer, elapsed)

    print("\n" + "-"*60)
    print(f"  Passed   : {result['passed']}")
    print(f"  Reason   : {result['reason']}")
    print(f"  Time     : {result['timing']['elapsed_seconds']}s — {result['timing']['note']}")
    if result.get("token"):
        print(f"  Token    : {result['token']['token']}")
        print(f"  Expires  : {result['token']['expires']}")
    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    print("1) Run as human user")
    print("2) Simulate bot attempt")
    choice = input("Choose (1/2): ").strip()
    run_captcha(simulate_bot=(choice == "2"))
