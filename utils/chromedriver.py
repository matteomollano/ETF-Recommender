import chromedriver_binary  # Adds chromedriver to PATH
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def get_chromedriver():
    """
    Initializes and returns a headless Chrome WebDriver instance.

    The function sets Chrome options for headless mode, disables GPU usage,
    and sets the window size to 1920x1080. It requires `chromedriver_binary`
    to be installed and available in the PATH.

    Returns:
        selenium.webdriver.Chrome: A configured Chrome WebDriver instance running in headless mode.
    """
    # Set Chrome options for headless mode
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    return driver