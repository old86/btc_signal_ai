"""
Sound Manager for Audio Alerts.

This module handles the playing of notification sounds for various events.
"""
from playsound import playsound
import os
from enum import Enum
from typing import Optional

from src.app_core.logger import logger

class SoundEvent(str, Enum):
    """Enumeration of events that can trigger a sound."""
    TRADE_EXECUTED = "trade_executed"
    CRITICAL_ALERT = "critical_alert"
    MARKET_OPEN = "market_open"
    NOTIFICATION_RECEIVED = "notification_received"

class SoundManager:
    """
    Manages the playback of audio files for alerts.
    """
    def __init__(self, sounds_dir: str = "./src/ui/assets/sounds"):
        """
        Initializes the SoundManager.

        Args:
            sounds_dir: The directory where sound files (.wav, .mp3) are stored.
        """
        self.sounds_dir = sounds_dir
        self.sound_map = {
            SoundEvent.TRADE_EXECUTED: "trade_success.wav",
            SoundEvent.CRITICAL_ALERT: "critical_error.wav",
            SoundEvent.MARKET_OPEN: "market_bell.mp3",
            SoundEvent.NOTIFICATION_RECEIVED: "notification.wav",
        }
        logger.info(f"SoundManager initialized. Sound assets directory: {self.sounds_dir}")

    def play_sound(self, event: SoundEvent, block: bool = False):
        """
        Plays a sound associated with a specific event.

        Args:
            event: The SoundEvent that occurred.
            block: If True, the function will wait for the sound to finish playing.
                   If False (default), the sound will play in a separate thread.
        """
        sound_filename = self.sound_map.get(event)
        if not sound_filename:
            logger.warning(f"No sound configured for event: {event.value}")
            return

        sound_filepath = os.path.join(self.sounds_dir, sound_filename)

        if not os.path.exists(sound_filepath):
            logger.error(f"Sound file not found: {sound_filepath}")
            return

        logger.debug(f"Playing sound for event '{event.value}': {sound_filepath}")

        try:
            # The `playsound` library can be run in a separate thread by default
            # on some platforms, which is ideal for a responsive UI.
            playsound(sound_filepath, block=block)
        except Exception as e:
            # Catching a broad exception as different platform-specific
            # errors can occur with the playsound library.
            logger.error(f"Failed to play sound {sound_filepath}: {e}", exc_info=True)

# Example usage:
# if __name__ == '__main__':
#     # Create dummy sound files for testing
#     # os.makedirs("./src/ui/assets/sounds", exist_ok=True)
#     # with open("./src/ui/assets/sounds/notification.wav", "w") as f: f.write("")
#     # with open("./src/ui/assets/sounds/critical_error.wav", "w") as f: f.write("")
#
#     sm = SoundManager()
#     print("Playing notification sound...")
#     sm.play_sound(SoundEvent.NOTIFICATION_RECEIVED)
#
#     print("Playing critical alert sound...")
#     sm.play_sound(SoundEvent.CRITICAL_ALERT)
#
#     print("Done.")
