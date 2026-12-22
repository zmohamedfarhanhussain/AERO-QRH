/**
 * Tactical Aeronautical Map & Dynamic Glide Range Engine
 * Integrates Leaflet.js with real-time glide ratio calculations,
 * METAR crosswind decomposition, and Mistral AI emergency diversion advice.
 */

class TacticalMapManager {
  constructor() {
    this.map = null;
    this.aircraftMarker = null;
    this.glideCircle = null;
    this.routeLine = null;
    this.airportMarkers = [];
    this.currentSector = "NYC";
    this.curLat = 40.7300;
    this.curLon = -73.9500;
    this.curAlt = 15000;
    this.aircraftType = "Boeing 737 MAX 8/9";
    this.currentEmergency = "DUAL_ENGINE_FAILURE";
    this.selectedAirport = null;
  }

  // Pre-configured airspace sectors for instant demonstration
  static SECTOR_PRESETS = {
    "NYC": { name: "New York Metro (Hudson River Area)", lat: 40.7500, lon: -73.9800, alt: 14000 },
    "MUMBAI": { name: "Mumbai Terminal Area (VABB / BOM)", lat: 19.1200, lon: 72.9500, alt: 16000 },
    "SFO": { name: "San Francisco Bay (KSFO / KOAK)", lat: 37.6800, lon: -122.2800, alt: 12000 },
    "LONDON": { name: "London Airspace (LHR / LGW)", lat: 51.3500, lon: -0.3000, alt: 15000 },
    "DUBAI": { name: "Dubai TMA (OMDB / DXB)", lat: 25.1800, lon: 55.2200, alt: 13000 }
  };

  initMap() {
    if (this.map) return;

    // Center map on initial coordinates
    this.map = L.map('aeroMap', {
      zoomControl: true,
      attributionControl: false
    }).setView([this.curLat, this.curLon], 10);

    // Free High-Contrast Aeronautical Dark Canvas (Esri ArcGIS - NO API KEY REQUIRED)
    const esriDarkTiles = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      maxZoom: 16,
      subdomains: ['server', 'services'],
      errorTileUrl: 'https://tile.openstreetmap.org/1/0/0.png'
    });

    // Free OpenStreetMap Standard Layer (Fallback)
    const osmTiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 18,
      className: 'osm-dark-filter'
    });

    // Add Esri Dark layer by default
    esriDarkTiles.addTo(this.map);

    // Add layer switcher control in top-right corner
    L.control.layers({
      "Cockpit Dark HUD (Esri)": esriDarkTiles,
      "OpenStreetMap (Aero)": osmTiles
    }, null, { position: 'topright' }).addTo(this.map);

    // Custom SVG Airplane Marker
    const planeIcon = L.divIcon({
      className: 'plane-map-icon',
      html: `<div style="transform: rotate(45deg); font-size: 26px; text-shadow: 0 0 10px #38bdf8;">✈️</div>`,
      iconSize: [30, 30],
      iconAnchor: [15, 15]
    });

    this.aircraftMarker = L.marker([this.curLat, this.curLon], { icon: planeIcon }).addTo(this.map);

    // Initial Glide Footprint Circle
    this.glideCircle = L.circle([this.curLat, this.curLon], {
      color: '#06b6d4',
      fillColor: '#06b6d4',
      fillOpacity: 0.12,
      weight: 2,
      dashArray: '6, 6'
    }).addTo(this.map);

    // Setup map click to allow moving aircraft
    this.map.on('click', (e) => {
      this.setAircraftPosition(e.latlng.lat, e.latlng.lng);
      this.evaluateDiversion();
    });

    // Run initial evaluation
    this.evaluateDiversion();
  }

  setSector(sectorKey) {
    const s = TacticalMapManager.SECTOR_PRESETS[sectorKey];
    if (s) {
      this.currentSector = sectorKey;
      this.curLat = s.lat;
      this.curLon = s.lon;
      this.curAlt = s.alt;
      
      const altSlider = document.getElementById('mapAltSlider');
      const altValDisplay = document.getElementById('mapAltDisplay');
      if (altSlider) altSlider.value = s.alt;
      if (altValDisplay) altValDisplay.innerText = `${s.alt.toLocaleString()} FT`;

      this.setAircraftPosition(s.lat, s.lon);
      this.map.setView([s.lat, s.lon], 10);
      this.evaluateDiversion();
    }
  }

  setAltitude(altFt) {
    this.curAlt = altFt;
    const altValDisplay = document.getElementById('mapAltDisplay');
    if (altValDisplay) altValDisplay.innerText = `${altFt.toLocaleString()} FT`;
    this.evaluateDiversion();
  }

  setAircraftPosition(lat, lon) {
    this.curLat = lat;
    this.curLon = lon;
    if (this.aircraftMarker) {
      this.aircraftMarker.setLatLng([lat, lon]);
    }
    if (this.glideCircle) {
      this.glideCircle.setLatLng([lat, lon]);
    }
  }

  // Calls backend to calculate reachability and retrieve Mistral AI briefing
  async evaluateDiversion() {
    const listContainer = document.getElementById('candidatesList');
    const briefingText = document.getElementById('tacticalBriefingText');
    const glideDistLabel = document.getElementById('glideRadiusDisplay');

    if (listContainer) {
      listContainer.innerHTML = `<div style="text-align:center; padding:20px; color:#94a3b8;">Computing glide footprint & scanning airports...</div>`;
    }

    try {
      const resp = await fetch('/api/diversion/evaluate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          lat: this.curLat,
          lon: this.curLon,
          altitude_ft: this.curAlt,
          aircraft: this.aircraftType,
          emergency_type: this.currentEmergency
        })
      });

      const res = await resp.json();
      if (res.status === 'success') {
        const radiusNm = res.glide_range_nm;
        const candidates = res.candidates || [];
        this.latestCandidates = candidates;
        const briefing = res.briefing || "";

        // Update Glide Circle (1 NM = 1852 meters)
        const radiusMeters = radiusNm * 1852;
        if (this.glideCircle) {
          this.glideCircle.setRadius(radiusMeters);
        }
        if (glideDistLabel) {
          glideDistLabel.innerText = `${radiusNm} NM (${Math.round(radiusNm * 1.852)} KM)`;
        }

        // Render AI Tactical Briefing
        if (briefingText) {
          briefingText.innerHTML = briefing.replace(/\n/g, '<br>');
        }

        // Render Map Markers & Sidebar Cards
        this.renderAirportMarkers(candidates);
        this.renderCandidateCards(candidates);
      }
    } catch (e) {
      console.error('Diversion evaluation error:', e);
    }
  }

  renderAirportMarkers(candidates) {
    // Clear old markers
    this.airportMarkers.forEach(m => this.map.removeLayer(m));
    this.airportMarkers = [];

    candidates.forEach(apt => {
      const isReachable = apt.is_glide_reachable;
      const isSuitable = apt.status === 'SUITABLE';

      let markerColor = '#10b981'; // Green
      if (!isReachable) markerColor = '#ef4444'; // Red
      else if (!isSuitable) markerColor = '#f59e0b'; // Amber

      const icon = L.divIcon({
        className: 'custom-airport-pin',
        html: `<div style="background:${markerColor}; color:#000; font-weight:800; font-size:11px; padding:3px 6px; border-radius:4px; border:1px solid #fff; box-shadow:0 0 8px ${markerColor}; text-align:center;">
                 ${apt.iata || apt.icao}
               </div>`,
        iconSize: [40, 20],
        iconAnchor: [20, 10]
      });

      const marker = L.marker([apt.lat, apt.lon], { icon }).addTo(this.map);

      // Popup Content
      const popupHtml = `
        <div style="font-family:sans-serif; min-width:200px;">
          <h4 style="margin:0 0 4px; color:#0f172a;">${apt.icao} - ${apt.name}</h4>
          <div style="font-size:12px; color:#475569; margin-bottom:6px;">${apt.city}, ${apt.country}</div>
          <div style="font-size:12px; margin-bottom:2px;"><strong>Distance:</strong> ${apt.distance_nm} NM | <strong>Bearing:</strong> ${apt.bearing_deg}°</div>
          <div style="font-size:12px; margin-bottom:2px;"><strong>Runway:</strong> ${apt.longest_runway_ft.toLocaleString()} ft (${apt.surface})</div>
          <div style="font-size:12px; margin-bottom:6px;"><strong>Wind:</strong> ${apt.weather.wind_dir}°@${apt.weather.wind_spd}kt (Xwind: ${apt.crosswind_kts}kt)</div>
          <div style="font-size:12px; font-weight:bold; color:${markerColor};">${apt.status}</div>
          <button onclick="window.tacticalMap.commitDiversion('${apt.icao}')" style="margin-top:8px; width:100%; background:#2563eb; color:#fff; border:none; padding:6px; border-radius:4px; font-weight:bold; cursor:pointer;">
            ✈️ COMMIT DIVERSION
          </button>
        </div>
      `;
      marker.bindPopup(popupHtml);
      this.airportMarkers.push(marker);
    });
  }

  renderCandidateCards(candidates) {
    const container = document.getElementById('candidatesList');
    if (!container) return;

    let html = '';
    candidates.forEach((apt, idx) => {
      const isReachable = apt.is_glide_reachable;
      const isSuitable = apt.status === 'SUITABLE';
      const borderClass = !isReachable ? 'border-red' : (isSuitable ? 'border-green' : 'border-amber');
      const badgeClass = !isReachable ? 'badge-red' : (isSuitable ? 'badge-green' : 'badge-amber');

      html += `
        <div class="airport-candidate-card ${borderClass}" onclick="window.tacticalMap.selectAirport('${apt.icao}')">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
              <span style="font-size:0.95rem; font-weight:800; color:#fff;">${apt.icao} / ${apt.iata || ''}</span>
              <span style="font-size:0.75rem; color:#94a3b8; margin-left:6px;">${apt.name}</span>
            </div>
            <span class="status-badge ${badgeClass}">${apt.status}</span>
          </div>

          <div class="apt-metrics-row">
            <div><strong>Dist:</strong> ${apt.distance_nm} NM</div>
            <div><strong>Track:</strong> ${apt.bearing_deg}°</div>
            <div><strong>Runway:</strong> ${apt.longest_runway_ft.toLocaleString()} ft</div>
            <div><strong>X-Wind:</strong> ${apt.crosswind_kts} kts</div>
          </div>

          <div style="font-size:0.7rem; color:#cbd5e1; margin-top:4px;">
            ${apt.reasons.join(' • ')}
          </div>

          <div style="margin-top:8px; display:flex; justify-content:space-between; align-items:center;">
            <span style="font-size:0.68rem; font-family:monospace; color:#38bdf8;">
              ${apt.is_glide_reachable ? '✅ WITHIN GLIDE CONE' : '❌ OUT OF UNPOWERED RANGE'}
            </span>
            <button class="commit-btn" onclick="event.stopPropagation(); window.tacticalMap.commitDiversion('${apt.icao}')">
              ✈️ COMMIT
            </button>
          </div>
        </div>
      `;
    });

    container.innerHTML = html;
  }

  selectAirport(icao) {
    const marker = this.airportMarkers.find(m => m.getPopup().getContent().includes(icao));
    if (marker) {
      this.map.panTo(marker.getLatLng());
      marker.openPopup();
    }
  }

  commitDiversion(icao) {
    const candidates = this.latestCandidates || [];
    const apt = candidates.find(a => a.icao === icao);
    if (!apt) return;

    // Draw dashed navigation course vector from aircraft to airport
    if (this.routeLine) {
      this.map.removeLayer(this.routeLine);
    }
    this.routeLine = L.polyline([
      [this.curLat, this.curLon],
      [apt.lat, apt.lon]
    ], {
      color: '#facc15',
      weight: 3,
      dashArray: '8, 8'
    }).addTo(this.map);

    const bearing = apt.bearing_deg || 0;
    const dist = apt.distance_nm || 0;

    // Audio announcement & PFD heading update
    const callout = `Diversion committed to ${apt.name}. Fly heading ${bearing} degrees. Distance ${dist} miles.`;
    window.cockpitAudio.speak(callout, true);

    // Update ATC callout in EFB
    const atcBox = document.getElementById('atcCalloutText');
    if (atcBox) {
      atcBox.innerText = `MAYDAY, MAYDAY, MAYDAY. [Callsign], EXPERIENCING EMERGENCY, DIVERTING TO ${apt.icao} (${apt.name}), SQUAWKING 7700, TURNING HEADING ${bearing} DEGREES.`;
    }

    alert(`✈️ DIVERSION COMMITTED TO ${apt.icao}!\n\nTarget Heading: ${bearing}°\nDistance: ${dist} NM\nLongest Runway: ${apt.longest_runway_ft.toLocaleString()} ft\n\nATC Mayday updated and radio transmission ready.`);
  }
}

// Global instance
window.tacticalMap = new TacticalMapManager();
