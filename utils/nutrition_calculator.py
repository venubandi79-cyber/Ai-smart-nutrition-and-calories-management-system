import pandas as pd
import os

def calculate_daily_calories(weight, height, age, gender):
    """Calculates the daily calorie intake based on weight, height, age, and gender."""
    if gender == 'Male':
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161

def calculate_bmi(weight, height):
    """Calculates BMI (Body Mass Index)."""
    height_m = height / 100  # Convert height to meters
    return weight / (height_m ** 2)

def clean_numeric_value(value):
    """Clean and convert a string value to float, handling ranges and special characters."""
    if pd.isna(value):
        return 0.0
    
    value_str = str(value).strip()
    
    # Handle trace amounts
    if value_str.lower() == 't' or value_str.lower() == 'a':
        return 0.0
    
    # Remove commas
    value_str = value_str.replace(',', '')
    
    # Handle ranges (e.g., '8-44') - take the average
    if '-' in value_str and not value_str.startswith('-'):
        try:
            parts = value_str.split('-')
            if len(parts) == 2:
                num1 = float(parts[0].strip())
                num2 = float(parts[1].strip())
                return (num1 + num2) / 2
        except:
            pass
    
    # Try to convert to float
    try:
        return float(value_str)
    except:
        return 0.0

def calculate_food_calories(food_name, weight_grams):
    """Calculates total calories for a given food and weight in grams."""
    # Load the nutrients CSV
    csv_path = os.path.join(os.path.dirname(__file__), 'nutrients.csv')
    df = pd.read_csv(csv_path)
    
    # Clean numeric columns using the helper function
    df['Calories'] = df['Calories'].apply(clean_numeric_value)
    df['Grams'] = df['Grams'].apply(clean_numeric_value)
    
    # Search for the food (case-insensitive partial match)
    df['Food_lower'] = df['Food'].str.lower()
    food_lower = food_name.lower()
    
    # Find matching food
    matches = df[df['Food_lower'].str.contains(food_lower, na=False)]
    
    if matches.empty:
        return None, f"Food '{food_name}' not found in database"
    
    # Use the first match
    food_data = matches.iloc[0]
    
    # Calculate calories per gram
    if food_data['Grams'] > 0:
        calories_per_gram = food_data['Calories'] / food_data['Grams']
        total_calories = calories_per_gram * weight_grams
    else:
        return None, f"Invalid gram value for {food_data['Food']}"
    
    return total_calories, food_data

def calculate_daily_calories_simple(weight, age, gender='Male'):
    """Simplified daily calorie calculation based on weight, age, and gender only.
    Uses average height (170cm for males, 160cm for females) for estimation."""
    if gender == 'Male':
        height = 170
    else:
        height = 160
    
    return calculate_daily_calories(weight, height, age, gender)
