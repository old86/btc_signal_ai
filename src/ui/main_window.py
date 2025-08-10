"""
Main UI Window for the Desktop Application.

This module sets up the main application window using PyQt6. It acts as a
container for the user interface, which could be a combination of native
widgets and a web-based view.
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt6.QtCore import QUrl
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage

from src.app_core.logger import logger

# A custom WebEnginePage to handle console logs from the webview
class WebEnginePage(QWebEnginePage):
    """Custom QWebEnginePage to capture JavaScript console messages."""
    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
        log_level_map = {
            QWebEnginePage.JavaScriptConsoleMessageLevel.InfoMessageLevel: "info",
            QWebEnginePage.JavaScriptConsoleMessageLevel.WarningMessageLevel: "warning",
            QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel: "error",
        }
        log_func = getattr(logger, log_level_map.get(level, "info"))
        log_func(f"JS Console ({sourceID}:{lineNumber}): {message}")

class MainWindow(QMainWindow):
    """
    The main window of the StockAI_Trader application.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("StockAI_Trader")
        self.setGeometry(100, 100, 1280, 800) # x, y, width, height

        # --- Central Widget and Layout ---
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)

        # --- Web View ---
        # This component will render the HTML/JS/CSS frontend.
        self.webview = QWebEngineView()

        # Set the custom page to capture console logs
        profile = QWebEngineProfile("storage", self.webview)
        web_page = WebEnginePage(profile)
        self.webview.setPage(web_page)

        # Load the local HTML file that serves as the entry point for the React/Vue/etc. app.
        # This assumes the app is run from the project root.
        # A more robust solution would use a path relative to this file.
        local_url = QUrl.fromLocalFile("./src/ui/webview/index.html")
        self.webview.setUrl(local_url)

        layout.addWidget(self.webview)

        logger.info("MainWindow initialized and webview loaded.")

    def closeEvent(self, event):
        """Handle the window close event."""
        logger.info("Main window is closing.")
        # Perform cleanup here if needed
        event.accept()


def launch_ui():
    """
    Initializes and runs the PyQt application.
    """
    logger.info("Launching desktop UI...")
    app = QApplication(sys.argv)

    main_window = MainWindow()
    main_window.show()

    sys.exit(app.exec())

# if __name__ == "__main__":
#     # This allows running the UI independently for development.
#     launch_ui()
