// RailWayX Frontend Application Controller

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initTabs();
  initForms();
  initChatbot();

  // Check URL parameters for quick checks
  const urlParams = new URLSearchParams(window.location.search);
  const queryLive = urlParams.get('query_live');
  if (queryLive) {
    const liveBtn = document.getElementById('tab-btn-live');
    if (liveBtn) {
      liveBtn.click();
      const liveForm = document.getElementById('live-status-form');
      if (liveForm) {
        const input = liveForm.querySelector('[name="train_no"]');
        if (input) {
          input.value = queryLive;
          handleLiveStatusSearch(liveForm);
        }
      }
    }
  }
});

// 1. Theme Configuration (Dark / Light Mode)
function initTheme() {
  const toggleBtn = document.getElementById('theme-toggle');
  if (!toggleBtn) return;
  
  // Set initial state
  if (localStorage.getItem('theme') === 'dark' || 
      (!localStorage.getItem('theme') && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.documentElement.classList.add('dark');
    toggleBtn.innerHTML = '☀️';
  } else {
    document.documentElement.classList.remove('dark');
    toggleBtn.innerHTML = '🌙';
  }
  
  toggleBtn.addEventListener('click', () => {
    if (document.documentElement.classList.contains('dark')) {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
      toggleBtn.innerHTML = '🌙';
    } else {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
      toggleBtn.innerHTML = '☀️';
    }
  });
}

// 2. Tab Navigation
function initTabs() {
  const tabs = document.querySelectorAll('.tab-btn');
  const panels = document.querySelectorAll('.tab-panel');
  
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      // Remove active states from all tabs
      tabs.forEach(t => {
        t.classList.remove('border-primary', 'text-primary', 'dark:text-sky-400', 'dark:border-sky-400');
        t.classList.add('border-transparent', 'text-gray-500', 'dark:text-gray-400');
      });
      
      // Add active state to clicked tab
      tab.classList.add('border-primary', 'text-primary', 'dark:text-sky-400', 'dark:border-sky-400');
      tab.classList.remove('border-transparent', 'text-gray-500', 'dark:text-gray-400');
      
      // Toggle visibility of panels
      const target = tab.dataset.target;
      panels.forEach(panel => {
        if (panel.id === target) {
          panel.classList.remove('hidden');
          panel.classList.add('animate-fade-in');
        } else {
          panel.classList.add('hidden');
          panel.classList.remove('animate-fade-in');
        }
      });
      
      // Reset result container when switching tabs
      const resultsContainer = document.getElementById('search-results');
      if (resultsContainer) {
        resultsContainer.classList.add('hidden');
      }
    });
  });
}

// 3. Search Forms & AJAX Submissions
function initForms() {
  const forms = [
    { id: 'pnr-form', action: handlePnrSearch },
    { id: 'live-status-form', action: handleLiveStatusSearch },
    { id: 'train-between-form', action: handleTrainsBetweenSearch },
    { id: 'seats-form', action: handleSeatSearch },
    { id: 'fare-form', action: handleFareSearch },
    { id: 'schedule-form', action: handleScheduleSearch },
    { id: 'station-form', action: handleStationSearch },
    { id: 'coach-form', action: handleCoachSearch }
  ];

  forms.forEach(f => {
    const el = document.getElementById(f.id);
    if (el) {
      el.addEventListener('submit', (e) => {
        e.preventDefault();
        f.action(el);
      });
    }
  });
}

// Show results container with loader
function prepareResultsContainer() {
  const container = document.getElementById('search-results');
  container.classList.remove('hidden');
  container.innerHTML = `
    <div class="flex flex-col items-center justify-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary dark:border-sky-400"></div>
      <p class="mt-4 text-gray-600 dark:text-gray-400 font-medium">Fetching real-time data...</p>
    </div>
  `;
  container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function showResultError(message) {
  const container = document.getElementById('search-results');
  container.innerHTML = `
    <div class="p-6 text-center bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/50 rounded-2xl animate-slide-up">
      <span class="text-4xl">⚠️</span>
      <h3 class="text-lg font-bold text-red-800 dark:text-red-400 mt-2">Search Failed</h3>
      <p class="text-red-600 dark:text-red-300 mt-1">${message}</p>
    </div>
  `;
}

// 4. Feature Search Handlers

// feature 1: PNR Status
function handlePnrSearch(form) {
  const pnr = form.querySelector('[name="pnr"]').value.trim();
  if (pnr.length !== 10 || isNaN(pnr)) {
    alert("Please enter a valid 10-digit PNR number.");
    return;
  }
  prepareResultsContainer();
  
  fetch(`/api/pnr/${pnr}`)
    .then(res => {
      if (!res.ok) throw new Error("PNR not found or invalid format.");
      return res.json();
    })
    .then(data => {
      let rows = '';
      data.passengers.forEach((p, idx) => {
        rows += `
          <tr class="border-b border-gray-100 dark:border-slate-800">
            <td class="px-6 py-4 font-medium text-gray-800 dark:text-gray-200">Passenger ${idx + 1} (${p.name || 'Anonymous'})</td>
            <td class="px-6 py-4 text-gray-600 dark:text-gray-400">${p.booking_status}</td>
            <td class="px-6 py-4 text-gray-600 dark:text-gray-400">${p.coach || 'NA'} / ${p.berth || 'NA'} (${p.berth_type || 'NA'})</td>
            <td class="px-6 py-4">
              <span class="px-2.5 py-1 rounded-full text-xs font-semibold ${p.current_status === 'CNF' ? 'bg-green-100 text-green-800 dark:bg-green-950/40 dark:text-green-400' : 'bg-yellow-100 text-yellow-800 dark:bg-yellow-950/40 dark:text-yellow-400'}">
                ${p.current_status}
              </span>
            </td>
          </tr>
        `;
      });

      // Quick save PNR form to show on dashboard if logged in
      const saveBtn = document.getElementById('save-pnr-btn-wrapper') 
        ? `<button onclick="savePnrToDashboard('${data.pnr}')" class="px-4 py-2 bg-primary/10 hover:bg-primary/20 text-primary dark:text-sky-400 text-sm font-semibold rounded-lg">💾 Save PNR</button>` 
        : '';

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up">
          <div class="flex flex-wrap items-center justify-between border-b border-gray-100 dark:border-slate-800 pb-4 mb-4 gap-4">
            <div>
              <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">PNR Status Result</span>
              <h2 class="text-2xl font-black text-gray-800 dark:text-white mt-1">PNR: ${data.pnr}</h2>
            </div>
            <div class="flex items-center gap-2">
              ${saveBtn}
              <span class="px-3 py-1.5 rounded-full text-xs font-bold bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                ${data.chart_status}
              </span>
            </div>
          </div>
          
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl">
              <p class="text-xs text-gray-500 dark:text-gray-400">Train Info</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1">${data.train_number} - ${data.train_name}</p>
            </div>
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl">
              <p class="text-xs text-gray-500 dark:text-gray-400">Journey Details</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1">${data.boarding_station} ➔ ${data.destination_station}</p>
            </div>
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl">
              <p class="text-xs text-gray-500 dark:text-gray-400">Travel Date</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1">${data.journey_date}</p>
            </div>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-left border-collapse">
              <thead>
                <tr class="bg-gray-50 dark:bg-slate-800/60 text-gray-600 dark:text-gray-400 text-xs font-bold uppercase">
                  <th class="px-6 py-3 rounded-l-xl">Passenger</th>
                  <th class="px-6 py-3">Booking Status</th>
                  <th class="px-6 py-3">Coach / Berth</th>
                  <th class="px-6 py-3 rounded-r-xl">Current Status</th>
                </tr>
              </thead>
              <tbody>
                ${rows}
              </tbody>
            </table>
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// feature 2: Live Status
function handleLiveStatusSearch(form) {
  const trainNo = form.querySelector('[name="train_no"]').value.trim();
  if (trainNo.length !== 5 || isNaN(trainNo)) {
    alert("Please enter a valid 5-digit train number.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/live-status/${trainNo}`)
    .then(res => {
      if (!res.ok) throw new Error("Train running status not found.");
      return res.json();
    })
    .then(data => {
      // Build vertical animated timeline
      let timelineHtml = '';
      data.timeline.forEach((stop, index) => {
        let nodeClass = stop.status; // passed, current, upcoming
        let statusBadge = '';
        if (stop.status === 'current') {
          statusBadge = `<span class="ml-2 px-2 py-0.5 text-[10px] font-bold bg-red-500 text-white rounded animate-pulse">CURRENT LOCATION</span>`;
        }
        
        timelineHtml += `
          <div class="timeline-node ${nodeClass} pb-8">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div>
                <h4 class="font-bold text-gray-800 dark:text-white flex items-center">
                  ${stop.station_code} - ${stop.station_name} ${statusBadge}
                </h4>
                <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">Platform ${stop.platform || '1'} | Distance: ${stop.distance} km</p>
              </div>
              <div class="text-right text-xs">
                <p class="text-gray-600 dark:text-gray-400"><span class="text-gray-400 dark:text-gray-500">Sch:</span> Arr: ${stop.scheduled_arrival} | Dep: ${stop.scheduled_departure}</p>
                <p class="font-semibold text-primary dark:text-sky-400 mt-0.5"><span class="text-gray-400 dark:text-gray-500 font-normal">Act:</span> Arr: ${stop.actual_arrival} | Dep: ${stop.actual_departure}</p>
              </div>
            </div>
          </div>
        `;
      });

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up">
          <div class="flex flex-wrap items-center justify-between border-b border-gray-100 dark:border-slate-800 pb-4 mb-6 gap-4">
            <div>
              <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Live Running Status</span>
              <h2 class="text-2xl font-black text-gray-800 dark:text-white mt-1">${data.train_number} - ${data.train_name}</h2>
            </div>
            <div>
              <span class="px-4 py-2 rounded-xl text-sm font-black ${data.delay === 0 ? 'bg-green-100 text-green-800 dark:bg-green-950/40 dark:text-green-400' : 'bg-red-100 text-red-800 dark:bg-red-950/40 dark:text-red-400'}">
                ${data.running_status}
              </span>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl text-center">
              <p class="text-xs text-gray-500 dark:text-gray-400">Current Station</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1 text-lg">${data.current_station}</p>
            </div>
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl text-center">
              <p class="text-xs text-gray-500 dark:text-gray-400">Next Station</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1 text-lg">${data.next_station}</p>
            </div>
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl text-center">
              <p class="text-xs text-gray-500 dark:text-gray-400">Delay</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1 text-lg">${data.delay} Mins</p>
            </div>
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl text-center">
              <p class="text-xs text-gray-500 dark:text-gray-400">Platform Number</p>
              <p class="font-bold text-gray-800 dark:text-white mt-1 text-lg">PF ${data.platform || '1'}</p>
            </div>
          </div>

          <!-- Vertical Timeline container -->
          <div class="relative pl-4 mt-4 max-w-2xl mx-auto">
            <div class="timeline-stem"></div>
            ${timelineHtml}
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// feature 3: Train between stations
function handleTrainsBetweenSearch(form) {
  const source = form.querySelector('[name="source"]').value.trim().toUpperCase();
  const destination = form.querySelector('[name="destination"]').value.trim().toUpperCase();
  const date = form.querySelector('[name="date"]').value;
  
  if (!source || !destination) {
    alert("Please enter source and destination stations.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/trains-between?source=${source}&destination=${destination}&date=${date}`)
    .then(res => res.json())
    .then(data => {
      let listHtml = '';
      if (!data.trains || data.trains.length === 0) {
        listHtml = `<p class="text-center py-6 text-gray-500 dark:text-gray-400">No trains available between these stations on this date.</p>`;
      } else {
        data.trains.forEach(t => {
          listHtml += `
            <div class="p-5 border border-gray-100 dark:border-slate-800 rounded-2xl flex flex-wrap items-center justify-between gap-4 hover:border-primary/30 dark:hover:border-sky-500/30">
              <div>
                <h3 class="font-bold text-gray-800 dark:text-white text-lg">${t.number} - ${t.name}</h3>
                <p class="text-xs text-gray-500 mt-1 dark:text-gray-400">Running Days: ${t.running_days.join(', ')}</p>
              </div>
              <div class="flex items-center gap-6">
                <div class="text-center">
                  <p class="text-xs text-gray-400">Departure</p>
                  <p class="font-bold text-gray-700 dark:text-gray-300 mt-0.5">${t.departure}</p>
                </div>
                <div class="w-12 h-0.5 bg-gray-300 dark:bg-slate-700 relative">
                  <span class="absolute -top-2 left-1/2 -translate-x-1/2 text-[9px] text-gray-400">➔</span>
                </div>
                <div class="text-center">
                  <p class="text-xs text-gray-400">Arrival</p>
                  <p class="font-bold text-gray-700 dark:text-gray-300 mt-0.5">${t.arrival}</p>
                </div>
                <div class="text-center">
                  <p class="text-xs text-gray-400">Duration</p>
                  <p class="text-xs font-semibold text-gray-600 dark:text-gray-400 mt-0.5">${t.duration}</p>
                </div>
              </div>
              <div class="flex gap-2">
                <button onclick="autofillSeatChecker('${t.number}', '${source}', '${destination}')" class="px-3.5 py-2 text-xs font-semibold bg-primary text-white rounded-xl hover:bg-primary-hover shadow-md">Check Seats</button>
                <button onclick="autofillFareCalculator('${t.number}')" class="px-3.5 py-2 text-xs font-semibold bg-gray-100 hover:bg-gray-200 text-gray-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700 rounded-xl">Calculate Fare</button>
              </div>
            </div>
          `;
        });
      }

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up">
          <div class="border-b border-gray-100 dark:border-slate-800 pb-4 mb-6">
            <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Search Results</span>
            <h2 class="text-2xl font-black text-gray-800 dark:text-white mt-1">Trains: ${data.source_name} ➔ ${data.destination_name}</h2>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">Journey Date: ${data.date || 'Any Date'}</p>
          </div>
          <div class="flex flex-col gap-4">
            ${listHtml}
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// Autofill helpers to sync tabs
window.autofillSeatChecker = function(train, src, dest) {
  document.getElementById('seats-train-no').value = train;
  document.getElementById('seats-source').value = src;
  document.getElementById('seats-destination').value = dest;
  document.getElementById('tab-btn-seat').click();
}

window.autofillFareCalculator = function(train) {
  document.getElementById('fare-train-no').value = train;
  document.getElementById('tab-btn-fare').click();
}

// feature 4: Seat Availability
function handleSeatSearch(form) {
  const trainNo = form.querySelector('[name="train_no"]').value.trim();
  const date = form.querySelector('[name="date"]').value;
  const travelClass = form.querySelector('[name="travel_class"]').value;
  const source = form.querySelector('[name="source"]').value.trim().toUpperCase();
  const destination = form.querySelector('[name="destination"]').value.trim().toUpperCase();

  if (!trainNo || !date || !source || !destination) {
    alert("Please fill out all search parameters.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/seats?train_no=${trainNo}&date=${date}&travel_class=${travelClass}&source=${source}&destination=${destination}`)
    .then(res => res.json())
    .then(data => {
      // Color probability meter
      let colorClass = 'text-green-500 bg-green-50 dark:bg-green-950/20';
      const prob = parseInt(data.confirmation_probability);
      if (prob < 40) {
        colorClass = 'text-red-500 bg-red-50 dark:bg-red-950/20';
      } else if (prob < 80) {
        colorClass = 'text-yellow-500 bg-yellow-50 dark:bg-yellow-950/20';
      }

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up max-w-xl mx-auto">
          <div class="text-center border-b border-gray-100 dark:border-slate-800 pb-4 mb-6">
            <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Seat Availability Checker</span>
            <h2 class="text-xl font-black text-gray-800 dark:text-white mt-1">${data.train_name} (${data.train_number})</h2>
            <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">${data.source} ➔ ${data.destination} | Class: ${data.travel_class} | Date: ${data.date}</p>
          </div>

          <div class="flex flex-col items-center justify-center py-4">
            <div class="text-3xl font-black ${data.available_seats > 0 ? 'text-green-500' : 'text-yellow-500'}">
              ${data.status}
            </div>
            <p class="text-xs text-gray-400 mt-1">Current Availability Status</p>
          </div>

          <div class="grid grid-cols-2 gap-4 mt-6">
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl text-center">
              <p class="text-xs text-gray-500 dark:text-gray-400">RAC Status</p>
              <p class="font-bold text-gray-700 dark:text-gray-300 mt-1">${data.rac_status}</p>
            </div>
            <div class="p-4 bg-gray-50/50 dark:bg-slate-800/40 rounded-2xl text-center">
              <p class="text-xs text-gray-500 dark:text-gray-400">Waitlist status</p>
              <p class="font-bold text-gray-700 dark:text-gray-300 mt-1">${data.waiting_list_status}</p>
            </div>
          </div>

          <div class="mt-6 p-4 rounded-2xl flex items-center justify-between ${colorClass}">
            <div>
              <p class="text-sm font-semibold text-gray-800 dark:text-gray-300">Confirmation Probability</p>
              <p class="text-xs text-gray-500 dark:text-gray-400 mt-0.5">Based on historical ticketing trends</p>
            </div>
            <div class="text-2xl font-black">
              ${data.confirmation_probability}
            </div>
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// feature 5: Fare Calculator
function handleFareSearch(form) {
  const trainNo = form.querySelector('[name="train_no"]').value.trim();
  const travelClass = form.querySelector('[name="travel_class"]').value;
  const passengerCount = form.querySelector('[name="passenger_count"]').value;

  if (!trainNo) {
    alert("Please enter a train number.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/fare?train_no=${trainNo}&travel_class=${travelClass}&passenger_count=${passengerCount}`)
    .then(res => res.json())
    .then(data => {
      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up max-w-md mx-auto">
          <div class="text-center border-b border-gray-100 dark:border-slate-800 pb-4 mb-4">
            <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Fare Calculation Receipt</span>
            <h2 class="text-lg font-black text-gray-800 dark:text-white mt-1">${data.train_name}</h2>
            <p class="text-xs text-gray-400 mt-0.5">Class: ${data.travel_class} | Passengers: ${data.passenger_count}</p>
          </div>

          <div class="space-y-3.5 my-6 text-sm">
            <div class="flex justify-between">
              <span class="text-gray-500 dark:text-gray-400">Base Fare</span>
              <span class="font-bold text-gray-700 dark:text-gray-300">₹${data.base_fare}.00</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500 dark:text-gray-400">Reservation & Superfast Charges</span>
              <span class="font-bold text-gray-700 dark:text-gray-300">₹${data.reservation_charges}.00</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500 dark:text-gray-400">GST (5% where applicable)</span>
              <span class="font-bold text-gray-700 dark:text-gray-300">₹${data.gst}.00</span>
            </div>
            <div class="border-t border-dashed border-gray-200 dark:border-slate-800 pt-3 flex justify-between text-base font-black">
              <span class="text-gray-800 dark:text-white">Total Fare</span>
              <span class="text-primary dark:text-sky-400">₹${data.total_fare}.00</span>
            </div>
          </div>

          <div class="text-center text-[10px] text-gray-400 border-t border-gray-100 dark:border-slate-800 pt-3">
            *Final fares might vary slightly depending on concession criteria or booking gateway fees.
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// feature 6: Train Schedule
function handleScheduleSearch(form) {
  const trainNo = form.querySelector('[name="train_no"]').value.trim();
  if (trainNo.length !== 5 || isNaN(trainNo)) {
    alert("Please enter a 5-digit train number.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/schedule/${trainNo}`)
    .then(res => {
      if (!res.ok) throw new Error("Train schedule not found.");
      return res.json();
    })
    .then(data => {
      let timelineNodes = '';
      data.schedule.forEach(stop => {
        timelineNodes += `
          <div class="timeline-node passed pb-6">
            <div class="flex justify-between items-start">
              <div>
                <h4 class="font-bold text-gray-800 dark:text-white">${stop.station_code} - ${stop.station_name}</h4>
                <p class="text-xs text-gray-500 dark:text-gray-400 mt-0.5">Platform ${stop.platform || '1'} | Distance: ${stop.distance} km</p>
              </div>
              <div class="text-right text-xs text-gray-600 dark:text-gray-400">
                <p>Arrival: <strong class="text-gray-800 dark:text-white">${stop.arrival}</strong></p>
                <p>Departure: <strong class="text-gray-800 dark:text-white">${stop.departure}</strong></p>
                <p class="text-[10px] mt-0.5 text-gray-400">Halt: ${stop.halt} mins</p>
              </div>
            </div>
          </div>
        `;
      });

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up">
          <div class="flex flex-wrap items-center justify-between border-b border-gray-100 dark:border-slate-800 pb-4 mb-6 gap-4">
            <div>
              <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Train Schedule Route</span>
              <h2 class="text-2xl font-black text-gray-800 dark:text-white mt-1">${data.number} - ${data.name}</h2>
              <p class="text-xs text-gray-500 mt-1 dark:text-gray-400">Type: ${data.type} | Running Days: ${data.running_days.join(', ')}</p>
            </div>
            <button onclick="saveTrainToFavorites('${data.number}', '${data.name}')" class="px-4 py-2 bg-primary/10 hover:bg-primary/20 text-primary dark:text-sky-400 text-sm font-semibold rounded-lg">⭐ Add Favorite</button>
          </div>

          <div class="relative pl-4 max-w-2xl mx-auto">
            <div class="timeline-stem"></div>
            ${timelineNodes}
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// Add favorite train helper
window.saveTrainToFavorites = function(num, name) {
  const formBody = new URLSearchParams();
  formBody.append('train_number', num);
  formBody.append('train_name', name);
  
  fetch('/dashboard/favorites/add', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: formBody
  })
  .then(res => res.json())
  .then(data => {
    alert(data.message || "Action processed.");
  })
  .catch(err => alert("Please log in to save favorite trains."));
}

window.savePnrToDashboard = function(pnr) {
  const note = prompt("Enter a brief description/note for this PNR (e.g., 'Mom travelling'):") || '';
  const formBody = new URLSearchParams();
  formBody.append('pnr_number', pnr);
  formBody.append('note', note);
  
  fetch('/dashboard/pnrs/add', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: formBody
  })
  .then(res => res.json())
  .then(data => {
    alert(data.message || "Action processed.");
  })
  .catch(err => alert("Please log in to save PNR codes."));
}

// feature 7: Station Finder
function handleStationSearch(form) {
  const query = form.querySelector('[name="query"]').value.trim();
  if (query.length < 2) {
    alert("Please enter at least 2 characters.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/stations?query=${query}`)
    .then(res => res.json())
    .then(data => {
      let cards = '';
      if (data.length === 0) {
        cards = `<p class="text-center py-6 text-gray-500 dark:text-gray-400">No stations matching details found.</p>`;
      } else {
        data.forEach(st => {
          cards += `
            <div class="p-5 border border-gray-100 dark:border-slate-800 rounded-2xl flex flex-wrap justify-between items-center gap-4 hover:border-primary/20">
              <div>
                <h3 class="font-bold text-gray-800 dark:text-white text-lg">${st.name} (${st.code})</h3>
                <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">Zone: ${st.zone} | Platforms: ${st.platforms}</p>
              </div>
              <div class="text-right">
                <span class="text-xs text-gray-400">Nearby hubs:</span>
                <div class="flex gap-1.5 mt-1">
                  ${st.nearby.map(n => `<span class="px-2 py-0.5 bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300 rounded text-xs font-semibold">${n}</span>`).join('')}
                </div>
              </div>
            </div>
          `;
        });
      }

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up">
          <div class="border-b border-gray-100 dark:border-slate-800 pb-4 mb-6">
            <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Station Finder Results</span>
            <h2 class="text-2xl font-black text-gray-800 dark:text-white mt-1">Search Query: "${query.toUpperCase()}"</h2>
          </div>
          <div class="flex flex-col gap-4">
            ${cards}
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// feature 8: Coach Position Finder
function handleCoachSearch(form) {
  const trainNo = form.querySelector('[name="train_no"]').value.trim();
  if (trainNo.length !== 5 || isNaN(trainNo)) {
    alert("Please enter a 5-digit train number.");
    return;
  }
  prepareResultsContainer();

  fetch(`/api/coach-position/${trainNo}`)
    .then(res => res.json())
    .then(data => {
      let coachesHtml = '';
      data.coaches.forEach((c, index) => {
        let specialClass = '';
        if (c === 'ENGINE') {
          specialClass = 'engine';
        } else if (c === 'PC') {
          specialClass = 'pantry';
        }
        
        coachesHtml += `
          <div class="flex items-center">
            <div class="coach-box ${specialClass}">
              <span>${c}</span>
              <span class="text-[9px] opacity-75 font-normal">Pos: ${index + 1}</span>
            </div>
            ${index < data.coaches.length - 1 ? '<div class="coach-link"></div>' : ''}
          </div>
        `;
      });

      const container = document.getElementById('search-results');
      container.innerHTML = `
        <div class="glass-premium p-6 rounded-3xl animate-slide-up">
          <div class="border-b border-gray-100 dark:border-slate-800 pb-4 mb-6">
            <span class="text-xs font-semibold text-primary dark:text-sky-400 uppercase tracking-wider">Coach Position Finder</span>
            <h2 class="text-2xl font-black text-gray-800 dark:text-white mt-1">${data.train_name} (${data.train_number})</h2>
            <p class="text-xs text-gray-500 mt-1 dark:text-gray-400">Engine Orientation: **${data.engine_position}** facing</p>
          </div>

          <div class="overflow-x-auto py-6 px-4 flex items-center bg-slate-50 dark:bg-slate-900/60 rounded-2xl scrollbar-thin">
            <div class="flex items-center gap-0">
              ${coachesHtml}
            </div>
          </div>
        </div>
      `;
    })
    .catch(err => showResultError(err.message));
}

// 5. AI Railway Assistant Chatbot
function initChatbot() {
  const chatToggle = document.getElementById('chat-toggle');
  const chatWindow = document.getElementById('chat-window');
  const chatClose = document.getElementById('chat-close');
  const chatForm = document.getElementById('chat-form');
  const chatInput = document.getElementById('chat-input');
  const chatMessages = document.getElementById('chat-messages');

  if (!chatToggle) return;

  chatToggle.addEventListener('click', () => {
    chatWindow.classList.remove('hidden');
    chatToggle.classList.add('hidden');
    chatInput.focus();
  });

  chatClose.addEventListener('click', () => {
    chatWindow.classList.add('hidden');
    chatToggle.classList.remove('hidden');
  });

  chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const text = chatInput.value.trim();
    if (!text) return;

    // Append user bubble
    appendMessage(text, 'user');
    chatInput.value = '';

    // Append typing indicator
    const typingId = appendTypingIndicator();

    // Call API
    fetch('/api/chatbot', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    })
    .then(res => res.json())
    .then(data => {
      removeTypingIndicator(typingId);
      appendMessage(data.reply, 'bot');
    })
    .catch(err => {
      removeTypingIndicator(typingId);
      appendMessage("Sorry, I encountered an issue connecting to the assistant. Please try again.", 'bot');
    });
  });

  function appendMessage(text, sender) {
    const bubble = document.createElement('div');
    bubble.className = sender === 'user' 
      ? 'bg-primary text-white ml-auto max-w-[80%] p-3 rounded-2xl rounded-tr-none text-sm leading-relaxed shadow-sm'
      : 'bg-gray-100 text-gray-800 dark:bg-slate-800 dark:text-gray-200 mr-auto max-w-[80%] p-3 rounded-2xl rounded-tl-none text-sm leading-relaxed shadow-sm';
    
    // Parse simplified markdown in bot responses
    if (sender === 'bot') {
      let formatted = text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/- (.*?)\n/g, '• $1<br>')
        .replace(/\n/g, '<br>');
      bubble.innerHTML = formatted;
    } else {
      bubble.textContent = text;
    }

    const wrapper = document.createElement('div');
    wrapper.className = 'flex w-full mb-3';
    wrapper.appendChild(bubble);
    
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function appendTypingIndicator() {
    const indicatorId = 'typing-' + Date.now();
    const wrapper = document.createElement('div');
    wrapper.id = indicatorId;
    wrapper.className = 'flex w-full mb-3';
    
    wrapper.innerHTML = `
      <div class="bg-gray-100 dark:bg-slate-800 mr-auto p-3 rounded-2xl rounded-tl-none flex gap-1 items-center">
        <span class="w-1.5 h-1.5 bg-gray-500 rounded-full animate-bounce" style="animation-delay: 0.1s"></span>
        <span class="w-1.5 h-1.5 bg-gray-500 rounded-full animate-bounce" style="animation-delay: 0.2s"></span>
        <span class="w-1.5 h-1.5 bg-gray-500 rounded-full animate-bounce" style="animation-delay: 0.3s"></span>
      </div>
    `;
    
    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return indicatorId;
  }

  function removeTypingIndicator(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
  }
}
