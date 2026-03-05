"""
Turing Test Simulation
======================
A simplified Turing Test where an Interrogator interacts with either a Human
or an AI agent via a blind relay. The interrogator then guesses which is which.

Architecture:
    Interrogator UI --> Message Router (blind relay) --> Human / AI Agent
                                                     --> Scoring Module
"""

import random
import time
import json
import os
from datetime import datetime


# ---------------------------------------------------------------------------
# AI Agent (rule-based chatbot simulating human responses)
# ---------------------------------------------------------------------------

class AIAgent:
    """Simple rule-based AI that attempts to pass as human."""

    RESPONSES = {
        "hello": ["Hey! How's it going?", "Hi there!", "Hello! Nice to meet you."],
        "how are you": ["I'm doing well, thanks for asking!", "Pretty good, a bit tired actually.", "Great! Had a busy day."],
        "what is your name": ["I'd rather keep that private for now.", "Just call me Alex.", "Does it matter? 😄"],
        "are you human": ["Of course! Why would you think otherwise?", "Yes, I am. What made you ask?", "Ha! That's a funny question."],
        "what do you do": ["I'm a student studying computer science.", "I work in tech, mostly software stuff.", "I'm still figuring that out honestly."],
        "favorite color": ["I'd say blue — especially deep navy.", "Green, like forests.", "Hard to pick just one!"],
        "default": ["Interesting point.", "I see what you mean.", "Tell me more.", "Hmm, I hadn't thought about it that way.", "That's a good question!"]
    }

    def __init__(self):
        self.name = "AI"

    def respond(self, message: str) -> str:
        msg = message.lower().strip()
        for key, replies in self.RESPONSES.items():
            if key in msg:
                time.sleep(random.uniform(0.5, 1.5))  # simulate typing delay
                return random.choice(replies)
        time.sleep(random.uniform(0.5, 2.0))
        return random.choice(self.RESPONSES["default"])


# ---------------------------------------------------------------------------
# Human Agent (proxied via console input)
# ---------------------------------------------------------------------------

class HumanAgent:
    """Represents the human participant — input comes from the terminal."""

    def __init__(self):
        self.name = "Human"

    def respond(self, message: str) -> str:
        return input(f"  [HUMAN] You received: '{message}'\n  Your reply: ").strip()


# ---------------------------------------------------------------------------
# Message Router (blind relay)
# ---------------------------------------------------------------------------

class MessageRouter:
    """
    Blindly routes messages between the interrogator and agents.
    Shuffles agent identities (A/B) so the interrogator cannot tell who is who.
    """

    def __init__(self, agent1, agent2):
        agents = [agent1, agent2]
        random.shuffle(agents)
        self.mapping = {"A": agents[0], "B": agents[1]}
        self.log = []

    def send(self, label: str, message: str) -> str:
        agent = self.mapping[label]
        response = agent.respond(message)
        self.log.append({
            "label": label,
            "true_identity": agent.name,
            "message": message,
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
        return response

    def reveal(self) -> dict:
        return {k: v.name for k, v in self.mapping.items()}


# ---------------------------------------------------------------------------
# Scoring Module
# ---------------------------------------------------------------------------

class ScoringModule:
    """Evaluates whether the interrogator correctly identified the AI."""

    def evaluate(self, guess: dict, truth: dict, log: list) -> dict:
        correct = sum(1 for label in guess if guess[label] == truth[label])
        score = correct / len(guess) if guess else 0
        return {
            "guess": guess,
            "truth": truth,
            "correct_identifications": correct,
            "accuracy": score,
            "turing_test_passed": score < 1.0,  # AI passes if NOT fully identified
            "conversation_turns": len(log),
            "session_log": log
        }


# ---------------------------------------------------------------------------
# Main simulation
# ---------------------------------------------------------------------------

def run_turing_test(num_turns: int = 5, use_real_human: bool = False):
    print("\n" + "="*60)
    print("      TURING TEST SIMULATION")
    print("="*60)
    print("You are the Interrogator. Two entities (A and B) await.")
    print("One is human, one is AI. Ask questions to find out.\n")

    ai = AIAgent()
    human = HumanAgent() if use_real_human else AIAgent()  # demo: both AI
    router = MessageRouter(ai, human)

    for turn in range(1, num_turns + 1):
        print(f"\n--- Turn {turn}/{num_turns} ---")
        target = input("  Talk to (A/B): ").strip().upper()
        if target not in ("A", "B"):
            print("  Invalid choice, skipping turn.")
            continue
        question = input("  Your question: ").strip()
        response = router.send(target, question)
        print(f"  {target} says: {response}")

    print("\n--- Make your guess ---")
    guess = {
        "A": input("  Is A 'Human' or 'AI'? ").strip().capitalize(),
        "B": input("  Is B 'Human' or 'AI'? ").strip().capitalize(),
    }

    scorer = ScoringModule()
    result = scorer.evaluate(guess, router.reveal(), router.log)

    print("\n" + "="*60)
    print("                  RESULTS")
    print("="*60)
    print(f"  Truth:    A={result['truth']['A']}, B={result['truth']['B']}")
    print(f"  Guessed:  A={result['guess']['A']}, B={result['guess']['B']}")
    print(f"  Accuracy: {result['accuracy']*100:.0f}%")
    print(f"  Turing Test PASSED by AI: {result['turing_test_passed']}")

    # Save session log
    log_path = "turing_session_log.json"
    with open(log_path, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\n  Session log saved to: {log_path}")
    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    run_turing_test(num_turns=5, use_real_human=False)
