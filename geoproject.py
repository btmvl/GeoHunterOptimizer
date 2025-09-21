import pandas as pd
import itertools

def split_rank_country(value):
    if pd.isna(value):
        return (None, None)
    try:
        rank, country = value.split(". ", 1)
        return int(rank), country
    except:
        return (None, value)

# Lees de CSV in, sla de laatste 5 rijen over (die zijn geen data)
df = pd.read_csv("ranking.csv", delimiter=";", skipfooter=5, engine="python")

# Vraag gebruiker om maximaal 8 topics, gescheiden door komma's
print("Beschikbare topics zijn:")
print(", ".join(df.columns))
topics_input = input("Voer maximaal 8 topics in, gescheiden door komma's: ").strip()
topics = [t.strip() for t in topics_input.split(",") if t.strip() in df.columns][:8]

if not topics:
    print("Geen geldige topics ingevoerd. Programma stopt.")
    exit()

# Vraag gebruiker om maximaal 9 landen, gescheiden door komma's
countries_input = input("Voer maximaal 9 landen in, gescheiden door komma's: ").strip()
countries = [c.strip() for c in countries_input.split(",") if c.strip()][:9]

if len(countries) < len(topics) + 1:
    print("Je moet minstens 1 land meer invoeren dan het aantal topics.")
    exit()

# Maak een matrix van ranks: ranks[country][topic] = rank (of None)
ranks = {country: {} for country in countries}
for topic in topics:
    for country in countries:
        rank_found = None
        for cell in df[topic]:
            rank, ctry = split_rank_country(cell)
            if ctry and ctry.lower() == country.lower():
                rank_found = rank
                break
        ranks[country][topic] = rank_found

best_assignment = None
best_total = None
best_countries = None

from itertools import combinations, permutations

# Voor elke combinatie van 8 landen uit de 9
for selected_countries in combinations(countries, len(topics)):
    # Voor elke permutatie van topics over deze landen
    for topic_perm in permutations(topics, len(selected_countries)):
        total = 0
        valid = True
        assignment = []
        used_topics = set()
        for i, country in enumerate(selected_countries):
            topic = topic_perm[i]
            rank = ranks[country][topic]
            if rank is None:
                valid = False
                break
            total += rank
            assignment.append((country, topic, rank))
            used_topics.add(topic)
        # Check dat alle topics gebruikt zijn
        if valid and len(used_topics) == len(topics):
            if best_total is None or total < best_total:
                best_total = total
                best_assignment = assignment
                best_countries = set(selected_countries)

# Print resultaten
if best_assignment:
    for country, topic, rank in best_assignment:
        print(f"{country}: beste score is {rank} voor topic '{topic}'")
    print(f"Totaalscore (som van ranks): {best_total}")
    unused = set(countries) - best_countries
    if unused:
        print(f"Niet gebruikte land: {', '.join(unused)}")
else:
    print("Geen geldige toewijzing gevonden voor de opgegeven landen en topics.")