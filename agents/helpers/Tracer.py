# agents/helpers/Tracer.py
import time
from dataclasses import dataclass
from typing import List

@dataclass
class ExecutionStep:
    step_number: int
    prompt: str
    response: str
    timestamp: float

class AgentTracer:
    def __init__(self):
        self.steps: List[ExecutionStep] = []

    def add_step(self, prompt: str, response: str):
        step = ExecutionStep(
            step_number=len(self.steps) + 1,
            prompt=prompt,
            response=response,
            timestamp=time.time()
        )
        self.steps.append(step)

    def get_trace(self):
        return [vars(step) for step in self.steps]
