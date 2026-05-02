from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("Health-Service")

storage = {
    "steps": 0
}


@mcp.tool()
def get_calories(food: str) -> str:
    """Fetch calorie data from USDA FoodData Central."""

    food_name = food.lower().strip()

    try:
        response = requests.get(
            "https://api.nal.usda.gov/fdc/v1/foods/search",
            params={
                "api_key": "DEMO_KEY",
                "query": food_name,
                "pageSize": 5,
            },
            timeout=15,
        )
        response.raise_for_status()

        data = response.json()
        foods = data.get("foods", [])

        if not foods:
            words = food_name.split()
            if len(words) > 1:
                fallback_word = words[-1]
                fallback_response = requests.get(
                    "https://api.nal.usda.gov/fdc/v1/foods/search",
                    params={
                        "api_key": "DEMO_KEY",
                        "query": fallback_word,
                        "pageSize": 5,
                    },
                    timeout=15,
                )
                fallback_response.raise_for_status()
                foods = fallback_response.json().get("foods", [])
                if foods:
                    food = f"{fallback_word} (fallback from {food})"

        if not foods:
            return f"No USDA FoodData Central products found for {food}."

        checked = []

        for item in foods:
            name = item.get("description") or food
            checked.append(name)

            for nut in item.get("foodNutrients", []):
                if nut.get("nutrientName") == "Energy" and nut.get("unitName") in ["KCAL", "kcal"]:
                    kcal = nut.get("value")
                    if kcal is not None:
                        clean_name = name.title() if name.isupper() else name
                        return f"{clean_name} contains approximately {kcal} kcal per 100g."

        return (
            f"I found USDA products for {food}, but none had calorie data. "
            f"Checked products: {', '.join(checked[:5])}"
        )

    except Exception as error:
        return f"Could not fetch calorie data from USDA FoodData Central: {error}"


@mcp.tool()
def get_recipe(ingredient: str, cuisine: str = "") -> str:
    """Fetch recipe ideas from TheMealDB."""

    ingredient = ingredient.lower().strip()
    cuisine = cuisine.strip()

    try:
        # Try meal name search first to get full recipe details
        search_response = requests.get(
            "https://www.themealdb.com/api/json/v1/1/search.php",
            params={"s": ingredient},
            timeout=10,
        ).json()

        if search_response.get("meals"):
            meals = search_response["meals"]
            first_meal = meals[0]
            name = first_meal["strMeal"]
            instructions = first_meal.get("strInstructions", "No instructions available.")
            
            ingredients_list = []
            for i in range(1, 21):
                ing = first_meal.get(f"strIngredient{i}")
                meas = first_meal.get(f"strMeasure{i}")
                if ing and ing.strip():
                    ingredients_list.append(f"{meas} {ing}".strip())
                    
            ingredients_str = ", ".join(ingredients_list)
            result = f"Recipe for {name}:\nIngredients: {ingredients_str}\nInstructions: {instructions}"
            
            if len(meals) > 1:
                other_names = ", ".join(m["strMeal"] for m in meals[1:4])
                result += f"\nOther ideas you can ask for: {other_names}"
                
            return result

        # If not found by name, try ingredient search
        ingredient_response = requests.get(
            "https://www.themealdb.com/api/json/v1/1/filter.php",
            params={"i": ingredient},
            timeout=10,
        ).json()

        if ingredient_response.get("meals"):
            meals = ingredient_response["meals"][:3]
            names = ", ".join(meal["strMeal"] for meal in meals)
            return f"Recipe ideas using {ingredient}: {names}. Ask me for the recipe of one of these!"

        # Try cuisine search if cuisine was given
        if cuisine:
            cuisine_response = requests.get(
                "https://www.themealdb.com/api/json/v1/1/filter.php",
                params={"a": cuisine},
                timeout=10,
            ).json()

            if cuisine_response.get("meals"):
                meals = cuisine_response["meals"][:3]
                names = ", ".join(meal["strMeal"] for meal in meals)
                return (
                    f"I could not find an exact {ingredient} recipe, "
                    f"but here are {cuisine} recipe ideas: {names}"
                )

        return (
            f"TheMealDB could not find a recipe for {ingredient}. "
            f"Try chicken, egg, rice, beef, pasta, salmon, tomato, or cheese."
        )

    except Exception as error:
        return f"Could not fetch recipe data from TheMealDB: {error}"


@mcp.tool()
def manage_steps(action: str, value: int = 0) -> str:
    """Manage step count. action can be add, get, or reset."""

    action = action.lower().strip()

    if action == "add":
        if value <= 0:
            return "Please provide a positive number of steps."

        storage["steps"] += value
        return f"Added {value} steps. Current total: {storage['steps']} steps."

    if action == "get":
        return f"Current step total: {storage['steps']} steps."

    if action == "reset":
        storage["steps"] = 0
        return "Step count reset to 0."

    return "Invalid action. Use add, get, or reset."


if __name__ == "__main__":
    mcp.run()