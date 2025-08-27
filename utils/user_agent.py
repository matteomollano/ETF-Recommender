from random_user_agent.user_agent import UserAgent
from random_user_agent.params import SoftwareName, OperatingSystem

def get_user_agent():
    """
    Generates and returns a random Chrome user agent string.

    The function uses the `random_user_agent` library to create a user agent rotator
    that selects from Chrome browsers on Windows and Linux operating systems.

    Returns:
        str: A randomly selected user agent string.
    """
    software_names = [SoftwareName.CHROME.value]
    operating_systems = [OperatingSystem.WINDOWS.value, OperatingSystem.LINUX.value]

    user_agent_rotator = UserAgent(software_names=software_names, operating_systems=operating_systems, limit=100)

    # Get a Random User Agent String
    user_agent = user_agent_rotator.get_random_user_agent()
    
    return user_agent