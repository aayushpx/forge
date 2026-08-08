const stages = [
  { key: 'architect', name: 'Architect', role: 'Systems architecture', status: 'Architect is designing the system...' },
  { key: 'engineer', name: 'Engineer', role: 'Implementation planning', status: 'Engineer is turning architecture into implementation...' },
  { key: 'adversary', name: 'Adversary', role: 'Technical attack review', status: 'Adversary is attacking weak assumptions...' },
  { key: 'revision', name: 'Engineer — Revision', role: 'Plan hardening', status: 'Engineer is revising the plan...' },
  { key: 'pitcher', name: 'Pitcher', role: 'Final proposal strategy', status: 'Pitcher is forging the final proposal...' },
];

const form = document.querySelector('#forge-form');
const ideaInput = document.querySelector('#idea');
const forgeButton = document.querySelector('#forge-button');
const errorBox = document.querySelector('#error');
const timelinePanel = document.querySelector('#timeline-panel');
const timeline = document.querySelector('#timeline');
const results = document.querySelector('#results');

let progressTimer = null;
let activeStage = 0;

function escapeHtml(value) {
  return String(value || '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function renderTimeline() {
  timeline.innerHTML = stages.map((stage, index) => {
    let state = 'waiting';
    let label = 'Waiting for previous agent';
    if (index < activeStage) {
      state = 'done';
      label = 'Completed';
    } else if (index === activeStage) {
      state = 'running';
      label = stage.status;
    }
    return `
      <div class="timeline-item ${state}">
        <div class="node"><span></span></div>
        <div class="timeline-card">
          <div class="timeline-title"><strong>${stage.name}</strong><small>${stage.role}</small></div>
          <p>${label}</p>
        </div>
      </div>`;
  }).join('');
}

function beginProgress() {
  timelinePanel.hidden = false;
  activeStage = 0;
  renderTimeline();
  clearInterval(progressTimer);
  progressTimer = setInterval(() => {
    if (activeStage < stages.length - 1) {
      activeStage += 1;
      renderTimeline();
    }
  }, 9000);
}

function completeProgress() {
  clearInterval(progressTimer);
  activeStage = stages.length;
  renderTimeline();
}

function stopProgressOnError() {
  clearInterval(progressTimer);
  renderTimeline();
  const running = timeline.querySelector('.timeline-item.running p');
  if (running) running.textContent = 'Workflow stopped because this stage failed.';
}

function parseSections(markdown) {
  const desired = [
    'Project Name', 'Tagline', 'Problem', 'Solution', 'How It Works', 'Architecture',
    'Technology Stack', 'MVP', 'Stretch Goals', 'Key Differentiator', 'Risks & Mitigations',
    'Suggested Demo Flow', '60-Second Pitch', 'Suggested Hackathon Submission Description'
  ];
  const normalized = String(markdown || '').replace(/\r\n/g, '\n');
  const sections = {};
  const headingRegex = /^#{1,3}\s+(.+?)\s*$/gm;
  const matches = [...normalized.matchAll(headingRegex)];

  matches.forEach((match, index) => {
    const title = match[1].replace(/[*:]/g, '').trim();
    const start = match.index + match[0].length;
    const end = index + 1 < matches.length ? matches[index + 1].index : normalized.length;
    sections[title.toLowerCase()] = normalized.slice(start, end).trim();
  });

  return desired.map((title) => {
    const exact = sections[title.toLowerCase()];
    const lookup = title.toLowerCase()
      .replace('tagline', 'tagline')
      .replace('architecture', 'architecture')
      .replace('risks & mitigations', 'risks and mitigations')
      .replace('key ', '');
    const looseKey = Object.keys(sections).find((key) => key.includes(lookup) || lookup.includes(key));
    return { title, body: exact || (looseKey ? sections[looseKey] : '') };
  });
}

function renderFinalCards(markdown) {
  const cards = parseSections(markdown);
  const container = document.querySelector('#final-cards');
  container.innerHTML = cards.map(({ title, body }) => `
    <article class="final-card ${title === '60-Second Pitch' ? 'wide' : ''}">
      <h3>${escapeHtml(title)}</h3>
      <p>${escapeHtml(body || 'See complete Pitcher output below.').replaceAll('\n', '<br>')}</p>
    </article>
  `).join('');
}

function showResults(data) {
  document.querySelector('#architect-output').textContent = data.architect;
  document.querySelector('#engineer-output').textContent = data.engineer;
  document.querySelector('#adversary-output').textContent = data.adversary;
  document.querySelector('#revised-output').textContent = data.revised_engineer;
  document.querySelector('#pitcher-output').textContent = data.pitcher;
  renderFinalCards(data.pitcher);
  results.hidden = false;
  results.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

document.querySelectorAll('.accordion').forEach((button) => {
  button.addEventListener('click', () => button.parentElement.classList.toggle('collapsed'));
});

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const idea = ideaInput.value.trim();
  if (!idea) {
    errorBox.textContent = 'Please enter a project idea before forging.';
    errorBox.hidden = false;
    return;
  }

  errorBox.hidden = true;
  forgeButton.disabled = true;
  forgeButton.textContent = 'FORGING...';
  beginProgress();

  try {
    const response = await fetch('/api/forge', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok || !data.success) {
      throw new Error(data.stage ? `${data.stage}: ${data.error}` : (data.error || 'FORGE workflow failed.'));
    }
    completeProgress();
    showResults(data);
  } catch (error) {
    stopProgressOnError();
    errorBox.textContent = error.message || 'The FORGE workflow failed. Please try again.';
    errorBox.hidden = false;
  } finally {
    forgeButton.disabled = false;
    forgeButton.textContent = 'FORGE IDEA';
  }
});
