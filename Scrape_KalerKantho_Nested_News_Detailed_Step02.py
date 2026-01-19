from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import json, html, re
from bs4 import BeautifulSoup

def Scrape_Internal_Data(URL):
    # ---- Selenium options ----
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1400,900")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
    )

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        driver.get(URL)
        script_tag = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, '//script[@type="application/ld+json"]'))
        )

        scripts = driver.find_elements(By.XPATH, '//script[@type="application/ld+json"]')
        article_data = None
        for s in scripts:
            try:
                data = s.get_attribute("innerHTML")
                json_data = html.unescape(data)
                obj = json.loads(json_data)
                if isinstance(obj, dict) and obj.get("@type") == "NewsArticle":
                    article_data = obj
                    break
            except:
                continue

        if article_data:
            article_body_html = article_data.get("articleBody", "")
            soup = BeautifulSoup(article_body_html, "html.parser")
            text = soup.get_text(separator="\n").strip()
            text = html.unescape(text)
            raw_bangla_text = re.sub(r'<[^>]+>', '', text)
            raw_bangla_text = re.sub(r'\s+', ' ', raw_bangla_text).strip()
        else:
            raw_bangla_text = ""

    finally:
        driver.quit()  # Always quit even if error occurs

    return raw_bangla_text


