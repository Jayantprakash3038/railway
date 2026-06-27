import re
from railway_x.api_client import RailwayAPIClient

# Initialize local API client for AI data access
client = RailwayAPIClient()

FAQ_RESPONSES = {
    "tatkal": (
        "**Tatkal Booking Timings:**\n"
        "- **AC Classes (1A, 2A, 3A, CC, EC):** Bookings open at **10:00 AM** daily for the next day's journey.\n"
        "- **Non-AC Classes (SL, 2S):** Bookings open at **11:00 AM** daily.\n"
        "*Tip: Login 5-10 minutes early and save passenger details in your Master List for faster checkout.*"
    ),
    "refund": (
        "**Cancellation & Refund Rules (IRCTC):**\n"
        "- **Confirmed Tickets:** Cancel at least 48 hours before departure to get a refund after deducting flat cancellation charges: Rs. 240 (1A/EC), Rs. 200 (2A), Rs. 180 (3A/CC), Rs. 120 (SL), Rs. 60 (2S).\n"
        "- **WL/RAC Tickets:** Cancel up to 30 mins before train departure; refund is granted after deducting a clerkage charge of Rs. 60 per passenger."
    ),
    "waitlist": (
        "**Waitlist Classifications:**\n"
        "- **GNWL (General Waitlist):** Highest confirmation probability. Tickets issued from the origin station.\n"
        "- **RLWL (Remote Location Waitlist):** Lower confirmation probability. Issued for intermediate key stations.\n"
        "- **PQWL (Pooled Quota Waitlist):** Shared waitlist for minor stations. Lowest confirmation chance."
    ),
    "luggage": (
        "**Luggage Allowance per Passenger:**\n"
        "- **AC First Class:** 70 kg free allowance (max limit 150 kg).\n"
        "- **AC 2-Tier / 3-Tier:** 50 kg free allowance (max limit 100 kg).\n"
        "- **Sleeper Class:** 40 kg free allowance (max limit 80 kg).\n"
        "*Excess baggage is charged at 1.5x of the normal luggage rate.*"
    ),
}

def process_ai_query(user_message):
    msg = user_message.lower().strip()
    
    # 1. Check for PNR queries
    pnr_match = re.search(r'\b\d{10}\b', msg)
    if pnr_match or "pnr" in msg:
        pnr_no = pnr_match.group(0) if pnr_match else None
        if not pnr_no:
            # Check if there's any PNR-like query
            return "To check your PNR status, please provide a valid 10-digit PNR number. (e.g. 'Status of PNR 9876543210')"
        
        pnr_info = client.get_pnr_status(pnr_no)
        if not pnr_info:
            return f"I couldn't find details for PNR **{pnr_no}**. Please verify the number."
        
        passengers_str = ""
        for idx, p in enumerate(pnr_info["passengers"]):
            passengers_str += f"\n  {idx+1}. {p['name']} ({p['gender']}/{p['age']}) - Status: **{p['current_status']}** (Coach: {p['coach']}, Berth: {p['berth']})"
            
        return (
            f"Here is the status for PNR **{pnr_no}**:\n"
            f"- **Train:** {pnr_info['train_number']} - {pnr_info['train_name']}\n"
            f"- **Route:** {pnr_info['boarding_station']} ➔ {pnr_info['destination_station']}\n"
            f"- **Date of Journey:** {pnr_info['journey_date']}\n"
            f"- **Chart Status:** {pnr_info['chart_status']}\n"
            f"- **Passenger Details:**{passengers_str}"
        )
        
    # 2. Check for Live Train Status
    train_match = re.search(r'\b\d{5}\b', msg)
    if train_match or "live" in msg or "status" in msg or "running" in msg:
        train_no = train_match.group(0) if train_match else None
        if not train_no:
            return "Please provide a 5-digit train number to check its live status (e.g. 'Where is train 12952?')."
            
        status = client.get_live_train_status(train_no)
        if not status:
            return f"I could not retrieve live running status for train **{train_no}**."
            
        return (
            f"**Live Running Status of {status['train_name']} ({status['train_number']}):**\n"
            f"- **Current Station:** {status['current_station']} (Platform: {status['platform']})\n"
            f"- **Next Station:** {status['next_station']}\n"
            f"- **Expected Arrival:** {status['expected_arrival']} (Delay: {status['delay']} mins)\n"
            f"- **Running Status:** **{status['running_status']}**"
        )

    # 3. Check for Train route/schedule
    if "schedule" in msg or "route" in msg:
        train_no = train_match.group(0) if train_match else None
        if not train_no:
            return "Please provide the 5-digit train number to retrieve the schedule (e.g. 'Show route of train 22436')."
            
        train = client.get_train_schedule(train_no)
        if not train:
            return f"Could not find the schedule for train **{train_no}**."
            
        sched_list = train.get("schedule", [])
        schedule_str = ""
        for stop in sched_list:
            arr = stop["arrival"]
            dep = stop["departure"]
            schedule_str += f"\n- **{stop['station_code']}** ({stop['station_name']}): Arr: {arr} | Dep: {dep} | Halt: {stop['halt']}m | Platform: {stop['platform']}"
            
        return (
            f"**Schedule of {train['name']}:**"
            f"{schedule_str}"
        )

    # 4. Check for Station search or finder
    station_match = re.search(r'\b[a-z]{3,4}\b', msg)
    if "station" in msg or "find" in msg:
        query = station_match.group(0).upper() if station_match else None
        if not query:
            return "To search for a station, please provide a station name or code (e.g. 'Find station NDLS' or 'Information on station Mumbai Central')."
            
        stations = client.search_stations(query)
        if not stations:
            return f"No stations matching '**{query}**' were found."
            
        st = stations[0]
        return (
            f"**Station Details found for {st['name']} ({st['code']}):**\n"
            f"- **Zone:** {st['zone']}\n"
            f"- **Number of Platforms:** {st['platforms']}\n"
            f"- **Nearby Stations:** {', '.join(st['nearby'])}"
        )

    # 5. Check for FAQ queries
    for key, response in FAQ_RESPONSES.items():
        if key in msg:
            return response
            
    # 6. Check for Travel Suggestions (Station A to Station B)
    suggest_match = re.findall(r'\b[a-z]{3,4}\b', msg)
    if "suggest" in msg or "between" in msg or "trains from" in msg or len(suggest_match) >= 2:
        src = suggest_match[0].upper() if len(suggest_match) >= 1 else "NDLS"
        dest = suggest_match[1].upper() if len(suggest_match) >= 2 else "BCT"
        
        res = client.get_train_between_stations(src, dest, "2026-07-01")
        trains_list = res.get("trains", [])
        
        trains_str = ""
        for t in trains_list:
            trains_str += f"\n- **{t['number']} - {t['name']}** (Dep: {t['departure']} | Arr: {t['arrival']} | Duration: {t['duration']})"
            
        return (
            f"Here are the trains operating between **{src}** and **{dest}**:\n"
            f"{trains_str}\n\n"
            f"Let me know if you would like me to check seat availability or calculate fares for any of these trains!"
        )

    # Default greeting/fallback
    return (
        "Hello! I am your **RailWayX AI Assistant**.\n"
        "I can help you with:\n"
        "- Checking **PNR Status** (e.g., 'Status of PNR 9876543210')\n"
        "- Finding **Live Train Status** (e.g., 'Where is train 12952?')\n"
        "- Looking up **Train Route & Schedules** (e.g., 'Route of train 22436')\n"
        "- Finding **Station Details** (e.g., 'Station BCT')\n"
        "- Providing **Travel Suggestions** (e.g., 'Trains from NDLS to SBC')\n"
        "- Answering general **Railway FAQs** (e.g., 'Tatkal timings', 'Refund rules', 'Waitlist classifications')\n\n"
        "What can I help you with today?"
    )
