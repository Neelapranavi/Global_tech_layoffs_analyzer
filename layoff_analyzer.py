# layoff_analyzer.py

import streamlit as st
import pandas as pd
import pymongo
import plotly.express as px

# MongoDB Compass connection
client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["layoffs_db"]
collection = db["layoff_data"]

# Load data from MongoDB
data = pd.DataFrame(list(collection.find()))

# Drop _id column from MongoDB
if "_id" in data.columns:
    data.drop(columns=["_id"], inplace=True)

# Clean and rename columns
data.columns = [col.strip().lower().replace(' ', '_') for col in data.columns]

# Rename date column if necessary
if 'date_' in data.columns:
    data.rename(columns={'date_': 'date'}, inplace=True)
elif 'date(yyyy-mm-dd)' in data.columns:
    data.rename(columns={'date(yyyy-mm-dd)': 'date'}, inplace=True)

# Debug: show current column names
st.write("🧪 Columns in dataset:", data.columns.tolist())

# Convert date to datetime
data['date'] = pd.to_datetime(data['date'], errors='coerce')

# Sidebar filters
st.sidebar.title("📊 Layoff Filters")
years = sorted(data['date'].dt.year.dropna().unique())
selected_year = st.sidebar.selectbox("Select Year", options=years)

industries = data['industry'].dropna().unique()
selected_industry = st.sidebar.multiselect("Select Industries", options=industries, default=list(industries))

# Filter the data
filtered_data = data[
    (data['date'].dt.year == selected_year) &
    (data['industry'].isin(selected_industry))
]

# Page title
st.title("📉 Global Tech Layoff Analyzer")

# Metric: Total Layoffs
total_layoffs = filtered_data['total_laid_off'].sum()
st.metric("Total Layoffs", total_layoffs)

# Company-wise layoffs
company_chart = px.bar(
    filtered_data.groupby('company')['total_laid_off'].sum().sort_values(ascending=False).head(10),
    title="Top 10 Companies by Layoffs",
    labels={'total_laid_off': 'Total Laid Off', 'company': 'Company'}
)
st.plotly_chart(company_chart)

# Country-wise layoffs map
country_chart = px.choropleth(
    filtered_data,
    locations='country',
    locationmode='country names',
    color='total_laid_off',
    title='Layoffs by Country',
    color_continuous_scale='Reds'
)
st.plotly_chart(country_chart)

# Monthly trend
monthly = filtered_data.groupby(filtered_data['date'].dt.to_period('M'))['total_laid_off'].sum().reset_index()
monthly['date'] = monthly['date'].astype(str)

trend_chart = px.line(monthly, x='date', y='total_laid_off', title='Monthly Layoff Trend')
st.plotly_chart(trend_chart)


search_company = st.sidebar.text_input("🔍 Search Company (optional)")
if search_company:
    filtered_data = filtered_data[filtered_data['company'].str.contains(search_company, case=False, na=False)]


industry_summary = filtered_data.groupby('industry')['total_laid_off'].sum().reset_index()
pie_chart = px.pie(industry_summary, names='industry', values='total_laid_off', title='Layoffs by Industry')
st.plotly_chart(pie_chart)


avg_layoffs = int(filtered_data['total_laid_off'].mean())
st.metric("Average Layoffs per Company", avg_layoffs)


with st.expander("📄 View Filtered Data Table"):
    st.dataframe(filtered_data)

csv = filtered_data.to_csv(index=False)
st.download_button(
    label="⬇️ Download Filtered Data as CSV",
    data=csv,
    file_name='filtered_layoffs.csv',
    mime='text/csv',
)
