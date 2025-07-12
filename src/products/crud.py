from fastapi import Request, HTTPException

from src.cache.products.cache_service import cache_product_set, cache_product_get, cache_seller_set, cache_seller_get, \
    cache_all_products_get, cache_all_products_set, clear_all_products_cache, clear_only_one_seller_cache, \
    cache_price_by_uuid_set, cache_price_by_uuid_get
from src.core.jwt import decode_jwt_token
from src.db.database import get_session
from src.core.utils import gen_uuid
from src.products.enum import ProductsCategories
from src.products.models import Product
from src.products.schemas import ProductAdd, ProductOutAdd, ProductGetByUUID, ProductOutGet, \
    ProductsUUIDGetBySellerName, ProductsGetAllDataBySellerName, OutGetAllProductsUUIDs, OutGetAllProductsData, \
    ProductRemove, GetPriceByUUID
from src.shopping_cart.models import ShoppingCart
from src.user.enum import UserRoles
from src.user.models import User

from sqlalchemy import select, update, func


async def add_product_to_shop(product: ProductAdd, request: Request):
    try:
       async with get_session() as session:
        owner = await decode_jwt_token(request)
        if owner is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        if product.quantity < 1:
            raise HTTPException(status_code=400, detail="Quantity must be greater than 0")

        stmt = await session.execute(select(User).where(User.username == owner))
        result = stmt.scalars().first()

        if result.role != UserRoles.ADMIN and result.role != UserRoles.SELLER:
            raise HTTPException(status_code=403, detail="You don't have permission to add products")

        uuid_for_product = gen_uuid()
        uuid_for_product_str = str(uuid_for_product)

        product_db = Product(
            name=product.tittle,
            description=product.description,
            price=product.price,
            category=product.category,
            owner=result.username,
            uuid=uuid_for_product,
            quantity=product.quantity,
        )

        session.add(product_db)
        cache_data = {
            "tittle": product.tittle,
            "description": product.description,
            "price": product.price,
            "category": product.category.value,
            "owner": result.username,
            "quantity": product.quantity,
        }

        await session.execute(
            update(User)
            .where(User.username == owner)
            .values(products_uuids=func.array_append(User.products_uuids, uuid_for_product_str))
        )


        await cache_product_set(uuid_for_product_str, cache_data)
        return ProductOutAdd(
            tittle=product.tittle,
            description=product.description,
            price=product.price,
            category=product.category,
            owner=result.username,
            quantity=product.quantity,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_product_by_uuid(product: ProductGetByUUID):
    try:
        cached = await cache_product_get(str(product.uuid))
        if cached is not None:
            return ProductOutGet(
                tittle=cached["tittle"],
                description=cached["description"],
                price=cached["price"],
                category=cached["category"],
                owner=cached["owner"],
                uuid=product.uuid,
                quantity=cached["quantity"],
            )

        async with get_session() as session:
            stmt = await session.execute(select(Product).where(Product.uuid == product.uuid))
            result = stmt.scalars().first()
            if result is None:
                raise HTTPException(status_code=404, detail="Product not found")

            cache_data = {
                "tittle": result.name,
                "description": result.description,
                "price": result.price,
                "category": result.category.value,
                "owner": result.owner,
                "quantity": result.quantity,
            }

            await cache_product_set(str(product.uuid), cache_data)

            return ProductOutGet(
                tittle=result.name,
                description=result.description,
                price=result.price,
                category=result.category,
                owner=result.owner,
                uuid=product.uuid,
                quantity=result.quantity,
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_products_uuids_by_seller_name(seller: ProductsUUIDGetBySellerName):
    try:
        cached = await cache_product_get(seller.name)
        if cached is not None:
            return cached["products_uuids"]

        async with get_session() as session:
            stmt = await session.execute(select(User).where(User.username == seller.name))
            result = stmt.scalars().first()
            if result is None:
                raise HTTPException(status_code=404, detail="User not found")

            all_products = []
            for uuid in result.products_uuids:
                all_products.append(uuid)

            cache_data = {"products_uuids": all_products}

            await cache_product_set(seller.name, cache_data)

            return all_products
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_products_all_data_by_seller_name(seller: ProductsGetAllDataBySellerName):
    try:
        cached = await cache_seller_get(seller.name)
        if cached is not None:
            return cached["products_data_all_by_seller"]

        all_uuids = await get_products_uuids_by_seller_name(seller)

        all_products_with_all_data = []
        for uuid in all_uuids:
            product = await get_product_by_uuid(ProductGetByUUID(uuid=uuid))
            all_products_with_all_data.append(product)

        cache_data = {
            "products_data_all_by_seller": [
                {**product.model_dump(), "uuid": str(product.uuid), "category": product.category.value}
                for product in all_products_with_all_data
            ]
        }

        await cache_seller_set(seller.name, cache_data)

        return all_products_with_all_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_all_products_uuids():
    try:
        cached = await cache_all_products_get("all_products_uuids")
        if cached is not None:
            return cached["all_products_uuids"]

        async with get_session() as session:
            stmt = await session.execute(select(Product.uuid))
            result = stmt.scalars().all()
            if result is None:
                raise HTTPException(status_code=404, detail="Products not found")

            all_products_uuids = []
            for uuid in result:
                all_products_uuids.append(str(uuid))

            cache_data = {"all_products_uuids": [f"products_uuids {all_products_uuids}"]}

            await cache_all_products_set("all_products_uuids", cache_data)

            return OutGetAllProductsUUIDs(products_uuids=all_products_uuids)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_all_products_data():
    try:
        cached = await cache_all_products_get("all_products_data")
        if cached is not None:
            return cached["all_products_data"]

        all_products_uuids = await get_all_products_uuids()

        all_products_data = []
        for uuid in all_products_uuids.products_uuids:
            product = await get_product_by_uuid(ProductGetByUUID(uuid=uuid))
            all_products_data.append(product)

        cache_data = {
            "all_products_data": [
                {**product.model_dump(), "uuid": str(product.uuid), "category": product.category.value}
                for product in all_products_data
            ]
        }

        await cache_all_products_set("all_products_data", cache_data)

        return OutGetAllProductsData(products=all_products_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def remove_product_from_shop(product: ProductRemove, request: Request):
    try:
        async with get_session() as session:
            owner = await decode_jwt_token(request)
            if owner is None:
                raise HTTPException(status_code=401, detail="Invalid token")

            stmt = await session.execute(select(Product).where(Product.uuid == product.uuid))
            result = stmt.scalars().first()

            if result is None:
                raise HTTPException(status_code=404, detail="Product not found")

            if result.owner != owner:
                raise HTTPException(status_code=403, detail="You don't have permission to remove this product")

            stmt_for_shopping_cart = await session.execute(
                select(ShoppingCart).where(ShoppingCart.product == product.uuid)
            )
            result_for_shopping_cart = stmt_for_shopping_cart.scalars().all()

            if result_for_shopping_cart is None:
                await session.execute(
                    update(User)
                    .where(User.username == owner)
                    .values(products_uuids=func.array_remove(User.products_uuids, str(product.uuid)))
                )

                await clear_all_products_cache()
                await clear_only_one_seller_cache(owner)

                await session.delete(result)

            for delete in result_for_shopping_cart:
                await session.delete(delete)
            await session.execute(
                update(User)
                .where(User.username == owner)
                .values(products_uuids=func.array_remove(User.products_uuids, str(product.uuid)))
            )
            await session.delete(result)

            await clear_all_products_cache()
            await clear_only_one_seller_cache(owner)

            return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_price_by_uuid(uuid: GetPriceByUUID):
    try:
        cached = await cache_price_by_uuid_get(str(uuid.uuid))
        if cached is not None:
            return cached["price_by_uuid"]

        async with get_session() as session:
            stmt = await session.execute(select(Product).where(Product.uuid == uuid.uuid))
            result = stmt.scalars().first()

            if result is None:
                raise HTTPException(status_code=404, detail="Product not found")

            cache_data = {"price_by_uuid": result.price}

            await cache_price_by_uuid_set(str(uuid.uuid), cache_data)

            return result.price
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))