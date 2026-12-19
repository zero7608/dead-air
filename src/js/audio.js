/* Audio: generated chiptune via WebAudio (no files needed for v1) + sfx synth */
"use strict";

const Audio = {
  ctx: null, master: null, musicGain: null, muted: false,
  currentTrack: null, trackTimer: null,

  init() {
    try { this.muted = localStorage.getItem('deadair_muted') === '1'; } catch (e) {}
    try {
      this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      this.master = this.ctx.createGain(); this.master.gain.value = this.muted ? 0 : 0.5;
      this.master.connect(this.ctx.destination);
      this.musicGain = this.ctx.createGain(); this.musicGain.gain.value = 0.35;
      this.musicGain.connect(this.master);
      this.roomGain = this.ctx.createGain(); this.roomGain.gain.value = 0.6;
      this.roomGain.connect(this.master);
      // two seconds of white noise, shared by footsteps and room tone
      const n = this.ctx.sampleRate * 2;
      this.noiseBuf = this.ctx.createBuffer(1, n, this.ctx.sampleRate);
      const d = this.noiseBuf.getChannelData(0);
      for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    } catch (e) { console.warn('no audio', e); }
    // resume on first click (autoplay policy)
    document.addEventListener('click', () => {
      if (this.ctx && this.ctx.state === 'suspended') this.ctx.resume();
    }, { once: true });
  },

  /* --- sfx: tiny synth, no assets --- */
  sfx(name) {
    if (!this.ctx || this.muted) return;
    const t = this.ctx.currentTime;
    const o = this.ctx.createOscillator(); const g = this.ctx.createGain();
    o.connect(g); g.connect(this.master);
    const P = {
      click:   ['square', 220, 0.05, 0.15],
      blip:    ['square', 660, 0.04, 0.12],
      pickup:  ['triangle', 523, 0.12, 0.25],
      clue:    ['sine', 880, 0.25, 0.3],
      door:    ['sawtooth', 110, 0.2, 0.2],
      static:  ['sawtooth', 60, 0.3, 0.1],
      sting:   ['square', 196, 0.4, 0.3],
    }[name] || ['square', 440, 0.05, 0.1];
    o.type = P[0]; o.frequency.setValueAtTime(P[1], t);
    g.gain.setValueAtTime(P[3], t);
    g.gain.exponentialRampToValueAtTime(0.001, t + P[2]);
    o.start(t); o.stop(t + P[2] + 0.02);
    if (name === 'pickup') o.frequency.exponentialRampToValueAtTime(1046, t + 0.12);
    if (name === 'clue') { o.frequency.setValueAtTime(880, t); o.frequency.exponentialRampToValueAtTime(1760, t + 0.25); }
  },

  setMuted(m) {
    this.muted = m;
    try { localStorage.setItem('deadair_muted', m ? '1' : '0'); } catch (e) {}
    if (this.master) this.master.gain.value = m ? 0 : 0.5;
    if (!m && Game.scene && Game.scene.music) { this.stop(); this.play(Game.scene.music); }   // music loop stops while muted
  },

  /* --- noise helpers --- */
  _burst(filter, freq, q, vol, dur, dest, t) {
    if (!this.ctx || !this.noiseBuf) return;
    t = t || this.ctx.currentTime;
    const s = this.ctx.createBufferSource(); s.buffer = this.noiseBuf;
    const f = this.ctx.createBiquadFilter(); f.type = filter; f.frequency.value = freq; f.Q.value = q;
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    s.connect(f); f.connect(g); g.connect(dest || this.master);
    s.start(t, Math.random() * 1.5); s.stop(t + dur + 0.02);
  },
  _tone(type, freq, vol, dur, dest, t) {
    if (!this.ctx) return;
    this._note(type, freq, t || this.ctx.currentTime, dur, vol, dest || this.roomGain);
  },

  /* --- footsteps: the floor decides the sound --- */
  step(floor) {
    if (!this.ctx || this.muted) return;
    const F = { wood: ['bandpass', 520, 1.2, 0.22, 0.07], tile: ['highpass', 1800, 0.7, 0.12, 0.04],
                street: ['bandpass', 900, 0.8, 0.14, 0.05], grass: ['lowpass', 500, 0.5, 0.1, 0.09],
                metal: ['bandpass', 1400, 3, 0.16, 0.06] }[floor || 'wood'];
    this._burst(F[0], F[1] * (0.9 + Math.random() * 0.2), F[2], F[3], F[4]);
    if (floor === 'metal') this._tone('square', 310 + Math.random() * 40, 0.025, 0.12, this.master);
  },

  /* --- room tone: looping beds and little scheduled noises, per scene --- */
  room(kinds) {
    this.stopRoom();
    if (!this.ctx || !kinds || !kinds.length) return;
    const gen = this._roomGen = (this._roomGen || 0) + 1;
    const live = () => gen === this._roomGen;
    const every = (min, max, fn) => {          // fire fn at random intervals while this room lasts
      const slot = this._roomTimers.length;   // one live timer per sound, reused
      const go = () => { if (!live()) return; if (!this.muted) fn(); this._roomTimers[slot] = setTimeout(go, (min + Math.random() * (max - min)) * 1000); };
      this._roomTimers[slot] = setTimeout(go, Math.random() * min * 1000);
    };
    const bed = (filter, freq, q, vol, lfo) => {  // continuous filtered noise
      const s = this.ctx.createBufferSource(); s.buffer = this.noiseBuf; s.loop = true;
      const f = this.ctx.createBiquadFilter(); f.type = filter; f.frequency.value = freq; f.Q.value = q;
      const g = this.ctx.createGain(); g.gain.value = vol;
      s.connect(f); f.connect(g); g.connect(this.roomGain); s.start();
      this._roomNodes.push(s);
      if (lfo) {                                  // slow wobble on the filter (wind) or the level (murmur)
        const o = this.ctx.createOscillator(), og = this.ctx.createGain();
        o.frequency.value = lfo[0]; og.gain.value = lfo[1];
        o.connect(og); og.connect(lfo[2] === 'gain' ? g.gain : f.frequency); o.start();
        this._roomNodes.push(o);
      }
    };
    const hum = (freq, vol) => {
      const o = this.ctx.createOscillator(), g = this.ctx.createGain();
      o.type = 'sawtooth'; o.frequency.value = freq; g.gain.value = vol;
      const f = this.ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = freq * 3;
      o.connect(f); f.connect(g); g.connect(this.roomGain); o.start(); this._roomNodes.push(o);
    };
    for (const k of kinds) {
      if (k === 'rain') { bed('lowpass', 1400, 0.4, 0.05); every(0.05, 0.25, () => this._burst('highpass', 3000, 0.5, 0.025, 0.02, this.roomGain)); }
      if (k === 'wind') bed('bandpass', 500, 2.5, 0.09, [0.13, 260]);
      if (k === 'hum') hum(60, 0.012);
      if (k === 'buzz') hum(120, 0.008);
      if (k === 'tick') every(1, 1, () => this._burst('highpass', 3500, 1, 0.05, 0.015, this.roomGain));
      if (k === 'bar') {
        bed('bandpass', 420, 1.1, 0.05, [0.4, 0.025, 'gain']);
        every(2.5, 7, () => { const t = this.ctx.currentTime; this._tone('sine', 2400 + Math.random() * 900, 0.03, 0.25, null, t); this._tone('sine', 3100 + Math.random() * 600, 0.02, 0.2, null, t + 0.07); });
      }
      if (k === 'typewriter') every(4, 9, () => {   // a burst of keys, then the bell
        const t0 = this.ctx.currentTime, n = 8 + Math.floor(Math.random() * 14);
        let t = t0;
        for (let i = 0; i < n; i++) { this._burst('bandpass', 2200, 2, 0.12, 0.025, this.roomGain, t); t += 0.07 + Math.random() * 0.08; }
        if (Math.random() < 0.6) this._tone('sine', 1760, 0.06, 0.6, null, t + 0.05);
      });
      if (k === 'switchboard') every(5, 12, () => {    // a ring, and a plug going in
        const t = this.ctx.currentTime;
        if (Math.random() < 0.6) for (let r = 0; r < 2; r++) { this._tone('square', 440, 0.012, 0.35, null, t + r * 0.5); this._tone('square', 480, 0.012, 0.35, null, t + r * 0.5); }
        else this._burst('bandpass', 1200, 4, 0.12, 0.04, this.roomGain, t);
      });
      if (k === 'radio') { bed('bandpass', 1800, 0.8, 0.012); every(6, 14, () => this._burst('bandpass', 1500, 0.6, 0.07, 0.5 + Math.random() * 0.8, this.roomGain)); }
      if (k === 'diner') every(9, 18, () => { const t = this.ctx.currentTime; this._tone('sine', 2093, 0.05, 0.9, null, t); this._tone('sine', 2637, 0.025, 0.7, null, t); });   // order-up bell
      if (k === 'purr') bed('lowpass', 180, 0.8, 0.05, [24, 0.04, 'gain']);
    }
  },
  stopRoom() {
    this._roomGen = (this._roomGen || 0) + 1;
    for (const id of this._roomTimers || []) clearTimeout(id);
    for (const n of this._roomNodes || []) { try { n.stop(); } catch (e) {} }
    this._roomTimers = []; this._roomNodes = [];
  },

  /* --- music: simple generated loop; track = {bpm, bass:[], lead:[]} midi-ish --- */
  play(trackId) {
    if (!this.ctx || this.currentTrack === trackId) return;
    this.stop();
    const tr = MUSIC[trackId]; if (!tr) return;
    tr._id = Math.random();   // invalidate any running loop for this track
    this.currentTrack = trackId;
    this._playLoop(tr, trackId);
  },
  stop() {
    if (this.trackTimer) { clearTimeout(this.trackTimer); this.trackTimer = null; }
    this.currentTrack = null;
  },
  _playLoop(tr, trackId) {
    if (this.muted || !this.ctx) return;
    const stepDur = 60 / tr.bpm / 2;
    let step = 0;
    const myId = tr._id;
    const tick = () => {
      if (this.currentTrack !== trackId || tr._id !== myId) return;
      const t = this.ctx.currentTime;
      const b = tr.bass[step % tr.bass.length];
      const l = tr.lead[step % tr.lead.length];
      if (b !== null) this._note('triangle', 55 * Math.pow(2, b / 12), t, stepDur * 0.9, 0.5, this.musicGain);
      if (l !== null) this._note('square', 220 * Math.pow(2, l / 12), t, stepDur * 0.7, 0.25, this.musicGain);
      step++;
      this.trackTimer = setTimeout(tick, stepDur * 1000);
    };
    tick();
  },
  _note(type, freq, t, dur, vol, dest) {
    const o = this.ctx.createOscillator(); const g = this.ctx.createGain();
    o.type = type; o.frequency.value = freq;
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    o.connect(g); g.connect(dest);
    o.start(t); o.stop(t + dur);
  },
};

/* MUSIC data filled by data/music.js */
const MUSIC = {};