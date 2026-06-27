import os
import requests
from railway_x import mock_data

class RailwayAPIClient:
    def __init__(self, mode=None, api_key=None, api_host=None):
        self.mode = mode or os.environ.get("API_MODE", "MOCK")
        self.api_key = api_key or os.environ.get("RAPIDAPI_KEY", "")
        self.api_host = api_host or os.environ.get("RAPIDAPI_HOST", "api-indian-railway.p.rapidapi.com")
        
    def _get_headers(self):
        return {
            "x-rapidapi-key": self.api_key,
            "x-rapidapi-host": self.api_host
        }

    def get_pnr_status(self, pnr):
        if self.mode == "LIVE" and self.api_key:
            try:
                # Example RapidAPI PNR status query
                url = f"https://{self.api_host}/pnr/{pnr}"
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                # log warning and fallback to mock
                print(f"API Error: {e}, falling back to Mock.")
        
        return mock_data.get_or_generate_pnr(pnr)

    def get_live_train_status(self, train_no):
        if self.mode == "LIVE" and self.api_key:
            try:
                # Example RapidAPI Live status query
                url = f"https://{self.api_host}/liveStatus/{train_no}"
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                print(f"API Error: {e}, falling back to Mock.")
                
        return mock_data.get_live_status(train_no)

    def get_train_between_stations(self, source, destination, date):
        if self.mode == "LIVE" and self.api_key:
            try:
                url = f"https://{self.api_host}/trainsBetweenStations"
                params = {"source": source, "destination": destination, "date": date}
                response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                print(f"API Error: {e}, falling back to Mock.")
                
        return mock_data.get_trains_between(source, destination, date)

    def check_seat_availability(self, train_no, date, travel_class, source, destination):
        if self.mode == "LIVE" and self.api_key:
            try:
                url = f"https://{self.api_host}/seatAvailability"
                params = {
                    "trainNo": train_no,
                    "date": date,
                    "class": travel_class,
                    "source": source,
                    "destination": destination
                }
                response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                print(f"API Error: {e}, falling back to Mock.")
                
        return mock_data.check_seat_availability(train_no, date, travel_class, source, destination)

    def calculate_fare(self, train_no, travel_class, passenger_count):
        # Fare calculation is usually local based on class rules and travel length
        return mock_data.calculate_fare(train_no, travel_class, passenger_count)

    def get_train_schedule(self, train_no):
        if self.mode == "LIVE" and self.api_key:
            try:
                url = f"https://{self.api_host}/schedule/{train_no}"
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                print(f"API Error: {e}, falling back to Mock.")
                
        return mock_data.get_or_generate_train(train_no)

    def search_stations(self, query):
        if self.mode == "LIVE" and self.api_key:
            try:
                url = f"https://{self.api_host}/searchStation"
                params = {"query": query}
                response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
                if response.status_code == 200:
                    return response.json()
            except Exception as e:
                print(f"API Error: {e}, falling back to Mock.")
                
        return mock_data.find_stations(query)

    def get_coach_position(self, train_no):
        train = mock_data.get_or_generate_train(train_no)
        # Standard default coaches layout if not explicitly provided
        coaches = train.get("coaches", ["ENGINE", "A1", "B1", "B2", "B3", "B4", "PC", "S1", "S2", "S3", "S4", "S5", "S6", "SLR"])
        
        # Decide if engine is facing front or rear
        engine_pos = "FRONT" if coaches[0] == "ENGINE" else "REAR"
        
        return {
            "train_number": train["number"],
            "train_name": train["name"],
            "coaches": coaches,
            "engine_position": engine_pos
        }
