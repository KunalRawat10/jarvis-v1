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
        "chrome": (r"C:\Program Files\Google\Chrome\Application\chrome.exe", "chrome.exe"),
        "notepad": ("notepad.exe", "notepad.exe"),
        "calculator": ("calc.exe", "calc.exe"),
    }

    # -----------------------------
    # Close Commands
    # -----------------------------

    close_verbs = ["close", "terminate", "stop", "kill"]

    if any(verb in command for verb in close_verbs):

        target = None

        import re

        words = re.findall(r"\b\w+\b", command)

        if any(w in words for w in ["it", "that", "app", "application", "program"]):

            from core.ai.context import context

            target = context.get_last_action_target()

        else:

            for app_name in apps:

                if app_name in command:

                    target = app_name

                    break

        if target:

            target_lower = target.lower()

            if target_lower in apps:

                proc_name = apps[target_lower][1]

                logger.info(f"Closing {target_lower}")

                try:

                    subprocess.run(
                        f"taskkill /f /im {proc_name}",
                        shell=True,
                        capture_output=True,
                    )

                    return f"Closed {target.title()}."

                except Exception as e:

                    logger.exception(e)

                    return f"Sorry, I couldn't close {target}."

            return f"I don't know how to close {target}."

        return "I don't know what application to close."

    for app_name, (app_path, _) in apps.items():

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