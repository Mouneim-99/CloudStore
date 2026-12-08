import os
import sys
import streamlit as st
import grpc

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../generated")
    )
)

import catalog_pb2
import catalog_pb2_grpc

import orders_pb2
import orders_pb2_grpc


st.set_page_config(
    page_title="CloudStore",
    page_icon="S",
    layout="wide"
)

st.title("CloudStore")
st.subheader("Your Online Shopping Store")

customer_id = st.number_input(
    "Customer ID",
    min_value=1,
    value=1
)

# Connect to Catalog Service
st.header("Available Products")

try:
    with grpc.insecure_channel("localhost:50051") as channel:
        catalog = catalog_pb2_grpc.CatalogServiceStub(channel)

        products = list(
            catalog.ListProducts(catalog_pb2.Empty())
        )

    if products:
        for product in products:
            st.write(f"### {product.name}")
            st.write(product.description)
            st.write(f"Price: {product.price:.2f} DA")
            st.write(f"Stock: {product.stock}")
            st.divider()

        product_options = {
            f"{p.name} - {p.price:.2f} DA": p.id
            for p in products
        }

        selected_product = st.selectbox(
            "Choose a product",
            list(product_options.keys())
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1
        )

        if st.button("Place Order"):
            try:
                with grpc.insecure_channel("localhost:50053") as channel:
                    orders = orders_pb2_grpc.OrderServiceStub(channel)

                    response = orders.PlaceOrder(
                        orders_pb2.OrderRequest(
                            customer_id=customer_id,
                            product_id=product_options[selected_product],
                            quantity=quantity
                        )
                    )

                if response.success:
                    st.success(
                        f"Order #{response.order_id}: {response.message}"
                    )
                else:
                    st.error(response.message)

            except grpc.RpcError as error:
                st.error(f"Order Service error: {error.details()}")

    else:
        st.info("No products available.")

except grpc.RpcError as error:
    st.error(f"Catalog Service error: {error.details()}")


# Display customer orders
st.header("My Orders")

if st.button("Refresh My Orders"):
    try:
        with grpc.insecure_channel("localhost:50053") as channel:
            orders = orders_pb2_grpc.OrderServiceStub(channel)

            my_orders = list(
                orders.GetMyOrders(
                    orders_pb2.CustomerRequest(
                        customer_id=customer_id
                    )
                )
            )

        if my_orders:
            for order in my_orders:
                st.write(
                    f"Order #{order.order_id} | "
                    f"Product: {order.product_id} | "
                    f"Quantity: {order.quantity} | "
                    f"Status: {order.status}"
                )
        else:
            st.info("You have no orders yet.")

    except grpc.RpcError as error:
        st.error(f"Order Service error: {error.details()}")