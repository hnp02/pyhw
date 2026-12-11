import csv
import re
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

URL = "https://owasp.org/www-project-top-ten/"

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get(URL)

# most current ("OWASP Top 10 2025")
current_edition = driver.find_element(
    By.XPATH, "//a[starts-with(normalize-space(.), 'OWASP Top 10 20') and contains(@href, '/Top10/')]"
)
driver.get(current_edition.get_attribute("href"))

# Each vulnerability is a link whose text looks like "A01:2025 - Broken Access Control".
links = driver.find_elements(
    By.XPATH, "//a[starts-with(normalize-space(.), 'A') and contains(normalize-space(.), ':20')]"
)

# One dict per vulnerability is appended to this list.
vulnerabilities = []
seen = set()
for link in links:
    title = link.text.strip()
    # Keep only entries like "A05:2025 - Injection", and skip duplicates (e.g. sidebar copies).
    if not re.match(r"^A\d{2}:\d{4}", title) or title in seen:
        continue
    seen.add(title)
    vulnerabilities.append({"title": title, "href": link.get_attribute("href")})

driver.quit()

for vulnerability in vulnerabilities:
    print(vulnerability)

# Write the list of dicts to owasp_top_10.csv in the same folder as this script.
csv_path = Path(__file__).resolve().parent / "owasp_top_10.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
    writer = csv.DictWriter(csv_file, fieldnames=["title", "href"])
    writer.writeheader()
    writer.writerows(vulnerabilities)
print(f"Saved {len(vulnerabilities)} rows to {csv_path}")
