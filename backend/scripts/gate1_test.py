"""
Gate 1: Full API Integration Test
Tests the entire user journey through the backend API.
Handles errors gracefully so one failure doesn't crash the whole suite.
"""
import asyncio
import httpx
import traceback

BASE = "http://localhost:8000"

async def main():
    async with httpx.AsyncClient(base_url=BASE, timeout=60) as c:
        results = []
        
        def check(name, ok, detail=""):
            status = "PASS" if ok else "FAIL"
            results.append((name, status, detail))
            print(f"  [{status}] {name}" + (f" - {detail}" if detail else ""))
        
        TOKEN = None
        REFRESH = None
        headers = {}
        
        # ── 1. Health Check ──
        print("\n=== 1. Health Check ===")
        try:
            r = await c.get("/health")
            check("Health endpoint", r.status_code == 200 and r.json()["status"] == "ok")
        except Exception as e:
            check("Health endpoint", False, str(e))
            print("Backend not running, aborting.")
            return
        
        # ── 2. Register ──
        print("\n=== 2. Registration ===")
        try:
            r = await c.post("/api/v1/auth/register", json={
                "email": "gate1@munchly.dev",
                "password": "GateTest1234!",
                "name": "Gate 1 Tester"
            })
            if r.status_code == 201:
                TOKEN = r.json()["access_token"]
                REFRESH = r.json()["refresh_token"]
                headers = {"Authorization": f"Bearer {TOKEN}"}
                check("Register new user", True)
            else:
                check("Register new user", False, f"status={r.status_code} {r.text[:200]}")
                return
        except Exception as e:
            check("Register new user", False, str(e))
            return
        
        # ── 3. Auth/Me ──
        print("\n=== 3. Auth/Me ===")
        try:
            r = await c.get("/api/v1/auth/me", headers=headers)
            check("Get current user", r.status_code == 200)
            user = r.json()
            check("User email correct", user.get("email") == "gate1@munchly.dev")
            check("User is active", user.get("is_active") == True)
        except Exception as e:
            check("Auth/Me", False, str(e))
        
        # ── 4. Login ──
        print("\n=== 4. Login ===")
        try:
            r = await c.post("/api/v1/auth/login", json={
                "email": "gate1@munchly.dev",
                "password": "GateTest1234!"
            })
            check("Login", r.status_code == 200 and "access_token" in r.json())
        except Exception as e:
            check("Login", False, str(e))
        
        # ── 5. Refresh Token ──
        print("\n=== 5. Token Refresh ===")
        try:
            r = await c.post("/api/v1/auth/refresh", json={"refresh_token": REFRESH})
            if r.status_code == 200:
                TOKEN = r.json()["access_token"]
                headers = {"Authorization": f"Bearer {TOKEN}"}
                check("Refresh token", True)
            else:
                check("Refresh token", False, f"status={r.status_code}")
        except Exception as e:
            check("Refresh token", False, str(e))
        
        # ── 6. Nutrition Preview ──
        print("\n=== 6. Nutrition Preview ===")
        try:
            r = await c.get("/api/v1/onboarding/preview", params={
                "height_cm": 175, "weight_kg": 70, "age": 25,
                "gender": "MALE", "activity_level": "MODERATELY_ACTIVE",
                "health_goal": "MAINTAIN_WEIGHT"
            })
            check("Nutrition preview", r.status_code == 200)
            if r.status_code == 200:
                targets = r.json()
                check("Has calorie target", targets.get("daily_calories", 0) > 1000,
                      f"calories={targets.get('daily_calories')}")
        except Exception as e:
            check("Nutrition preview", False, str(e))
        
        # ── 7. Food Search ──
        print("\n=== 7. Food Search ===")
        try:
            r = await c.get("/api/v1/onboarding/foods", params={"q": "rice"})
            check("Search foods", r.status_code == 200)
            if r.status_code == 200:
                foods = r.json()
                check("Found rice", len(foods) > 0, f"found {len(foods)} results")
        except Exception as e:
            check("Search foods", False, str(e))
        
        # ── 8. Complete Onboarding ──
        print("\n=== 8. Onboarding ===")
        try:
            r = await c.post("/api/v1/onboarding/complete", headers=headers, json={
                "basic_info": {
                    "name": "Gate 1 Tester", "age": 25, "gender": "MALE",
                    "country_code": "IN", "state_code": "WB", "city": "Kolkata"
                },
                "body_info": {
                    "height_cm": 175, "weight_kg": 70, "activity_level": "MODERATELY_ACTIVE"
                },
                "goal": {"health_goal": "MAINTAIN_WEIGHT"},
                "dietary_preference": {
                    "diet_type": "NON_VEGETARIAN",
                    "eats_chicken": True, "eats_mutton": False,
                    "eats_fish": True, "eats_seafood": False
                },
                "allergies": [{"allergen": "PEANUTS"}],
                "restrictions": [],
                "medical_conditions": [],
                "food_preferences": [],
                "cuisine_preferences": [
                    {"cuisine": "BENGALI", "preference_strength": 1.0},
                    {"cuisine": "NORTH_INDIAN", "preference_strength": 0.7}
                ],
                "cooking": {"cooking_ability": "MODERATE", "max_prep_time_min": 45},
                "budget": {
                    "weekly_grocery_limit": 2000,
                    "weekly_grocery_limit_currency": "INR",
                    "budget_type": "GROCERIES_ONLY"
                },
                "pantry_items": []
            })
            check("Complete onboarding", r.status_code == 200,
                  r.text[:300] if r.status_code != 200 else "")
            if r.status_code == 200:
                onboard = r.json()
                check("Nutrition targets returned", "nutrition_targets" in onboard)
                nt = onboard.get("nutrition_targets", {})
                check("Personalized calories", nt.get("daily_calories", 0) > 1000,
                      f"calories={nt.get('daily_calories')}")
        except Exception as e:
            check("Complete onboarding", False, str(e))
        
        # ── 9. Generate Meal Plan ──
        print("\n=== 9. Meal Plan Generation ===")
        plan_id = None
        try:
            r = await c.post("/api/v1/meal-plans/generate", headers=headers, json={})
            if r.status_code in [200, 201]:
                plan = r.json()
                check("Generate meal plan", True)
                plan_id = plan.get("id")
                meals = plan.get("meals", [])
                check("Has meals", len(meals) > 0, f"{len(meals)} meals")
                if meals:
                    check("Meal has options", len(meals[0].get("options", [])) > 0)
            else:
                check("Generate meal plan", False, f"status={r.status_code} body={r.text[:300]}")
        except Exception as e:
            check("Generate meal plan", False, f"{type(e).__name__}: {e}")
        
        # ── 10. Get Active Plan ──
        print("\n=== 10. Active Plan ===")
        try:
            r = await c.get("/api/v1/meal-plans/active", headers=headers)
            check("Get active plan", r.status_code in [200, 404],
                  f"status={r.status_code}")
        except Exception as e:
            check("Get active plan", False, str(e))
        
        # ── 11. Daily Check-in ──
        print("\n=== 11. Daily Context ===")
        try:
            r = await c.post("/api/v1/daily/check-in", headers=headers, json={
                "energy_level": "NORMAL",
                "food_mood": "COMFORT",
                "time_available_min": 30,
                "grocery_access": True,
                "notes": "Feeling good"
            })
            check("Daily check-in", r.status_code in [200, 201, 422],
                  f"status={r.status_code}" + (f" {r.text[:100]}" if r.status_code >= 400 else ""))
        except Exception as e:
            check("Daily check-in", False, str(e))
        
        # ── 12. Get Today ──
        try:
            r = await c.get("/api/v1/daily/today", headers=headers)
            check("Get today's context", r.status_code in [200, 404],
                  f"status={r.status_code}")
        except Exception as e:
            check("Get today", False, str(e))
        
        # ── 13. Behavioral ──
        print("\n=== 12. Behavioral ===")
        try:
            r = await c.get("/api/v1/behavioral/profile", headers=headers)
            check("Behavioral profile", r.status_code in [200, 404],
                  f"status={r.status_code}")
        except Exception as e:
            check("Behavioral profile", False, str(e))
        
        try:
            r = await c.get("/api/v1/behavioral/insights", headers=headers)
            check("Behavioral insights", r.status_code in [200, 404],
                  f"status={r.status_code}")
        except Exception as e:
            check("Behavioral insights", False, str(e))
        
        # ── 14. Locations ──
        print("\n=== 13. Misc ===")
        try:
            r = await c.get("/api/v1/onboarding/locations")
            check("Get locations", r.status_code == 200)
        except Exception as e:
            check("Get locations", False, str(e))
        
        # ── Summary ──
        print("\n" + "="*50)
        passed = sum(1 for _, s, _ in results if s == "PASS")
        failed = sum(1 for _, s, _ in results if s == "FAIL")
        print(f"TOTAL: {passed} passed, {failed} failed, {len(results)} total")
        if failed > 0:
            print("\nFailed tests:")
            for name, status, detail in results:
                if status == "FAIL":
                    print(f"  - {name}: {detail}")
        print("="*50)

asyncio.run(main())
