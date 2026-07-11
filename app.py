import streamlit as st
from utils.data_fetcher import fetch_nutritional_data
from utils.nutrition_calculator import calculate_daily_calories, calculate_bmi, calculate_food_calories, calculate_daily_calories_simple
from utils.ai_recommendation import get_ai_meal_recommendation
from utils.design import set_page_style

# Set page design
set_page_style()

# App Title
st.title("AI-Powered Personalized Nutrition and Meal Planning")

# User input section
st.subheader("Enter your details for a personalized meal plan")

name = st.text_input("Name")
age = st.number_input("Age", min_value=1, max_value=120)
weight = st.number_input("Weight (kg)", min_value=1.0)
height = st.number_input("Height (cm)", min_value=50.0)
gender = st.radio("Gender", ('Male', 'Female'))
diet_pref = st.selectbox("Diet Preference", ['None', 'Vegetarian', 'Non-Vegetarian' ])#'Keto', 'Paleo'

# Calculate daily calorie needs and BMI
if st.button("Calculate My Plan"):
    daily_calories = calculate_daily_calories(weight, height, age, gender)
    bmi = calculate_bmi(weight, height)
    
    st.write(f"Your daily intake needs to be: {daily_calories:.1f} calories")
    st.write(f"Your BMI: {bmi:.2f} ({'Normal' if 18.5 <= bmi < 25 else 'Abnormal'})")

    # Fetch nutritional data from an online source
    nutritional_data = fetch_nutritional_data(diet_pref)

    # Display nutritional information
    st.subheader(f"Nutritional Recommendations ({diet_pref})")
    st.dataframe(nutritional_data)

    
    
    meal_plan = get_ai_meal_recommendation(name, daily_calories, diet_pref)
    print(meal_plan)
    st.write(meal_plan)


    # Get AI-powered meal recommendation
    if st.button("Get AI Meal Plan"):
        meal_plan = get_ai_meal_recommendation(name, daily_calories, diet_pref)
        st.subheader("Your Personalized Meal Plan")
        st.write(meal_plan)
        print(meal_plan)

st.divider()

# Feature 1: Food Calorie Calculator
st.subheader("Food Calorie Calculator")
st.write("Enter a food name and weight to calculate total calories")

food_name = st.text_input("Food Name (e.g., 'Apple', 'Chicken', 'Rice')")
food_weight = st.number_input("Weight (grams)", min_value=1.0, value=100.0)

if st.button("Calculate Food Calories"):
    if food_name:
        total_calories, food_data = calculate_food_calories(food_name, food_weight)
        
        if total_calories is not None:
            st.success(f"Total Calories: {total_calories:.1f} calories")
            st.write(f"Based on: {food_data['Food']} ({food_data['Measure']})")
            st.write(f"Calories per 100g: {(food_data['Calories'] / food_data['Grams'] * 100):.1f} calories")
        else:
            st.error(food_data)
    else:
        st.warning("Please enter a food name")

st.divider()

# Feature 2: Daily Calorie Requirement Calculator (Simplified)
st.subheader("Daily Calorie Requirement Calculator")
st.write("Enter your details to calculate recommended daily calorie intake")

simple_name = st.text_input("Your Name", key="simple_name")
simple_age = st.number_input("Age", min_value=1, max_value=120, value=25, key="simple_age")
simple_weight = st.number_input("Weight (kg)", min_value=1.0, value=70.0, key="simple_weight")
simple_gender = st.radio("Gender", ('Male', 'Female'), key="simple_gender")

if st.button("Calculate Daily Calorie Requirement"):
    if simple_name:
        daily_calories_simple = calculate_daily_calories_simple(simple_weight, simple_age, simple_gender)
        st.success(f"Hello {simple_name}! Your recommended daily calorie intake is: {daily_calories_simple:.1f} calories")
        st.info("Note: This calculation uses average height estimates (170cm for males, 160cm for females)")
    else:
        st.warning("Please enter your name")
