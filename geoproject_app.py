import streamlit as st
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

# Load CSV
df = pd.read_csv("ranking.csv", delimiter=";", skipfooter=5, engine="python")

# Prepare options
all_topics = list(df.columns)
all_countries = set()
for col in df.columns:
    for cell in df[col]:
        _, ctry = split_rank_country(cell)
        if ctry:
            all_countries.add(ctry)
all_countries = sorted(all_countries)

st.title("GeoHunter Optimizer")

# Set a light green background color
st.markdown(
    """
    <style>
    body, .stApp {
        background-color: #e6f9e6;
    }
    header[data-testid="stHeader"] {
        background-color: #e6f9e6;
    }
    .st-emotion-cache-18ni7ap, .st-emotion-cache-1avcm0n {
        background-color: #e6f9e6 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

topics = st.multiselect(
    "Select up to 8 topics:",
    options=all_topics,
    default=all_topics[:8],
    max_selections=8
)

countries = st.multiselect(
    "Select up to 9 countries:",
    options=all_countries,
    default=all_countries[:9],
    max_selections=9
)

if st.button("Calculate"):
    if len(topics) == 0 or len(countries) < len(topics) + 1:
        st.error("Please select at least one topic and at least one more country than topics.")
    else:
        # Build ranks matrix
        ranks = {country: {} for country in countries}
        for topic in topics:
            for country in countries:
                rank_found = None
                for cell in df[topic]:
                    rank, ctry = split_rank_country(cell)
                    if ctry and ctry.lower() == country.lower():
                        rank_found = rank
                        break
                ranks[country][topic] = rank_found if rank_found is not None else 100

        best_assignment = None
        best_total = None
        best_countries = None

        for selected_countries in itertools.combinations(countries, len(topics)):
            for topic_perm in itertools.permutations(topics, len(selected_countries)):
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
                if valid and len(used_topics) == len(topics):
                    if best_total is None or total < best_total:
                        best_total = total
                        best_assignment = assignment
                        best_countries = set(selected_countries)

        if best_assignment:
            st.success("Optimal assignment found!")
            st.write("### Assignment")
            for country, topic, rank in best_assignment:
                st.write(f"**{country}**: score is **{rank}** for topic '**{topic}**'")
            st.write(f"**Total score:** {best_total}")
            unused = set(countries) - best_countries
            if unused:
                st.write(f"**Unused country:** {', '.join(unused)}")
        else:
            st.error("No valid assignment found for the selected countries and topics.")