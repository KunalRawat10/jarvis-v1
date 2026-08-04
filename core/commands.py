import subprocess
import webbrowser

from core.logger import logger


def execute_command(command):
    """
    Execute desktop commands.

    Returns:
        str : Response if a command was executed.
        None : If the command isn't recognized.
    """

    command = command.lower().strip()

    # -----------------------------
    # Applications
    # -----------------------------

    apps = {
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
    }

    for app_name, app_path in apps.items():

        if f"open {app_name}" in command:

            logger.info(f"Opening {app_name}")

            try:
                subprocess.Popen(app_path)
                return f"Opening {app_name.title()}."

            except Exception as e:
                logger.exception(e)
                return f"Sorry, I couldn't open {app_name}."

    # -----------------------------
    # Websites
    # -----------------------------

    websites = {
        "google": "https://google.com",
        "youtube": "https://youtube.com",
        "github": "https://github.com",
        "chatgpt": "https://chatgpt.com",
    }

    for site_name, url in websites.items():

        if f"open {site_name}" in command:

            logger.info(f"Opening {site_name}")

            webbrowser.open(url)

            return f"Opening {site_name.title()}."

    return None