# trends_app.py

import streamlit as st
import pandas as pd
from pytrends.request import TrendReq
import plotly.express as px
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import seaborn as sns

# Initialize PyTrends
pytrends = TrendReq(hl='en-US', tz=360)

# App title
st.title("🌐 Global Google Trends Dashboard")

# Sidebar inputs
keywords = st.sidebar.text_input("Enter keywords (comma separated)", "AI, Machine Learning, Deep Learning")
kw_list = [kw.strip() for kw in keywords.split(",")]

timeframe = st.sidebar.selectbox("Select Timeframe", ['today 12-m', 'today 3-m', 'today 7-d'])
top_n = st.sidebar.slider("Top N countries", 5, 20, 10)

# Build PyTrends payload
pytrends.build_payload(kw_list, cat=0, timeframe=timeframe, geo='')

# ------------------ Interest Over Time ------------------
st.header("📈 Interest Over Time")
time_df = pytrends.interest_over_time()
if 'isPartial' in time_df.columns:
    time_df = time_df[time_df['isPartial'] == False]

if not time_df.empty:
    st.line_chart(time_df[kw_list])
else:
    st.write("No data available for these keywords.")

# ------------------ Interest by Region ------------------
st.header("🌍 Top Countries")
region_data = pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=True)
if not region_data.empty:
    region_data = region_data[kw_list]
    # Show top N countries based on the first keyword
    region_data_sorted = region_data.sort_values(by=kw_list[0], ascending=False).head(top_n)
    st.dataframe(region_data_sorted)

    # World map for the first keyword
    region_data_reset = region_data_sorted.reset_index()
    fig = px.choropleth(region_data_reset,
                        locations='geoName',
                        locationmode='country names',
                        color=kw_list[0],
                        title=f"Top Countries for '{kw_list[0]}'",
                        color_continuous_scale='Blues')
    st.plotly_chart(fig)
else:
    st.write("No region data available.")

# ------------------ Related Queries Word Cloud ------------------
st.header("☁️ Related Queries Word Cloud")
for kw in kw_list:
    related = pytrends.related_queries().get(kw, {}).get('top')
    if related is not None:
        text = " ".join(related['query'].tolist())
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)
        plt.figure(figsize=(10,5))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title(f"Related Searches for '{kw}'")
        st.pyplot(plt)
    else:
        st.write(f"No related queries for '{kw}'")
