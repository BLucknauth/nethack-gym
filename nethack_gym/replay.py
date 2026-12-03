"""Seed/action replay owned by this package, independent of experiment tooling."""

from __future__ import annotations

import copy
import pickle

class ReplayState:
    """Record/replay an environment using its seed and input history.

    Checkpoints use pickle and must only be loaded from trusted sources.
    Campaign adds engine/frontend fingerprints and selects an explicit seed.
    """

    def __init__(self, env):
        self.env = env
        self._episode = None

    def reset(self, *, seed=None, options=None):
        result = self.env.reset(seed=seed, options=options)
        self._episode = {"seed": seed, "options": copy.deepcopy(options), "actions": []}
        return result

    def step(self, action):
        if self._episode is None:
            raise RuntimeError("Reset before stepping a replay environment")
        result = self.env.step(action)
        self._episode["actions"].append(copy.deepcopy(action))
        return result

    def get_state(self) -> bytes:
        if self._episode is None:
            raise RuntimeError("Reset before taking a replay checkpoint")
        return pickle.dumps(self._episode, protocol=5)

    def set_state(self, blob: bytes):
        episode = pickle.loads(blob)
        if not isinstance(episode, dict) or not {"seed", "actions"} <= episode.keys():
            raise ValueError("Invalid replay checkpoint")
        if episode["seed"] is None:
            raise ValueError("Replay checkpoints require an explicit seed")
        if not isinstance(episode["actions"], list):
            raise ValueError("Replay actions must be a list")
        # Call the underlying environment directly to avoid Campaign.reset()
        # recursively restoring its initial_state or recording actions twice.
        result = self.env.reset(seed=episode["seed"], options=episode.get("options"))
        for action in episode["actions"]:
            if len(result) == 5 and (result[2] or result[3]):
                raise ValueError("Replay contains actions after the episode ended")
            result = self.env.step(copy.deepcopy(action))
        self._episode = copy.deepcopy(episode)
        return (result[0], result[-1])
