import os
import sys
import grpc

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../generated")
    )
)

import inventory_pb2
import inventory_pb2_grpc


def run():
    with grpc.insecure_channel("localhost:50052") as channel:
        stub = inventory_pb2_grpc.InventoryServiceStub(channel)

        # Test 1: Check stock
        print("=== Initial Stock ===")
        response = stub.CheckStock(
            inventory_pb2.StockRequest(product_id=1)
        )
        print(response)

        # Test 2: Reserve 3 laptops
        print("=== Reserve Stock ===")
        result = stub.ReserveStock(
            inventory_pb2.ReserveRequest(
                product_id=1,
                quantity=3
            )
        )
        print(result)

        # Test 3: Check stock again
        print("=== Stock After Reservation ===")
        response = stub.CheckStock(
            inventory_pb2.StockRequest(product_id=1)
        )
        print(response)


if __name__ == "__main__":
    run()