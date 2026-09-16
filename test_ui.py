import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        await page.add_init_script("""
            window.localStorage.clear();
        """)

        async def handle_route(route):
            mock_csv = """Timestamp,"Assignment Name","Unit Number",Done,Special,Link
2024-12-16T12:00:00Z,"Test Assignment 1","Unit 1",TRUE,,
2024-12-17T12:00:00Z,"Project 1","Unit 1",FALSE,,
2024-12-18T12:00:00Z,"Another Test","Unit 1",FALSE,,
"""
            await route.fulfill(status=200, content_type="text/csv", body=mock_csv)

        await page.route("**/corsproxy.io/**", handle_route)

        import os
        filepath = "file://" + os.path.abspath("index.html")
        await page.goto(filepath)

        print("Waiting for data to load...")
        await page.wait_for_selector('.card', timeout=5000)

        print("Testing search...")
        search_input = page.locator('#searchInput')
        await search_input.fill("test")

        cards = await page.locator('.card').count()
        print(f"Number of cards matching 'test': {cards}")
        assert cards == 2, "Expected 2 cards matching 'test'"

        await search_input.fill("")

        print("Testing progress format...")
        prog_text = await page.locator('#progCount').inner_text()
        print(f"Progress text: {prog_text}")
        assert "%" in prog_text, "Expected '%' in progress text"

        # Checking date logic
        is_past_0 = await page.evaluate("isPast(assignments[0].date)")
        print(f"Is past 0? {is_past_0}")

        await browser.close()
        print("Tests finished successfully.")

if __name__ == '__main__':
    asyncio.run(main())
