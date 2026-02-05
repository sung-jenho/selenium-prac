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

    titles = wait.until(EC.presence_of_all_elements_located(
        (By.XPATH, '//h2[contains(@class,"product-name")]')
    ))

    print(f"\nProducts found: {len(titles)}\n")

    for i, title_elem in enumerate(titles, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", title_elem)
        time.sleep(0.5)

        # TITLE
        try:
            title = title_elem.find_element(By.XPATH, './/a').text.strip()
        except:
            title = "No title found"

        # Go up to product card container
        product_card = title_elem.find_element(By.XPATH, './ancestor::div[contains(@class,"prod")]')

        # PRICE
        try:
            price = product_card.find_element(
                By.XPATH,
                './/strong[contains(@class,"price")]'
            ).text.strip()
        except:
            price = "Price not available"

        print(f"{i}. {title} | {price}")



# ---------------- MULTI-SCROLL FUNCTION (KEPT) ----------------
def scroll_full_page(driver, pause=0.6):
    total_height = driver.execute_script("return document.body.scrollHeight")
    current_height = 0
    time.sleep(1)

    while current_height < total_height:
        driver.execute_script(f"window.scrollTo(0, {current_height});")
        time.sleep(pause)
        current_height += 600
        total_height = driver.execute_script("return document.body.scrollHeight")

    driver.execute_script(f"window.scrollTo(0, {total_height});")
    time.sleep(1)
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)


# ---------------- SAVE EVIDENCE ----------------
def save_evidence(driver, page_number):

    scroll_full_page(driver, pause=0.5)

    total_height = driver.execute_script("return document.body.scrollHeight")
    # Convert pixels to inches (Chrome uses 1 inch = 96 px)
    height_in_inches = total_height / 96

    screenshot_path = f"evidences/page{page_number}.png"
    driver.save_screenshot(screenshot_path)
    print(f"Saved screenshot: {screenshot_path}")
    # Set PDF Path
    pdf_path = os.path.abspath(f"evidences/page{page_number}.pdf")

    result = driver.execute_cdp_cmd("Page.printToPDF", {
        "landscape": False,
        "printBackground": True,
        "paperWidth": 8.27,         # A4 width in inches
        "paperHeight": height_in_inches,  # Set height dynamically
        "marginTop": 0,
        "marginBottom": 0,
        "marginLeft": 0,
        "marginRight": 0,
    })
    # Save PDF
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
        time.sleep(3)

        # SEARCH
        input_box = wait.until(EC.presence_of_element_located((By.NAME, "word")))
        input_box.send_keys('dress')
        driver.find_element(By.ID, 'J-nail-search-submit').click()

        # MULTIPLE SCROLLS (KEPT)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(2)

        wait.until(EC.presence_of_all_elements_located(
            (By.XPATH, '//h2[contains(@class,"product-name")]')
        ))

        # FILTERS
        min_order = wait.until(EC.element_to_be_clickable((By.ID, "J-order")))
        min_order.clear()
        min_order.send_keys("50")
        driver.find_element(By.ID, "J-order-btn").click()

        max_price = wait.until(EC.element_to_be_clickable((By.ID, "J-max")))
        max_price.clear()
        max_price.send_keys("100")
        driver.find_element(By.ID, "J-price-btn").click()
        
        business_type = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/div/div[1]/div[1]/div/div[3]/div[2]/a[1]/div/span")))
        business_type.click()
        
        time.sleep(3)

        time.sleep(3)
        scroll_full_page(driver)

        # PAGE 1
        save_evidence(driver, 1)
        extract_products(driver)

        # PAGE 2
        try:
            page2 = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[normalize-space()="2"]')))
            page2.click()
            wait.until(EC.presence_of_all_elements_located(
                (By.XPATH, '//h2[contains(@class,"product-name")]')
            ))
            scroll_full_page(driver)

            save_evidence(driver, 2)
            extract_products(driver)

        except:
            print("Page 2 not found.")

        # OPEN FIRST PRODUCT
        first_product = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '(//h2[contains(@class,"product-name")]/a)[1]')
        ))
        first_product.click()
        time.sleep(3)

        # SWITCH TAB
        driver.switch_to.window(driver.window_handles[-1])

        # HIGHLIGHT "Dress" (KEPT)
        product_title = wait.until(
            EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Dress')]"))
        )

        driver.execute_script("""
            const el = arguments[0];
            el.innerHTML = el.innerHTML.replace(/dress/ig,
                m => `<mark style="background-color: yellow">${m}</mark>`);
        """, product_title)

        time.sleep(5)

    finally:
        driver.quit()


if __name__ == "__main__":
    crawl("https://www.made-in-china.com")
