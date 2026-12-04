"""Seed data for Munchly prototype.

Indian food items, recipes, and medical rules with real nutrition data.
Source: IFCT (Indian Food Composition Tables) / USDA approximations.
"""

import asyncio
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import settings
from app.db.base import Base
from app.models import *


async def seed():
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as db:
        # ============================================================
        # FOODS (20 common Indian ingredients with real-ish nutrition)
        # ============================================================
        foods = {}
        food_data = [
            # (name, category, cal, protein, carbs, fat, fiber, sodium, is_vegan, is_veg,
            #  calcium, iron, magnesium, potassium, zinc, vit_a, vit_b12, vit_c, vit_d, folate, phosphorus, sugar)
            ("Basmati Rice", FoodCategory.GRAIN, 130, 2.7, 28, 0.3, 0.4, 1, True, True,
             10, 0.2, 12, 35, 0.5, 0, 0, 0, 0, 8, 43, 0.1),
            ("Toor Dal", FoodCategory.PULSE, 116, 7.6, 20, 0.4, 5.0, 5, True, True,
             56, 3.7, 44, 370, 1.4, 3, 0, 0, 0, 160, 200, 1.5),
            ("Moong Dal", FoodCategory.PULSE, 105, 7.0, 18, 0.4, 4.1, 4, True, True,
             49, 3.0, 48, 350, 1.2, 6, 0, 1, 0, 140, 190, 1.2),
            ("Paneer", FoodCategory.DAIRY, 265, 18.3, 1.2, 20.8, 0, 20, False, True,
             480, 0.5, 20, 100, 2.0, 200, 0.8, 0, 0.5, 12, 350, 1.2),
            ("Chicken Breast", FoodCategory.MEAT, 165, 31.0, 0, 3.6, 0, 74, False, False,
             11, 1.0, 29, 256, 1.0, 6, 0.3, 0, 0.4, 4, 228, 0),
            ("Onion", FoodCategory.VEGETABLE, 40, 1.1, 9, 0.1, 1.7, 4, True, True,
             23, 0.2, 10, 146, 0.2, 0, 0, 7, 0, 19, 29, 4.2),
            ("Tomato", FoodCategory.VEGETABLE, 18, 0.9, 3.9, 0.2, 1.2, 5, True, True,
             10, 0.3, 11, 237, 0.2, 42, 0, 14, 0, 15, 24, 2.6),
            ("Potato", FoodCategory.VEGETABLE, 77, 2.0, 17, 0.1, 2.2, 6, True, True,
             12, 0.8, 23, 421, 0.3, 0, 0, 20, 0, 15, 57, 0.8),
            ("Spinach", FoodCategory.VEGETABLE, 23, 2.9, 3.6, 0.4, 2.2, 79, True, True,
             99, 2.7, 79, 558, 0.5, 469, 0, 28, 0, 194, 49, 0.4),
            ("Egg", FoodCategory.EGG, 155, 13.0, 1.1, 11.0, 0, 124, False, False,
             56, 1.8, 12, 138, 1.3, 149, 0.9, 0, 2.0, 47, 198, 1.1),
            ("Coconut Oil", FoodCategory.OIL_FAT, 862, 0, 0, 100, 0, 0, True, True,
             0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
            ("Mustard Oil", FoodCategory.OIL_FAT, 884, 0, 0, 100, 0, 0, True, True,
             0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
            ("Wheat Flour (Atta)", FoodCategory.GRAIN, 340, 12.0, 72, 1.5, 10.7, 2, True, True,
             34, 3.6, 25, 107, 0.7, 0, 0, 0, 0, 44, 108, 0.4),
            ("Curd (Yogurt)", FoodCategory.DAIRY, 60, 3.5, 5.0, 3.3, 0, 46, False, True,
             121, 0.1, 12, 155, 0.6, 27, 0.4, 1, 0.1, 7, 95, 5.0),
            ("Green Chili", FoodCategory.SPICE, 40, 1.9, 8.8, 0.4, 1.5, 3, True, True,
             14, 1.0, 23, 322, 0.3, 53, 0, 143, 0, 23, 43, 5.3),
            ("Cauliflower", FoodCategory.VEGETABLE, 25, 1.9, 5.0, 0.3, 2.0, 30, True, True,
             22, 0.4, 15, 299, 0.3, 0, 0, 48, 0, 57, 44, 1.9),
            ("Chickpea (Chana)", FoodCategory.PULSE, 164, 8.9, 27, 2.6, 7.6, 11, True, True,
             49, 2.9, 48, 291, 1.5, 3, 0, 1, 0, 172, 168, 4.8),
            ("Milk (Full Fat)", FoodCategory.DAIRY, 62, 3.3, 5.0, 3.3, 0, 44, False, True,
             119, 0.1, 10, 150, 0.4, 46, 0.4, 1, 1.3, 5, 93, 5.1),
            ("Banana", FoodCategory.FRUIT, 89, 1.1, 23, 0.3, 2.6, 1, True, True,
             5, 0.3, 27, 358, 0.2, 3, 0, 9, 0, 20, 22, 12.2),
            ("Ghee", FoodCategory.DAIRY, 900, 0.3, 0, 99.5, 0, 0, False, True,
             0, 0, 0, 0, 0, 840, 0, 0, 1.8, 0, 0, 0),
        ]

        for fd in food_data:
            name, cat, cal, prot, carbs, fat, fiber, sodium, vegan, veg = fd[:10]
            ca, fe, mg, k, zn, va, vb12, vc, vd, fol, phos, sug = fd[10:]
            food = Food(
                id=uuid.uuid4(), name=name, category=cat,
                calories_per_100g=cal, protein_per_100g=prot,
                carbs_per_100g=carbs, fat_per_100g=fat,
                fiber_per_100g=fiber, sodium_per_100g=sodium,
                is_vegan=vegan, is_vegetarian=veg,
                nutrition_source="IFCT/USDA", nutrition_source_id=f"seed_{name.lower().replace(' ', '_')}",
                nutrient_completeness=1.0,
                calcium_mg_per_100g=ca, iron_mg_per_100g=fe,
                magnesium_mg_per_100g=mg, potassium_mg_per_100g=k,
                zinc_mg_per_100g=zn, vitamin_a_mcg_per_100g=va,
                vitamin_b12_mcg_per_100g=vb12, vitamin_c_mg_per_100g=vc,
                vitamin_d_mcg_per_100g=vd, folate_mcg_per_100g=fol,
                phosphorus_mg_per_100g=phos, sugar_g_per_100g=sug,
                created_at=datetime.utcnow(),
            )
            db.add(food)
            foods[name] = food

        # Add allergen info
        db.add(FoodAllergen(id=uuid.uuid4(), food_id=foods["Paneer"].id, allergen=Allergen.MILK))
        db.add(FoodAllergen(id=uuid.uuid4(), food_id=foods["Curd (Yogurt)"].id, allergen=Allergen.MILK))
        db.add(FoodAllergen(id=uuid.uuid4(), food_id=foods["Milk (Full Fat)"].id, allergen=Allergen.MILK))
        db.add(FoodAllergen(id=uuid.uuid4(), food_id=foods["Ghee"].id, allergen=Allergen.MILK))
        db.add(FoodAllergen(id=uuid.uuid4(), food_id=foods["Egg"].id, allergen=Allergen.EGGS))
        db.add(FoodAllergen(id=uuid.uuid4(), food_id=foods["Wheat Flour (Atta)"].id, allergen=Allergen.WHEAT))

        # Add regional availability (WB = West Bengal, KA = Karnataka, etc.)
        for food in foods.values():
            db.add(FoodRegion(id=uuid.uuid4(), food_id=food.id,
                              country_code="IN", state_code="WB", availability_score=0.9))

        # Add prices (INR per kg or per unit)
        price_map = {
            "Basmati Rice": 90, "Toor Dal": 130, "Moong Dal": 120,
            "Paneer": 350, "Chicken Breast": 280, "Onion": 35,
            "Tomato": 40, "Potato": 30, "Spinach": 40, "Egg": 7,
            "Coconut Oil": 200, "Mustard Oil": 180, "Wheat Flour (Atta)": 45,
            "Curd (Yogurt)": 60, "Green Chili": 80, "Cauliflower": 40,
            "Chickpea (Chana)": 110, "Milk (Full Fat)": 60, "Banana": 50, "Ghee": 550,
        }
        for fname, price in price_map.items():
            db.add(FoodPrice(
                id=uuid.uuid4(), food_id=foods[fname].id,
                country_code="IN", state_code="WB",
                price_per_unit=price, currency="INR", unit="kg",
                source="seed_data", updated_at=datetime.utcnow(),
            ))

        await db.flush()

        # ============================================================
        # RECIPES (10 Indian recipes with computed nutrition)
        # ============================================================
        def make_recipe(name, prep_time, cook_time, servings, instructions,
                        ingredients_list, diet_compat, meal_types, cuisines,
                        estimated_cost=None):
            """Create recipe + ingredients + metadata. Nutrition computed from ingredients."""
            # Compute nutrition from ingredients
            total = {k: 0.0 for k in [
                "calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sodium_mg",
                "calcium_mg", "iron_mg", "magnesium_mg", "potassium_mg", "zinc_mg",
                "vitamin_a_mcg", "vitamin_b12_mcg", "vitamin_c_mg", "vitamin_d_mcg",
                "folate_mcg", "phosphorus_mg", "sugar_g"
            ]}
            for food_name, qty_g in ingredients_list:
                f = foods[food_name]
                ratio = qty_g / 100.0
                total["calories"] += float(f.calories_per_100g or 0) * ratio
                total["protein_g"] += float(f.protein_per_100g or 0) * ratio
                total["carbs_g"] += float(f.carbs_per_100g or 0) * ratio
                total["fat_g"] += float(f.fat_per_100g or 0) * ratio
                total["fiber_g"] += float(f.fiber_per_100g or 0) * ratio
                total["sodium_mg"] += float(f.sodium_per_100g or 0) * ratio
                total["calcium_mg"] += float(f.calcium_mg_per_100g or 0) * ratio
                total["iron_mg"] += float(f.iron_mg_per_100g or 0) * ratio
                total["magnesium_mg"] += float(f.magnesium_mg_per_100g or 0) * ratio
                total["potassium_mg"] += float(f.potassium_mg_per_100g or 0) * ratio
                total["zinc_mg"] += float(f.zinc_mg_per_100g or 0) * ratio
                total["vitamin_a_mcg"] += float(f.vitamin_a_mcg_per_100g or 0) * ratio
                total["vitamin_b12_mcg"] += float(f.vitamin_b12_mcg_per_100g or 0) * ratio
                total["vitamin_c_mg"] += float(f.vitamin_c_mg_per_100g or 0) * ratio
                total["vitamin_d_mcg"] += float(f.vitamin_d_mcg_per_100g or 0) * ratio
                total["folate_mcg"] += float(f.folate_mcg_per_100g or 0) * ratio
                total["phosphorus_mg"] += float(f.phosphorus_mg_per_100g or 0) * ratio
                total["sugar_g"] += float(f.sugar_g_per_100g or 0) * ratio

            # Per-serving
            for k in total:
                total[k] = round(total[k] / servings, 1)

            recipe = Recipe(
                id=uuid.uuid4(), name=name,
                prep_time_min=prep_time + cook_time,
                servings=servings, instructions=instructions,
                estimated_cost=estimated_cost or 0,
                cost_currency="INR",
                nutrition_computed_at=datetime.utcnow(),
                **total,
            )
            db.add(recipe)

            # Ingredients
            for food_name, qty_g in ingredients_list:
                db.add(RecipeIngredient(
                    id=uuid.uuid4(), recipe_id=recipe.id,
                    food_id=foods[food_name].id, quantity_g=qty_g, unit="g",
                ))

            # Diet compatibility
            for dt in diet_compat:
                db.add(RecipeDietCompatibility(
                    id=uuid.uuid4(), recipe_id=recipe.id, diet_type=dt,
                ))

            # Meal types
            for mt in meal_types:
                db.add(RecipeMealType(
                    id=uuid.uuid4(), recipe_id=recipe.id, meal_type=mt,
                ))

            # Cuisines
            for c in cuisines:
                db.add(RecipeCuisine(
                    id=uuid.uuid4(), recipe_id=recipe.id, cuisine=c,
                ))

            # Region
            db.add(RecipeRegion(
                id=uuid.uuid4(), recipe_id=recipe.id,
                country_code="IN", state_code="WB",
            ))

            return recipe

        # 1. Dal Rice
        make_recipe("Dal Rice", 10, 25, 2,
            "Cook toor dal. Boil rice. Temper with onion, tomato, green chili. Serve.",
            [("Basmati Rice", 200), ("Toor Dal", 100), ("Onion", 50),
             ("Tomato", 50), ("Mustard Oil", 10), ("Green Chili", 5)],
            [DietType.VEGAN, DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.LUNCH, MealType.DINNER], [Cuisine.BENGALI, Cuisine.NORTH_INDIAN],
            estimated_cost=45)

        # 2. Paneer Bhurji
        make_recipe("Paneer Bhurji", 10, 15, 2,
            "Crumble paneer. Sauté onion, tomato, green chili. Add paneer. Season.",
            [("Paneer", 200), ("Onion", 80), ("Tomato", 80),
             ("Green Chili", 10), ("Mustard Oil", 15)],
            [DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.BREAKFAST, MealType.LUNCH], [Cuisine.NORTH_INDIAN, Cuisine.PUNJABI],
            estimated_cost=120)

        # 3. Chicken Curry
        make_recipe("Chicken Curry", 15, 40, 3,
            "Marinate chicken. Sauté onion, tomato. Add chicken, cook until done.",
            [("Chicken Breast", 300), ("Onion", 100), ("Tomato", 100),
             ("Mustard Oil", 20), ("Potato", 150), ("Green Chili", 10)],
            [DietType.NON_VEGETARIAN],
            [MealType.LUNCH, MealType.DINNER], [Cuisine.BENGALI, Cuisine.NORTH_INDIAN],
            estimated_cost=180)

        # 4. Aloo Paratha
        make_recipe("Aloo Paratha", 20, 15, 3,
            "Knead dough. Make potato filling. Roll parathas. Cook on tawa with ghee.",
            [("Wheat Flour (Atta)", 200), ("Potato", 200), ("Green Chili", 10),
             ("Ghee", 30), ("Onion", 50)],
            [DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.BREAKFAST], [Cuisine.NORTH_INDIAN, Cuisine.PUNJABI],
            estimated_cost=40)

        # 5. Palak Paneer
        make_recipe("Palak Paneer", 15, 25, 2,
            "Blanch spinach. Blend. Sauté paneer. Add spinach puree. Simmer.",
            [("Spinach", 300), ("Paneer", 200), ("Onion", 50),
             ("Tomato", 50), ("Ghee", 15)],
            [DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.LUNCH, MealType.DINNER], [Cuisine.NORTH_INDIAN, Cuisine.PUNJABI],
            estimated_cost=150)

        # 6. Egg Bhurji
        make_recipe("Egg Bhurji", 5, 10, 2,
            "Beat eggs. Sauté onion, tomato, chili. Add eggs, scramble. Serve with roti.",
            [("Egg", 200), ("Onion", 80), ("Tomato", 60),
             ("Green Chili", 5), ("Mustard Oil", 10)],
            [DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.BREAKFAST, MealType.DINNER], [Cuisine.NORTH_INDIAN, Cuisine.BENGALI],
            estimated_cost=50)

        # 7. Chana Masala
        make_recipe("Chana Masala", 10, 30, 3,
            "Soak chickpeas. Pressure cook. Prepare onion-tomato masala. Combine. Simmer.",
            [("Chickpea (Chana)", 200), ("Onion", 100), ("Tomato", 100),
             ("Mustard Oil", 15), ("Green Chili", 10)],
            [DietType.VEGAN, DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.LUNCH, MealType.DINNER], [Cuisine.NORTH_INDIAN, Cuisine.PUNJABI],
            estimated_cost=60)

        # 8. Moong Dal Khichdi
        make_recipe("Moong Dal Khichdi", 10, 25, 2,
            "Wash rice and dal. Pressure cook with ghee and turmeric. Temper with cumin.",
            [("Basmati Rice", 150), ("Moong Dal", 100), ("Ghee", 15),
             ("Onion", 30)],
            [DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.LUNCH, MealType.DINNER], [Cuisine.BENGALI, Cuisine.NORTH_INDIAN],
            estimated_cost=35)

        # 9. Banana Smoothie
        make_recipe("Banana Smoothie", 5, 0, 1,
            "Blend banana, milk, curd, and honey.",
            [("Banana", 120), ("Milk (Full Fat)", 200), ("Curd (Yogurt)", 100)],
            [DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.BREAKFAST], [Cuisine.SOUTH_INDIAN, Cuisine.NORTH_INDIAN],
            estimated_cost=30)

        # 10. Cauliflower Sabzi
        make_recipe("Cauliflower Sabzi", 10, 20, 2,
            "Cut cauliflower. Sauté with potato, onion, tomato. Cook until tender.",
            [("Cauliflower", 250), ("Potato", 150), ("Onion", 80),
             ("Tomato", 60), ("Mustard Oil", 15)],
            [DietType.VEGAN, DietType.VEGETARIAN, DietType.EGGETARIAN, DietType.NON_VEGETARIAN],
            [MealType.LUNCH, MealType.DINNER], [Cuisine.BENGALI, Cuisine.NORTH_INDIAN],
            estimated_cost=45)

        await db.commit()
        print("[OK] Seed data inserted successfully!")
        print(f"   Foods: {len(foods)}")
        print(f"   Recipes: 10")
        print(f"   Allergens, regions, prices, ingredients all linked.")


if __name__ == "__main__":
    asyncio.run(seed())
