import os
import sys
from concurrent import futures

import grpc

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../generated")
    )
)

import inventory_pb2
import inventory_pb2_grpc


# Temporary stock data
STOCK = {
    1: 10,  # Laptop
    2: 25,  # Mouse
    3: 15,  # Keyboard
}


class InventoryService(inventory_pb2_grpc.InventoryServiceServicer):

    # Check available stock
    def CheckStock(self, request, context):
        quantity = STOCK.get(request.product_id, 0)

        return inventory_pb2.StockResponse(
            product_id=request.product_id,
            available_stock=quantity,
            available=quantity > 0
        )

    # Reserve product quantity
    def ReserveStock(self, request, context):
        product_id = request.product_id
        quantity = request.quantity

        if quantity <= 0:
            return inventory_pb2.ReserveResponse(
                success=False,
                message="Quantity must be greater than zero"
            )

        available = STOCK.get(product_id, 0)

        if available < quantity:
            return inventory_pb2.ReserveResponse(
                success=False,
                message="Insufficient stock"
            )

        STOCK[product_id] -= quantity

        return inventory_pb2.ReserveResponse(
            success=True,
            message=f"Successfully reserved {quantity} units"
        )


def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    inventory_pb2_grpc.add_InventoryServiceServicer_to_server(
        InventoryService(),
        server
    )

    server.add_insecure_port("[::]:50052")
    server.start()

    print("Inventory Service running on port 50052...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()