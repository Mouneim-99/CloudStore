import os
import sys
import grpc

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../generated")
    )
)

import catalog_pb2
import catalog_pb2_grpc


def run():
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = catalog_pb2_grpc.CatalogServiceStub(channel)

        # Test 1: Get one product (Unary RPC)
        print("=== Get Product ===")
        product = stub.GetProduct(
            catalog_pb2.ProductRequest(product_id=1)
        )
        print(product)

        # Test 2: List all products (Server Streaming RPC)
        print("=== List Products ===")
        for product in stub.ListProducts(catalog_pb2.Empty()):
            print(product)


if __name__ == "__main__":
    run()