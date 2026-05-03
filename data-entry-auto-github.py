import time

import requests, os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

#================================================
FORM_URL_CHECK = "YOUR_FORM_URL_CHECK"
FORM_URL = "YOUR_FORM_URL"
ZL_URL = "https://appbrewery.github.io/Zillow-Clone/"
FORM_URL_RES = "YOUR_FORM_URL_RES"

#================================================
chrome_options = Options()
chrome_options.add_experimental_option("detach", True)
driver = webdriver.Chrome(options=chrome_options)
# ================================================
wait = WebDriverWait(driver, 3)
# ================================================
def scrape_zillow():
    header = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8"
    }
    response = requests.get(ZL_URL, headers=header)
    soup = BeautifulSoup(response.content, 'html.parser')   
    list_item = soup.select("ul.List-c11n-8-84-3-photo-cards > li")    
    form_data = []

    for item in list_item:
        child_form_data = []
        raw_addr = item.select_one("address[data-test]").text
        addr = raw_addr.split("|")[-1].strip()
    
        raw_price = item.select_one("span[data-test]").get_text()
        price = raw_price.strip().split("+")[0]
    
        url = item.select_one("a").get("href")
    
        child_form_data.append(addr)
        child_form_data.append(price)
        child_form_data.append(url)

        form_data.append(child_form_data)
    return form_data

# This is for my scraping debug
# for i, item in enumerate(list_item):
#     url = item.select_one("a")
#     addr_tag = item.select_one("address[data-test]")
#     price_tag = item.select_one("span[data-test]")
#     print(f"Item {i}:url={url is not None}, addr={addr_tag is not None}, price={price_tag is not None}")
def fill_form(form_data):     
    driver.get(FORM_URL)    
    time.sleep(2)    
    i = 0
    q_list = driver.find_elements(By.CSS_SELECTOR, "div[role='listitem']")
    
    while i < len(form_data):
        q_list = driver.find_elements(By.CSS_SELECTOR, "div[role='listitem']")
        for idx, q in enumerate(q_list):
            answer = q.find_element(By.CSS_SELECTOR, "input[type='text']")
            answer.send_keys(form_data[i][idx])
    
        btn_submit = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='button']")))
        driver.execute_script("arguments[0].click();", btn_submit)
    
        if i < len(form_data) - 1:
            btn_another = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, f"a[href*='{FORM_URL_CHECK}']")))
            driver.execute_script("arguments[0].click();", btn_another)
    
        i += 1

def create_sheet():
    # SET UP----------------
    user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
    
    chrome_options = Options()
    chrome_options.add_argument(f"user-data-dir={user_data_dir}")
    chrome_options.add_experimental_option("detach", True)
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Chrome(options=chrome_options)
    
    driver.get(FORM_URL_RES)
    
    wait = WebDriverWait(driver, 5)
    
    link_to_sheet = wait.until(EC.presence_of_element_located((By.XPATH, "//span[text()='Link to Sheets']")))
    link_text = link_to_sheet.text
    link_to_sheet.click()

    # Click dialog to focus
    dialog = wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']")))
    dialog.click()
    
    # Tab to Create then Enter
    driver.switch_to.active_element.send_keys(Keys.TAB)
    driver.switch_to.active_element.send_keys(Keys.ENTER)

    return driver
#=====================================
form_dt = scrape_zillow()
d = None
try:
    fill_form(form_dt)
    d = create_sheet()
finally:
    if d:
        d.quit()
    driver.quit()
#=====================================

