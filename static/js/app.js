// =============================================================
//  AI Career Guidance — app.js
//  IBM watsonx.ai Granite 4 | Frontend Logic
// =============================================================
'use strict';

/* ---------- State ---------- */
const state = {
  profile: {},
  lastReport: '',
  activeTab: 'explore',
};

/* ---------- DOM ---------- */
const $ = s => document.querySelector(s);
const $$ = s => document.querySelectorAll(s);

/* ---------- Toast ---------- */
function toast(msg, type = 'info', ms = 4500) {
  const el = $('#toast');
  el.textContent = msg;
  el.className = `toast show ${type}`;
  setTimeout(() => { el.className = 'toast'; }, ms);
}

/* ---------- Loader ---------- */
const loaderStepMsgs = [
  'Analyzing your profile…',
  'Matching career paths with IBM Granite…',
  'Generating personalized insights…',
  'Preparing your guidance report…',
];
let loaderInterval = null;

function showLoader(msg = 'IBM Granite AI is working…') {
  $('#loader-msg').textContent = msg;
  $('#loader-overlay').classList.add('show');
  $$('.btn-primary').forEach(b => b.disabled = true);

  let step = 0;
  const stepsEl = $$('.loader-step');
  stepsEl.forEach(s => s.classList.remove('active'));

  loaderInterval = setInterval(() => {
    stepsEl.forEach(s => s.classList.remove('active'));
    if (stepsEl[step]) stepsEl[step].classList.add('active');
    step = (step + 1) % stepsEl.length;
  }, 1800);
}

function hideLoader() {
  clearInterval(loaderInterval);
  $('#loader-overlay').classList.remove('show');
  $$('.btn-primary').forEach(b => b.disabled = false);
}

/* ---------- Tab switching ---------- */
function initTabs() {
  $$('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const tab = btn.dataset.tab;
      $$('.tab-btn').forEach(b => b.classList.toggle('active', b === btn));
      $$('.tab-panel').forEach(p => p.classList.toggle('active', p.id === `tab-${tab}`));
      state.activeTab = tab;
      if (tab === 'history') loadHistory();
    });
  });
}

/* ---------- Skill chips ---------- */
function renderChips(inputId, previewId) {
  const input = document.getElementById(inputId);
  const preview = document.getElementById(previewId);
  if (!input || !preview) return;

  const updateChips = () => {
    const skills = input.value.split(',').map(s => s.trim()).filter(Boolean);
    preview.innerHTML = skills.map(s =>
      `<span class="chip">${s}</span>`
    ).join('');
  };

  input.addEventListener('input', updateChips);
  updateChips();
}

/* ---------- Collect profile form ---------- */
function collectProfile(formPrefix = '') {
  const g = id => document.getElementById(formPrefix + id)?.value?.trim() || '';
  return {
    name:             g('name'),
    age:              g('age'),
    education:        g('education'),
    field_of_study:   g('field_of_study'),
    experience_years: g('experience_years') || '0',
    current_role:     g('current_role'),
    tech_skills:      g('tech_skills'),
    soft_skills:      g('soft_skills'),
    interests:        g('interests'),
    career_goals:     g('career_goals'),
    work_style:       g('work_style'),
    location_pref:    g('location_pref'),
    weekly_hours:     g('weekly_hours') || '10',
    learning_style:   g('learning_style'),
  };
}

/* ---------- Profile preview widget ---------- */
function updateProfilePreview(profile) {
  const el = $('#profile-preview');
  if (!el) return;
  const items = [
    { k: 'Name',       v: profile.name || '—' },
    { k: 'Education',  v: profile.education || '—' },
    { k: 'Field',      v: profile.field_of_study || '—' },
    { k: 'Experience', v: (profile.experience_years || '0') + ' yrs' },
    { k: 'Role',       v: profile.current_role || 'Student' },
  ];
  el.querySelector('.profile-kv').innerHTML = items
    .map(i => `<div class="kv-item"><span>${i.k}:</span> ${i.v}</div>`).join('');
  el.style.display = 'block';
}

/* ---------- Render markdown-ish result ---------- */
function renderResult(raw) {
  if (!raw) return '';
  return raw
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    // headings
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^#### (.+)$/gm, '<h4>$1</h4>')
    // bold
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    // italic
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    // horizontal rule
    .replace(/^---+$/gm, '<hr>')
    // numbered headings like "1. TITLE" at start of line
    .replace(/^(\d+)\.\s+([A-Z][A-Z\s\-/]+)$/gm, '<h2>$1. $2</h2>')
    // bullet lines
    .replace(/^[-•]\s+(.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>\n?)+/gs, m => `<ul>${m}</ul>`)
    // paragraphs
    .replace(/\n{2,}/g, '</p><p>')
    .replace(/\n/g, '<br>')
    .replace(/^/, '<p>').replace(/$/, '</p>');
}

function setResult(bodyId, html) {
  const el = document.getElementById(bodyId);
  if (el) { el.innerHTML = html; state.lastReport = el.innerText; }
}

/* ---------- Copy / Print ---------- */
function copyResult(bodyId) {
  const el = document.getElementById(bodyId);
  if (!el) return;
  navigator.clipboard.writeText(el.innerText || el.textContent).then(() => {
    toast('Copied to clipboard!', 'success', 2500);
  }).catch(() => toast('Copy failed — select text manually.', 'error'));
}

function printResult() { window.print(); }

/* ---------- API call helper ---------- */
async function callAPI(endpoint, body, loaderMsg) {
  showLoader(loaderMsg);
  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const json = await res.json();
    if (!json.success) throw new Error(json.error || 'API call failed.');
    return json;
  } catch (err) {
    toast(`Error: ${err.message}`, 'error', 6000);
    throw err;
  } finally {
    hideLoader();
  }
}

/* =============================================================
   Feature functions
   ============================================================= */

/* 1. Career Paths */
async function getCareerPaths() {
  const profile = collectProfile();

  if (!profile.field_of_study) {
    toast('Please fill in your Field of Study.', 'error'); return;
  }

  updateProfilePreview(profile);
  state.profile = profile;

  const json = await callAPI('/api/career-paths', profile, 'Analyzing your profile and matching career paths…').catch(() => null);
  if (!json) return;

  setResult('career-result-body', renderResult(json.result));
  $('#career-result-section').style.display = 'block';
  $('#career-placeholder').style.display = 'none';
  $('#career-result-body').scrollIntoView({ behavior: 'smooth', block: 'start' });
  toast('✅ Career paths generated!', 'success');
}

/* 2. Skill Gap */
async function getSkillGap() {
  const profile     = collectProfile('sg-');
  const target_role = document.getElementById('sg-target-role')?.value?.trim();

  if (!target_role) { toast('Please enter a Target Role.', 'error'); return; }

  const json = await callAPI('/api/skill-gap', { ...profile, target_role }, `Analyzing skill gaps for ${target_role}…`).catch(() => null);
  if (!json) return;

  setResult('skillgap-result-body', renderResult(json.result));
  $('#skillgap-result-section').style.display = 'block';
  $('#skillgap-placeholder').style.display = 'none';
  $('#skillgap-result-body').scrollIntoView({ behavior: 'smooth', block: 'start' });
  toast('📊 Skill gap analysis complete!', 'success');
}

/* 3. Learning Roadmap */
async function getLearningRoadmap() {
  const profile     = collectProfile('rm-');
  const target_role = document.getElementById('rm-target-role')?.value?.trim();

  if (!target_role) { toast('Please enter a Target Role.', 'error'); return; }

  const json = await callAPI('/api/learning-roadmap', { ...profile, target_role }, `Building your learning roadmap for ${target_role}…`).catch(() => null);
  if (!json) return;

  setResult('roadmap-result-body', renderResult(json.result));
  $('#roadmap-result-section').style.display = 'block';
  $('#roadmap-placeholder').style.display = 'none';
  $('#roadmap-result-body').scrollIntoView({ behavior: 'smooth', block: 'start' });
  toast('🗺️ Learning roadmap ready!', 'success');
}

/* 4. Full Report */
async function getFullReport() {
  const profile = collectProfile('fr-');

  if (!profile.field_of_study) { toast('Please fill in your Field of Study.', 'error'); return; }
  if (!profile.interests)       { toast('Please fill in your Interests.', 'error'); return; }
  if (!profile.career_goals)    { toast('Please fill in your Career Goals.', 'error'); return; }

  updateProfilePreview(profile);

  const json = await callAPI('/api/full-report', profile, 'Generating your complete AI career guidance report…').catch(() => null);
  if (!json) return;

  setResult('fullreport-result-body', renderResult(json.result));
  $('#fullreport-result-section').style.display = 'block';
  $('#fullreport-placeholder').style.display = 'none';
  $('#fullreport-result-body').scrollIntoView({ behavior: 'smooth', block: 'start' });
  toast('📋 Full career report ready!', 'success');
}

/* 5. Interview Prep */
async function getInterviewPrep() {
  const profile     = collectProfile('ip-');
  const target_role = document.getElementById('ip-target-role')?.value?.trim();

  if (!target_role) { toast('Please enter a Target Role.', 'error'); return; }

  const json = await callAPI('/api/interview-prep', { ...profile, target_role }, `Preparing interview guide for ${target_role}…`).catch(() => null);
  if (!json) return;

  setResult('interviewprep-result-body', renderResult(json.result));
  $('#interviewprep-result-section').style.display = 'block';
  $('#interviewprep-placeholder').style.display = 'none';
  $('#interviewprep-result-body').scrollIntoView({ behavior: 'smooth', block: 'start' });
  toast('🎯 Interview guide ready!', 'success');
}

/* ---------- History ---------- */
async function loadHistory() {
  const container = $('#history-list');
  if (!container) return;
  try {
    const res  = await fetch('/api/history');
    const json = await res.json();
    const items = (json.history || []).reverse();
    if (!items.length) {
      container.innerHTML = '<p style="color:var(--muted);font-style:italic;font-size:.875rem;padding:24px;text-align:center;">No reports generated yet.</p>';
      return;
    }
    container.innerHTML = items.map(item => `
      <div style="display:flex;justify-content:space-between;align-items:center;padding:14px 18px;border:1px solid var(--border);border-radius:8px;background:var(--surface2);font-size:.85rem;margin-bottom:10px;">
        <div>
          <div style="font-weight:700;">${item.name}</div>
          <div style="color:var(--muted);font-size:.78rem;margin-top:2px;">${item.type}</div>
        </div>
        <div style="color:var(--muted);font-size:.78rem;">${item.timestamp}</div>
      </div>`).join('');
  } catch { container.innerHTML = '<p style="color:var(--muted)">Could not load history.</p>'; }
}

/* ---------- Health ping ---------- */
async function pingHealth() {
  try {
    const r = await fetch('/api/health');
    const j = await r.json();
    if (j.status === 'ok') {
      const el = $('#model-badge');
      if (el) el.textContent = j.model.split('/').pop();
    }
  } catch {}
}

/* ---------- Weekly hours slider ---------- */
function initSliders() {
  ['weekly_hours', 'rm-weekly_hours', 'fr-weekly_hours', 'ip-weekly_hours'].forEach(id => {
    const el = document.getElementById(id);
    const display = document.getElementById(id + '-display');
    if (el && display) {
      el.addEventListener('input', () => { display.textContent = el.value + ' hrs/wk'; });
    }
  });
}

/* ---------- Bootstrap ---------- */
document.addEventListener('DOMContentLoaded', () => {
  initTabs();
  initSliders();
  pingHealth();

  // Skill chip previews
  renderChips('tech_skills', 'tech-chips');
  renderChips('soft_skills', 'soft-chips');
  renderChips('sg-tech_skills', 'sg-tech-chips');
  renderChips('sg-soft_skills', 'sg-soft-chips');
  renderChips('rm-tech_skills', 'rm-tech-chips');
  renderChips('fr-tech_skills', 'fr-tech-chips');
  renderChips('fr-soft_skills', 'fr-soft-chips');
  renderChips('ip-tech_skills', 'ip-tech-chips');

  // Button wiring
  $('#btn-career-paths')?.addEventListener('click', getCareerPaths);
  $('#btn-skill-gap')?.addEventListener('click', getSkillGap);
  $('#btn-roadmap')?.addEventListener('click', getLearningRoadmap);
  $('#btn-full-report')?.addEventListener('click', getFullReport);
  $('#btn-interview-prep')?.addEventListener('click', getInterviewPrep);

  // Copy/Print
  $('#btn-copy-career')?.addEventListener('click', () => copyResult('career-result-body'));
  $('#btn-copy-skillgap')?.addEventListener('click', () => copyResult('skillgap-result-body'));
  $('#btn-copy-roadmap')?.addEventListener('click', () => copyResult('roadmap-result-body'));
  $('#btn-copy-fullreport')?.addEventListener('click', () => copyResult('fullreport-result-body'));
  $('#btn-copy-interviewprep')?.addEventListener('click', () => copyResult('interviewprep-result-body'));
  $$('.btn-print').forEach(b => b.addEventListener('click', printResult));
});
