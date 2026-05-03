import time

import requests, os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.expected_conditions import element_to_be_clickable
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
header = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8"
}

response = requests.get(ZL_URL, headers=header)
# print(response.status_code)
# print(response.text)

soup = BeautifulSoup(response.content, 'html.parser')
# print(soup.prettify())

list_item = soup.select("ul.List-c11n-8-84-3-photo-cards > li")

form_data = []

# This is for my scraping debug
# for i, item in enumerate(list_item):
#     url = item.select_one("a")
#     addr_tag = item.select_one("address[data-test]")
#     price_tag = item.select_one("span[data-test]")
#     print(f"Item {i}:url={url is not None}, addr={addr_tag is not None}, price={price_tag is not None}")

for item in list_item[0:4]:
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

print(form_data)

#================================================

driver.get(FORM_URL)

time.sleep(2)

i = 0
q_list = driver.find_elements(By.CSS_SELECTOR, "div[role='listitem']")

while i <= len(q_list[0:4]):
    q_list = driver.find_elements(By.CSS_SELECTOR, "div[role='listitem']")
    for idx, q in enumerate(q_list):
        answer = q.find_element(By.CSS_SELECTOR, "input[type='text']")
        answer.send_keys(form_data[i][idx])


    btn_submit = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='button']")))
    driver.execute_script("arguments[0].click();", btn_submit)

    if i < 5:
        btn_another = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, f"a[href*='{FORM_URL_CHECK}']")))
        driver.execute_script("arguments[0].click();", btn_another)

    i += 1
# #=====================================
# print("đã nhập data xong")
driver.quit()
#=====================================
# SET UP----------------
# 1. Định nghĩa đường dẫn thư mục profile ngay trong project
user_data_dir = os.path.join(os.getcwd(), "chrome_profile")

# 2. Thiết lập Chrome Options
chrome_options = Options()
# Quan trọng: Chỉ định đường dẫn thư mục lưu profile
chrome_options.add_argument(f"user-data-dir={user_data_dir}")
chrome_options.add_experimental_option("detach", True)
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option("useAutomationExtension", False)
# 3. Khởi chạy Driver với options này
driver = webdriver.Chrome(options=chrome_options)

driver.get(FORM_URL_RES)

wait = WebDriverWait(driver, 5)

link_to_sheet = wait.until(EC.presence_of_element_located((By.XPATH, "//span[text()='Link to Sheets']")))
link_text = link_to_sheet.text
print(link_text)
link_to_sheet.click()

# driver.execute_script("arguments[0].click();", link_to_sheet)
# create_link = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'span[class="NPEfkd RveJvd snByac"]')))

# create_link = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="yDmH0d"]/div[19]/div/div[2]/div[3]/div[2]/span/span')))
# create_link_text = create_link.text
# print(create_link_text)
# create_link.click()

# Click dialog to focus
dialog = wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']")))
dialog.click()

# Tab to Create then Enter
driver.switch_to.active_element.send_keys(Keys.TAB)
driver.switch_to.active_element.send_keys(Keys.ENTER)

