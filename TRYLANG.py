import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import base64


# ---------------- PRODUCT EXTRACTION ----------------
def extract_products(driver):
    wait = WebDriverWait(driver, 15)

    # Wait for individual product cards (NOT the outer container)
    wait.until(EC.presence_of_all_elements_located(
        (By.XPATH, '//div[contains(@class,"prod-item")]')
    ))

    products = driver.find_elements(By.XPATH, '//div[contains(@class,"prod-item")]')
    print(f"\nProducts found: {len(products)}\n")

    for i, product in enumerate(products, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", product)
        time.sleep(0.5)

        # -------- TITLE --------
        try:
            title_elem = product.find_element(
                By.XPATH,
                './/h2//a | .//a[contains(@class,"ft-tit")] | .//a[contains(@class,"tit")]'
            )
            title = title_elem.text.strip()
        except:
            title = "No title found"

        # -------- PRICE (MULTIPLE LAYOUTS) --------
        price = "Price not available"

        price_xpaths = [
            './/span[contains(@class,"price")]//strong',
            './/div[contains(@class,"product-price")]//strong',
            './/span[contains(text(),"US $")]',
            './/span[contains(text(),"$")]'
        ]

        for px in price_xpaths:
            try:
                price_elem = product.find_element(By.XPATH, px)
                if price_elem.is_displayed() and price_elem.text.strip():
                    price = price_elem.text.strip()
                    break
            except:
                continue

        print(f"{i}. {title} | {price}")


# ---------------- SMOOTH SCROLL ----------------
def scroll_full_page(driver, pause=0.8):
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script("window.scrollBy(0, 1200);")
        time.sleep(pause)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height


# ---------------- SAVE EVIDENCE ----------------
def save_evidence(driver, page_number):
    os.makedirs("evidences", exist_ok=True)

    scroll_full_page(driver)
    time.sleep(1)

    total_height = driver.execute_script("return document.body.scrollHeight")
    driver.set_window_size(1920, total_height)

    screenshot_path = f"evidences/page{page_number}.jpg"
    driver.save_screenshot(screenshot_path)
    print(f"Saved screenshot: {screenshot_path}")

    pdf_path = os.path.abspath(f"evidences/page{page_number}.pdf")
    print_options = {"landscape": False, "printBackground": True,
                     "paperWidth": 8.27, "paperHeight": 11.69}
    result = driver.execute_cdp_cmd("Page.printToPDF", print_options)
    with open(pdf_path, "wb") as f:
        f.write(base64.b64decode(result['data']))
    print(f"Saved PDF: {pdf_path}")


# ---------------- MAIN CRAWLER ----------------
def crawl(url: str):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")

    driver = uc.Chrome(options=options, version_main=114)
    wait = WebDriverWait(driver, 20)

    try:
        driver.get(url)

        # Search "dress"
        search_input = wait.until(EC.presence_of_element_located((By.NAME, "word")))
        search_input.send_keys("dress")

        search_btn = driver.find_element(By.ID, "J-nail-search-submit")
        search_btn.click()

        # Wait for results
        wait.until(EC.presence_of_all_elements_located((By.XPATH, '//div[contains(@class,"prod-item")]')))
        print("Search results loaded")

        # Apply filters
        min_order = wait.until(EC.element_to_be_clickable((By.ID, "J-order")))
        min_order.clear()
        min_order.send_keys("50")
        driver.find_element(By.ID, "J-order-btn").click()

        max_price = wait.until(EC.element_to_be_clickable((By.ID, "J-max")))
        max_price.clear()
        max_price.send_keys("100")
        driver.find_element(By.ID, "J-price-btn").click()

        time.sleep(3)

        scroll_full_page(driver)

        # -------- PAGE 1 --------
        save_evidence(driver, 1)
        extract_products(driver)
        print("\nFINISHED PAGE 1\n")

        # -------- PAGE 2 --------
        try:
            page2 = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[normalize-space()="2"]')))
            page2.click()
            wait.until(EC.presence_of_all_elements_located((By.XPATH, '//div[contains(@class,"prod-item")]')))
            scroll_full_page(driver)

            save_evidence(driver, 2)
            extract_products(driver)
            print("\nFINISHED PAGE 2\n")

        except:
            print("Page 2 not found.")

    finally:
        driver.quit()


if __name__ == "__main__":
    crawl("https://www.made-in-china.com")
