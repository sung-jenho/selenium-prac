import os
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def crawl(url: str):
    
    
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
    proxy = "gw.proxy.cc:4512"
    options.add_argument(f'--proxy-server={proxy}')
    extension_path = os.path.join(os.path.dirname(__file__), 'proxy_auth_extension_US_IL') # Replace with actual extension path
    options.add_argument(f"--load-extension={extension_path}")
    # options.add_argument("--headless=new")  # enable if needed
    
    driver = uc.Chrome(options=options, version_main=114)
    
    try:
        driver.get(url)
        time.sleep(10)
        
        print("Page Title ani:", driver.title)
        
        articles = driver.find_elements_by_tag_name("article")
        
        
        
        
        
    finally:
        driver.quit()
        
if __name__ == "__main__":
    crawl("https://yzqroundtoy.en.made-in-china.com/product/SOxTZXwJyWkj/China-Reversible-Double-Face-Emoji-Plush-Octopus-Stuffed-Soft-Gift-Toy.html?header_search_page=lv")            
