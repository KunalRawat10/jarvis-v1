from core.commands import execute_command


def handle_request(prompt):
    """
    Decide how to handle the user's request.

    Returns:
        handled (bool)
        response (str or None)
    """

    result = execute_command(prompt)

    if result:
        return True, result

    return False, None 