import requests
import os
from dotenv import load_dotenv
load_dotenv()
def weather_details(city):
    parameters_directory = {
        "q": city,
        "appid": os.getenv("API_KEY"),
        "units": "metric"
    }
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    x = requests.get(base_url, params=parameters_directory)
    y = x.json()
    print(y['name'])


city = input("Enter the city name: ")
weather_details(city)
