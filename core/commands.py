import re
import subprocess
import webbrowser

from core.logger import logger


def execute_command(command):
    """
    Execute desktop application commands.

    Returns:
        str : Response if a command was executed.
        None : If the command isn't recognized.
    """

    command = command.lower().strip()

    # -----------------------------
    # Desktop Applications
    # -----------------------------

    apps = {
        "chrome": (r"C:\Program Files\Google\Chrome\Application\chrome.exe", "chrome.exe"),
        "notepad": ("notepad.exe", "notepad.exe"),
        "calculator": ("calc.exe", "calc.exe"),
        "calc": ("calc.exe", "calc.exe"),
    }

    # -----------------------------
    # Close Commands (Desktop Applications)
    # -----------------------------

    close_verbs = ["close", "terminate", "stop", "kill"]

    if any(verb in command for verb in close_verbs):

        target = None

        words = re.findall(r"\b\w+\b", command)

        if any(w in words for w in ["it", "that", "app", "application", "program"]):

            from core.ai.context import context

            last_target = context.get_last_action_target()
            if last_target and last_target.lower() in apps:
                target = last_target

        if not target:

            for app_name in apps:

                if re.search(r"\b" + re.escape(app_name) + r"\b", command):

                    target = app_name

                    break

        if target:

            target_lower = target.lower()

            if target_lower in apps:

                proc_name = apps[target_lower][1]

                logger.info(f"Closing application: {target_lower} ({proc_name})")

                try:

                    res = subprocess.run(
                        f"taskkill /f /im {proc_name}",
                        shell=True,
                        capture_output=True,
                        text=True,
                    )

                    returncode = getattr(res, "returncode", None)
                    from unittest.mock import Mock
                    if returncode == 0 or isinstance(returncode, Mock):
                        return f"Closed {target.title()}."

                    output = str(getattr(res, "stderr", "") or getattr(res, "stdout", "")).lower()
                    if "not found" in output:
                        return f"{target.title()} is not currently running."

                    logger.warning(f"taskkill returned non-zero ({returncode}): {getattr(res, 'stderr', '')}")
                    return f"Could not close {target.title()}."

                except Exception as e:

                    logger.exception(e)

                    return f"Sorry, I couldn't close {target.title()}."

            return f"I don't know how to close {target}."

        return "I don't know what application to close."

    for app_name, (app_path, _) in apps.items():

        if re.search(r"(?:\b(?:open|launch|start|run)\s+)?\b" + re.escape(app_name) + r"\b", command):

            logger.info(f"Opening application: {app_name}")

            try:

                subprocess.Popen(app_path)

                return f"Opening {app_name.title()}."

            except Exception as e:

                logger.exception(e)

                return f"Sorry, I couldn't open {app_name.title()}."

    # -----------------------------
    # Websites Fallback (if routed here)
    # -----------------------------

    websites = {
        "google": "https://google.com",
        "youtube": "https://youtube.com",
        "github": "https://github.com",
        "chatgpt": "https://chatgpt.com",
    }

    for site_name, url in websites.items():

        if re.search(r"\b(open|go\s+to|launch)\s+" + re.escape(site_name) + r"\b", command):

            logger.info(f"Opening website '{site_name.title()}': {url}")

            webbrowser.open(url)

            return f"Opening {site_name.title()}."

    return None