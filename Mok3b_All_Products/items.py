import re

import scrapy
from itemloaders.processors import TakeFirst, MapCompose


def clean_price(value):
    value = value.strip()
    value = re.sub(r"\s+", " ", value)
    return value
def clean(n):
    return n.strip()


class Mok3BAllProductsItem(scrapy.Item):
    name = scrapy.Field(input_processor=MapCompose(clean),output_processor=TakeFirst())
    sku = scrapy.Field(output_processor=TakeFirst())
    price = scrapy.Field(
        input_processor=MapCompose(clean_price),
        output_processor=TakeFirst()
    )
    price_without_discount = scrapy.Field(
        input_processor=MapCompose(clean_price),
        output_processor=TakeFirst()
    )
    description = scrapy.Field(output_processor=TakeFirst())
    image_url = scrapy.Field()
    rating_stars = scrapy.Field(output_processor=TakeFirst())
    reviews_count = scrapy.Field(output_processor=TakeFirst())
    availability = scrapy.Field(output_processor=TakeFirst())
    product_url = scrapy.Field(output_processor=TakeFirst())
    brand_url = scrapy.Field(output_processor=TakeFirst())
