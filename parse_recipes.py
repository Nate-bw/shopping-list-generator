
import csv
from collections import defaultdict
from tlManager import tlManager


def parse_recipes_from_csv(csv_path):
    recipe_dict = defaultdict(list)
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            recipe = row["\ufeffRecipe Name"]
            ingredient = row["Ingredient"]
            recipe_dict[recipe].append(ingredient)
    return dict(recipe_dict)


# recipe_to_add = "Fajitas"

# recipes = parse_recipes_from_csv("recipe_template.csv")

# tlm = tlManager()

# list_id = tlm.create_tasklist("Test Shopping List")

# shop_list = tlm.tasklist
# shop_list.open_tasklist(tasklist_id=list_id)
# shop_list.add_tasks(recipes[recipe_to_add])