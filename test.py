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
    wait.until(EC.presence_of_element_located((By.XPATH, '//*[starts-with(@id,"qp-prod-")]')))
 
    products = driver.find_elements(By.XPATH, '//*[starts-with(@id,"qp-prod-")]')
 
    for product in products:
        # Scroll into view for lazy loading
        driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", product)
        time.sleep(0.3)
 
        # Title
        try:
            title = product.find_element(By.XPATH, './/a[contains(@class,"ft-tit") or contains(@class,"ft-tit-link") or h3]').text.strip()
        except:
            title = "No title found"
 
        # Price
        try:
            price = product.find_element(By.XPATH, './/div[contains(@class,"product-price")]/span/strong[@class="price"]').text.strip()
        except:
            price = "Price not visible"
 
        print(f"Product: {title} | Price: {price}")
 
 
def crawl(url: str):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
 
    driver = uc.Chrome(options=options, version_main=114)
    wait = WebDriverWait(driver, 15)
 
    try:
        driver.get(url)
        time.sleep(5)
 
        # 1. Minimum order = 50
        min_order = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input.ft-input.filter-order-input")))
        min_order.clear()
        min_order.send_keys("50")
        driver.find_element(By.CSS_SELECTOR, "button.filter-order-btn").click()
        time.sleep(2)
 
        # 2. Maximum price = 100
        max_field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input.filter-price-input[placeholder='Max']")))
        max_field.clear()
        max_field.send_keys("100")
        driver.find_element(By.CSS_SELECTOR, "button.ft-btn.filter-price-btn").click()
        time.sleep(2)
 
        # 3. Select 2nd Business Type: Trading Company
        business_type = wait.until(EC.element_to_be_clickable((By.XPATH, "//label[.//span[contains(@class,'ft-checkbox-label') and text()='Trading Company']]")))
        business_type.click()
        time.sleep(2)
 
        # 4. Gather products on page 1
        extract_products(driver)
        print("FINISHED EXTRACTING PRODUCTS FROM PAGE 1")
        time.sleep(3)
 
        # 5. Go to page 2
        try:
            page2 = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[normalize-space()="2"]')))
            page2.click()
            time.sleep(5)
        except:
            return
 
        # 6. Gather products on page 2
        extract_products(driver)
        print("FINISHED EXTRACTING PRODUCTS FROM PAGE 2")
        time.sleep(2)
 
 
        facebook = driver.find_element(By.CSS_SELECTOR, "body > div.m-footer > div > div.m-footer-soft-social.cf > div.m-footer-social > a:nth-child(2)")
        facebook.click()
        time.sleep(2)
        
        tabs = driver.window_handles
        driver.switch_to.window(tabs[0])
        driver.close()
        
    finally:
        driver.quit()
 
 
if __name__ == "__main__":
    crawl("https://www.made-in-china.com/quality-china-product/productSearch?word=emoji")