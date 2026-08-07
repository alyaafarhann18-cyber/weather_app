import pandas as pd
import streamlit as st
import os
import requests
from dotenv import load_dotenv
from openai import OpenAI

''' ### Record a new weather observation  
1. The date in "MM-DD-YYYY" format  
2. The temperature in degrees Celsius  
3. Weather conditions (Sunny, Cloudy, Rainy, Snowy, etc.)  
4. Humidity percentage  
5. Wind speed in km/h 
'''

def Record_new_weather_observation(date,temperature,weather_condition,humidity,wind_speed):
    df=pd.read_csv("f.csv")
    new_observation = {
        "date": date,
        "temperature": temperature,
        "condition": weather_condition,
        "humidity": humidity,
        "wind_speed": wind_speed}
    new_row= pd.DataFrame(new_observation,index=[len(df)])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv('f.csv', index=False)
    return " "

    

'''###view weather statistics:  
1. The program displays the average, minimum, and maximum temperatures  
2. The program displays the most commonly recorded weather condition
'''

def view_weather_statistics():
    df=pd.read_csv("f.csv")
    st.subheader("the average, minimum, and maximum temperatures")
    st.write(df['temperature'].agg(['min', 'max', 'mean']))
    st.subheader("the most commonly weather condition")
    st.write(df.condition.value_counts().idxmax())
    return " "

'''search by date:  
1. The program asks for a date to search for  
2. The program displays all observations from that date
'''

def search_by_date(date):
    df=pd.read_csv("f.csv")
    st.subheader("this is all observations for this date",date)
    the_filter = df.date == date 
    st.write(df[the_filter])
    return " "
    


''' view all observations:  
1. The program displays all recorded weather data in a formatted table Technical
'''

def view_all_observations():
    df=pd.read_csv("f.csv")
    st.subheader("All recorded weather data")
    return st.write(df)

''' 

Search_by_month  -----------------------------------------------------------------------

'''

def Search_by_month(month):
    df=pd.read_csv("f.csv")
    df['date'] = pd.to_datetime(df['date'])
    st.write(df[df['date'].dt.month_name()==month])
    return " "

''' 

Search_by_season  -----------------------------------------------------------------------

'''

def Search_by_season(season):
    df=pd.read_csv("f.csv")
    df['date'] = pd.to_datetime(df['date'])

    # Spring months: March, April, May
    if season=="Spring":
        the_filter=(df['date'].dt.month_name()=="March")|(df['date'].dt.month_name()=="April")|(df['date'].dt.month_name()=="April")
        return st.write(df[the_filter])
        
    # Summer months:June, July, August
    elif season=="Summer":
        the_filter=(df['date'].dt.month_name()=="June")|(df['date'].dt.month_name()=="July")|(df['date'].dt.month_name()=="August")
        return st.write(df[the_filter])
        
    # Autumn months:September, October, November
    elif season=="Autumn":
        the_filter=(df['date'].dt.month_name()=="September")|(df['date'].dt.month_name()=="October")|(df['date'].dt.month_name()=="November")
        return st.write(df[the_filter])
        
     # Winter months:December, January, February  
    elif season=="Winter":
        the_filter=(df['date'].dt.month_name()=="December")|(df['date'].dt.month_name()=="January")|(df['date'].dt.month_name()=="February")
        return st.write(df[the_filter])
        
''' 
compare_years----------------------------------------------------------------------------------------------------

'''

def compare_years(year):
    df=pd.read_csv("f.csv")
    df['date'] = pd.to_datetime(df['date'])
    df["year"]=df['date'].dt.year
    
    st.write(df[df["year"]== int(year)])
    st.write(df[df["year"]== int(year)-1])
    
    return " "


'''
API Part ----------------------------------------------------------------------------------------------------------------
'''

load_dotenv('.env', override=True)

W_APP_KEY = st.secrets.get("W_APP_KEY") or os.getenv("W_APP_KEY")
W_KEY = st.secrets.get("W_KEY") or os.getenv("W_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=W_KEY
)


def fetch_and_save_live_weather(lat=37.4419, lon=-122.1430):
    url = f"https://api.openweathermap.org/data/2.5/forecast?units=metric&cnt=1&lat={lat}&lon={lon}&appid={W_APP_KEY}"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        forecast = data['list'][0]
        
        date = forecast['dt_txt'].split(" ")[0]
        temp = forecast['main']['temp']
        condition = forecast['weather'][0]['main']
        humidity = forecast['main']['humidity']
        wind_speed = forecast['wind']['speed']
        wind_speed = round(wind_speed * 3.6, 2)

        Record_new_weather_observation(date, temp, condition, humidity, wind_speed)
        
        return {
            "City": data['city']['name'],
            "Date": date,
            "Temperature (°C)": temp,
            "Condition": condition,
            "Humidity (%)": humidity,
            "Wind Speed (km/h)": wind_speed
        }
    else:
        return None


def get_ai_outfit_recommendation(temp, condition, wind_speed):
    weather_string = f"The temperature is {temp}°C. It is currently {condition}, with a wind speed of {wind_speed} km/h."
    prompt = f"Based on the following weather, suggest an appropriate outdoor outfit in a short sentence, no need to write the temp number:\n\nForecast: {weather_string}"
    
    try:
        completion = client.chat.completions.create(
            model="nvidia/nemotron-3-nano-30b-a3b:free",
            messages=[
                {"role": "system", "content": "You are a helpful weather and outfit assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0
        )
        return completion.choices[0].message.content
    except Exception:
        return "error"








        
    
    
    
    
    
    
    
    
    


