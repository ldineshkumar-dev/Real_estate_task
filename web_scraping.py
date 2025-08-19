from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Launch Chrome
driver = webdriver.Chrome()
driver.get("https://www.oakville.ca/business-development/zoning/")

wait = WebDriverWait(driver, 20)

# --- Step 1: Click on the Interactive Zoning Map link ---
# Use partial link text for flexibility
link = wait.until(EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Zoning Map")))
link.click()

# --- Step 2: Switch to the new tab/window ---
driver.switch_to.window(driver.window_handles[-1])

# --- Step 3: Wait for the search box on the map page ---
# (You'll need to inspect the actual page to confirm the correct ID/class)
try:
    search_box = wait.until(EC.presence_of_element_located((By.ID, "searchInput")))
except:
    print("Search box not found by ID. Trying alternative selector...")
    search_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='text']")))

# --- Step 4: Enter property address ---
search_box.send_keys("383 Maplehurst Avenue, Oakville")
search_box.send_keys(Keys.RETURN)

# --- Step 5: Wait for results and extract zoning info ---
# NOTE: Update '.result-class' with the actual class name from Oakville's site
try:
    result = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "result-class")))
    print("Zoning details:", result.text)
except:
    print("⚠️ Could not find result element. Please inspect the site for the correct class name.")

# Optional pause to see browser before quitting
time.sleep(10)
driver.quit()
