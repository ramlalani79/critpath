from dataclasses import dataclass


@dataclass
class Workflow:
    name: str
    tasks: dict          # task -> list of tasks it depends on
    tokens: dict         # task -> how many tokens the model call uses
    deadline: float      # seconds allowed, counted from arrival
    arrival: float = 0.0  # seconds after the experiment starts