# # import pandas as pd
# #
# # # أسماء الملفات
# # files = [
# #     "products.csv",
# #     "products_2.csv",
# #     "products_3.csv"
# # ]
# #
# # # قراءة ودمج الملفات
# # dfs = [pd.read_csv(file, encoding="utf-8-sig", encoding_errors="ignore") for file in files]
# # merged_df = pd.concat(dfs, ignore_index=True)
# #
# # # حفظ الناتج في ملف Excel
# # merged_df.to_excel("merged_products.xlsx", index=False)
# #
# # print("تم دمج الملفات وحفظها في ملف Excel باسم merged_products.xlsx")
#
#
#
#
# import json
# from openpyxl import Workbook
#
# INPUT_FILE = "results.jl"
# OUTPUT_FILE = "results.xlsx"
#
# wb = Workbook()
# ws = wb.active
# ws.title = "products"
#
# headers = [
#     "name",
#     "sku",
#     "price",
#     "price_without_discount",
#     "description",
#     "rating_stars",
#     "reviews_count",
#     "availability",
#     "product_url",
#     "brand_url",
#     "image_url",
# ]
#
# # header row
# for col, header in enumerate(headers, start=1):
#     ws.cell(row=1, column=col, value=header)
#
# row_num = 2
#
# with open(INPUT_FILE, "r", encoding="utf-8") as f:
#     for line in f:
#         item = json.loads(line)
#
#         image_value = item.get("image_url", "")
#         if isinstance(image_value, list):
#             image_value = " | ".join(image_value)
#
#         row = [
#             item.get("name", ""),
#             item.get("sku", ""),
#             item.get("price", ""),
#             item.get("price_without_discount", ""),
#             item.get("description", ""),
#             item.get("rating_stars", ""),
#             item.get("reviews_count", ""),
#             item.get("availability", ""),
#             item.get("product_url", ""),
#             item.get("brand_url", ""),
#             image_value,
#         ]
#
#         for col, value in enumerate(row, start=1):
#             ws.cell(row=row_num, column=col, value=value)
#
#         row_num += 1
#
# wb.save(OUTPUT_FILE)
# print(f"Saved to {OUTPUT_FILE}")

import pandas as pd
import glob
import os

# البحث عن كل ملفات الإكسيل
excel_files = glob.glob("*.xlsx") + glob.glob("*.xls")

# استبعاد ملف الناتج إذا كان موجودًا
output_file = "All_Products.xlsx"
excel_files = [file for file in excel_files if os.path.basename(file) != output_file]

if not excel_files:
    print("لم يتم العثور على أي ملفات Excel في المجلد.")
else:
    all_data = []

    for file in excel_files:
        try:
            df = pd.read_excel(file)
            all_data.append(df)
            print(f"تم قراءة الملف: {file}")
        except Exception as e:
            print(f"حدث خطأ أثناء قراءة الملف {file}: {e}")

    if all_data:
        merged_df = pd.concat(all_data, ignore_index=True)

        # حذف الصفوف المكررة بالكامل
        merged_df = merged_df.drop_duplicates()
        merged_df = merged_df.drop_duplicates(subset=["product_url"])

        # حفظ الملف النهائي
        merged_df.to_excel(output_file, index=False)

        print(f"\nتم دمج الملفات بنجاح وحفظها في: {output_file}")
        print(f"عدد الصفوف بعد الدمج وإزالة التكرار: {len(merged_df)}")
    else:
        print("لم يتم دمج أي بيانات.")