"""
User Interface (UI) Package.

This package contains all modules related to the graphical user interface,
whether it's a desktop application, a web interface, or both.
"""
# This file makes the 'ui' directory a Python package.

from .main_window import launch_ui
from .notifications.notifier import Notifier
from .notifications.sound_manager import SoundManager, SoundEvent
