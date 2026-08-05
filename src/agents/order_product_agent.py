"""Order & Product Agent - resolves order items, sellers, products, categories."""

from __future__ import annotations

from llm_client import call_llm

SYSTEM_PROMPT = (
    "Ban la Order & Product Agent trong he thong dieu tra khieu nai e-commerce. "
    "Nhiem vu: doi chieu item, seller, product cua don hang va tom tat ngan gon. "
    "Chi dua tren du lieu duoc cung cap, khong bia them thong tin."
)


def run(data_store, case: dict, trace_logger=None) -> dict:
    order_id = case["customer_request"]["claimed_order_id"]
    items = data_store.get_items(order_id)

    # Preserve order of first appearance in the source item rows (README:
    # arrays must keep stable source-data order, not be re-sorted).
    seller_ids = list(dict.fromkeys(item["seller_id"] for item in items))
    product_ids = list(dict.fromkeys(item["product_id"] for item in items))

    sellers = data_store.get_sellers_by_ids(seller_ids)
    products = data_store.get_products_by_ids(product_ids)
    category_by_product = {
        p["product_id"]: p.get("product_category_name_english") or p.get("product_category_name")
        for p in products
    }
    category_names = list(
        dict.fromkeys(
            category_by_product[pid]
            for pid in product_ids
            if category_by_product.get(pid)
        )
    )

    user_prompt = (
        f"Don hang {order_id} co {len(items)} item, {len(seller_ids)} seller, "
        f"{len(product_ids)} product, thuoc cac category: {category_names}.\n"
        "Hay tom tat trong 1 cau ngan cho dieu tra vien ve cau truc don hang nay."
    )
    summary = call_llm(
        "order_product_agent", SYSTEM_PROMPT, user_prompt, trace_logger, case_id=case["case_id"]
    )

    return {
        "items": items,
        "seller_ids": seller_ids,
        "product_ids": product_ids,
        "category_names": category_names,
        "summary": summary,
    }
