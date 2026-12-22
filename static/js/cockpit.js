/**
 * Main Cockpit EFB Client Controller
 * Controls voice recognition, checklist progression, PFD HUD updates,
 * and Mistral AI emergency diagnostics.
 */

document.addEventListener('DOMContentLoaded', () => {
  // UI References
  const pttBtn = document.getElementById('pttBtn');
  const symptomInput = document.getElementById('symptomInput');
  const diagnoseBtn = document.getElementById('diagnoseBtn');
  const aircraftSelect = document.getElementById('aircraftSelect');
  const scenarioCards = document.querySelectorAll('.scenario-card');
  const qrhContent = document.getElementById('qrhContent');

  // Master Annunciator Elements
  const masterWarning = document.getElementById('masterWarning');
  const masterCaution = document.getElementById('masterCaution');
  const masterStatus = document.getElementById('masterStatus');

  // PFD Elements
  const horizon = document.getElementById('horizon');
  const tapeSpeedVal = document.getElementById('tapeSpeedVal');
  const tapeAltVal = document.getElementById('tapeAltVal');
  const eng1Fill = document.getElementById('eng1Fill');
  const eng2Fill = document.getElementById('eng2Fill');
  const eng1Val = document.getElementById('eng1Val');
  const eng2Val = document.getElementById('eng2Val');

  let currentDiagnosis = null;
  let recognition = null;
  let isRecording = false;

  // Initialize Speech Recognition (Web Speech API)
  if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      isRecording = true;
      pttBtn.classList.add('recording');
      pttBtn.innerHTML = `<span>🔴</span> TRANSMITTING...`;
      window.cockpitAudio.playMicClick(true);
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      symptomInput.value = transcript;
    };

    recognition.onerror = (event) => {
      console.warn('Speech recognition error:', event.error);
      stopRecording();
    };

    recognition.onend = () => {
      stopRecording();
      if (symptomInput.value.trim().length > 3) {
        runDiagnosis();
      }
    };
  } else {
    pttBtn.title = 'Speech Recognition not supported in this browser. Use text input.';
  }

  function startRecording() {
    if (!recognition) return;
    try {
      recognition.start();
    } catch (e) {
      console.error(e);
    }
  }

  function stopRecording() {
    isRecording = false;
    pttBtn.classList.remove('recording');
    pttBtn.innerHTML = `<span>🎙️</span> PTT MIC`;
    window.cockpitAudio.playMicClick(false);
  }

  pttBtn.addEventListener('click', () => {
    if (isRecording) {
      if (recognition) recognition.stop();
    } else {
      startRecording();
    }
  });

  // Diagnose Button
  diagnoseBtn.addEventListener('click', runDiagnosis);
  symptomInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') runDiagnosis();
  });

  // Scenario Cards Trigger
  scenarioCards.forEach(card => {
    card.addEventListener('click', () => {
      scenarioCards.forEach(c => c.classList.remove('active'));
      card.classList.add('active');

      const code = card.getAttribute('data-code');
      loadOfficialScenario(code);
    });
  });

  // Reset Annunciators
  function resetAnnunciators() {
    masterWarning.classList.remove('active');
    masterCaution.classList.remove('active');
    window.cockpitAudio.stopMasterWarning();
  }

  // Trigger Annunciators
  function triggerAnnunciators(level) {
    resetAnnunciators();
    if (level === 'RED' || level === 'CRITICAL') {
      masterWarning.classList.add('active');
      window.cockpitAudio.playMasterWarning();
    } else {
      masterCaution.classList.add('active');
      window.cockpitAudio.playMasterCaution();
    }
  }

  // Run AI Diagnosis via Mistral
  async function runDiagnosis() {
    const text = symptomInput.value.trim();
    if (!text) {
      alert('Please enter or speak emergency symptoms.');
      return;
    }

    diagnoseBtn.disabled = true;
    diagnoseBtn.innerHTML = `<span>⏳</span> ANALYZING...`;

    try {
      const response = await fetch('/api/diagnose', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          symptoms: text,
          aircraft: aircraftSelect.value
        })
      });

      const res = await response.json();
      if (res.status === 'success') {
        currentDiagnosis = res.data;
        renderEmergencyProcedure(res.data);
        updatePFDTelemetry(res.data.matched_code || 'DEFAULT');
      } else {
        alert('Diagnostic Error: ' + (res.message || 'Unknown error'));
      }
    } catch (err) {
      console.error(err);
      alert('Connection error with Flask server.');
    } finally {
      diagnoseBtn.disabled = false;
      diagnoseBtn.innerHTML = `<span>⚡</span> DIAGNOSE`;
    }
  }

  // Load Official Pre-indexed Scenario
  async function loadOfficialScenario(code) {
    try {
      const response = await fetch(`/api/scenario/${code}`);
      const res = await response.json();
      if (res.status === 'success') {
        currentDiagnosis = res.data;
        renderEmergencyProcedure(res.data);
        updatePFDTelemetry(code);
      }
    } catch (err) {
      console.error('Error loading scenario:', err);
    }
  }

  // Render Emergency Procedure to EFB Main Panel
  function renderEmergencyProcedure(data) {
    triggerAnnunciators(data.urgency_level || data.severity);

    // Announce Voice Alert
    if (data.voice_announcement) {
      window.cockpitAudio.speak(data.voice_announcement, true);
    }

    const isRed = (data.urgency_level === 'RED' || data.severity === 'CRITICAL');
    const memoryItems = data.memory_items || [];
    const secondaryItems = data.secondary_checklist || [];
    const physics = data.target_physics || {};
    const accident = data.historical_accident || {};

    let html = `
      <!-- Emergency Header Banner -->
      <div class="emergency-banner ${isRed ? 'red' : 'amber'}">
        <div class="emergency-title-box">
          <h2>
            <span>${isRed ? '🚨' : '⚠️'}</span>
            ${data.emergency_title}
          </h2>
          <p>${data.primary_diagnosis}</p>
        </div>
        <div class="voice-alert-badge">
          <span>🔊</span>
          <span>"${data.voice_announcement || 'EXECUTE RECALL ITEMS'}"</span>
          <button class="speak-btn" id="replayVoiceBtn" title="Replay Co-Pilot Voice Callout">▶</button>
        </div>
      </div>

      <!-- Quick Action: Tactical Glide Map -->
      <div style="display:flex; gap:10px; align-items:center;">
        <button class="diagnose-btn" onclick="window.openDiversionMap('${data.matched_code || 'EMERGENCY'}')" style="background:linear-gradient(135deg, #0284c7, #0369a1); width:100%; justify-content:center; padding:9px; font-size:0.82rem;">
          <span>🗺️</span> VIEW DYNAMIC GLIDE CONE & SUITABLE DIVERSION RUNWAYS
        </button>
      </div>

      <!-- Phase 1: RECALL / MEMORY ITEMS (Immediate Action) -->
      <div class="section-card memory">
        <div class="section-header">
          <div class="section-title">
            <span>⚡ PHASE 1: IMMEDIATE RECALL ITEMS</span>
            <span class="badge-recall">MEMORY CRITICAL</span>
          </div>
          <span style="font-size:0.75rem; color:var(--c-muted); font-family:var(--font-mono);" id="memoryProgress">
            0 / ${memoryItems.length} COMPLETED
          </span>
        </div>
        <div class="checklist-container" id="memoryChecklist">
    `;

    memoryItems.forEach((item, idx) => {
      html += `
        <div class="checklist-step" data-id="${item.id || idx}">
          <input type="checkbox" class="step-checkbox" id="mem_step_${idx}">
          <div class="step-info">
            <div class="step-action">${item.action}</div>
            <div class="step-instruction">${item.instruction}</div>
          </div>
        </div>
      `;
    });

    html += `
        </div>
      </div>

      <!-- Flight Physics Targets (Pitch + Power) -->
      <div class="section-card">
        <div class="section-header">
          <div class="section-title">
            <span>📐 AERODYNAMIC TARGET STATE (PITCH + POWER)</span>
          </div>
        </div>
        <div class="physics-grid">
          <div class="physics-box">
            <div class="physics-label">Pitch Attitude</div>
            <div class="physics-val">${physics.pitch_target || 'Level Flight (+3°)'}</div>
          </div>
          <div class="physics-box">
            <div class="physics-label">Engine Thrust (N1)</div>
            <div class="physics-val">${physics.thrust_target || '75% N1'}</div>
          </div>
          <div class="physics-box">
            <div class="physics-label">Safe Airspeed</div>
            <div class="physics-val">${physics.speed_target || '220 kts'}</div>
          </div>
        </div>
      </div>

      <!-- Historical Accident Context & Prevention -->
      <div class="section-card">
        <div class="section-header">
          <div class="section-title">
            <span>🛡️ HISTORICAL ACCIDENT & SAFETY LESSON</span>
          </div>
        </div>
        <div class="accident-box">
          <div class="accident-title">
            <span>✈️</span> Case Study: ${accident.flight || 'Civil Aviation Investigation'} (${accident.aircraft || 'Transport Jet'})
          </div>
          <div class="accident-lesson">
            ${accident.lesson_learned || 'Immediate execution of memory items restores aerodynamic control.'}
          </div>
        </div>
      </div>

      <!-- Phase 2: Secondary / Non-Normal Checklist -->
      <div class="section-card">
        <div class="section-header">
          <div class="section-title">
            <span>📋 PHASE 2: SECONDARY REFERENCE CHECKLIST</span>
          </div>
        </div>
        <div class="checklist-container">
    `;

    secondaryItems.forEach((sec, idx) => {
      html += `
        <div class="checklist-step secondary-step">
          <input type="checkbox" class="step-checkbox" id="sec_step_${idx}">
          <div class="step-info">
            <div class="step-action" style="font-weight: normal; font-size: 0.82rem;">${sec}</div>
          </div>
        </div>
      `;
    });

    html += `
        </div>
      </div>

      <!-- ATC Distress Phraseology -->
      <div class="atc-box">
        <div class="atc-label">📡 Standard ICAO Radiotelephony Distress Message:</div>
        <div class="atc-text" id="atcCalloutText">${data.atc_mayday_callout || 'MAYDAY MAYDAY MAYDAY'}</div>
        <button class="diagnose-btn" id="broadcastAtcBtn" style="margin-top:10px; width:auto; padding:6px 14px; font-size:0.75rem;">
          <span>🎙️</span> Broadcast Distress to ATC
        </button>
      </div>
    `;

    qrhContent.innerHTML = html;

    // Attach Checklist Interactivity
    setupChecklistListeners(memoryItems.length);

    // Replay Voice Button
    const replayBtn = document.getElementById('replayVoiceBtn');
    if (replayBtn) {
      replayBtn.addEventListener('click', () => {
        window.cockpitAudio.speak(data.voice_announcement, true);
      });
    }

    // Broadcast ATC button
    const broadcastAtcBtn = document.getElementById('broadcastAtcBtn');
    if (broadcastAtcBtn) {
      broadcastAtcBtn.addEventListener('click', () => {
        window.cockpitAudio.playMicClick(true);
        window.cockpitAudio.speak(data.atc_mayday_callout, false);
      });
    }
  }

  // Interactive Checklist Checkboxes
  function setupChecklistListeners(totalMemoryItems) {
    const memorySteps = document.querySelectorAll('#memoryChecklist .checklist-step');
    const progressText = document.getElementById('memoryProgress');

    memorySteps.forEach(step => {
      const checkbox = step.querySelector('.step-checkbox');
      
      const toggle = () => {
        checkbox.checked = !checkbox.checked;
        if (checkbox.checked) {
          step.classList.add('completed');
          window.cockpitAudio.playMasterCaution();
        } else {
          step.classList.remove('completed');
        }

        const completedCount = document.querySelectorAll('#memoryChecklist .checklist-step.completed').length;
        progressText.innerText = `${completedCount} / ${totalMemoryItems} COMPLETED`;

        if (completedCount === totalMemoryItems && totalMemoryItems > 0) {
          progressText.style.color = 'var(--c-normal)';
          progressText.innerText = `ALL MEMORY ITEMS SATISFIED ✓`;
          window.cockpitAudio.speak('Memory items completed. Aircraft stabilized.', false);
        }
      };

      step.addEventListener('click', (e) => {
        if (e.target !== checkbox) toggle();
      });
      checkbox.addEventListener('change', () => {
        if (checkbox.checked) {
          step.classList.add('completed');
        } else {
          step.classList.remove('completed');
        }
      });
    });

    // Secondary steps
    const secondarySteps = document.querySelectorAll('.secondary-step');
    secondarySteps.forEach(step => {
      const checkbox = step.querySelector('.step-checkbox');
      step.addEventListener('click', (e) => {
        if (e.target !== checkbox) checkbox.checked = !checkbox.checked;
        if (checkbox.checked) step.classList.add('completed');
        else step.classList.remove('completed');
      });
    });
  }

  // Update Primary Flight Display (PFD) HUD
  async function updatePFDTelemetry(code) {
    try {
      const res = await fetch(`/api/telemetry/${code}`);
      const data = await res.json();
      if (data.status === 'success') {
        const t = data.telemetry;

        // Animate Horizon: In real PFD, Nose UP (+pitch) moves horizon DOWN, Nose DOWN (-pitch) moves horizon UP
        const pitchPx = (t.pitch || 0) * 5.0;
        const rollDeg = -(t.roll || 0);
        horizon.style.transform = `translate(-50%, calc(-50% + ${pitchPx}px)) rotate(${rollDeg}deg)`;

        // Tapes
        tapeSpeedVal.innerText = Math.round(t.airspeed || 250);
        tapeAltVal.innerText = Math.round(t.altitude || 10000);

        // Engines
        const n1_1 = t.eng1_n1 !== undefined ? t.eng1_n1 : (t.n1 || 70);
        const n1_2 = t.eng2_n1 !== undefined ? t.eng2_n1 : (t.n1 || 70);

        eng1Val.innerText = `${Math.round(n1_1)}%`;
        eng2Val.innerText = `${Math.round(n1_2)}%`;

        eng1Fill.style.width = `${Math.min(100, n1_1)}%`;
        eng2Fill.style.width = `${Math.min(100, n1_2)}%`;

        if (n1_1 < 20 || n1_1 > 95) eng1Fill.classList.add('red');
        else eng1Fill.classList.remove('red');

        if (n1_2 < 20 || n1_2 > 95) eng2Fill.classList.add('red');
        else eng2Fill.classList.remove('red');
      }
    } catch (e) {
      console.warn('PFD update error:', e);
    }
  }

  // --- VIEW TABS & TACTICAL MAP INTEGRATION ---
  const tabQrhBtn = document.getElementById('tabQrhBtn');
  const tabMapBtn = document.getElementById('tabMapBtn');
  const mapContent = document.getElementById('mapContent');
  const sectorSelect = document.getElementById('sectorSelect');
  const mapAltSlider = document.getElementById('mapAltSlider');
  const recalcDiversionBtn = document.getElementById('recalcDiversionBtn');

  function switchTab(target) {
    if (target === 'map') {
      tabQrhBtn.classList.remove('active');
      tabMapBtn.classList.add('active');
      qrhContent.style.display = 'none';
      mapContent.style.display = 'flex';

      // Initialize map on first view & trigger Leaflet resize
      setTimeout(() => {
        if (window.tacticalMap) {
          window.tacticalMap.initMap();
          if (window.tacticalMap.map) {
            window.tacticalMap.map.invalidateSize();
          }
        }
      }, 100);
    } else {
      tabMapBtn.classList.remove('active');
      tabQrhBtn.classList.add('active');
      mapContent.style.display = 'none';
      qrhContent.style.display = 'flex';
    }
  }

  if (tabQrhBtn && tabMapBtn) {
    tabQrhBtn.addEventListener('click', () => switchTab('qrh'));
    tabMapBtn.addEventListener('click', () => switchTab('map'));
  }

  // Map Controls Event Listeners
  if (sectorSelect) {
    sectorSelect.addEventListener('change', (e) => {
      if (window.tacticalMap) {
        window.tacticalMap.setSector(e.target.value);
      }
    });
  }

  if (mapAltSlider) {
    mapAltSlider.addEventListener('input', (e) => {
      if (window.tacticalMap) {
        window.tacticalMap.setAltitude(parseInt(e.target.value, 10));
      }
    });
  }

  if (recalcDiversionBtn) {
    recalcDiversionBtn.addEventListener('click', () => {
      if (window.tacticalMap) {
        window.tacticalMap.evaluateDiversion();
      }
    });
  }

  // Expose global helper to open map directly from QRH
  window.openDiversionMap = function(emergencyCode) {
    if (window.tacticalMap) {
      window.tacticalMap.currentEmergency = emergencyCode || 'DUAL_ENGINE_FAILURE';
    }
    switchTab('map');
  };
});
