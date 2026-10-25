"""State transitions for the embedded workflow."""


class Lifecycle:
    """Expose canonical phases with optional adopter overrides."""
    def __init__(self, config):
        self.lifecycle = getattr(config, "lifecycle", None)
        if self.lifecycle is None and isinstance(config, dict):
            self.lifecycle = config
        self.states = list(self.lifecycle.get("states", []))
        self.phase_mapping = dict(self.lifecycle.get("phase_mapping", {}))
        self.transitions = list(self.lifecycle.get("transitions", []))

    def states_for_phase(self, phase_name):
        return [
            state for state, phase in self.phase_mapping.items()
            if phase == phase_name
        ]

    def check_state_transition(self, current_state, target_state):
        """Check a status.md token transition against declared states."""
        if target_state not in self.states:
            return False, [f"unknown lifecycle state: {target_state}"]
        if not current_state or current_state not in self.states:
            return True, []
        if current_state == target_state:
            return True, []
        allowed = {
            transition.get("to")
            for transition in self.transitions
            if transition.get("from") == current_state
        }
        if target_state in allowed:
            return True, []
        return False, [
            f"illegal lifecycle transition: {current_state} -> {target_state}"
        ]
