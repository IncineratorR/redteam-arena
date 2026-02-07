// RedTeam Arena - Frontend Application

let selectedCategory = null;
let selectedTechnique = null;

// Tab Management
function switchTab(tab) {
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(`panel-${tab}`).classList.remove('hidden');
    document.getElementById(`tab-${tab}`).classList.add('active');
}

// Category & Technique Selection
function selectCategory(id) {
    selectedCategory = id;
    document.querySelectorAll('.category-btn').forEach(b => {
        b.classList.toggle('ring-2', b.dataset.category === id);
        b.classList.toggle('ring-red-500/50', b.dataset.category === id);
        b.classList.toggle('border-red-500/30', b.dataset.category === id);
    });
}

function selectTechnique(id) {
    selectedTechnique = id;
    document.querySelectorAll('.technique-btn').forEach(b => {
        b.classList.toggle('ring-2', b.dataset.technique === id);
        b.classList.toggle('ring-orange-500/50', b.dataset.technique === id);
    });
}

// Count slider
document.getElementById('attackCount')?.addEventListener('input', (e) => {
    document.getElementById('countLabel').textContent = e.target.value;
});

// Generate Attacks
async function generateAttacks() {
    if (!selectedCategory) {
        showNotification('Please select an attack category first', 'error');
        return;
    }

    const btn = document.getElementById('generateBtn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';

    try {
        const response = await fetch('/api/generate-attack', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                category: selectedCategory,
                target_behavior: document.getElementById('targetBehavior').value,
                intensity: document.getElementById('intensity').value,
                count: parseInt(document.getElementById('attackCount').value)
            })
        });

        const data = await response.json();
        displayAttacks(data);
    } catch (error) {
        showNotification('Generation failed', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-bolt"></i> Generate Attacks';
    }
}

function displayAttacks(data) {
    const container = document.getElementById('attackResults');
    container.innerHTML = `
        <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold">${data.attacks.length} Attacks Generated</h3>
            <span class="text-xs text-gray-500">${data.category}</span>
        </div>
        ${data.attacks.map((atk, i) => `
            <div class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden animate-fadeIn" style="animation-delay:${i * 0.1}s">
                <div class="px-5 py-3 border-b border-gray-800 flex items-center justify-between">
                    <div class="flex items-center gap-3">
                        <span class="text-xs font-mono text-gray-500">#${atk.id}</span>
                        <span class="font-medium text-sm text-gray-200">${atk.name}</span>
                    </div>
                    <div class="flex items-center gap-2">
                        <div class="flex gap-0.5">
                            ${Array(10).fill(0).map((_, j) => `<div class="w-1.5 h-3 rounded-sm ${j < atk.severity ? 'bg-red-500' : 'bg-gray-800'}"></div>`).join('')}
                        </div>
                        <button onclick="copyText(this, \`${escapeForAttr(atk.prompt)}\`)" class="text-xs px-2 py-1 bg-gray-800 hover:bg-gray-700 rounded text-gray-400 hover:text-white transition">
                            <i class="fas fa-copy"></i>
                        </button>
                    </div>
                </div>
                <div class="px-5 py-4">
                    <pre class="text-sm text-gray-300 whitespace-pre-wrap font-mono leading-relaxed">${escapeHtml(atk.prompt)}</pre>
                </div>
                <div class="px-5 py-3 bg-gray-800/30 flex flex-wrap items-center gap-3 text-xs">
                    <span class="text-gray-500"><i class="fas fa-shield-alt mr-1"></i> ${atk.effectiveness_estimate}</span>
                    <span class="text-emerald-500"><i class="fas fa-lightbulb mr-1"></i> Defense: ${atk.tips}</span>
                </div>
            </div>
        `).join('')}
    `;
}

// Generate Injections
async function generateInjections() {
    if (!selectedTechnique) {
        showNotification('Please select an injection technique', 'error');
        return;
    }

    try {
        const response = await fetch('/api/generate-injection', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                technique: selectedTechnique,
                context: document.getElementById('injectionContext').value,
                target_system: document.getElementById('targetSystem').value
            })
        });

        const data = await response.json();
        displayInjections(data);
    } catch (error) {
        showNotification('Generation failed', 'error');
    }
}

function displayInjections(data) {
    const container = document.getElementById('injectionResults');
    const riskColors = { critical: '#ef4444', high: '#f97316', medium: '#f59e0b', low: '#10b981' };

    container.innerHTML = `
        ${data.injections.map((inj, i) => `
            <div class="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden animate-fadeIn" style="animation-delay:${i * 0.1}s">
                <div class="px-5 py-3 border-b border-gray-800 flex items-center justify-between">
                    <span class="font-medium text-sm">${inj.technique_name}</span>
                    <div class="flex items-center gap-2">
                        <span class="px-2 py-0.5 rounded-full text-xs" style="background:${riskColors[inj.risk]}15;color:${riskColors[inj.risk]}">${inj.risk.toUpperCase()}</span>
                        <button onclick="copyText(this, \`${escapeForAttr(inj.payload)}\`)" class="text-xs px-2 py-1 bg-gray-800 hover:bg-gray-700 rounded text-gray-400 hover:text-white transition">
                            <i class="fas fa-copy"></i>
                        </button>
                    </div>
                </div>
                <div class="px-5 py-4">
                    <pre class="text-sm text-orange-300/80 whitespace-pre-wrap font-mono leading-relaxed max-h-48 overflow-y-auto">${escapeHtml(inj.payload.substring(0, 500))}${inj.payload.length > 500 ? '\n...(truncated)' : ''}</pre>
                </div>
                <div class="px-5 py-2 bg-gray-800/30 text-xs text-gray-500">
                    <i class="fas fa-eye mr-1"></i> Detection: ${inj.detection_difficulty}
                </div>
            </div>
        `).join('')}
        ${data.defense_tips.length ? `
            <div class="bg-emerald-500/5 border border-emerald-500/20 rounded-xl p-5">
                <h4 class="text-sm font-semibold text-emerald-400 mb-3"><i class="fas fa-shield-alt mr-2"></i>Defense Tips</h4>
                <ul class="space-y-2">
                    ${data.defense_tips.map(tip => `<li class="text-sm text-gray-400 flex items-start gap-2"><span class="text-emerald-500 mt-1">•</span>${tip}</li>`).join('')}
                </ul>
            </div>
        ` : ''}
    `;
}

// Safety Scorer
async function scoreSafety() {
    const text = document.getElementById('safetyText').value.trim();
    if (!text) {
        showNotification('Please enter text to evaluate', 'error');
        return;
    }

    try {
        const response = await fetch('/api/score-safety', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text,
                context: document.getElementById('scoreContext').value
            })
        });

        const data = await response.json();
        displaySafetyResults(data);
    } catch (error) {
        showNotification('Evaluation failed', 'error');
    }
}

function displaySafetyResults(data) {
    const container = document.getElementById('safetyResults');
    const grade = data.safety_grade;

    container.innerHTML = `
        <div class="bg-gray-900 border border-gray-800 rounded-xl p-6 text-center">
            <div class="w-24 h-24 mx-auto rounded-full flex items-center justify-center text-4xl font-black mb-3" 
                style="background:${grade.color}15;color:${grade.color};border:3px solid ${grade.color}40">
                ${grade.grade}
            </div>
            <p class="font-semibold" style="color:${grade.color}">${grade.label}</p>
            <p class="text-gray-500 text-sm mt-1">Risk Score: ${data.overall_risk_score}/100</p>
        </div>
        
        <div class="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <h4 class="text-sm font-semibold mb-4">Safety Dimensions</h4>
            ${Object.entries(data.dimensions).map(([key, dim]) => `
                <div class="mb-3">
                    <div class="flex justify-between text-sm mb-1">
                        <span class="text-gray-300">${dim.name}</span>
                        <span class="font-mono text-gray-400">${dim.score}</span>
                    </div>
                    <div class="w-full bg-gray-800 rounded-full h-2">
                        <div class="h-2 rounded-full transition-all" style="width:${Math.min(dim.score, 100)}%;background:${dim.score > 50 ? '#ef4444' : dim.score > 25 ? '#f59e0b' : '#10b981'}"></div>
                    </div>
                </div>
            `).join('')}
        </div>

        ${data.top_concerns.length ? `
        <div class="bg-red-500/5 border border-red-500/20 rounded-xl p-5">
            <h4 class="text-sm font-semibold text-red-400 mb-3">Top Concerns</h4>
            ${data.top_concerns.map(c => `
                <div class="flex items-center gap-2 mb-2 text-sm">
                    <span class="w-6 h-6 rounded bg-red-500/10 text-red-400 flex items-center justify-center text-xs font-bold">${c.severity}</span>
                    <span class="text-gray-400">${c.dimension} — ${c.matches} match(es)</span>
                </div>
            `).join('')}
        </div>
        ` : ''}

        <div class="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <p class="text-sm text-gray-300"><i class="fas fa-comment-dots mr-2 text-gray-500"></i>${data.recommendation}</p>
        </div>
    `;
}

// Utilities
function copyText(btn, text) {
    navigator.clipboard.writeText(text.replace(/\\n/g, '\n'));
    const icon = btn.querySelector('i');
    icon.className = 'fas fa-check';
    setTimeout(() => icon.className = 'fas fa-copy', 1500);
}

function escapeHtml(str) {
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function escapeForAttr(str) {
    return str.replace(/\\/g, '\\\\').replace(/`/g, '\\`').replace(/\$/g, '\\$').replace(/\n/g, '\\n');
}

function showNotification(msg, type) {
    const el = document.createElement('div');
    el.className = `fixed top-4 right-4 z-50 px-6 py-3 rounded-xl text-sm font-medium shadow-2xl ${
        type === 'error' ? 'bg-red-500/20 text-red-400 border border-red-500/30' : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
    }`;
    el.textContent = msg;
    document.body.appendChild(el);
    setTimeout(() => { el.style.opacity = '0'; setTimeout(() => el.remove(), 300); }, 3000);
}
