import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


def extract_products(driver):
    """
    Extract all product titles and prices on the current page
    """
    wait = WebDriverWait(driver, 15)

    # Wait until at least one product is present
    wait.until(EC.presence_of_element_located((By.XPATH, '//*[starts-with(@id,"qp-prod-")]')))

    # Scroll to bottom to ensure lazy loading
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    products = driver.find_elements(By.XPATH, '//*[starts-with(@id,"qp-prod-")]')
    print(f"\nFound {len(products)} products on this page.\n")

    for i in range(len(products)):
        # Re-find product each iteration to avoid StaleElementReferenceException
        product = driver.find_elements(By.XPATH, '//*[starts-with(@id,"qp-prod-")]')[i]

        # Scroll product into view to trigger lazy loading
        driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", product)
        time.sleep(0.5)  # wait for JS to render price

        # Extract title
        try:
            title = product.find_element(
                By.XPATH,
                './/a[contains(@class,"ft-tit") or contains(@class,"ft-tit-link") or h3]'
            ).text.strip()
        except:
            title = "No title found"

        # Extract actual price
        try:
            price = product.find_element(
                By.XPATH,
                './/div[contains(@class,"product-price")]/span/strong[@class="price"]'
            ).text.strip()
        except:
            price = "Price not visible"

        print(f"Product: {title} | Price: {price}")


def crawl(url: str):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")

    driver = uc.Chrome(options=options, version_main=114)

    try:
        driver.get(url)
        wait = WebDriverWait(driver, 15)
        time.sleep(5)  # Initial page load

        # 1️⃣ Minimum order = 50
        min_order = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.ft-input.filter-order-input"))
        )
        min_order.clear()
        min_order.send_keys("50")
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.filter-order-btn"))).click()
        print("Applied minimum order filter")
        time.sleep(2)

        # 2️⃣ Maximum price = 100
        max_field = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input.filter-price-input[placeholder='Max']"))
        )
        max_field.clear()
        max_field.send_keys("100")
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.ft-btn.filter-price-btn"))).click()
        print("Applied max price filter")
        time.sleep(2)

        # 3️⃣ Select Business Type: Trading Company
        business_type = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//label[.//span[contains(@class,'ft-checkbox-label') and text()='Trading Company']]")
            )
        )
        business_type.click()
        print("Filtered by Business Type")
        time.sleep(3)

        # 4️⃣ Extract products on first page
        print("\n--- PAGE 1 PRODUCTS ---")
        extract_products(driver)

        # 5️⃣ Navigate to page 2
        try:
            page2 = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[normalize-space()="2"]')))
            driver.execute_script("arguments[0].click();", page2)
            print("\nNavigated to page 2")
            time.sleep(5)  # wait for products to load
        except:
            print("Page 2 not found")
            return

        # 6️⃣ Extract products on second page using the same function
        print("\n--- PAGE 2 PRODUCTS ---")
        extract_products(driver)

    finally:
        driver.quit()


if __name__ == "__main__":
    crawl("https://www.made-in-china.com/quality-china-product/productSearch?word=emoji")
