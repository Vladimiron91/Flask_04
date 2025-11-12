from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker, joinedload
from sqlalchemy.exc import IntegrityError, DataError
from pydantic import ValidationError
from pathlib import Path

from hw4_models import Category, Product, engine
from schemas import (
    CategoryCreateSchema,
    ProductCreateSchema,
    CategoryWithProductsSchema,
    ProductResponseSchema,
)

# Создаём сессию
Session = sessionmaker(bind=engine)


def create_category(session, raw_data):
    try:
        validated = CategoryCreateSchema.model_validate(raw_data)
        category = Category(**validated.model_dump())
        session.add(category)
        session.commit()
        return category
    except Exception as e:
        session.rollback()
        print(f"Error creating category: {e}")


def create_product(session, raw_data):
    try:
        validated = ProductCreateSchema.model_validate(raw_data)
        stmt = select(Category).where(Category.name == validated.category_name)
        category = session.execute(stmt).scalar_one_or_none()

        if not category:
            raise ValueError(f"Category '{validated.category_name}' not found")

        product = Product(
            name=validated.name,
            price=validated.price,
            in_stock=validated.in_stock,
            category_id=category.id,
        )

        session.add(product)
        session.commit()
        return product
    except Exception as e:
        session.rollback()
        print(f"Error creating product: {e}")


def get_all_categories_with_products(session):
    stmt = select(Category).options(joinedload(Category.products))
    categories = session.execute(stmt).unique().scalars().all()
    return [CategoryWithProductsSchema.model_validate(cat) for cat in categories]


def update_product_price(session, product_name, new_price):
    stmt = select(Product).where(Product.name == product_name)
    product = session.scalars(stmt).first()
    if not product:
        print(f"Product '{product_name}' not found")
        return
    product.price = new_price
    session.commit()
    return ProductResponseSchema.model_validate(product)


def get_product_count_by_category(session):
    stmt = (
        select(Category.name, func.count(Product.id).label("count"))
        .join(Product, Category.id == Product.category_id, isouter=True)
        .group_by(Category.name)
    )
    return session.execute(stmt).all()


def get_categories_with_multiple_products(session):
    stmt = (
        select(Category.name, func.count(Product.id).label("count"))
        .join(Product, Category.id == Product.category_id, isouter=True)
        .group_by(Category.name)
        .having(func.count(Product.id) > 1)
    )
    return session.execute(stmt).all()



#  Основная логика ДЗ

if __name__ == "__main__":
    with Session() as session:
        # Задача 1: добавление категорий
        categories = [
            {"name": "Электроника", "description": "Гаджеты и устройства."},
            {"name": "Книги", "description": "Печатные книги и электронные книги."},
            {"name": "Одежда", "description": "Одежда для мужчин и женщин."},
        ]
        for data in categories:
            create_category(session, data)

        # Задача 1: добавление продуктов
        products = [
            {"name": "Смартфон", "price": 299.99, "in_stock": True, "category_name": "Электроника"},
            {"name": "Ноутбук", "price": 499.99, "in_stock": True, "category_name": "Электроника"},
            {"name": "Научно-фантастический роман", "price": 15.99, "in_stock": True, "category_name": "Книги"},
            {"name": "Джинсы", "price": 40.50, "in_stock": True, "category_name": "Одежда"},
            {"name": "Футболка", "price": 20.00, "in_stock": True, "category_name": "Одежда"},
        ]
        for data in products:
            create_product(session, data)

        # Задача 2: чтение категорий с продуктами
        print("\n=== Категории и продукты ===")
        for c in get_all_categories_with_products(session):
            print(c)

        # Задача 3: обновление цены
        print("\n=== Обновляем цену 'Смартфон' ===")
        updated = update_product_price(session, "Смартфон", 349.99)
        print(updated)

        # Задача 4: количество товаров в категориях
        print("\n=== Количество продуктов по категориям ===")
        for name, count in get_product_count_by_category(session):
            print(f"{name}: {count}")

        # Задача 5: категории с более чем одним продуктом
        print("\n=== Категории с более чем одним продуктом ===")
        for name, count in get_categories_with_multiple_products(session):
            print(f"{name}: {count}")
