"""
Project: Digital Recipe Book Manager
Description:
A menu-driven command-line application built with Python that allows users to
create, manage, search, filter, save, load, export, and analyze recipes.

Key Features:
- Recipe creation with strict input validation
- Search and filter recipes by ingredients, category, cooking time, and size
- Persistent storage using file handling
- Recipe editing and deletion
- Statistical analysis of stored recipes
- User-friendly navigation with a custom back-to-menu mechanism

This project demonstrates practical use of Python fundamentals and
intermediate concepts such as data structures, file I/O, exception handling,
and functional programming utilities.
"""

CATEGORIES = ["BREAKFAST", "LUNCH", "DINNER", "DESSERT", "SNACK", "BEVERAGE"]
ALLOWED_UNITS = ["g", "kg", "ml", "l", "cup", "tbsp", "tsp", "piece"]
DATA_FILE = "recipes.txt"
EXPORT_PREFIX = "recipe_"

class BackToMenu(Exception):
    pass

def input_with_back(prompt):
    s = input(prompt).strip()
    if s.lower() == "back":
        raise BackToMenu
    return s

def print_line():
    print("=" * 30)

def novalue_msg(msg):
    while True:
        s = input_with_back(msg).strip()
        if s:
            return s
        print("⚠️  Input cannot be empty.")

def yesno_msg(msg):
    while True:
        ans = input_with_back(msg + " (yes/no): ").strip().lower()
        if ans in ("yes", "y"):
            return True
        if ans in ("no", "n"):
            return False
        print("⚠Please answer yes or no.")

def hours_to_minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)

def minutes_to_hours(total):
    h = total // 60
    m = total % 60
    return f"{h:02d}:{m:02d}"

def validate_recipe_name():
    allowed_extra = " -'"
    while True:
        name = input_with_back("📝 Enter recipe name: ").strip()

        if not (3<=len(name)<=50):
            print("⚠️  Name must be 3–50 characters.")
            continue

        if not any(ch.isalpha() for ch in name):
            print("⚠️  Must contain at least one letter.")
            continue

        if not all(ch.isalnum() or ch in allowed_extra for ch in name):
            print("⚠️  Only letters, digits, space, hyphen(-), apostrophe(') allowed.")
            continue

        return name

def duplicate_ingredient(existing, ing):
    ing = ing.lower()
    for item in existing:
        if item[0].lower() == ing:
            return True
    return False

def validate_ingredient(existing):
    while True:
        ing = input_with_back("🧂 Enter ingredient (Name, quantity, unit): ").strip()
        parts = ing.split(",")

        if len(parts) !=3:
            print("⚠️  Use format: Name, qty, unit")
            continue

        name, qty_s, unit = parts[0].strip(), parts[1].strip(), parts[2].strip().lower()

        if not (3<=len(name)<=30):
            print("⚠️  Name must be 3–30 characters.")
            continue

        try:
            qty = float(qty_s)
            if qty <= 0:
                print("⚠️  Quantity must be positive.")
                continue
        except:
            print("⚠️  Quantity must be a number.")
            continue

        if unit not in ALLOWED_UNITS:
            print("⚠️  Unit must be one of:", ", ".join(ALLOWED_UNITS))
            continue

        if duplicate_ingredient(existing, name):
            if not yesno_msg("🧂 Ingredient exists. Add duplicate?"):
                continue

        return (name.capitalize(), qty, unit)

def collect_ingredients():
    items = []
    print("\n🧂 Enter ingredients (3 to 20):")

    while True:
        items.append(validate_ingredient(items))

        if len(items)>=20:
            print("⚠ Reached maximum of 20 ingredients.")
            break

        if len(items)>=3:
            if input_with_back("⚠ Add another ingredient? (yes/no): ").lower() not in ("y", "yes"):
                break

    return items

def validate_time():
    while True:
        t = input_with_back("⏱️Enter cooking time (HH:MM): ").strip()

        if ":" not in t:
            print("⚠️  Use HH:MM format.")
            continue

        hh, mm = t.split(":")
        if not (hh.isdigit() and mm.isdigit()):
            print("⚠️  Hours and minutes must be numbers.")
            continue

        h, m = int(hh), int(mm)

        if not (0<=h<=12):
            print("⚠️  Hours must be 0–12.")
            continue

        if not (0<=m<=59):
            print("⚠️  Minutes must be 0–59.")
            continue

        total = h*60 + m
        if total<5:
            print("⚠️  Minimum time is 00:05.")
            continue
        if total>12*60:
            print("⚠️  Maximum time is 12:00.")
            continue

        return f"{h:02d}:{m:02d}"

def validate_category():
    print("📂 Valid categories:", ", ".join(CATEGORIES))
    while True:
        cat = input_with_back("📂 Enter category: ").upper().strip()
        if cat in CATEGORIES:
            return cat
        print("⚠️  Invalid category. Choose from:", ", ".join(CATEGORIES))

def collect_tags():
    raw = input_with_back("🏷Enter tags (comma-separated, optional): ").strip()

    return {
        tag.strip().lower()
        for tag in raw.split(",")
        if tag.strip()
    } if raw else set()

def validate_recipe_input():
    print("\n===⚠️Recipe Input & Validation ===")
    name = validate_recipe_name()
    ingredients = collect_ingredients()
    time_hhmm = validate_time()
    category = validate_category()
    tags = collect_tags()

    print_line()
    print("Recipe Validation Successful ✅")
    print('')
    print("Name:", name)
    print("Ingredients:", len(ingredients))
    print("Category:", category)
    print("Cooking Time:", time_hhmm)
    print("Tags:", ", ".join(sorted(tags)) if tags else "(none)")

    return {
        "name": name,
        "ingredients": ingredients, 
        "time": time_hhmm,           
        "category": category,        
        "tags": tags            
    }

def generate_recipe_id(recipes_dict):
    used_ids = sorted(int(rid[3:]) for rid in recipes_dict)
    expected = 1
    for num in used_ids:
        if num != expected:
            break
        expected += 1
    return f"RCP{expected:03d}"

def add_recipe(recipes_dict):
    rid = generate_recipe_id(recipes_dict)
    recipes_dict[rid] = validate_recipe_input()
    print_line()
    print(f"✅ Recipe added with ID {rid}")

def single_recipe(recipes_dict, rid):
    if rid not in recipes_dict:
        print("⚠Recipe not found.")
        return

    r = recipes_dict[rid]
    print_line()
    print("Recipe ID:", rid)
    print("Name:", r["name"])
    print("Category:", r["category"])
    print("Cooking Time:", r["time"])
    print("\nIngredients : ")

    for i, (n, q, u) in enumerate(r["ingredients"], 1):
        print(f"{i}. {n} - {q} {u}")

    print("\nTags:", ", ".join(r["tags"]) if r["tags"] else "(none)")

def recipe_summary(recipes_dict):
    if not recipes_dict:
        print("⚠No recipes available.")
        return

    print_line()
    print(f'''📊Total Recipes : {len(recipes_dict)}
''')
    for rid, r in recipes_dict.items():
        print(rid, "|", r["name"], "|", r["category"], "|", r["time"])

def recipe_category(recipes_dict):
    print_line()
    category = validate_category()

    count = 0
    for r in recipes_dict.values():
        if r["category"] == category:
            count += 1
    print_line()
    print(f"Found {count} {category} recipes")

    for rid, r in recipes_dict.items():
        if r["category"] == category:
            print(rid, "|", r["name"], "|", r["time"])

def list_recipe_ids(recipes_dict):
    for rid, r in recipes_dict.items():
        print(rid, "-", r["name"])

def count_per_category(recipes_dict):
    for c in CATEGORIES:
        print(c, ":", sum(1 for r in recipes_dict.values() if r["category"] == c))

def save_recipes(recipes_dict):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            for rid, r in recipes_dict.items():
                f.write("===RECIPE===\n")
                f.write(f"ID:{rid}\n")
                f.write(f"NAME:{r['name']}\n")
                f.write(f"CATEGORY:{r['category']}\n")
                f.write(f"TIME:{r['time']}\n")

                ingredients_str = "\\".join(
                    f"{n},{q},{u}" for n, q, u in r["ingredients"]
                )
                f.write(f"INGREDIENTS:{ingredients_str}\n")
                f.write("TAGS:" + ",".join(r["tags"]) + "\n")
                f.write("===END===\n\n")

        print("💾 Recipes saved successfully to recipes.txt")

    except Exception as e:
        print("❌ Save failed:", e)

def load_recipes():
    recipes = {}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            block = []
            in_block = False

            for line in f:
                line = line.strip()

                if line == "===RECIPE===":
                    block = []
                    in_block = True

                elif line == "===END===" and in_block:
                    try:
                        rid, data = _parse_recipe_block(block)
                        recipes[rid] = data
                    except Exception:
                        print("⚠️  Skipping malformed recipe.")
                    in_block = False

                elif in_block:
                    block.append(line)

            if in_block:
                print("⚠️  Warning: missing ===END===")

        
        if recipes:
            print(f"📂Loaded {len(recipes)} recipes successfully")
        else:
            print("⚠️No saved recipes found. Starting fresh.")

    except FileNotFoundError:
        print("⚠️No saved recipes found. Starting fresh.")
    except Exception as e:
        print("⚠️ Could not load recipes:", e)

    return recipes

def _parse_recipe_block(lines):
    r = {"ingredients": [], "tags": set()}
    rid = ""

    for line in lines:
        if line.startswith("ID:"):
            rid = line[3:]
        elif line.startswith("NAME:"):
            r["name"] = line[5:]
        elif line.startswith("CATEGORY:"):
            r["category"] = line[9:]
        elif line.startswith("TIME:"):
            r["time"] = line[5:]
        elif line.startswith("INGREDIENTS:"):
            for i in line[12:].split("\\"):
                n, q, u = i.split(",")
                r["ingredients"].append((n, float(q), u))
        elif line.startswith("TAGS:"):
            r["tags"] = set(line[5:].split(",")) if line[5:] else set()

    return rid, r

def export_recipe(recipes_dict):
    print_line()
    rid = input_with_back("✏️Enter recipe ID: ").upper()
    if rid not in recipes_dict:
        print("⚠️ Recipe not found.")
        return

    r = recipes_dict[rid]
    safe_name = r["name"].replace(" ", "_").lower()
    filename = f"recipe_{safe_name}.txt"

    with open(filename, "w") as f:
        f.write(f"RECIPE: {r['name']}\n")
        f.write(f"Category: {r['category']}\n")
        f.write(f"Cooking Time: {r['time']}\n\n")

        f.write("INGREDIENTS:\n")
        for n, q, u in r["ingredients"]:
            f.write(f"- {n}: {q} {u}\n")

        f.write("\nTAGS:\n")
        if r["tags"]:
            f.write(", ".join(sorted(r["tags"])) + "\n")
        else:
            f.write("(none)\n")

    print()
    print(f"📤 Recipe {rid} exported successfully")

def search_by_ingredient(recipes_dict):
    print_line()

    while True:
        raw = input_with_back("🔍 Search ingredient(s) (comma-separated): ").lower()
        terms = [t.strip() for t in raw.split(",") if t.strip()]

        if terms:
            break
        print("⚠ Please enter at least one ingredient.")

    found = 0
    for rid, r in recipes_dict.items():
        ingredient_names = [n.lower() for n, _, _ in r["ingredients"]]

        if all(any(term in ing for ing in ingredient_names) for term in terms):
            print(rid, "|", r["name"], "|", r["category"])
            found += 1

    if found == 0:
        print("⚠️No recipes found with given ingredient(s).")

def _prompt_time_range():
    print("⏱️Enter Minimum and Maximum Cooking Time range respectively.")

    print("⏱️Mimimum Time : ")
    tmin = validate_time()
    print("\n⏱️Maximum Time :")
    tmax = validate_time()

    a = hours_to_minutes(tmin)
    b = hours_to_minutes(tmax)
    if a > b:
        a, b = b, a
    return (a, b)

def _prompt_count_range():
    def get_nonneg_int(msg):
        while True:
            s = input_with_back(msg).strip()
            if s.isdigit():
                return int(s)
            print("⚠️ Please enter a non-negative integer.")

    print("\n🧂Enter ingredient count range")
    cmin = get_nonneg_int("🧂Min ingredient count: ")
    cmax = get_nonneg_int("\n🧂Max ingredient count: ")
    if cmin > cmax:
        cmin, cmax = cmax, cmin
    return (cmin, cmax)

def filter_recipes(recipes_dict):
    if not recipes_dict:
        print("⚠️No recipes available.")
        return

    print_line()
    use_cat = yesno_msg("🔍 Filter by category?")
    cat = validate_category() if use_cat else None
    print_line()

    use_time = yesno_msg("🔍 Filter by cooking time range?")
    tmin, tmax = _prompt_time_range() if use_time else (None, None)
    print_line()

    use_cnt = yesno_msg("🔍 Filter by ingredient count range?")
    cmin, cmax = _prompt_count_range() if use_cnt else (None, None)
    print_line()

    if not (use_cat or use_time or use_cnt):
        print("⚠️No filters selected. Please choose at least one filter.")
        return

    matches = []
    for rid, r in recipes_dict.items():
        ok = True

        if use_cat and r["category"] != cat:
            ok = False

        if ok and use_time:
            mins = hours_to_minutes(r["time"])
            if not (tmin <= mins <= tmax):
                ok = False

        if ok and use_cnt:
            cnt = len(r["ingredients"])
            if not (cmin <= cnt <= cmax):
                ok = False

        if ok:
            matches.append(rid)

    if not matches:
        print("⚠️ No recipes match the selected filters.")
        return

    print(f"✅ Found {len(matches)} matching recipe(s).")
    print("")
    for rid in matches:
        r = recipes_dict[rid]
        print(rid, "|", r["name"], "|", r["category"], "|", r["time"], "|", len(r["ingredients"]), "items")

def list_recipe_ingredients(recipe):
    print("Ingredients:")
    for i, (n, q, u) in enumerate(recipe["ingredients"], 1):
        q = int(q) if q.is_integer() else q
        print(f"{i}. {n} - {q} {u}")

def edit_recipe(recipes_dict):
    print_line()
    rid = input_with_back("✏️Enter recipe ID: ").upper()
    if rid not in recipes_dict:
        print("⚠Recipe not found.")
        return

    r = recipes_dict[rid]

    while True:
        single_recipe(recipes_dict, rid)
        print_line()
        print("""✏ Edit Options:
\n1) Change name
2) Add ingredient
3) Remove ingredient
4) Update cooking time
5) Change category
6) Edit tags
7) Done""")
        print_line()
        choice = input_with_back("👉 Choose option: ").strip()
        print_line()

        if choice == "1":
            r["name"] = validate_recipe_name()

        elif choice == "2":
            r["ingredients"].append(validate_ingredient(r["ingredients"]))

        elif choice == "3":
            list_recipe_ingredients(r)

            if len(r["ingredients"]) <= 3:
                print("⚠ A recipe must have at least 3 ingredients.")
                continue

            try:
                idx = int(input_with_back("🧂 Ingredient number to remove: ")) - 1
                if idx in range(len(r["ingredients"])):
                    r["ingredients"].pop(idx)
                else:
                    print("⚠️ Invalid ingredient number.")
            except ValueError:
                print("⚠ Please enter a valid number.")

        elif choice == "4":
            r["time"] = validate_time()

        elif choice == "5":
            r["category"] = validate_category()

        elif choice == "6":
            r["tags"] = collect_tags()

        elif choice == "7":
            print("✅ Recipe", rid, "updated.")
            break

        else:
            print("👉 Please choose 1–7.")

def delete_recipe(recipes_dict):
    if not recipes_dict:
        print("⚠ No recipes available.")
        return
    print_line()
    rid = input_with_back("Enter recipe ID to delete: ").strip().upper()
    if rid not in recipes_dict:
        print("⚠️  Recipe ID not found.")
        return
    print_line()
    if yesno_msg(f"🔐 Are you sure you want to delete {rid}?"):
        recipes_dict.pop(rid)
        print(f'''
🗑 Recipe {rid} deleted successfully.''')
    else:
        print("⚠️ Deletion cancelled.")

def show_statistics(recipes):
    print("=" * 40, "\n📋 RECIPE BOOK SUMMARY\n", "=" * 40, sep="")

    total = len(recipes)
    print("📊 Total Recipes:", total)
    print('')
    
    print("📂Recipes by Category:")
    print('')
    for c in CATEGORIES:
        print(f"  {c}: {sum(r['category'] == c for r in recipes.values())}")
    quick = medium = long_ = 0
    for r in recipes.values():
        t = hours_to_minutes(r["time"])
        if t < 30:
            quick += 1
        elif t <= 60:
            medium += 1
        else:
            long_ += 1
    print_line()
    print("📈 Cooking Time Distribution:")
    print("")
    print("⏱Quick (<30 min):", quick)
    print("⏱Medium (30–60 min):", medium)
    print("⏱️Long (>60 min):", long_)

    freq = {}
    for r in recipes.values():
        for n, _, _ in r["ingredients"]:
            freq[n] = freq.get(n, 0) + 1
    print_line()
    print("📈 Most Used Ingredients:")
    top = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:3]
    for i, (n, c) in enumerate(top, 1):
        print(f"  {i}. {n} ({c})")
    if not top:
        print("  (none)")

    if total:
        sizes = [len(r["ingredients"]) for r in recipes.values()]
        print_line()
        print("📈 Average Ingredients:", round(sum(sizes) / total, 1))
        print("📈 Largest Recipe:", max(recipes, key=lambda k: len(recipes[k]["ingredients"])))
        print("📈 Smallest Recipe:", min(recipes, key=lambda k: len(recipes[k]["ingredients"])))
    else:
        print("\n⚠ No recipes to analyze")

def main_menu():
    global recipes
    print("")
    recipes = load_recipes()

    print("────────────────────────")
    print("🍽 DIGITAL RECIPE BOOK MANAGER")

    while True:
        try:
            print("""────────────────────────
📋 Main Menu:

1. Add New Recipe
2. View All Recipes
3. View Recipe by ID
4. View Recipe by CATEGORY
5. Search by Ingredient
6. Filter Recipes
7. Edit Recipe
8. Delete Recipe
9. View Statistics
10. Save Recipes
11. Export Recipe
12. Exit

(Type "Back" to get into Main Menu)
────────────────────────""")
            choice = input_with_back("👉 Enter your choice (1-12) : ").strip()
            print_line()

            if choice == "1":
                add_recipe(recipes)

            elif choice == "2":
                recipe_summary(recipes)

            elif choice == "3":
                rid = input_with_back("Enter recipe ID: ").strip().upper()
                single_recipe(recipes, rid)

            elif choice == "4":
                recipe_category(recipes)

            elif choice == "5":
                search_by_ingredient(recipes)

            elif choice == "6":
                filter_recipes(recipes)

            elif choice == "7":
                edit_recipe(recipes)

            elif choice == "8":
                delete_recipe(recipes)

            elif choice == "9":
                show_statistics(recipes)

            elif choice == "10":
                save_recipes(recipes)

            elif choice == "11":
                export_recipe(recipes)

            elif choice == "12":
                if yesno_msg("🔐 Save before exiting?"):
                    print_line()
                    print("💾 Auto-saving recipes...")
                    save_recipes(recipes)
                    print_line()
                print("👋 Goodbye !")
                break

            else:
                print("👉 Please choose a number between 1 and 12.")

        except BackToMenu:
            print('''
↩️ Back to main menu''')
            continue

if __name__ == "__main__":
    main_menu()
