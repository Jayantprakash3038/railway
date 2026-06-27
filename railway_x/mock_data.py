import random
import datetime

# Seeded famous stations
STATIONS = {
    "NDLS": {"name": "New Delhi", "code": "NDLS", "zone": "NR", "platforms": 16, "nearby": ["NZM", "DLI", "ANVT"]},
    "BCT": {"name": "Mumbai Central", "code": "BCT", "zone": "WR", "platforms": 10, "nearby": ["CSMT", "DDR", "BDTS"]},
    "HWH": {"name": "Howrah Junction", "code": "HWH", "zone": "ER", "platforms": 23, "nearby": ["SDAH", "KOAA", "SHM"]},
    "BSB": {"name": "Varanasi Junction", "code": "BSB", "zone": "NER", "platforms": 9, "nearby": ["MUV", "DDU"]},
    "SBC": {"name": "KSR Bengaluru City", "code": "SBC", "zone": "SWR", "platforms": 10, "nearby": ["YPR", "KJM", "BNC"]},
    "MAS": {"name": "MGR Chennai Central", "code": "MAS", "zone": "SR", "platforms": 12, "nearby": ["MS", "TBM"]},
    "PNBE": {"name": "Patna Junction", "code": "PNBE", "zone": "ECR", "platforms": 10, "nearby": ["PPTA", "DNR"]},
    "BPL": {"name": "Bhopal Junction", "code": "BPL", "zone": "WCR", "platforms": 6, "nearby": ["RKMP", "HBJ"]},
}

# Seeded famous trains
TRAINS = {
    "22436": {
        "number": "22436",
        "name": "New Delhi - Varanasi Vande Bharat Express",
        "type": "Vande Bharat",
        "running_days": ["Mon", "Tue", "Wed", "Fri", "Sat", "Sun"],
        "coaches": ["ENGINE", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "E1", "E2", "ENGINE"],
        "schedule": [
            {"station_code": "NDLS", "station_name": "New Delhi", "arrival": "Source", "departure": "06:00", "halt": 0, "distance": 0, "platform": 11},
            {"station_code": "CNB", "station_name": "Kanpur Central", "arrival": "10:08", "departure": "10:10", "halt": 2, "distance": 440, "platform": 5},
            {"station_code": "PRYJ", "station_name": "Prayagraj Junction", "arrival": "12:08", "departure": "12:10", "halt": 2, "distance": 634, "platform": 6},
            {"station_code": "BSB", "station_name": "Varanasi Junction", "arrival": "14:00", "departure": "Destination", "halt": 0, "distance": 755, "platform": 1}
        ]
    },
    "12952": {
        "number": "12952",
        "name": "Mumbai Rajdhani Express",
        "type": "Rajdhani",
        "running_days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "coaches": ["ENGINE", "H1", "A1", "A2", "A3", "A4", "A5", "PC", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "B11", "EOG"],
        "schedule": [
            {"station_code": "NDLS", "station_name": "New Delhi", "arrival": "Source", "departure": "16:55", "halt": 0, "distance": 0, "platform": 3},
            {"station_code": "KOTA", "station_name": "Kota Junction", "arrival": "21:30", "departure": "21:40", "halt": 10, "distance": 465, "platform": 1},
            {"station_code": "RTM", "station_name": "Ratlam Junction", "arrival": "00:42", "departure": "00:45", "halt": 3, "distance": 732, "platform": 4},
            {"station_code": "BRC", "station_name": "Vadodara Junction", "arrival": "03:40", "departure": "03:50", "halt": 10, "distance": 993, "platform": 2},
            {"station_code": "ST", "station_name": "Surat", "arrival": "05:13", "departure": "05:18", "halt": 5, "distance": 1123, "platform": 1},
            {"station_code": "BCT", "station_name": "Mumbai Central", "arrival": "08:35", "departure": "Destination", "halt": 0, "distance": 1386, "platform": 5}
        ]
    },
    "12002": {
        "number": "12002",
        "name": "New Delhi - Bhopal Shatabdi Express",
        "type": "Shatabdi",
        "running_days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "coaches": ["ENGINE", "E1", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "EOG"],
        "schedule": [
            {"station_code": "NDLS", "station_name": "New Delhi", "arrival": "Source", "departure": "06:00", "halt": 0, "distance": 0, "platform": 1},
            {"station_code": "MTJ", "station_name": "Mathura Junction", "arrival": "07:19", "departure": "07:20", "halt": 1, "distance": 141, "platform": 1},
            {"station_code": "AGC", "station_name": "Agra Cantt", "arrival": "07:50", "departure": "07:55", "halt": 5, "distance": 195, "platform": 1},
            {"station_code": "GWL", "station_name": "Gwalior Junction", "arrival": "09:23", "departure": "09:28", "halt": 5, "distance": 313, "platform": 1},
            {"station_code": "VGLJ", "station_name": "VGL Jhansi Junction", "arrival": "10:43", "departure": "10:51", "halt": 8, "distance": 411, "platform": 1},
            {"station_code": "LAR", "station_name": "Lalitpur Junction", "arrival": "11:42", "departure": "11:43", "halt": 1, "distance": 501, "platform": 1},
            {"station_code": "BINA", "station_name": "Bina Junction", "arrival": "12:40", "departure": "12:42", "halt": 2, "distance": 564, "platform": 2},
            {"station_code": "BPL", "station_name": "Bhopal Junction", "arrival": "14:40", "departure": "Destination", "halt": 0, "distance": 703, "platform": 1}
        ]
    }
}

# Add default fallbacks for query generation
def get_or_generate_train(train_no):
    train_no = str(train_no).strip()
    if train_no in TRAINS:
        return TRAINS[train_no]
    
    # Generate a realistic train
    types = ["Express", "Superfast", "Mail", "Jan Shatabdi", "Humsafar"]
    t_type = random.choice(types)
    prefix = random.choice(["Ganga", "Karnataka", "Punjab", "Tamil Nadu", "Gujarat", "Paschim", "Purushottam", "Deccan"])
    suffix = random.choice(["Express", "Mail", "Queen", "King", "Link", "Superfast"])
    name = f"{prefix} {suffix}"
    
    # Generate schedule
    src_code = random.choice(list(STATIONS.keys()))
    dest_code = random.choice([k for k in STATIONS.keys() if k != src_code])
    
    schedule = [
        {"station_code": src_code, "station_name": STATIONS[src_code]["name"], "arrival": "Source", "departure": "08:00", "halt": 0, "distance": 0, "platform": random.randint(1, 8)},
        {"station_code": "JTR", "station_name": "Intermediate Transit", "arrival": "13:30", "departure": "13:40", "halt": 10, "distance": 320, "platform": random.randint(1, 5)},
        {"station_code": dest_code, "station_name": STATIONS[dest_code]["name"], "arrival": "20:00", "departure": "Destination", "halt": 0, "distance": 680, "platform": random.randint(1, 8)}
    ]
    
    return {
        "number": train_no,
        "name": f"{train_no} - {name}",
        "type": t_type,
        "running_days": ["Mon", "Wed", "Fri", "Sat"],
        "coaches": ["ENGINE", "A1", "B1", "B2", "B3", "PC", "S1", "S2", "S3", "S4", "S5", "EOG"],
        "schedule": schedule
    }

# PNR details database
PNR_DATA = {
    "9876543210": {
        "pnr": "9876543210",
        "train_number": "12952",
        "train_name": "Mumbai Rajdhani Express",
        "boarding_station": "NDLS",
        "destination_station": "BCT",
        "journey_date": "2026-07-15",
        "chart_status": "CHART PREPARED",
        "passengers": [
            {"name": "Amit Sharma", "age": 34, "gender": "M", "booking_status": "CNF", "current_status": "CNF", "coach": "A1", "berth": "12", "berth_type": "LB"},
            {"name": "Priya Sharma", "age": 31, "gender": "F", "booking_status": "CNF", "current_status": "CNF", "coach": "A1", "berth": "14", "berth_type": "UB"}
        ]
    },
    "4321098765": {
        "pnr": "4321098765",
        "train_number": "22436",
        "train_name": "New Delhi - Varanasi Vande Bharat Express",
        "boarding_station": "NDLS",
        "destination_station": "BSB",
        "journey_date": "2026-08-01",
        "chart_status": "CHART NOT PREPARED",
        "passengers": [
            {"name": "Rahul Verma", "age": 28, "gender": "M", "booking_status": "RAC/3", "current_status": "CNF", "coach": "C4", "berth": "32", "berth_type": "WS"},
            {"name": "Sanjay Verma", "age": 55, "gender": "M", "booking_status": "WL/12", "current_status": "RAC/1", "coach": "C4", "berth": "Side", "berth_type": "SL"}
        ]
    }
}

def get_or_generate_pnr(pnr_no):
    pnr_no = str(pnr_no).strip()
    if pnr_no in PNR_DATA:
        return PNR_DATA[pnr_no]
    
    if len(pnr_no) != 10 or not pnr_no.isdigit():
        return None
    
    # Generate dynamic PNR
    train_no = random.choice(list(TRAINS.keys()))
    train = TRAINS[train_no]
    
    src = train["schedule"][0]["station_code"]
    dest = train["schedule"][-1]["station_code"]
    
    status_choices = [
        {"booking": "CNF", "current": "CNF", "coach": "B1", "berth": str(random.randint(1, 64))},
        {"booking": "WL/14", "current": "WL/3", "coach": "NONE", "berth": "NONE"},
        {"booking": "RAC/4", "current": "CNF", "coach": "B2", "berth": str(random.randint(1, 64))},
        {"booking": "WL/45", "current": "WL/23", "coach": "NONE", "berth": "NONE"}
    ]
    
    choice = random.choice(status_choices)
    chart = random.choice(["CHART PREPARED", "CHART NOT PREPARED"])
    
    # Dates from today onwards
    j_date = (datetime.date.today() + datetime.timedelta(days=random.randint(2, 30))).strftime("%Y-%m-%d")
    
    return {
        "pnr": pnr_no,
        "train_number": train_no,
        "train_name": train["name"],
        "boarding_station": src,
        "destination_station": dest,
        "journey_date": j_date,
        "chart_status": chart,
        "passengers": [
            {
                "name": "Passenger 1",
                "age": random.randint(18, 70),
                "gender": random.choice(["M", "F"]),
                "booking_status": choice["booking"],
                "current_status": choice["current"],
                "coach": choice["coach"],
                "berth": choice["berth"],
                "berth_type": random.choice(["LB", "MB", "UB", "SL", "SU"])
            }
        ]
    }

# Live Train Status DB
def get_live_status(train_no):
    train = get_or_generate_train(train_no)
    schedule = train["schedule"]
    
    # Calculate a mock progress state
    # We choose an active intermediate station or say it has completed
    total_stops = len(schedule)
    current_index = random.randint(0, total_stops - 1)
    
    delay = random.choice([0, 5, 12, 45, 90])  # in minutes
    
    current_station = schedule[current_index]["station_code"]
    next_station = schedule[current_index + 1]["station_code"] if current_index < total_stops - 1 else "Destination"
    
    expected_arrival = schedule[current_index]["arrival"]
    expected_departure = schedule[current_index]["departure"]
    
    # Adjust for delay
    if expected_arrival != "Source" and expected_arrival != "Destination":
        h, m = map(int, expected_arrival.split(":"))
        new_m = m + delay
        new_h = (h + new_m // 60) % 24
        new_m = new_m % 60
        expected_arrival = f"{new_h:02d}:{new_m:02d}"
        
    if expected_departure != "Source" and expected_departure != "Destination":
        h, m = map(int, expected_departure.split(":"))
        new_m = m + delay
        new_h = (h + new_m // 60) % 24
        new_m = new_m % 60
        expected_departure = f"{new_h:02d}:{new_m:02d}"
        
    running_status = "ON TIME" if delay == 0 else f"LATE BY {delay} MINS"
    
    # Build complete timeline status
    timeline = []
    for i, stop in enumerate(schedule):
        status = "passed" if i < current_index else ("current" if i == current_index else "upcoming")
        
        # Calculate actual arrival/departure
        act_arr = stop["arrival"]
        act_dep = stop["departure"]
        
        if status == "passed" or status == "current":
            # Apply delay to history
            if act_arr != "Source":
                h, m = map(int, act_arr.split(":"))
                new_m = (m + delay) % 60
                new_h = (h + (m + delay) // 60) % 24
                act_arr = f"{new_h:02d}:{new_m:02d}"
            if act_dep != "Destination":
                h, m = map(int, act_dep.split(":"))
                new_m = (m + delay) % 60
                new_h = (h + (m + delay) // 60) % 24
                act_dep = f"{new_h:02d}:{new_m:02d}"
                
        timeline.append({
            "station_code": stop["station_code"],
            "station_name": stop["station_name"],
            "scheduled_arrival": stop["arrival"],
            "scheduled_departure": stop["departure"],
            "actual_arrival": act_arr,
            "actual_departure": act_dep,
            "platform": stop["platform"],
            "status": status,
            "distance": stop["distance"]
        })
        
    return {
        "train_number": train["number"],
        "train_name": train["name"],
        "current_station": current_station,
        "next_station": next_station,
        "delay": delay,
        "expected_arrival": expected_arrival,
        "expected_departure": expected_departure,
        "platform": schedule[current_index]["platform"],
        "running_status": running_status,
        "timeline": timeline
    }

# Trains between Stations
def get_trains_between(source, destination, date):
    source = str(source).strip().upper()
    destination = str(destination).strip().upper()
    
    # Ensure source & destination exist in STATIONS or generate mock codes
    src_name = STATIONS.get(source, {}).get("name", f"Station {source}")
    dest_name = STATIONS.get(destination, {}).get("name", f"Station {destination}")
    
    # We will pick 2 or 3 trains that connect these
    available_trains = []
    
    # Check if there is an exact match in seeded trains
    for t_no, train in TRAINS.items():
        codes = [s["station_code"] for s in train["schedule"]]
        if source in codes and destination in codes:
            src_idx = codes.index(source)
            dest_idx = codes.index(destination)
            if src_idx < dest_idx:
                src_stop = train["schedule"][src_idx]
                dest_stop = train["schedule"][dest_idx]
                
                # Compute duration
                available_trains.append({
                    "number": train["number"],
                    "name": train["name"],
                    "departure": src_stop["departure"],
                    "arrival": dest_stop["arrival"],
                    "duration": f"{abs(dest_stop['distance'] - src_stop['distance']) // 70 + 1}h 30m",
                    "running_days": train["running_days"]
                })
                
    # Fallback/dynamic generation to make sure we always show trains
    if not available_trains:
        # Generate 2 dynamic trains
        numbers = [str(random.randint(12000, 22990)) for _ in range(2)]
        for num in numbers:
            train = get_or_generate_train(num)
            available_trains.append({
                "number": train["number"],
                "name": train["name"],
                "departure": f"{random.randint(5, 23):02d}:{random.choice([0, 15, 30, 45]):02d}",
                "arrival": f"{random.randint(5, 23):02d}:{random.choice([0, 15, 30, 45]):02d}",
                "duration": f"{random.randint(4, 18)}h {random.choice([10, 30, 45])}m",
                "running_days": ["Mon", "Wed", "Thu", "Sat", "Sun"]
            })
            
    return {
        "source": source,
        "source_name": src_name,
        "destination": destination,
        "destination_name": dest_name,
        "date": date,
        "trains": available_trains
    }

# Seat Availability
def check_seat_availability(train_no, date, travel_class, source, destination):
    train = get_or_generate_train(train_no)
    
    # Generate realistic seat counts
    available = random.choice([True, False])
    if available:
        seats = random.randint(5, 120)
        status_str = f"AVAILABLE - {seats}"
        rac_status = "NA"
        wl_status = "NA"
        probability = "95%"
    else:
        wl_no = random.randint(1, 40)
        status_str = f"WL {wl_no}"
        rac_status = f"RAC {random.randint(1, 10)}" if random.choice([True, False]) else "NA"
        wl_status = f"WL {wl_no}"
        
        # Calculate confirmation probability
        if wl_no < 5:
            probability = "88%"
        elif wl_no < 15:
            probability = "65%"
        elif wl_no < 30:
            probability = "42%"
        else:
            probability = "18%"
            
    return {
        "train_number": train["number"],
        "train_name": train["name"],
        "date": date,
        "travel_class": travel_class,
        "source": source,
        "destination": destination,
        "status": status_str,
        "available_seats": seats if available else 0,
        "rac_status": rac_status,
        "waiting_list_status": wl_status,
        "confirmation_probability": probability
    }

# Fare Calculator
def calculate_fare(train_no, travel_class, passenger_count):
    train = get_or_generate_train(train_no)
    passenger_count = int(passenger_count)
    
    # Fare matrix multipliers
    multipliers = {
        "1A": 3.2,
        "2A": 1.9,
        "3A": 1.3,
        "SL": 0.5,
        "CC": 1.0,
        "EC": 2.5
    }
    
    base_multiplier = multipliers.get(travel_class, 1.0)
    
    # Base fare based on total route distance (default to 600km if not found)
    dist = 600
    if train["schedule"]:
        dist = train["schedule"][-1]["distance"]
        if dist == 0:
            dist = 500
            
    base_fare = round(dist * 0.9 * base_multiplier * passenger_count)
    reservation = 40 * passenger_count
    superfast = 30 * passenger_count if "Rajdhani" in train["name"] or "Shatabdi" in train["name"] or "Vande Bharat" in train["name"] else 0
    gst = round((base_fare + reservation + superfast) * 0.05) if travel_class in ["1A", "2A", "3A", "CC", "EC"] else 0
    total = base_fare + reservation + superfast + gst
    
    return {
        "train_number": train["number"],
        "train_name": train["name"],
        "travel_class": travel_class,
        "passenger_count": passenger_count,
        "base_fare": base_fare,
        "reservation_charges": reservation + superfast,
        "gst": gst,
        "total_fare": total
    }

# Station Search
def find_stations(query):
    query = str(query).strip().upper()
    results = []
    
    for code, info in STATIONS.items():
        if query in code or query in info["name"].upper():
            results.append(info)
            
    if not results and len(query) >= 2:
        # Generate a mock matching station so search is never empty
        results.append({
            "name": f"Station {query} Junction",
            "code": query[:4],
            "zone": "IR",
            "platforms": random.randint(2, 8),
            "nearby": ["NDLS", "HWH"]
        })
        
    return results
