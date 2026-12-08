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

import orders_pb2
import orders_pb2_grpc

import inventory_pb2
import inventory_pb2_grpc


ORDERS = []
NEXT_ORDER_ID = 1


class OrderService(orders_pb2_grpc.OrderServiceServicer):

    def __init__(self):
        # Connect to Inventory Service through gRPC
        self.channel = grpc.insecure_channel("localhost:50052")
        self.inventory_stub = inventory_pb2_grpc.InventoryServiceStub(
            self.channel
        )

    def PlaceOrder(self, request, context):
        global NEXT_ORDER_ID

        if request.quantity <= 0:
            return orders_pb2.OrderResponse(
                success=False,
                message="Quantity must be greater than zero"
            )

        try:
            # Step 1: Check available stock
            stock = self.inventory_stub.CheckStock(
                inventory_pb2.StockRequest(
                    product_id=request.product_id
                ),
                timeout=3
            )

            if stock.available_stock < request.quantity:
                return orders_pb2.OrderResponse(
                    success=False,
                    message="Insufficient stock"
                )

            # Step 2: Reserve the stock
            reservation = self.inventory_stub.ReserveStock(
                inventory_pb2.ReserveRequest(
                    product_id=request.product_id,
                    quantity=request.quantity
                ),
                timeout=3
            )

            if not reservation.success:
                return orders_pb2.OrderResponse(
                    success=False,
                    message=reservation.message
                )

            # Step 3: Create the order
            order = orders_pb2.Order(
                order_id=NEXT_ORDER_ID,
                customer_id=request.customer_id,
                product_id=request.product_id,
                quantity=request.quantity,
                status="CONFIRMED"
            )

            ORDERS.append(order)
            NEXT_ORDER_ID += 1

            return orders_pb2.OrderResponse(
                success=True,
                order_id=order.order_id,
                message="Order placed successfully"
            )

        except grpc.RpcError:
            return orders_pb2.OrderResponse(
                success=False,
                message="Inventory Service is unavailable"
            )

    def GetMyOrders(self, request, context):
        for order in ORDERS:
            if order.customer_id == request.customer_id:
                yield order


def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    orders_pb2_grpc.add_OrderServiceServicer_to_server(
        OrderService(),
        server
    )

    server.add_insecure_port("[::]:50053")
    server.start()

    print("Order Service running on port 50053...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()