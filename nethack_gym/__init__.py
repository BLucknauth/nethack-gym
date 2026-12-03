"""A native NetHack window port registered lazily by Gymnasium."""

from __future__ import annotations

from gymnasium.envs.registration import register

register(id="NetHackGym-v0", entry_point="nethack_gym.env:NetHackGym")
