"""Standalone replay/campaign tests; no fmri-gym or recording imports."""

import pickle
import unittest

import gymnasium as gym
import numpy as np

from nethack_gym.campaign import decode_state, encode_state
from nethack_gym.replay import ReplayState


class Counter(gym.Env):
    action_space = gym.spaces.Discrete(2)
    observation_space = gym.spaces.Discrete(1000)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.value = int(self.np_random.integers(10))
        return self.value, {"options": options}

    def step(self, action):
        self.value += int(action) + 1
        return self.value, 0.0, self.value >= 20, False, {}


class ReplayTest(unittest.TestCase):
    def test_fresh_process_style_restore_and_append(self):
        first = ReplayState(Counter())
        first.reset(seed=42, options={"example": [1]})
        for action in (0, 1, 0):
            expected = first.step(action)
        blob = first.get_state()
        second = ReplayState(Counter())
        self.assertEqual(second.set_state(blob), (expected[0], expected[-1]))
        self.assertEqual(second.get_state(), blob)
        self.assertEqual(second.step(1), first.step(1))
        self.assertEqual(pickle.loads(second.get_state())["actions"], [0, 1, 0, 1])

    def test_restore_rejects_unseeded_or_post_terminal_history(self):
        second = ReplayState(Counter())
        for episode in ({"seed": None, "actions": []},
                        {"seed": 42, "actions": [1] * 30}):
            with self.assertRaises(ValueError):
                second.set_state(pickle.dumps(episode))

    def test_checkpoint_text_roundtrip(self):
        blob = pickle.dumps({"seed": 42, "actions": [0, 1]})
        self.assertEqual(decode_state(encode_state(blob)), blob)

    def test_native_campaign_restores_and_continues(self):
        import nethack_gym  # register environment
        first = gym.make("NetHackGym-v0", game_mode="modern")
        second = gym.make("NetHackGym-v0", game_mode="modern")
        try:
            first.reset(seed=1000)
            second.reset(seed=1000)
            # Checkpoint during the real on-screen keyboard flow, including
            # local-only cursor navigation that must be replayed too.
            for action in (1, 1, 2, 3, 4):
                first.step(action)
            blob = first.get_wrapper_attr("get_state")()
            expected = first.render().copy()
            restored, _ = second.get_wrapper_attr("set_state")(blob)
            np.testing.assert_array_equal(restored["pixels"], expected)
            for action in (1, 4, 5):
                a, b = first.step(action), second.step(action)
                np.testing.assert_array_equal(a[0]["pixels"], b[0]["pixels"])
                self.assertEqual(a[1:4], b[1:4])
        finally:
            first.close()
            second.close()


if __name__ == "__main__":
    unittest.main()
