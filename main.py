import json
import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timedelta


def get_weather_from_api(api_key, city):
    url = "https://api.weatherapi.com/v1/current.json"

    params = {
        "key": api_key,
        "q": city
    }

    response = requests.get(url, params=params)
    print(response.status_code)

    return response.json()


def save_cache(city, weather_data):
    cache_data = {
        "time": datetime.now().isoformat(),
        "city": city,
        "weather": weather_data
    }

    with open("weather_cache.json", "w") as file:
        json.dump(cache_data, file, indent=4)


def load_cache(city):
    if not os.path.exists("weather_cache.json"):
        return None

    with open("weather_cache.json", "r") as file:
        cache_data = json.load(file)

    cache_time = datetime.fromisoformat(cache_data["time"])
    current_time = datetime.now()

    time_difference = current_time - cache_time

    if (
        cache_data["city"].lower() == city.lower()
        and time_difference < timedelta(hours=5)
    ):
        print("Loading from cache")
        return cache_data["weather"]

    return None


def get_weather(api_key, city):
    weather_data = load_cache(city)

    if weather_data is not None:
        return weather_data

    print("Sending a new request")

    weather_data = get_weather_from_api(api_key, city)

    save_cache(city, weather_data)

    return weather_data


def show_weather(weather_data):
    state = weather_data["location"]["region"]
    condition = weather_data["current"]["condition"]["text"]
    temperature = weather_data["current"]["temp_c"]
    humidity = weather_data["current"]["humidity"]

    print(f"Time: {datetime.now()}")
    print(f"State: {state}")
    print(f"Weather: {condition}")
    print(f"Temperature: {temperature}°C")
    print(f"Humidity: {humidity}%")

def get_weather_image(condition):
    pexels_api_key = os.getenv("PEXELS_API_KEY")

    url = "https://api.pexels.com/v1/search"

    headers = {
        "Authorization": pexels_api_key}

    params = {
        "query": condition,
        "per_page": 1}

    response = requests.get(url, headers=headers, params=params)

    print(response.status_code)

    return response.json()

def download_image(image_url):
    response = requests.get(image_url)

    with open("weather_image.jpg", "wb") as file:
        file.write(response.content)

def main():
    load_dotenv()

    api_key = os.getenv("WEATHER_API_KEY")
    city = input("Enter a city name: ")

    weather_data = get_weather(api_key, city)

    show_weather(weather_data)

    condition = weather_data["current"]["condition"]["text"]

    search_query = f"{condition} weather land scape"

    image_data = get_weather_image(search_query)

    image_url = image_data["photos"][0]["src"]["large"]
    download_image(image_url)

    print(image_url)
main()