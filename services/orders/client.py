import os
import sys
import grpc

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../generated")
    )
)

import orders_pb2
import orders_pb2_grpc


def run():
    with grpc.insecure_channel("localhost:50053") as channel:
        stub = orders_pb2_grpc.OrderServiceStub(channel)

        print("=== Place Order ===")

        response = stub.PlaceOrder(
            orders_pb2.OrderRequest(
                customer_id=1,
                product_id=1,
                quantity=2
            )
        )

        print(response)

        print("=== My Orders ===")

        for order in stub.GetMyOrders(
            orders_pb2.CustomerRequest(customer_id=1)
        ):
            print(order)


if __name__ == "__main__":
    run()