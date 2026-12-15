"""An example module — replace it with your own project code.

It shows the pattern used in the assignments: small functions that are easy
to test, plus a main block so you can also run the file as a program:

    python code/project.py
"""
import streamlit as st
import pandas as pd
import seaborn as sns

@st.cache_data(ttl=3600)
def create_table(url):
    if url.endswith('.html'):
        df = pd.read_html(url)
        return df[0]
    if url.endswith('.csv'):
        df = pd.read_csv(url)
        return df

def clean_salary(salary_str):
    if isinstance(salary_str, str):
        return int(salary_str.replace("$", "").replace(",", ""))
    return salary_str
#Makes salary values in cells readable
def read_salary(salary):
    return f"${salary / 1_000_000:,.2f}M"

def merge_tables(table1, table2):
    return pd.merge(table1, table2, left_on="Player", right_on="Player", how="inner")

#Extracting datatables from sources
prg_df = create_table("https://www.basketball-reference.com/leagues/NBA_2027_per_game.html")
print(prg_df.head(10))

contract_df = create_table("https://www.basketball-reference.com/contracts/players.html")
print(contract_df.head(10))

birth_df = create_table("nba-players-2026.csv")
print(birth_df.info())

allstar_df = create_table("https://www.basketball-reference.com/awards/all_star_by_player.html")
print(allstar_df.head(10))

total_df = create_table("https://www.basketball-reference.com/leagues/NBA_2027_totals.html")
print(total_df.head(10))

rapm_df = create_table("timedecay-rapm-2026-12-13-6-all.csv")
print(rapm_df.info())
rapm_df.rename(columns={"player": "Player"}, inplace=True)

allstar_df.rename(columns={"Tot": "Allstar_selections"}, inplace=True)

birth_df.rename(columns={"name": "Player"}, inplace=True)
state_df = birth_df[["Player","birth_place"]]
state_df["birth_place"] = state_df["birth_place"].str.split(",").str[1].str.strip()
print(state_df.head(10))
# Engineering name columns to match across all dataframes for merging
contract_df.columns = ["Rank","Player","Tm","2026-2027", "2027-2028", "2028-2029", "2029-2030", "2030-2031", "2031-2032", "Guaranteed"]

print(prg_df.info())
print(contract_df.info())
print(state_df.info())

#Merging all the tables together to create a final dataframe that contains all the information I need to display

merge_df = merge_tables(prg_df, contract_df)
merge_df = merge_tables(merge_df, state_df)
merge_df = merge_tables(merge_df, rapm_df)
merge_df = pd.merge(merge_df, allstar_df, left_on="Player", right_on="Player", how="left")
merge_df["Allstar_selections"] = merge_df["Allstar_selections"].fillna(0).astype(int)
print(merge_df.head(20))

display_df = merge_df[["Player", "Team", "Pos", "G", "PTS", "TRB", "AST", "2026-2027", "birth_place", "Allstar_selections", "RAPM"]]
display_df.rename(columns={"2026-2027": "Salary", "PTS": "PPG", "birth_place": "State"}, inplace=True)

#Tranforming the strings in the salary column to integers 
display_df["Salary"] = display_df["Salary"].apply(clean_salary)
print(display_df.head(20))

state_search_tab, overview_tab = st.tabs(["State Search", "Overview"])

with state_search_tab:
    st.title("Which State Produces the Best Hoopers In America?")

    options = display_df["State"].dropna().unique()
    options = options.tolist()

    #Making sure users's options only include American states
    options = [item for item in options if len(item) <= 2]
    options = [item for item in options if item not in ["ON", "PQ"]]
    print(options)

    overview_df = display_df.copy()
    state_option = st.selectbox("Select a State", options)
    sort_option = st.selectbox(
        "Sort By",
        ["PPG", "AST", "TRB", "Salary", "RAPM", "Allstar_selections"],
    )

    if state_option:
        display_df = display_df[display_df["State"] == state_option].reset_index(drop=True)
        display_df = display_df.sort_values(
            by=sort_option,
            ascending=False,
        ).reset_index(drop=True)
        pt_avg, salary_avg, nba_count, allstar_count, = st.columns(4)
        pt_avg.metric("Average PPG", round(display_df["PPG"].mean(), 1))
        salary_avg.metric("Average Salary", read_salary(display_df["Salary"].mean()))
        nba_count.metric("# of NBA Players", display_df.shape[0])
        allstar_count.metric("# of All-Stars Selections", display_df["Allstar_selections"].sum())
        st.write(f"Players from {state_option}:")
        st.dataframe(
            display_df.style.format(
                {
                    "Salary": read_salary,
                    "PPG": "{:.1f}",
                    "TRB": "{:.1f}",
                    "AST": "{:.1f}",
                    "RAPM": "{:.1f}",
                    "G": "{:.1f}"
                }
            )
        )

with overview_tab:
    st.write("State Overview")
    sort_horizontal = st.selectbox(
        "Sort Values",
        ["Allstar_selections", "PPG", "Salary"],
    )
    mask = (overview_df["State"].str.len() <= 2) & (~overview_df["State"].isin(["ON", "PQ"]))
    overview_df = overview_df[mask]
    pivot_state = overview_df.pivot_table(
        index="State",
        values=["Allstar_selections", "Salary", "PPG"],
        aggfunc={
            "Allstar_selections": "count",
            "Salary": "mean",
            "PPG": "mean",
        },
    ).T
    pivot_state = pivot_state.sort_values(
        by=sort_horizontal,
        axis=1,
        ascending=False,
    )

    pivot_style = pivot_state.style.format(
        read_salary,
        subset=pd.IndexSlice["Salary", :],
    ).format(
        "{:.1f}",
        subset=pd.IndexSlice["PPG", :],
    ).format(
        "{:.0f}",
        subset=pd.IndexSlice["Allstar_selections", :],
    )
    st.dataframe(pivot_style)

    state_order = overview_df["State"].value_counts().index
    player_plot = sns.countplot(
        data=overview_df,
        y="State",
        order=state_order,
    )
    player_plot.set_title("Number of NBA Players by State")
    player_plot.figure.set_size_inches(10, max(6, 0.35 * len(state_order)))
    player_plot.figure.tight_layout()
    st.pyplot(player_plot.figure)


