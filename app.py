import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import pandas as pd
import json
import requests


st.title("PhonePe Transaction Insights Dashboard")
st.markdown("Interactive dashboard for analyzing digital payment trends across India.")

selected_year, selected_state = 'NaN','NaN'

r = st.sidebar.radio('Navigation',['Intro','Home','Decoding Transaction Dynamics on PhonePe','Device Dominance and User Engagement Analysis',
                                   'Insurance Penetration and Growth Potential Analysis','Transaction Analysis for Market Expansion',
                                   'User Engagement and Growth Strategy'])


st.sidebar.markdown("---")
st.sidebar.write("Current Filters")
st.sidebar.write(f"Year: {selected_year}")
st.sidebar.write(f"State: {selected_state}")


# Global Filters
selected_year = st.sidebar.selectbox(
    "Select Year",
    [2018, 2019, 2020, 2021, 2022, 2023, 2024]
)

selected_state = st.sidebar.selectbox(
    "Select State",
    ["All India","Karnataka","Tamil Nadu","Maharashtra","Kerala","Delhi"]
)


clr = st.sidebar.color_picker('Pic any color: ','#BC7ED1')
if clr:
    st.sidebar.write(clr)
    st.markdown(
        f"""
        <style>
                
        .stApp {{
            background-color: #4B4A4A;
        }}

        [data-testid="stSidebar"] {{
            background-color: {clr};
        }}
        </style>
        """,
        unsafe_allow_html=True
    )


st.title("PhonePe Data Analysis and Visualization")

# ----------------- INTRO PAGE -----------------
if r == 'Intro':
    st.header("About PhonePe and PhonePe Dataset")
    st.write("""
    PhonePe is one of the leading digital payments and financial services company providing Payment, Recharge 
    and Insurance options for its customer base across all states in India.
    
    We are presented with a dataset for Transaction, User, Insurance across State, Year, Quarter, District and other Parameters. 
    We are also presented with Aggrigate, Map and Top data for Transaction, User, Insurance data.
    """)

# ----------------- HOME PAGE -----------------
elif r == 'Home':
    st.header("A Streamlit App for Exploring Existing Trends in the Dataset")
    st.write("""
    In this project we are about to Extract and Analyse data from PhonePe database using Python and an SQLite database. 
    The Data Analysis provides visualizations for Transaction, User and Insurance across States, Districts, Year, Quater and other parameters.
    """)


    # Function to clean state names to match GeoJSON format
    def clean_state_name(state):
        # First, apply general cleaning: replace hyphens with spaces
        state = state.replace('-', ' ')
        # Convert all '&' to 'and' initially for consistent title casing
        state = state.replace('&', 'and')

        # Apply custom title casing, keeping 'and' lowercase
        state_parts = state.split()
        cleaned_parts = []
        for part in state_parts:
            if part.lower() == 'and':
                cleaned_parts.append('and') # Keep 'and' lowercase
            else:
                cleaned_parts.append(part.title()) # Title case other parts
        state = ' '.join(cleaned_parts) # Reconstruct the state name

        # Now, apply specific overrides to match GeoJSON exactly if they exist
        # This handles states that require '&' in their GeoJSON name, or other specific formats
        specific_geo_match = {
            'Andaman and Nicobar Islands': 'Andaman & Nicobar',
            'Jammu and Kashmir': 'Jammu & Kashmir',
            'Dadra & Nagar Haveli and Daman and Diu': 'Dadra and Nagar Haveli and Daman and Diu',
            'Ladakh': 'Ladakh' # Ensure correct spelling if it was 'Laddakh'
        }

        # Use .get() to return the corrected state name if a specific match is found,
        # otherwise return the generally cleaned state name.
        return specific_geo_match.get(state, state)


    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, sum(Transaction_count) as Total_Transaction_Count, sum(Transaction_amount) as Total_Transaction_Amount
    FROM Agg_Trans GROUP BY  State ORDER BY State ASC;"""

    df1 = pd.read_sql_query(query, conn)

    # Apply the cleaning function to the 'State' column of df1
    df1['State'] = df1['State'].apply(clean_state_name)

    query = """SELECT State, sum(User_count) as Total_User_Count
    FROM Agg_user GROUP BY State ORDER BY State ASC;"""

    df2 = pd.read_sql_query(query, conn)
    # Apply the cleaning function to the 'State' column of df2
    df2['State'] = df2['State'].apply(clean_state_name)

    query = """SELECT State, sum(Insurance_count) as Total_Insurance_Count, sum(Insurance_amount) as Total_Insurance_Amount
    FROM Agg_insurance GROUP BY State ORDER BY State ASC;"""

    df3 = pd.read_sql_query(query, conn)
    # Apply the cleaning function to the 'State' column of df3
    df3['State'] = df3['State'].apply(clean_state_name)

    conn.close()

    # Merge df1, df2, and df3
    merged_df = pd.merge(df1, df2, on='State', how='left')
    merged_df = pd.merge(merged_df, df3, on='State', how='left')

    # Fetch the GeoJSON content
    geojso_url = "https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson"
    response = requests.get(geojso_url)
    geojso_data = json.loads(response.text)

    # Create the choropleth map
    fig = px.choropleth(
        merged_df, 
        geojson=geojso_data,
        featureidkey='properties.ST_NM',
        locations='State',
        height=1500,
        width=1000,
        color='Total_Transaction_Amount',
        hover_name='State',
        hover_data=['Total_Transaction_Count', 'Total_Transaction_Amount', 'Total_User_Count', 'Total_Insurance_Count', 'Total_Insurance_Amount'],
        color_continuous_scale='Viridis',
        title='India PhonePe Transaction, User, and Insurance Analysis by State'
    )

    fig.update_geos(fitbounds="locations", visible=False)

    st.plotly_chart(fig, use_container_width=True)

    st.info("Please Use Fullscreen mode for deeper analysis.")



# ----------------- OPRATION PAGE -----------------
elif r == 'Decoding Transaction Dynamics on PhonePe':
    st.header("Transaction Visualization")
    st.info("Analysis and Visualizations of Transaction between Years 2018 -2024 will be shown here." \
    " Database used is Aggregate Transaction:")
    st.subheader("1: Analysing Transaction Amount Over the Years for each State")
#-----------------------------------------------------------------------------------------------------------------------------------
    # 1. Database Connection & Query
    conn = sqlite3.connect('PhonePe_database.sqlite')

    if selected_state == "All India":

        query = """
        SELECT State, Year, SUM(Transaction_amount) as Total_Amount
        FROM Agg_Trans
        WHERE Year = ?
        GROUP BY State, Year
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year,)
        )

    else:

        query = """
        SELECT State, Year, SUM(Transaction_amount) as Total_Amount
        FROM Agg_Trans
        WHERE Year = ?
        AND State = ?
        GROUP BY State, Year
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year, selected_state)
        )

    conn.close()
    # 2. Create Plotly Figure
    fig = px.line(
        df, 
        x="Year", 
        y="Total_Amount", 
        facet_col="State",       
        facet_col_wrap=9,        # Adjusted for better visibility on web screens
        markers=True,
        height=1000,
        width=1500,             
        title=f"Transaction Trends Analysis ({selected_year})",
        labels={"Total_Amount": "Amount", "Year": "Year"}
    )

    # 3. Clean up titles
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    fig.update_yaxes(matches=None)

    # 4. Display in Streamlit
    st.plotly_chart(fig, use_container_width=True)

    st.info("""   
            Insight:          We want to see how the Transaction amount is distributed in each state over the years.

            Key Findings:     We can see that the Total Transaction varies depending on the state.\
            
                              All the states except for Chandigarh, Manipur follow normal growth pattern.
            
            Recommendations:  The anomlies are found in Chandigarh & Manipur over the year 2023 and 2024, as the Transaction volume drops significantly in 2023 then proceede to stabalize moderately in 2024.  """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("2: Top 15 States by Total Transaction Count")


    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, sum(Transaction_count) as Total_Count
    FROM Agg_Trans group by State order by Total_Count desc limit 15"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    fig = px.bar(df, x='Total_Count', y='State', orientation='h', title='Top 15 States[2018 - 2024]')

    # This forces the highest values to the top
    fig.update_layout(yaxis={'categoryorder':'total ascending'})

    st.plotly_chart(fig, use_container_width=True)

    st.info("""   
            Insight:          We want to see how many transaction are coming from each state. \
            
                              We are restricting to plot the top 15 states to find the largest contributers.
            
            Key Findings:     We can see States like Maharashtra, Karnataka, Telangana, Andhra Pradesh, Uttar Pradesh and Rajastan appears to be the top tier contributers with more the 15 Billion Transaction count.\
            
                              States such as Madhya Pradesh, Bihar, West Bengal, Odisha, Delhi, Tamil Nadu, Haryana and Gujarat appears to be in the middle tier with more than 5 Billion Transaction Count.
            
            Recommendations:  We can see that the top 3 states cummulatively has over 89 Billion Transaction count. \
                              These 3 states show the most growth in Transaction, so recommend more aggressive payment to rewards offers to push more users from middle tier and below states.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("3: Analysing Transaction Total Over Each Quarter")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT Year, Quarter, sum(Transaction_amount) as Total_Amount 
    FROM Agg_Trans group by Year, Quarter order by Year, Quarter ASC """

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    # 1. Get the list of unique years in your data
    years = df['Year'].unique()
    n_years = len(years)

    # 2. Create a grid of subplots (e.g., 1 row per year, or a 2x3 grid)
    # We calculate rows/cols dynamically based on the number of years
    cols = 4
    rows = (n_years // cols) + (n_years % cols > 0)

    fig, axes = plt.subplots(rows, cols, figsize=(15, 5 * rows))
    axes = axes.flatten()  # Flatten to easily iterate if it's a 2D array

    # 3. Loop through each year and create a pie chart
    for i, year in enumerate(years):
        # Filter data for the specific year
        year_data = df[df['Year'] == year]
        
        # Create the pie chart on the specific subplot axis
        axes[i].pie(
            year_data['Total_Amount'], 
            labels=[f"Q{q}" for q in year_data['Quarter']], 
            autopct='%1.1f%%', 
            startangle=140,
            colors=sns.color_palette("pastel")
        )
        axes[i].set_title(f'Transaction Distribution: {year}', fontsize=14)

    # 4. Hide any empty subplots
    for j in range(i + 1, len(axes)):
        axes[j].axis('off')

    plt.tight_layout()
    st.pyplot(fig)

    st.info("""  
            Insight:          We want to see how transaction amount in each quarter over each year.

            Key Findings:     We can see Transactions getting a bigger percentage towards the end of each finiancial year.\
            
                              We see a common trend of Q1 being the lowest then Q2, Q3 where most of the transaction amount start to get bigger with Q4 being where most of the transactions accumulate. 
            
            Recommendations:  We can see the distribution of Transactions consistently being low in the first Finiancial quarter. \
            
                              Recommend giving more incentives to business owners to improve the digital transactions made during the month of july, august and september.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("4: Comparison: Top 50 vs Bottom 50 Transactions")


    conn = sqlite3.connect('PhonePe_database.sqlite')
    query = """SELECT State, Year, Transaction_amount FROM Agg_Trans 
    order by Transaction_amount desc limit 50"""

    df1 = pd.read_sql_query(query, conn)

    query = """SELECT State, Year, Quarter, Transaction_amount FROM Agg_Trans 
    order by Transaction_amount ASC limit 50"""

    df2 = pd.read_sql_query(query, conn)

    conn.close()
    

    # Set the style
    sns.set_theme(style="whitegrid")

    # 1. Create a figure with 2 subplots (1 row, 2 columns)
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))

    # 2. Left Chart: Top 50 Transaction Amounts
    sns.barplot(ax=axes[0], data=df1, x='Transaction_amount', y='State', hue='Year', palette='rocket')
    axes[0].set_title('Top 50 Transaction Amounts', fontsize=16)
    axes[0].set_xlabel('Amount')

    # 3. Right Chart: Bottom 50 Transaction Amounts
    sns.barplot(ax=axes[1], data=df2, x='Transaction_amount', y='State', hue='Year', palette='viridis')
    axes[1].set_title('Bottom 50 Transaction Amounts', fontsize=16)
    axes[1].set_xlabel('Amount')

    # Adjust layout to prevent overlapping
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.info("""  
            Insight:          We want to observe where the Top 50 Transaction amounts and Bottom 50 Transactions are distributed.

            Key Findings:     We can see that the Top tier cities dominate the with higer amount transactions and that to in recent years which shows that people are comfortable choosing Phonepe to do bigger transactions.\

                              As for the Bottom 50 Transactions, Lakshadweep is a remote island with low population so it not much of a surprise to see clustered low amounts over the years.\
            
                              As for the other 5 states, looking at the year they all are remote places either hill regions or island where people have just started digital transactions.
            
            Recommendations:  We can observe that the remote states where the native people were more comfortable using hard cash are now opting to go for digital transactions. \
            
                              Recommend more outreach to business owners in remote states so that eveyday transactions can be converted into digital ones.    """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("5: Deep Dive: Analysis of Bottom 250 Transaction Counts")


    # Analysing Each Transaction Type Vs Total Count across year & Transaction Type Vs Total Amount

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT Year, Transaction_type, Transaction_count as Total_Count, Transaction_amount as Total_Amount
    FROM Agg_Trans GROUP BY Year, Transaction_type ORDER BY Year ASC"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    # Create faceted plots where each Transaction Type gets its own subplot
    fig = px.line(df, 
                x='Year', 
                y='Total_Count', 
                color='Transaction_type',
                facet_col='Transaction_type', 
                facet_col_wrap=3, # Arranges plots in rows of 3
                markers=True,
                title='Individual Growth Trends by Transaction Type',
                labels={'Total_Count': 'Transaction Count', 'Year': 'Year'},
                template='plotly_white')

    # IMPORTANT: This allows each subplot to have its own unique Y-axis scale
    fig.update_yaxes(matches=None, showticklabels=True)

    # Clean up subplot titles (removes "Transaction_type=")
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    st.plotly_chart(fig, use_container_width=True)

    # Create faceted plots where each Transaction Type gets its own subplot
    fig = px.line(df, 
                x='Year', 
                y='Total_Amount', 
                color='Transaction_type',
                facet_col='Transaction_type', 
                facet_col_wrap=3, # Arranges plots in rows of 3
                markers=True,
                title='Individual Growth Trends by Transaction Type',
                labels={'Total_Amount': 'Transaction Amount', 'Year': 'Year'},
                template='plotly_white')

    # IMPORTANT: This allows each subplot to have its own unique Y-axis scale
    fig.update_yaxes(matches=None, showticklabels=True)

    # Clean up subplot titles (removes "Transaction_type=")
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want see what type of transactions dominate in terms of Transaction Count and Transaction amount over the years.

            Key Findings:     We can see all type of transaction follow a similar growth trend over the years.\
            
                              Merchent Payments and Peer to peer payments are 2 types with the most transaction count as well as Transaction amount.
            
            Recommendations:  Recommend more schemes/ offers to boost up Transactions on Finiancial services and Recharge& Bill payments.    """)


#-----------------------------------------------------------------------------------------------------------------------------------    
elif r == 'Device Dominance and User Engagement Analysis':
    st.header("User Devices Visualization")
    st.info("Analysis and Visualizations of User Devises between Years 2018 -2022 will be shown here." \
    " Database used is Aggregate User:")
    st.subheader("1: Analysing User Devices Brand Vs User Devices Count")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    if selected_state == "All India":

        query = """
        SELECT UserBrand_type, SUM(User_count) as Total_User_Count
        FROM Agg_user
        WHERE Year = ?
        GROUP BY UserBrand_type
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year,)
        )

    else:

        query = """
        SELECT UserBrand_type, SUM(User_count) as Total_User_Count
        FROM Agg_user
        WHERE Year = ?
        AND State = ?
        GROUP BY UserBrand_type
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year, selected_state)
        )   

    conn.close()

    # Create the pie chart
    fig = px.pie(
        df, 
        values='Total_User_Count', 
        names='UserBrand_type', 
        title=f'Market Share by Mobile Brand ({selected_year})',
        hole=0.3,  # Optional: makes it a donut chart for a modern look
        color_discrete_sequence=px.colors.sequential.RdBu
    )

    # Show percentages and labels on the slices
    fig.update_traces(textposition='inside', textinfo='percent+label')

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see what type of user brands are used and How many people use each device brand.

            Key Findings:     We can see Xiaomi is the dominant brand used by PhonePe Users. \
            
                              The other prominantly used user brands are Samsung, Vivo and Oppo. These 4 Brands are used to by 70% of the user base.
            
            Recommendations:  We can see few brands that are budget friendly like Gionee which means users from all financial class are transaction. \
            
                              So recommend extensive software support for low budget phones as well.   """)

#----------------------------------------------------------------------------------------------------------------------------------- 

    st.subheader("2: Total User Count Across States")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, sum(User_count) as Total_Interactions
    FROM Agg_user GROUP BY State"""

    df = pd.read_sql_query(query, conn)

    conn.close()
      
    # 1. Sort the data to ensure descending order
    df = df.sort_values('Total_Interactions', ascending=True)

    # 2. Create the horizontal bar chart
    fig = px.bar(
        df, 
        x='Total_Interactions', 
        y='State', 
        orientation='h', 
        title='Total User Count across States',
        color='Total_Interactions',
        color_continuous_scale='Viridis',
        labels={'Total_Interactions': 'User Count', 'State': 'State'},
        height=800  # Adjust height based on the number of states
    )

    # 3. Add data labels for quick reading
    fig.update_traces(texttemplate='%{x:.2s}', textposition='outside')
    #fig.update_layout(yaxis={'categoryorder':'total ascending'})

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see total registered users in each state.

            Key Findings:     We can see Maharashtra dominates the User Count over any other states. We can consider Maharashtra, Utter Pradesh, karnataka as Top tier states as they have more than 250 Million users.\
            
                              States from Andra pradesh to Odisha can be considered as Middle tier states as they have more than 100 Million users and less than 250 Million users.
            
            Recommendations:  As for the rest of the states there is room to grow the user base. \
                              State specific trageted campaign is recommended to boost more user to register.    """)

#----------------------------------------------------------------------------------------------------------------------------------- 

    st.subheader("3: Analysing User Brand vs User Count across each state")


    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, UserBrand_type, sum(User_Count) as Total_Count FROM Agg_user GROUP BY State, UserBrand_type"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go

    # 1. Get unique states and define grid (4 columns)
    states = df['State'].unique()
    cols = 9
    rows = (len(states) // cols) + (1 if len(states) % cols > 0 else 0)

    # 2. Create the subplot structure
    fig = make_subplots(
        rows=rows, cols=cols, 
        specs=[[{'type': 'domain'}] * cols] * rows,
        subplot_titles=states
    )

    # 3. Add a donut chart for each state
    for i, state in enumerate(states):
        state_df = df[df['State'] == state]
        row = (i // cols) + 1
        col = (i % cols) + 1
        
        fig.add_trace(
            go.Pie(
                labels=state_df['UserBrand_type'], 
                values=state_df['Total_Count'], 
                name=state,
                hole=0.15,           # This creates the donut hole
                textinfo='none',    # Keeps the UI clean; rely on hover
                hoverinfo='label+value+percent'
            ),
            row=row, col=col
        )

    # 4. Finalise Layout
    fig.update_layout(
        height=250 * rows,  # Adjust height based on number of rows
        width=1800,
        title_text="Mobile Brand Market Share per State",
        showlegend=True     # Shows the brand names on the side
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see user device types used across each state.

            Key Findings:     We can see that Xiaomi, Samsung , Vivo are the most used brands across all the state.\
            
                              The next set of user devices used are Oppo, Realme and Other brands. Rest of the brands including apple are in minorty in every state.
            
            Recommendations:  We can see Xiaomi, Samsung and Vivo dominate in all States. so recommend having good integrated brand support for new devices.   """)

#----------------------------------------------------------------------------------------------------------------------------------- 

    st.subheader("4: Analysing User Count over Each Quarter ")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT Year, Quarter, sum(User_count) as Total_User_Count FROM Agg_user group by Year, Quarter"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    # 1. Ensure data is sorted chronologically
    df = df.sort_values(['Year', 'Quarter'])

    # 2. Create the plot
    fig = px.bar(
        df, 
        x='Year', 
        y='Total_User_Count', 
        color='Quarter',
        barmode='group',  # 'group' for side-by-side, 'stack' for total height
        title='Total User Count Growth by Year and Quarter',
        labels={'Total_User_Count': 'User Count', 'Year': 'Year'},
        color_continuous_scale=px.colors.sequential.Viridis
    )

    # 3. Force X-axis to show every year clearly
    fig.update_layout(xaxis_type='category', bargap=0.2)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see How the growth trend is in each quarter for Total user count across the year.

            Key Findings:     We can observe that over each quarter the user count grows about 15-40% and the Growth seems to be stable throughout the years.   \
                  
                              We are getting vizualiztion only up to 2022 becoz our dataset is inconsistent from 2022. 
            
            Recommendations:  Recommend a user growth info menu to track each user's engagement statistics where the user can track their info.     """)

#----------------------------------------------------------------------------------------------------------------------------------- 

    st.subheader("5: Analysing User Count In the 2021 over states")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Year, sum(User_count) as Total_Count FROM Agg_user WHERE Year = 2021 GROUP BY State ORDER BY Total_Count ASC"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    # 1. Create the horizontal bar chart
    fig = px.bar(
        df, 
        x='Total_Count', 
        y='State', 
        orientation='h', 
        title='Total User Count by State in 2021',
        color='Total_Count',
        color_continuous_scale='Blues',
        labels={'Total_Count': 'User Count', 'State': 'State'},
        height=800
    )

    # 2. Add data labels at the end of the bars
    fig.update_traces(texttemplate='%{x:.2s}', textposition='outside')

    # 3. Final layout clean-up
    fig.update_layout(
        xaxis_title="Total User Count",
        yaxis_title="State",
        coloraxis_showscale=False  # Hides the color bar for a cleaner look
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see the year 2021 Total User registeration stats across every state.

            Key Findings:     We can see over a 100 million user registerations in each of the top 3 states Maharashtra, Uttar Pradesh, Karnataka.\
            
                              We can see that the states from Andra Pradesh to Bihar have around 80 million to 60 million in each state. 
            
            Recommendations:  States from Delhi to Uttarakhand have around 40 million to 10 million, which is under performing and can have some boost in thier number of registered users. \
            
                              Recommend focused ads which can be state specific to promote more user registerations   """)

#-----------------------------------------------------------------------------------------------------------------------------------

elif r == 'Insurance Penetration and Growth Potential Analysis':
    st.header("Insurance Visualization")
    st.info("Analysis and Visualizations of Insurance between Years 2020 -2024 will be shown here." \
    " Database used is Aggregate Insurance:")

    st.subheader(f"Insurance Analysis ({selected_year})")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    if selected_state == "All India":

        query = """
        SELECT State, SUM(Insurance_count) as Total_Count
        FROM Agg_insurance
        WHERE Year = ?
        GROUP BY State
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year,)
        )

    else:

        query = """
        SELECT State, SUM(Insurance_count) as Total_Count
        FROM Agg_insurance
        WHERE Year = ?
        AND State = ?
        GROUP BY State
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year, selected_state)
        )
    conn.close()
    
    # 1. Sort the data to show the highest insurance counts at the top
    df = df.sort_values('Total_Count', ascending=True)

    # 2. Create the horizontal bar chart
    fig = px.bar(
        df, 
        x='Total_Count', 
        y='State', 
        orientation='h', 
        title='Total Insurance Policies Across States',
        color='Total_Count',
        color_continuous_scale='Plasma',
        labels={'Total_Count': 'Insurance Count', 'State': 'State'},
        height=800
    )

    # 3. Add data labels to see exact counts at the end of each bar
    fig.update_traces(texttemplate='%{x:.2s}', textposition='outside')

    # 4. Clean up layout
    fig.update_layout(yaxis={'categoryorder':'total ascending'}, showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see how many Insurance policies are registered in each state.

            Key Findings:     We can see the highest Insurance policy count is from Karnataka and Maharastra which is 2 million and 1.8 million.\
            
                              The First tier of States are Tamil Nadu to kerala which has aorund 1.2 million to 800 thousand Insureance policies registered. \
            
                              The Second tier states are Andra Pradesh to Madhya Pradesh with each having around 700 k to 490 k Insurance count. 
            
            Recommendations:  The Third tier states from Odisha to Arunachal Pradesh are having Insurance count range from 320k to 10k. \
            
                              The rest of the states are outliers where people have less outreach on digital insurance mediums. \
            
                              Need more outreach for all the states in Third tier and below.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("2: Analysing Insurance Amount over Each state")

        
    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Year, sum(Insurance_amount) as Total_Amount
    FROM Agg_insurance GROUP BY State, Year"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    import plotly.express as px

    # 1. Create the faceted bar chart
    fig = px.bar(
        df, 
        x='Year', 
        y='Total_Amount', 
        facet_col='State',       # Creates a mini-chart for each state
        facet_col_wrap=9,        # 5 states per row
        color='Year',            # Colors bars by year to see growth easily
        title='Yearly Insurance Amount Trends by State',
        labels={'Total_Amount': 'Amount (₹)', 'Year': 'Year'},
        height=1000,
        width=1600
    )

    # 2. Clean up titles (removes "State=" from headers)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    # 3. Make Y-axes independent 
    # Important: This allows you to see trends in smaller states 
    # without them being squashed by giants like Maharashtra.
    fig.update_yaxes(matches=None)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see how the Total Insurance amount trends in each state over the years.

            Key Findings:     We can see that the growth seems to be steady in all states which is a good sign. \
            
                              The Total amount may vary from state to state but we can see atleast 2x growth in many states.\
            
                              We can observe anomalies in 2 states Manipur and Mizoram in the year 2023. \
            
                              As for manipur in year 2023 there was internal crisis that could have affected the growth. \
            
                              As for Mizoram we can see there is no significant growth in year 2022 and 2023.
            
            Recommendations:  Recommend Quarterly outreach to remote States where the growth trends seem stagnent.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("3: Analysing Total Insurance Count across each state")

    
    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Year, sum(Insurance_count) as Total_Count
    FROM Agg_insurance GROUP BY State, Year"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    import plotly.express as px

    # 1. Create the chart
    fig = px.bar(
        df, 
        x='Year', 
        y='Total_Count', 
        facet_col='State',       # One mini-chart per state
        facet_col_wrap=9,        # 5 states per row
        color='Year',            # Visualise growth by year
        title='Insurance Policy Count Growth by State & Year',
        labels={'Total_Count': 'Number of Policies', 'Year': 'Year'},
        height=1000,              # Tall enough to fit all rows
        width=1600
    )

    # 2. Clean up the titles (removes "State=" from headers)
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    # 3. Independent Y-axes
    # Crucial: Small states (like Goa) won't be invisible compared to large ones (like Karnataka)
    fig.update_yaxes(matches=None)

    # 4. Force X-axis to show only the years present
    fig.update_xaxes(type='category')

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see how the Total Insurance Count trends in each state over the years.

            Key Findings:     We can see that the growth seems to be steady in all states with Maharashtra peaking at 555k in 2024.\
            
                              The Total Count varies from state to state but we can see more people choosing to register year after year.\
            
                              We can observe anomalies in 2 states Manipur and Mizoram just like we saw in Total Insurance Amount Trends. \
            
                              As for manipur, lets consider the year 2023 as outlier. As for Mizoram we can see there is very minimal growth in year 2021, 2022 and 2023.
            
            Recommendations:  Recommend Quarterly outreach to States where the growth trends seem stagnent.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("4: Analysing Insurance Count vs Insurance Amount Across Year")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT Year, Quarter, sum(Insurance_count) as Total_Count, sum(Insurance_amount) as Total_Amount
    FROM Agg_insurance GROUP BY Year, Quarter"""

    df = pd.read_sql_query(query, conn)

    conn.close()
    
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    # 1. Prepare a chronological 'Time' column (e.g., '2020-Q1')
    df['Time'] = df['Year'].astype(str) + '-Q' + df['Quarter'].astype(str)
    df = df.sort_values(['Year', 'Quarter'])

    # 2. Create a figure with a secondary y-axis
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 3. Add Insurance Count as Bars (Primary Y-axis)
    fig.add_trace(
        go.Bar(
            x=df['Time'],
            y=df['Total_Count'],
            name="Policy Count",
            marker_color='skyblue',
            opacity=0.7
        ),
        secondary_y=False,
    )

    # 4. Add Insurance Amount as a Line (Secondary Y-axis)
    fig.add_trace(
        go.Scatter(
            x=df['Time'],
            y=df['Total_Amount'],
            name="Total Amount",
            mode='lines+markers',
            line=dict(color='darkred', width=3)
        ),
        secondary_y=True,
    )

    # 5. Finalise Layout
    fig.update_layout(
        title_text="Quarterly Trend: Insurance Count vs. Total Amount",
        xaxis=dict(title="Year-Quarter", type='category'),
        width=1000,
        height=600
    )

    fig.update_yaxes(title_text="<b>Count</b> of Policies", secondary_y=False)
    fig.update_yaxes(title_text="<b>Total Amount</b> (₹)", secondary_y=True)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see Growth Trend in Insurance Count vs Insurance Amount in each Quarter.

            Key Findings:     We can see both the Insurance count and Insurance Amount are showing strong upward growth.\
            
                              We can observe a significant growth from 2021 Q3 to 2022 Q4 and from 2023 Q3 to 2024 Q1.
            
            Recommendations:  We can observe both Insurance Count and Insurance Amount drops significantly in 2024 Q1. \
            
                              Recommend further ananlysis into that period of time to understand the shortfall.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("5: Analysing Insurance amount across each year ")

        
    conn = sqlite3.connect('PhonePe_database.sqlite')
    query = """SELECT Year, sum(Insurance_amount) as Total_Amount
    FROM Agg_insurance GROUP BY Year"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    import plotly.express as px

    fig = px.bar(
        df, 
        x='Year', 
        y='Total_Amount', 
        color='Year', 
        title='Year-on-Year Insurance Premium Volume',
        labels={'Total_Amount': 'Total Amount (₹)', 'Year': 'Year'},
        template="plotly_white"
    )

    # 3. Refine Layout
    fig.update_layout(
        xaxis_type='category',
        showlegend=False,
        yaxis_title="Premium Amount (₹)"
    )

    # 4. Display
    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see how much is the total insurance Amount across each year.

            Key Findings:     We can see that there is a positive growth in the Insurance amount each year.\
            
                              We can see 5X Growth from year 2020 to 2021. In the year 2022 the Insurance growth reaches its peak.
            
            Recommendations:  We can see that the growth slows down in the year 2023, recommend doing a deeper analysis on the year 2023.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

elif r == 'Transaction Analysis for Market Expansion':
    st.header("Transaction Visualization")
    st.info("Analysis and Visualizations of Transaction in Districts between Years 2018 -2024 will be shown here." \
    " Database used is Map Transaction:")

    st.subheader("1: Analysing Transaction amount over each state and district")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    if selected_state == "All India":

        query = """
        SELECT State, Area_map as District_Name,
        SUM(Transaction_amount) as Total_Amount
        FROM Map_Trans
        WHERE Year = ?
        GROUP BY State, Area_map
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year,)
        )

    else:

        query = """
        SELECT State, Area_map as District_Name,
        SUM(Transaction_amount) as Total_Amount
        FROM Map_Trans
        WHERE Year = ?
        AND State = ?
        GROUP BY State, Area_map
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year, selected_state)
        )
    conn.close()

    import plotly.express as px

    # 1. Create the TreeMap
    fig = px.treemap(
        df, 
        path=[px.Constant("India"), 'State', 'District_Name'], # Sets the hierarchy
        values='Total_Amount',
        color='Total_Amount',
        color_continuous_scale='RdBu', # Red-Blue scale for financial intensity
        title=f'Transaction Hierarchy Analysis ({selected_year})'
    )

    # 2. Add labels that show both the name and the total amount
    fig.update_traces(textinfo="label+value")

    # 3. Clean up the layout
    fig.update_layout(margin=dict(t=50, l=25, r=25, b=25), height=800)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see how much transaction amount each district inside every state is distributed.

            Key Findings:     We can see that telangana has the highest Total Transcation amount overall in terms of states.\
            
                              But we can see bengaluru district from karnataka has the highest distribution across all the districts.
            
            Recommendations:  Recommend a sepaerate analysis on Benagaluru district as it has the highest Transaction Amount.   """)

#-----------------------------------------------------------------------------------------------------------------------------------


    st.subheader("2: Analysing Top 50 Transaction Count in each District over the years")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT Year, Area_map as District_Name, sum(Transaction_count) as Total_Amount
    FROM Map_Trans GROUP BY Year, Area_map"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    import plotly.express as px

    # 1. Pivot the data: Rows = Districts, Columns = Years, Values = Counts
    # We filter for the top 50 districts by volume so the chart isn't too long
    top_districts = df.groupby('District_Name')['Total_Amount'].sum().nlargest(50).index
    df1 = df[df['District_Name'].isin(top_districts)]

    pivot_df = df1.pivot(index='District_Name', columns='Year', values='Total_Amount')

    # 2. Create the Heatmap
    fig = px.imshow(
        pivot_df,
        labels=dict(x="Year", y="District Name", color="Transactions"),
        x=pivot_df.columns,
        y=pivot_df.index,
        color_continuous_scale='Greens',
        aspect="auto",
        title="Top 50 Districts: Transaction Count Intensity (Year-on-Year)"
    )

    fig.update_layout(height=1000, width=800)
    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          As we have too many districts to analyse, We are going to see how much total transaction count is across the top 50 districts over the years.

            Key Findings:     We can see Bengaluru urban district peaked in 2024 with 6 Billion, as a district its clearly a outlier.\
            
                              Districts like Pune peaked in 2024 with 3.2 billion transaction and Hydrabad district peaked in 2022 with 2.9 billion transactions.
            
            Recommendations:  We can clearly see there is consistent growth in all districts, but there is a sudden growth in some metro politan districts which needs to be studied with a deeper analysis.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("3: Analysing Transaction Count vs Transaction Amount in the Lowest 15 Districts ")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Area_map as District_Name, sum(Transaction_count) as Total_Count, sum(Transaction_amount) as Total_Amount
    FROM Map_Trans GROUP BY Area_map ORDER BY Total_Count asc LIMIT 15"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    import plotly.express as px

    # Create the interactive bubble chart
    fig = px.scatter(
        df, 
        x="Total_Count", 
        y="Total_Amount",
        size="Total_Amount",       # Larger bubbles for higher money volume
        color="State",             # Color code by State
        hover_name="District_Name", # Show district name on hover
        title="Transaction Count vs Amount: Lowest 15 Districts",
        labels={"Total_Count": "Total Transactions", "Total_Amount": "Total Value (₹)"},
        template="plotly_white"
    )

    # Improve label positioning
    fig.update_traces(textposition='top center')
    fig.update_layout(height=600)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see Transaction count vs Transaction Amount in the lowest 15 districts.

            Key Findings:     We can see districts have a positive corellation between Transaction count and Transaction Amount.\
            
                              Districts like Khanwzawl, Hnahthail, Eastern west khasi hills, Nicobar district are anomalies because they have High Transaction count and medium growth in Transaction Amount.
            
            Recommendations:  Recommend targeted campaings with Businesses who has high customer base in these districts Khanwzawl, Hnahthail, Eastern west khasi hills, Nicobar district to boost the transaction amount.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("4: Analysing Highest Vs Lowest Transaction Amount across district")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Area_map as District_Name, Transaction_amount 
    FROM Map_Trans GROUP BY State, Area_map ORDER BY Transaction_amount DESC limit 100"""

    df1 = pd.read_sql_query(query, conn)

    query = """SELECT State, Area_map as District_Name, Transaction_amount 
    FROM Map_Trans GROUP BY State, Area_map ORDER BY Transaction_amount ASC limit 100"""

    df2 = pd.read_sql_query(query, conn)

    conn.close()

    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    import plotly.express as px

    # 1. Create subplots
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=("Top 100 Districts (Grouped by State)", "Bottom 100 Districts (Grouped by State)"),
        vertical_spacing=0.15
    )

    # 2. Top 100 Plot
    # We use px.scatter to easily generate the color mapping, then extract the traces
    fig_top = px.scatter(df1, x="State", y="Transaction_amount", color="District_Name")
    for trace in fig_top.data:
        trace.showlegend = False # Hide massive legend for 100 districts
        fig.add_trace(trace, row=1, col=1)

    # 3. Bottom 100 Plot
    fig_bottom = px.scatter(df2, x="State", y="Transaction_amount", color="District_Name")
    for trace in fig_bottom.data:
        trace.showlegend = False
        fig.add_trace(trace, row=2, col=1)

    # 4. Layout and Independent Axes
    fig.update_layout(
        height=900, 
        title_text="Transaction Amount: State-wise District Distribution",
        template="plotly_white"
    )

    # Labels
    fig.update_yaxes(title_text="High Amount (₹)", row=1, col=1)
    fig.update_yaxes(title_text="Low Amount (₹)", row=2, col=1)
    fig.update_xaxes(tickangle=45)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see Total Transaction Amount of Top 100 districts vs Bottom 100 districts

            Key Findings:     We can see in the top 100 districts, states like Maharashtra and Telangana show a wide vertical spread meaning some districts are dominating than the others in the same state. \
            
                              We can see in the bottom 100 districts, states like Arunachal Pradesh, Mizoram, Manipur, and Nagaland and the districts within them are dominating meaning lowest transactions are clustered in these regions.
            
            Recommendations:  We can see in the bottom 100 districts suggests that geography and infrastructure are major limiting factors for transaction volume in these areas. \
            
                              Recommend launching targeted digital adoption campaigns specifically for the Northeastern states to increase their baseline transaction levels.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("5: Analysing 100 Lowest Transaction Count across District")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Year, Quarter, Area_map as District_Name, Transaction_count
    FROM Map_Trans GROUP BY Area_map ORDER BY Transaction_count ASC LIMIT 100"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    import plotly.express as px

    # Create an interactive bar chart
    fig = px.bar(
        df, 
        x="State", 
        y="Transaction_count", 
        color="District_Name", # Differentiate districts by color
        hover_name="District_Name",
        hover_data=["Year", "Quarter"],
        title="Bottom 100 Districts by Transaction Count",
        labels={"Transaction_count": "Count", "State": "State"},
        template="plotly_white"
    )

    # Move the legend if it gets too long
    fig.update_layout(
        showlegend=False, # 100 districts will clutter the legend; use hover instead
        height=600,
        xaxis={'categoryorder':'total ascending'} # Sort states by their total bottom-count volume
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see the Bottom 100 Transaction Count Districts grouped by states is distributed.

            Key Findings:     We can see that most of the stats are from the year 2018 meaning over the years there have been growth in all the districts.\
            
                              We can observe few districts that are isolated have the lowest counts and in few states there are multiple districts that have low counts which can mean these districts could have lower population or lack of merchants in those areas.
            
            Recommendations:  Recommend trageted coustomer awerness or merchant onboarding with incentives to accelerate the growth in these districts.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

elif r == 'User Engagement and Growth Strategy':
    st.header("User Visualization")
    st.info("Analysis and Visualizations of User in Districts between Years 2018 -2024 will be shown here." \
    " Database used is Map User:")

    st.subheader(f"User Growth vs Engagement Analysis ({selected_state} | Up to {selected_year})")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    if selected_state == "All India":

        query = """
        SELECT Year,
            SUM(User_count) as Total_Count,
            SUM(User_appOpens) as Total_Interactions
        FROM Map_user
        WHERE Year <= ?
        GROUP BY Year
        ORDER BY Year
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year,)
        )

    else:

        query = """
        SELECT Year,
            SUM(User_count) as Total_Count,
            SUM(User_appOpens) as Total_Interactions
        FROM Map_user
        WHERE Year <= ?
        AND State = ?
        GROUP BY Year
        ORDER BY Year
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(selected_year, selected_state)
        )

    conn.close()
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    # 1. Create a figure with a secondary y-axis
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 2. Add User Count as a Bar Chart
    fig.add_trace(
        go.Bar(x=df['Year'], y=df['Total_Count'], name="Total User Count", marker_color='teal'),
        secondary_y=False,
    )

    # 3. Add App Interactions as a Line Chart
    fig.add_trace(
        go.Scatter(x=df['Year'], y=df['Total_Interactions'], name="Total App Opens", mode='lines+markers', line=dict(color='orange', width=4)),
        secondary_y=True,
    )

    # 4. Update Layout
    fig.update_layout(
        title_text=f"User Growth vs App Interaction Trends (Up to {selected_year})",
        xaxis_title="Year",
        template="plotly_white",
        legend=dict(x=0.08, y=0.99)
    )

    # Set y-axes titles
    fig.update_yaxes(title_text="<b>User Count</b>", secondary_y=False)
    fig.update_yaxes(title_text="<b>App Interactions</b>", secondary_y=True)

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see Total User count Growth vs Total User interactions over the years. 

            Key Findings:     We can see there is a postive growth trend in both the user count and user interactions.\
            
                              We can see from 2021 the gap between user growth and interactions begins to narrow and by 2023 interactions are nearing their peak relative to the total user count.
            
            Recommendations:  Recommend intoducing new strategies to retain old users and keep up with growing trend in user interactions.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("2: Analysing Top 20 Vs Bottom 20 Interaction in any quarter across District, State")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Year, Quarter, Area_map as District_Name, User_appOpens as User_Interactions
    FROM Map_user GROUP BY User_appOpens ORDER BY User_Interactions DESC LIMIT 20"""

    df1 = pd.read_sql_query(query, conn)

    query = """SELECT State, Year, Quarter, Area_map as District_Name, User_appOpens as User_Interactions
    FROM Map_user where User_Interactions > 0 GROUP BY User_appOpens ORDER BY User_Interactions ASC LIMIT 20"""

    df2 = pd.read_sql_query(query, conn)

    conn.close()


    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    # 1. Create subplots (1 row, 2 columns)
    fig = make_subplots(
        rows=1, cols=2, 
        subplot_titles=("Top 20 Districts (Highest Interactions)", "Bottom 20 Districts (Lowest Interactions)"),
        horizontal_spacing=0.15
    )

    # 2. Add Top 20 Bars (Blue)
    fig.add_trace(
        go.Bar(
            y=df1['District_Name'], 
            x=df1['User_Interactions'], 
            orientation='h',
            name='High Activity',
            marker_color='royalblue',
            customdata=df1[['State', 'Year', 'Quarter']],
            hovertemplate="<b>%{y}</b><br>State: %{customdata[0]}<br>Time: %{customdata[1]} Q%{customdata[2]}<br>Interactions: %{x}<extra></extra>"
        ),
        row=1, col=1
    )

    # 3. Add Bottom 20 Bars (Red)
    fig.add_trace(
        go.Bar(
            y=df2['District_Name'], 
            x=df2['User_Interactions'], 
            orientation='h',
            name='Low Activity',
            marker_color='crimson',
            customdata=df2[['State', 'Year', 'Quarter']],
            hovertemplate="<b>%{y}</b><br>State: %{customdata[0]}<br>Time: %{customdata[1]} Q%{customdata[2]}<br>Interactions: %{x}<extra></extra>"
        ),
        row=1, col=2
    )

    # 4. Layout Updates
    fig.update_layout(
        height=600, 
        title_text="District-wise User Interaction Extremes", 
        showlegend=False,
        template="plotly_white"
    )

    # Reverse y-axis to show the highest/lowest at the top
    fig.update_yaxes(autorange="reversed")

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see overall User interactions among Top 20 districts vs Bottom 20 districts in each quarter.
            
            Key Findings:     We can see from the top 20 districts that Bengaluru Urban District is the undisputed leader followed by Delhi and Pune. These top districts represent major tech and commercial centers.\
            
                              We can see from the bottom 20 districts that the bottom performers are largely located in geographically remote areas where limited internet infrastructure likely hampers engagement.
            
            Recommendations:  Recommend deeper analysis for bottom-tier districts to investigate whether the low engagement is due to connectivity issues or a lack of localized content which can help us focus on where to provide more stability.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("3: Analysing Bottom 50 User Counts in across Quarter")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Year, Quarter, Area_map as District_Name, User_count as User_Count
    FROM Map_user GROUP BY User_count ORDER BY User_count ASC LIMIT 50"""

    df = pd.read_sql_query(query, conn)

    conn.close()


    import plotly.express as px

    # 1. Create a combined chronological label for the Y-axis
    df['Year_Quarter'] = df['Year'].astype(str) + " Q" + df['Quarter'].astype(str)

    # 2. Sort the dataframe by Year and Quarter to ensure the axis follows time
    df = df.sort_values(['Year', 'Quarter'])

    # 3. Create the plot
    fig = px.scatter(
        df, 
        x="User_Count", 
        y="Year_Quarter", 
        color="State",
        hover_name="District_Name",
        title="Bottom 50 User Counts by Year & Quarter",
        labels={"User_Count": "Number of Users", "Year_Quarter": "Time Period"},
        template="plotly_white"
    )

    # 4. Customise layout for readability
    fig.update_traces(marker=dict(size=12, opacity=0.7))
    fig.update_layout(
        height=700,
        yaxis={'categoryorder':'category ascending'}, # Keeps years in order (2018 -> 2024)
        xaxis_title="Registered User Count"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see Bottom 50 user counts by each Quarter.
            
            Key Findings:     We can see that the bottom performers are exclusively from the Northeast (Arunachal Pradesh, Manipur, Meghalaya, Nagaland) suggesting that the challenge is regional rather than district-specific.\
            
                              We can see many districts in Arunachal and Nagaland have low sure counts which indicates outreach was low in the years 2018 and 2019.
            
            Recommendations:  We can observe that Nagaland districts have low count in the 2024 as well. Recommend Merchanct specifics onboarding and promotions to have more people enlist in digital payment mediums.   """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("4: Analysing Total Users By Year and Quarter")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT Year, Quarter, sum(User_count) as User_Count
    FROM Map_user GROUP BY Year, Quarter ORDER BY User_count ASC"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    import plotly.express as px

    # 1. Combine Year & Quarter for a cleaner chronological X-axis
    df['Year_Quarter'] = df['Year'].astype(str) + " Q" + df['Quarter'].astype(str)

    # 2. Sort the data chronologically (from oldest to newest)
    df = df.sort_values(['Year', 'Quarter'])

    # 3. Create an interactive Bar Chart
    fig = px.bar(
        df, 
        x='Year_Quarter', 
        y='User_Count',
        text_auto='.2s', # Automatically formats labels (e.g., 1.2M)
        title="Total Registered User Growth by Year & Quarter",
        labels={'Year_Quarter': 'Time Period', 'User_Count': 'Total Registered Users'},
        template='plotly_white',
        color='User_Count',
        color_continuous_scale='Viridis'
    )

    # 4. Customise the appearance
    fig.update_layout(
        xaxis_tickangle=-45,
        height=600,
        coloraxis_showscale=False # Hide color scale for a cleaner look
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""  
            Insight:          We want to see the Total user count growth across every quater.
            
            Key Findings:     We can see steady positive growth of user count throughout each quarter with no sudden drop which is a very good sign.\
            
                              We can observe that the total registered user count has grown by roughly 550% over the period shown.
            
            Recommendations:  We can see the growth of user count is steady so recommend further marketing strategy to modulate and supplement attention towards what other areas the users are looking invest in to nurture more interactions.    """)

#-----------------------------------------------------------------------------------------------------------------------------------

    st.subheader("5: Analysing Total User Count across Top 25 District")

    conn = sqlite3.connect('PhonePe_database.sqlite')

    query = """SELECT State, Area_map as District_Name, sum(User_count) as Total_Count
    FROM Map_user GROUP BY District_Name Order by Total_Count DESC Limit 25;"""

    df = pd.read_sql_query(query, conn)

    conn.close()

    import plotly.express as px

    # 1. Create the Horizontal Bar Chart
    fig = px.bar(
        df, 
        x="Total_Count", 
        y="District_Name", 
        color="State",             # Color code by State to see regional grouping
        orientation='h',           # 'h' makes it horizontal
        title="Top 25 Districts by Total User Count",
        labels={"Total_Count": "Total Registered Users", "District_Name": "District"},
        text_auto='.2s',           # Adds readable labels (e.g., 1.5M) on the bars
        template="plotly_white"
    )

    # 2. Customise Layout
    fig.update_layout(
        height=850,                # Extra height for 25 districts
        yaxis={'categoryorder':'total ascending'}, # Shows the highest count at the top
        showlegend=True
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""
        Insight:          We want to see what the Top 25 districts grouped by total user count.
        
        Key Findings:     We can see Bengaluru Urban district and Pune district dominate by have 500 million user counts between them.\

                          We can see two states appear most frequently at the top of the list, with districts like Pune, Thane, Mumbai Suburban, Hyderabad, and Rangareddy showing high market penetration.
        
        Recommendations:  We can observe that the scale of Bengaluru Urban district being 300 million, recommend rolling out district-specific features or localized merchant offers to maintain the momentum in this high-density area.     """)

#-----------------------------------------------------------------------------------------------------------------------------------









           


