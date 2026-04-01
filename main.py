import codecs
import csv

from fastapi import FastAPI, HTTPException, UploadFile, status

app = FastAPI()


@app.post("/analysis-inventory", status_code=status.HTTP_200_OK)
async def upload_inventory(file: UploadFile):
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only CSV file is accepted.",
        )

    item = []
    stock = []
    low_stock = []
    annomalies = []
    product = {}

    content = csv.DictReader(
        codecs.iterdecode(file.file, encoding="utf-8"), delimiter=";"
    )

    for i, row in enumerate(content):
        try:
            row["quantity"] = int(row.get("quantity"))

            if not row.get("product_id") in product:
                if row.get("type") == "in":
                    product[row.get("product_id")] = row["quantity"]
                else:
                    product[row.get("product_id")] = -row["quantity"]
                item.append(row)
            else:
                if row.get("type") == "in":
                    product[row.get("product_id")] += row.get("quantity")
                else:
                    product[row.get("product_id")] -= row.get("quantity")

        except Exception as e:
            print(f"\033[31m{file.filename} has a invalid data in line {i}: {e}")
            continue

    for prod in item:
        prod["quantity"] = product[prod.get("product_id")]
        prod.pop("timestamp", None)
        prod.pop("type", None)

        if prod["quantity"] >= 10:
            stock.append(prod)
        elif prod["quantity"] < 0:
            prod.pop("quantity", None)
            prod["message"] = "Stock went negative"
            annomalies.append(prod)
        else:
            low_stock.append(prod)

    return {
        "stock": stock,
        "low_stock": low_stock,
        "annomalies": annomalies,
    }
