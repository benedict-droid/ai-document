import csv
from typing import Union
from app.validation.schemas import CanonicalOrder

class OutputWriter:
    def __init__(self, output_dir: str = "output_data"):
        self.output_dir = output_dir

    def write_json(self, data: CanonicalOrder, filename: str):
        with open(filename, 'w') as f:
            f.write(data.model_dump_json(indent=2))
            
    def print_summary(self, data: CanonicalOrder):
        print(f"--- Document Summary ---")
        if data.order_date:
            print(f"Date: {data.order_date}")
        if data.buyer_name:
            print(f"Buyer: {data.buyer_name}")
        print(f"Items: {len(data.items)}")
        if data.total_quantity is not None:
             print(f"Grand Total Qty: {data.total_quantity}")
