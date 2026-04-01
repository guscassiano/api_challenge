import codecs
import csv
import logging

from fastapi import FastAPI, HTTPException, UploadFile, status

logging.basicConfig(
    filename="error_logs.log",
    format="%(asctime)s - %(levelname)s: %(message)s",
    level=logging.ERROR,
)
app = FastAPI()


@app.post("/analysis-inventory", status_code=status.HTTP_200_OK)
async def upload_inventory(file: UploadFile):
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only CSV file is accepted.",
        )

    stock = []
    low_stock = []
    anomalies = []
    inventory_state = {}

    content = csv.DictReader(
        codecs.iterdecode(file.file, encoding="utf-8"), delimiter=";"
    )

    for i, row in enumerate(content):
        try:
            product_id = row.get("product_id")
            quantity = int(row.get("quantity"))
            movement_type = row.get("type")

            if not product_id in inventory_state:
                inventory_state[product_id] = {
                    "product_id": product_id,
                    "product_name": row.get("product_name"),
                    "quantity": 0,
                }
            if movement_type == "in":
                inventory_state[product_id]["quantity"] += quantity
            elif movement_type == "out":
                inventory_state[product_id]["quantity"] -= quantity

        except ValueError as v:
            logging.error(f"{file.filename} has a invalid data in line {i}: {v}")
            continue

        except Exception as e:
            logging.error(f"{file.filename} has problem in line {i}: {e}")
            continue

    for prod_id, data in inventory_state.items():
        if data["quantity"] >= 10:
            stock.append(data)
        elif data["quantity"] < 0:
            data["message"] = "Stock went negative"
            anomalies.append(data)
        else:
            low_stock.append(data)

    return {
        "stock": stock,
        "low_stock": low_stock,
        "anomalies": anomalies,
    }
