import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import os
import base64

def extract_products(driver):
    wait = WebDriverWait(driver, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'prod-list')))
    print("Product list card located")

    products = driver.find_elements(By.CLASS_NAME, 'prod-list')
    print(f"Products found: {products}")

    for product in products:
        driver.execute_script(
            "arguments[0].scrollIntoView({behavior:'smooth', block:'center'});",
            product
        )
        time.sleep(0.5)

        try:
            title = product.find_element(
                By.XPATH,
                './/h2[contains(@class,"product-name")]/a'
            ).text.strip()
        except:
            title = "No title found"

        try:
            price = product.find_element(
                By.XPATH,
                './/div[contains(@class,"product-price")]/span/strong[@class="price"]'
            ).text.strip()
        except:
            price = "Price not visible"

        print(f"Product: {title} | Price: {price}")


def scroll_full_page(driver, pause=0.5):
  
    # Slowly scroll from top to bottom to ensure all images load properly.
   
    total_height = driver.execute_script("return document.body.scrollHeight")
    current_height = 0
    time.sleep(1)

    while current_height < total_height:
        driver.execute_script(f"window.scrollTo(0, {current_height});")
        time.sleep(pause)  # allow lazy images to load
        current_height += 500
        total_height = driver.execute_script("return document.body.scrollHeight")

    # Scroll to bottom and back to top to trigger any remaining lazy-loaded images
    driver.execute_script(f"window.scrollTo(0, {total_height});")
    time.sleep(1)
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)


def save_evidence(driver, page_number):
    scroll_full_page(driver, pause=0.5)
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


def crawl(url: str):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")

    driver = uc.Chrome(options=options, version_main=114)
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(url)
        time.sleep(3)

        # Search "dress"
        input_box = driver.find_element(By.XPATH, '//input[@name="word"]')
        input_box.send_keys('dress')
        print('Input search term')
        time.sleep(1)

        search_btn = driver.find_element(By.ID, 'J-nail-search-submit')
        search_btn.click()
        time.sleep(2)

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

        product_list = wait.until(  
            EC.presence_of_element_located(
                (By.CLASS_NAME, 'prod-list')
            )
        )
        print(f"Product list: {product_list}")

        min_order = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="J-order"]')))
        min_order.clear()
        min_order.send_keys("50")
        driver.find_element(By.ID, "J-order-btn").click()
        time.sleep(2)

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

        max_field = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="J-max"]')))
        max_field.clear()
        max_field.send_keys("100")
        driver.find_element(By.ID, "J-price-btn").click()
        time.sleep(2)

        business_type = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "/html/body/div[3]/div[2]/div/div[1]/div[1]/div/div[3]/div[2]/a[1]/div/span")
            )
        )
        business_type.click()
        time.sleep(3)

        wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'prod-list')))

        save_evidence(driver, 1)
        extract_products(driver)
        print("FINISHED EXTRACTING PRODUCTS FROM PAGE 1")
        time.sleep(2)

        # Page 2
        try:
            page2 = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[normalize-space()="2"]')))
            page2.click()
            wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'prod-list')))
            time.sleep(3)
            save_evidence(driver, 2)
            extract_products(driver)
            print("FINISHED EXTRACTING PRODUCTS FROM PAGE 2")
        except:
            print("Page 2 not found. Ending crawl.")

        # Open first product
        first_product = driver.find_element(
            By.XPATH, '/html/body/div[3]/div[2]/div/div[1]/div[2]/div/div[1]/div[4]/div[1]/div[1]/div/div[1]/div/h2/a'
        )
        first_product.click()
        time.sleep(3)

        # Switch to new tab
        tabs = driver.window_handles
        driver.switch_to.window(tabs[-1])

        # Highlight "Dress" in product title
        product_title = wait.until(
            EC.presence_of_element_located((By.XPATH, "//span[contains(., 'Dress')]"))
        )
        driver.execute_script("""
        const el = arguments[0];
        if (el && el.textContent) {
            el.innerHTML = el.textContent.replace(/dress/ig, m =>
                `<mark style="background-color: yellow">${m}</mark>`
            );
        }
        """, product_title)

    finally:
        driver.quit()


if __name__ == "__main__":
    crawl("https://www.made-in-china.com")