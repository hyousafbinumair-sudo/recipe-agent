import os
import sys

# Add the project root to sys.path so we can import src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.agents.recipe_agent import get_recipes
from src.tools.nutrition import estimate_nutrition

print("--- Testing Hugging Face API Connection ---")
ingredients = ["chicken", "onion", "garlic", "tomatoes"]
cuisine = "Desi / Pakistani"
servings = 2

print(f"Inputs: {ingredients}, Cuisine: {cuisine}")
print("Calling get_recipes()... (this may take 5-15 seconds)")

result = get_recipes(ingredients, cuisine, servings)

if "error" in result:
    print("\n[ERROR]:", result["error"])
else:
    recipes = result.get("recipes", [])
    print(f"\n[SUCCESS] Generated {len(recipes)} recipes.\n")
    for i, r in enumerate(recipes, 1):
        print(f"Recipe {i}: {r.get('name')}")
        print(f"Time: {r.get('time')} mins | Difficulty: {r.get('difficulty')}")
        print(f"Description: {r.get('description')}")
        print("-" * 40)
        
    print("\nTesting Nutrition Estimator on the first recipe...")
    nutri = estimate_nutrition(recipes[0].get("ingredients", []), servings)
    print(f"Nutrition: {nutri}")
