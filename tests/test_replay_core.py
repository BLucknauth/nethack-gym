"""Replay round trips without Gymnasium, SDL, or experiment dependencies."""

import importlib.util
from pathlib import Path
import pickle
import random
import unittest


spec = importlib.util.spec_from_file_location(
    "standalone_replay", Path(__file__).resolve().parents[1]
    / "nethack_gym" / "replay.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
ReplayState = module.ReplayState


class SeededEnvironment:
    def reset(self, *, seed=None, options=None):
        self.value = random.Random(seed).randrange(10)
        return self.value, {"options": options}

    def step(self, action):
        self.value += action + 1
        return self.value, 0.0, self.value >= 20, False, {}


class ReplayCoreTest(unittest.TestCase):
    def test_restore_then_continue_matches_original_episode(self):
        first = ReplayState(SeededEnvironment())
        options = {"example": [1]}
        first.reset(seed=42, options=options)
        options["example"].append(99)
        for action in (0, 1, 0):
            result = first.step(action)
        checkpoint = first.get_state()
        second = ReplayState(SeededEnvironment())
        self.assertEqual(second.set_state(checkpoint), (result[0], result[-1]))
        self.assertEqual(second.get_state(), checkpoint)
        self.assertEqual(pickle.loads(checkpoint)["options"], {"example": [1]})
        self.assertEqual(first.step(1), second.step(1))
        self.assertEqual(first.get_state(), second.get_state())

    def test_empty_history_and_repeated_restore(self):
        replay = ReplayState(SeededEnvironment())
        expected = replay.reset(seed=10)
        checkpoint = replay.get_state()
        self.assertEqual(replay.set_state(checkpoint), expected)
        replay.step(1)
        self.assertEqual(replay.set_state(checkpoint), expected)
        self.assertEqual(replay.get_state(), checkpoint)

    def test_reject_unseeded_and_actions_after_termination(self):
        replay = ReplayState(SeededEnvironment())
        for episode in ({"seed": None, "actions": []},
                        {"seed": 42, "actions": [1] * 30},
                        {"seed": 42, "actions": "invalid"}):
            with self.assertRaises(ValueError):
                replay.set_state(pickle.dumps(episode))

    def test_reset_required(self):
        replay = ReplayState(SeededEnvironment())
        with self.assertRaises(RuntimeError):
            replay.get_state()
        with self.assertRaises(RuntimeError):
            replay.step(0)


if __name__ == "__main__":
    unittest.main()
