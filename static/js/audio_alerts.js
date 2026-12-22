/**
 * Cockpit Audio Synthesizer using Web Audio API
 * Generates realistic Boeing/Airbus Master Warning, Master Caution,
 * Altitude Alerts, and Radio PTT Mic Clicks without external assets.
 */

class CockpitAudio {
  constructor() {
    this.audioCtx = null;
    this.warningInterval = null;
    this.synth = window.speechSynthesis;
  }

  _initContext() {
    if (!this.audioCtx) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      this.audioCtx = new AudioContext();
    }
    if (this.audioCtx.state === 'suspended') {
      this.audioCtx.resume();
    }
  }

  // Master Warning Cavalry Charge / Siren (RED)
  playMasterWarning() {
    this._initContext();
    this.stopMasterWarning(); // Clear any ongoing

    let count = 0;
    const playTone = () => {
      if (count >= 6) { // Run 3 cycles of high-low
        this.stopMasterWarning();
        return;
      }
      const osc = this.audioCtx.createOscillator();
      const gain = this.audioCtx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(count % 2 === 0 ? 880 : 587, this.audioCtx.currentTime);

      gain.gain.setValueAtTime(0.2, this.audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.01, this.audioCtx.currentTime + 0.18);

      osc.connect(gain);
      gain.connect(this.audioCtx.destination);
      osc.start();
      osc.stop(this.audioCtx.currentTime + 0.2);
      count++;
    };

    playTone();
    this.warningInterval = setInterval(playTone, 220);
  }

  stopMasterWarning() {
    if (this.warningInterval) {
      clearInterval(this.warningInterval);
      this.warningInterval = null;
    }
  }

  // Master Caution Chime (AMBER)
  playMasterCaution() {
    this._initContext();
    const osc = this.audioCtx.createOscillator();
    const gain = this.audioCtx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(520, this.audioCtx.currentTime);
    gain.gain.setValueAtTime(0.3, this.audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, this.audioCtx.currentTime + 0.6);

    osc.connect(gain);
    gain.connect(this.audioCtx.destination);
    osc.start();
    osc.stop(this.audioCtx.currentTime + 0.6);
  }

  // PTT Mic Click (Radio Click)
  playMicClick(start = true) {
    this._initContext();
    const osc = this.audioCtx.createOscillator();
    const gain = this.audioCtx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(start ? 2400 : 1800, this.audioCtx.currentTime);
    gain.gain.setValueAtTime(0.08, this.audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, this.audioCtx.currentTime + 0.05);

    osc.connect(gain);
    gain.connect(this.audioCtx.destination);
    osc.start();
    osc.stop(this.audioCtx.currentTime + 0.05);
  }

  // Cockpit Aural Voice Announcement (Speech Synthesis)
  speak(text, priority = false) {
    if (!this.synth) return;

    if (priority) {
      this.synth.cancel(); // Interrupt existing speech for emergency
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.05; // Slightly authoritative brisk pace
    utterance.pitch = 0.95;
    utterance.volume = 1.0;

    // Pick English cockpit voice if available
    const voices = this.synth.getVoices();
    const englishVoices = voices.filter(v => v.lang.startsWith('en'));
    if (englishVoices.length > 0) {
      utterance.voice = englishVoices[0];
    }

    this.synth.speak(utterance);
  }
}

// Global instance
window.cockpitAudio = new CockpitAudio();
