import requests
from bs4 import BeautifulSoup
import csv
import time

BASE_URL = "https://borderlands4.wiki.fextralife.com"

# The 5 main gear categories
GEAR_CATEGORIES = {
    "Weapons": f"{BASE_URL}/Weapons",
    "Shields": f"{BASE_URL}/Shields",
    "Grenades": f"{BASE_URL}/Grenades",
    "Class Mods": f"{BASE_URL}/Class+Mods",
    "Artifacts": f"{BASE_URL}/Artifacts",
}

def get_soup(url):
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")

def get_item_links(category_url):
    """Find all gear item links in a category page"""
    soup = get_soup(category_url)
    links = []
    for a in soup.select("a"):
        href = a.get("href")
        if not href or href.startswith("#"):
            continue
        if href.startswith("/"):
            href = BASE_URL + href
        if "borderlands4.wiki.fextralife.com" in href and not href.endswith(("Weapons", "Shields", "Grenades", "Class+Mods", "Artifacts")):
            links.append(href)
    return sorted(set(links))

def scrape_item_page(url):
    """Extract item name and drop sources from item page"""
    soup = get_soup(url)

    # Item name
    name = soup.select_one("h1")
    name = name.get_text(strip=True) if name else url.split("/")[-1]

    # Right-hand info box
    sidebar = soup.select_one("div.col-sm-4")
    found_in, drop_from = "", ""

    if sidebar:
        text = sidebar.get_text("\n", strip=True)
        for line in text.splitlines():
            if line.startswith("Can be found in:"):
                found_in = line.replace("Can be found in:", "").strip()
            elif line.startswith("Can drop from:"):
                drop_from = line.replace("Can drop from:", "").strip()

    return name, found_in, drop_from

def main():
    with open("borderlands4_gear.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Category", "Item", "Found In", "Drop From"])

        for category, url in GEAR_CATEGORIES.items():
            print(f"\n🔹 Scraping category: {category}")
            item_links = get_item_links(url)

            for link in item_links:
                try:
                    print(f"  → Scraping {link}")
                    name, found_in, drop_from = scrape_item_page(link)
                    writer.writerow([category, name, found_in, drop_from])
                    time.sleep(1)  # polite delay
                except Exception as e:
                    print(f"  !! Failed {link}: {e}")

if __name__ == "__main__":
    main()
