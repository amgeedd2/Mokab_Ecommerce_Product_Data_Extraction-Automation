import scrapy
from scrapy.loader import ItemLoader
from scrapy_playwright.page import PageMethod
from Mok3b_All_Products.items import Mok3BAllProductsItem
import asyncio


async def click_load_more(page):
    locator = page.locator("custom-salla-product-card a[href*='/p']")

    for _ in range(15):
        button = page.locator("button.s-infinite-scroll-btn")

        if await button.count() == 0:
            break

        if not await button.first.is_visible():
            break

        before_count = await locator.count()

        try:
            await button.first.scroll_into_view_if_needed()
            await button.first.click(timeout=8000)
            await page.wait_for_timeout(1500)
        except Exception:
            break

        after_count = await locator.count()

        if after_count <= before_count:
            break




class Mok3bSpider(scrapy.Spider):
    name = "mok3b"
    allowed_domains = ["mokab.com"]
    first_browser_open = True

    def start_requests(self):
        yield scrapy.Request(
            "https://mokab.com/brands",
            callback=self.parse,
            errback=self.errback_close_page,
            meta={
                "playwright": True,
                "playwright_include_page": True,
                # "playwright_page_methods": [
                #     PageMethod("wait_for_timeout", 20000),
                # ]
            },
        )

    async def parse(self, response):
        page = response.meta["playwright_page"]


        try:
            # if self.first_browser_open:
            #     self.logger.warning("⏳ Waiting 20 seconds on first browser open...")
            #     await page.wait_for_timeout(20000)
            #     self.first_browser_open = False

            brand_links = response.xpath(
                "//div[contains(@class,'px-12')]//a[contains(@href,'/brand-')]/@href"
            ).getall()

            brand_links = list(dict.fromkeys(brand_links))
            brand_links = brand_links [48:]

            for link in brand_links:
                yield response.follow(
                    link,
                    callback=self.parse_brand,
                    errback=self.errback_close_page,
                    meta={
                        "playwright": True,
                        "playwright_include_page": True,
                    #     "playwright_page_methods": [
                    #         PageMethod("wait_for_timeout", 50000),
                    #     ]
                     },
                )
        finally:
            if page and not page.is_closed():
                await page.close()

    async def parse_brand(self, response):
        page = response.meta["playwright_page"]
        page.wait_for_timeout(5000)

        try:
            await page.wait_for_timeout(2000)
            await asyncio.wait_for(click_load_more(page), timeout=50)

            locator = page.locator("custom-salla-product-card a[href*='/p']")
            product_links = await locator.evaluate_all(
                "(els) => els.map(e => e.href).filter(Boolean)"
            )

            product_links = list(dict.fromkeys(product_links))

            brand_url = response.url

            self.logger.warning(f"BRAND={brand_url} | PRODUCTS={len(product_links)}")

            for link in product_links:
                yield scrapy.Request(
                    link,
                    callback=self.parse_product,
                    cb_kwargs={"brand_url": brand_url},
                )

        finally:
            if not page.is_closed():
                await page.close()

    async def errback_close_page(self, failure):
        page = failure.request.meta.get("playwright_page")
        if page and not page.is_closed():
            await page.close()

    def parse_product(self, response,brand_url):
        item = ItemLoader(item=Mok3BAllProductsItem(), response=response)

        item.add_xpath('name', '//div[@class="main-dts"]//h1[@class="p-name"]/text()')
        item.add_xpath('sku', '//div[@class="main-dts"]//span[@class="subdata"]//em/text()')
        item.add_xpath('price', '//div[@class="main-dts"]//div[@class="price-descount-box"]//p[@class="n-price"]/text()')
        item.add_xpath('price_without_discount', '//div[@class="main-dts"]//div[@class="price-descount-box"]//p[@class="o-price"]/b/text()')
        item.add_xpath('description', 'normalize-space(string(//div[@class="tab-content"]//div[@class="p-about"]))')
        item.add_xpath('image_url', '//div[@class="g-view"]//a[@data-fslightbox]/@href')
        item.add_xpath('rating_stars', 'normalize-space(//salla-rating-stars/@value)')
        item.add_xpath('reviews_count', 'normalize-space(//salla-rating-stars/@reviews)')
        item.add_xpath('availability', 'normalize-space(//salla-add-product-button/@product-status)')
        item.add_value('product_url', response.url)
        item.add_value('brand_url', brand_url)
        yield item.load_item()