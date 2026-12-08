import os
import sys
from concurrent import futures

import grpc

# Allow Python to find the generated gRPC files
sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../generated")
    )
)

import catalog_pb2
import catalog_pb2_grpc


# Temporary products database
PRODUCTS = {
    1: {
        "id": 1,
        "name": "Laptop",
        "description": "Dell Latitude",
        "price": 85000.0,
        "stock": 10,
    },
    2: {
        "id": 2,
        "name": "Mouse",
        "description": "Wireless mouse",
        "price": 2500.0,
        "stock": 25,
    },
    3: {
        "id": 3,
        "name": "Keyboard",
        "description": "Mechanical keyboard",
        "price": 6500.0,
        "stock": 15,
    },
}


class CatalogService(catalog_pb2_grpc.CatalogServiceServicer):

    # Unary RPC: return one product
    def GetProduct(self, request, context):
        product = PRODUCTS.get(request.product_id)

        if product is None:
            context.abort(
                grpc.StatusCode.NOT_FOUND,
                "Product not found"
            )

        return catalog_pb2.Product(**product)

    # Server streaming RPC: return all products
    def ListProducts(self, request, context):
        for product in PRODUCTS.values():
            yield catalog_pb2.Product(**product)


def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    catalog_pb2_grpc.add_CatalogServiceServicer_to_server(
        CatalogService(),
        server
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("Catalog Service running on port 50051...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()