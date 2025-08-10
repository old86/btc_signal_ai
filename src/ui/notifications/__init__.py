"""
Notifications Package.

This sub-package handles user-facing notifications, including
desktop pop-ups and audio alerts.
"""
# This file makes the 'notifications' directory a Python package.

from .notifier import Notifier
from .sound_manager import SoundManager, SoundEvent
