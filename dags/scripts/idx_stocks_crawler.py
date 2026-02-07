from playwright.sync_api import sync_playwright
import pandas as pd
import os
import time

try:
    from playwright_stealth.stealth import stealth
except ImportError:
    stealth = None

def crawl_idx_all_at_once():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "idx_stocks.csv")
    
    with sync_playwright() as p:
        print("🚀 Launching Scraper: Setting Baris to 'All'...")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 3000} 
        )
        page = context.new_page()

        if callable(stealth):
            stealth(page)

        try:
            url = "https://www.idx.co.id/id/data-pasar/data-saham/daftar-saham/"
            page.goto(url, wait_until="networkidle", timeout=90000)
            
            page.wait_for_selector("table tbody tr td", timeout=45000)
            print("✅ Page loaded. Changing row count to 'All'...")

            # Select 'All' from the dropdown
            page.select_option("select", value="-1")
            
            print("⏳ Waiting 15 seconds for 900+ rows to render...")
            time.sleep(15) 

            print("📊 Extracting full table...")
            # FIXED: Changed .strip() to .trim() and fixed regex backslash
            stock_data = page.evaluate(r"""() => {
                const rows = Array.from(document.querySelectorAll('table tbody tr'));
                return rows.map(row => {
                    const cells = Array.from(row.querySelectorAll('td'));
                    if (cells.length < 5) return null;
                    return {
                        "No": cells[0] ? cells[0].innerText.trim() : "",
                        "Code": cells[1] ? cells[1].innerText.trim() : "",
                        "Name": cells[2] ? cells[2].innerText.trim() : "",
                        "ListingDate": cells[3] ? cells[3].innerText.trim() : "",
                        "Shares": cells[4] ? cells[4].innerText.trim().replace(/\./g, '') : "",
                        "Board": cells[5] ? cells[5].innerText.trim() : ""
                    };
                }).filter(item => item !== null && item.Code !== "");
            }""")

            if stock_data:
                df = pd.DataFrame(stock_data)
                df.to_csv(output_path, index=False)
                print(f"✅ SUCCESS! Total stocks saved: {len(df)}")
            else:
                print("❌ Extraction returned no data.")

        except Exception as e:
            print(f"💥 Error: {e}")
            page.screenshot(path=os.path.join(script_dir, "debug_all_rows.png"))
        finally:
            browser.close()

if __name__ == "__main__":
    crawl_idx_all_at_once()