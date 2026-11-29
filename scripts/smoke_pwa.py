"""Check the production web workspace's manifest and offline navigation in Chrome."""

import sys
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright


def main():
    url = sys.argv[1]
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        context = browser.new_context()
        try:
            page = context.new_page()
            assert page.goto(url).ok
            manifest_url = page.locator('link[rel="manifest"]').get_attribute("href")
            assert manifest_url
            response = page.request.get(urljoin(url, manifest_url))
            assert response.ok
            manifest = response.json()
            assert manifest["display"] == "standalone"
            assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512"}
            for icon in manifest["icons"]:
                assert page.request.get(urljoin(url, icon["src"])).ok

            page.wait_for_function("navigator.serviceWorker.controller !== null")
            context.set_offline(True)
            page.reload()
            page.get_by_role("heading", name="You’re offline").wait_for()
            context.set_offline(False)
            page.get_by_role("link", name="Try again").click()
            page.get_by_role("heading", name="Job applications").wait_for()
        finally:
            browser.close()
    print("Chrome verified the PWA manifest, icons, offline fallback, and reconnection.")


if __name__ == "__main__":
    main()
