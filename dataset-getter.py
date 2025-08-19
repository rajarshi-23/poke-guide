import requests
import csv

BASE_URL = "https://pokeapi.co/api/v2"

# --- 1. Get first 151 Pokémon ---
pokemon_data = []
for i in range(1, 152):  # Gen 1 only
    r = requests.get(f"{BASE_URL}/pokemon/{i}").json()
    name = r["name"].capitalize()

    types = [t["type"]["name"].capitalize() for t in r["types"]]
    type1 = types[0]
    type2 = types[1] if len(types) > 1 else ""

    pokemon_data.append([name, type1, type2])

# Save pokemon.csv
with open("pokemon.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "type1", "type2"])
    writer.writerows(pokemon_data)

# --- 2. Collect moves + learnsets ---
moves_set = set()
learnset_data = []

for i in range(1, 152):
    r = requests.get(f"{BASE_URL}/pokemon/{i}").json()
    name = r["name"].capitalize()

    for move_entry in r["moves"]:
        move_name = move_entry["move"]["name"].replace("-", " ").title()
        move_url = move_entry["move"]["url"]

        # Fetch move details (type)
        move_info = requests.get(move_url).json()
        move_type = move_info["type"]["name"].capitalize()

        moves_set.add((move_name, move_type))
        learnset_data.append([name, move_name])

# Save moves.csv
with open("moves.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "type"])
    writer.writerows(list(moves_set))

# Save learnset.csv
with open("learnset.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["pokemon", "move"])
    writer.writerows(learnset_data)
