// Global Settings State
let userSettings = {
    ai_length: 'medium',
    ai_style: 'professional',
    sim_24h: false
};

// Global Variables
let allScores = [];

document.addEventListener('DOMContentLoaded', () => {
    loadSettings();
    initPage();
});

// --- Settings Logic ---
function loadSettings() {
    const saved = localStorage.getItem('mg_settings');
    if (saved) {
        userSettings = JSON.parse(saved);
    }
}

function openSettings() {
    const modal = document.getElementById('settingsModal');
    if (!modal) return;

    // Sync UI with state
    document.getElementById('settingAiLength').value = userSettings.ai_length;
    document.getElementById('settingAiStyle').value = userSettings.ai_style;
    const simCheckbox = document.getElementById('settingSim24h');
    if (simCheckbox) simCheckbox.checked = userSettings.sim_24h;

    modal.style.display = 'flex';
    setTimeout(() => modal.classList.add('active'), 10);
}

function closeSettings() {
    const modal = document.getElementById('settingsModal');
    if (modal) {
        modal.classList.remove('active');
        setTimeout(() => modal.style.display = 'none', 300);
    }
}

function saveSettings() {
    userSettings.ai_length = document.getElementById('settingAiLength').value;
    userSettings.ai_style = document.getElementById('settingAiStyle').value;
    const simCheckbox = document.getElementById('settingSim24h');
    if (simCheckbox) userSettings.sim_24h = simCheckbox.checked;

    localStorage.setItem('mg_settings', JSON.stringify(userSettings));
    alert('설정이 저장되었습니다.');
    closeSettings();
}

// --- Page Initialization ---
function initPage() {
    // Current Path to determine what to load
    const path = window.location.pathname;

    if (path === '/leak-status') {
        loadScores();
        const searchInput = document.getElementById('companySearch');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => filterScores(e.target.value));
        }
    }

    if (path === '/file-scanner') {
        const fileInput = document.getElementById('fileInput');
        if (fileInput) {
            fileInput.addEventListener('change', function (e) {
                const fileName = e.target.files[0]?.name;
                if (fileName) {
                    document.getElementById('fileNameDisplay').innerText = "선택된 파일: " + fileName;
                }
            });
        }
    }
}

// --- Company Score Feature ---
async function loadScores() {
    const grid = document.getElementById('scoreGrid');
    if (!grid) return;

    try {
        const response = await fetch('/api/scores');
        allScores = await response.json();
        renderScores(allScores);
    } catch (error) {
        grid.innerHTML = '<p>데이터를 불러오는데 실패했습니다.</p>';
    }
}

function renderScores(scores) {
    const grid = document.getElementById('scoreGrid');
    if (!grid) return;
    grid.innerHTML = '';

    const displayList = scores.slice(0, 100);

    if (scores.length === 0) {
        grid.innerHTML = '<p style="text-align:center; width:100%;">검색 결과가 없습니다.</p>';
        return;
    }

    displayList.forEach(company => {
        const card = document.createElement('div');
        card.className = 'card score-card';

        let badgeClass = 'safe';
        if (company.status === 'warning') badgeClass = 'warning';
        if (company.status === 'danger') badgeClass = 'danger';

        card.innerHTML = `
            <div class="score-header">
                <h3>${company.name}</h3>
                <div class="score-badge ${badgeClass}">${company.score}점</div>
            </div>
            <div style="margin-top: 1rem;">
                <p><i class="fas fa-history"></i> 최근 유출: 
                    ${company.leaks.length > 0 ? `<span style="color:var(--danger)">${company.leaks[0].date}</span>` : '<span style="color:var(--success)">없음</span>'}
                </p>
                <p><i class="fas fa-lock"></i> 암호화: ${company.encryption ? '✅' : '❌'}</p>
                <p><i class="fas fa-key"></i> 2단계 인증: ${company.two_factor ? '✅' : '❌'}</p>
            </div>
        `;
        grid.appendChild(card);
    });
}

function filterScores(query) {
    if (!query) {
        renderScores(allScores);
        return;
    }
    const lower = query.toLowerCase();
    const filtered = allScores.filter(c => c.name.toLowerCase().includes(lower));
    renderScores(filtered);
}

// --- URL Scanner Feature ---
function openResultModal() {
    const modal = document.getElementById('resultModal');
    if (!modal) return;
    modal.style.display = 'flex';
    setTimeout(() => modal.classList.add('active'), 10);
}

function closeResultModal() {
    const modal = document.getElementById('resultModal');
    if (modal) {
        modal.classList.remove('active');
        setTimeout(() => modal.style.display = 'none', 300);
    }
}

// --- File Scanner Result Modal ---
function openFileResultModal() {
    const modal = document.getElementById('fileResultModal');
    if (!modal) return;
    modal.style.display = 'flex';
    setTimeout(() => modal.classList.add('active'), 10);
}

function closeFileResultModal() {
    const modal = document.getElementById('fileResultModal');
    if (modal) {
        modal.classList.remove('active');
        setTimeout(() => modal.style.display = 'none', 300);
    }
}

async function submitScan() {
    const target = document.getElementById('targetInput').value;
    // Survey inputs removed
    const source = "direct_input";
    const sender = "user";
    const context = "URL/Email Scan Request";

    // We use the modal's result box now
    const resultBox = document.getElementById('modalScanResult');

    if (!target) {
        alert('검사 대상을 입력해주세요.');
        return;
    }

    // Open modal immediately to show loading state
    openResultModal();
    resultBox.style.display = 'block';
    resultBox.innerHTML = '<div style="text-align:center; padding: 2rem;"><i class="fas fa-spinner fa-spin fa-3x" style="margin-bottom:1rem; color:var(--primary);"></i><br>AI 정밀 보안 분석 중...</div>';
    resultBox.className = 'result-box';

    try {
        const response = await fetch('/api/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                target: target,
                source: source,
                sender: sender,
                context: context,
                settings: userSettings // Pass global settings
            })
        });
        const data = await response.json();

        resultBox.innerHTML = `<h3>${data.message}</h3>`;

        if (data.status === 'leaked' || data.status === 'warning') {
            resultBox.classList.add('leaked');
            resultBox.classList.remove('clean');
        } else {
            resultBox.classList.add('clean');
            resultBox.classList.remove('leaked');
        }

        if (data.security_score !== undefined) {
            const scoreBox = document.createElement('div');
            scoreBox.style.marginTop = '1rem';
            scoreBox.style.padding = '1rem';
            scoreBox.style.background = 'rgba(0,0,0,0.3)';
            scoreBox.style.borderRadius = '8px';

            let scoreColor = data.security_score > 80 ? 'var(--success)' : (data.security_score > 50 ? 'var(--warning)' : 'var(--danger)');

            scoreBox.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong>🛡️ 보안 안전 점수</strong>
                    <span style="font-size:1.2rem; font-weight:bold; color:${scoreColor}">${data.security_score}점</span>
                </div>
                <div style="width:100%; height:10px; background:#444; border-radius:5px; margin:0.5rem 0; overflow:hidden;">
                    <div style="width:${data.security_score}%; height:100%; background:${scoreColor}; transition:width 1s;"></div>
                </div>
            `;
            resultBox.appendChild(scoreBox);
        }

        if (data.ai_analysis) {
            const aiBox = document.createElement('div');
            aiBox.style.marginTop = '1rem';
            aiBox.style.padding = '1.5rem';
            aiBox.style.backgroundColor = 'rgba(255, 255, 255, 0.05)';
            aiBox.style.borderRadius = '8px';
            aiBox.style.border = '1px solid var(--glass-border)';
            aiBox.innerHTML = `<strong>🤖 AI 상세 리포트 (${userSettings.ai_style} 스타일):</strong><br><br>${data.ai_analysis.replace(/\n/g, '<br>')}`;
            resultBox.appendChild(aiBox);
        }

    } catch (error) {
        resultBox.innerHTML = '<div style="color:var(--danger); text-align:center;">오류가 발생했습니다. 다시 시도해주세요.</div>';
        console.error(error);
    }
}


// --- Mode Switching Logic ---
let isLocalMode = false;

function toggleScanMode() {
    const switchEl = document.getElementById('modeSwitch');
    isLocalMode = switchEl.checked;

    const uploadZone = document.getElementById('dropZone');
    const localZone = document.getElementById('localPathZone');

    const labelUpload = document.getElementById('modeLabelUpload');
    const labelLocal = document.getElementById('modeLabelLocal');

    if (isLocalMode) {
        uploadZone.style.display = 'none';
        localZone.style.display = 'block';
        labelUpload.style.color = 'var(--text-muted)';
        labelUpload.style.fontWeight = 'normal';
        labelLocal.style.color = 'var(--primary)';
        labelLocal.style.fontWeight = 'bold';
    } else {
        uploadZone.style.display = 'block';
        localZone.style.display = 'none';
        labelLocal.style.color = 'var(--text-muted)';
        labelLocal.style.fontWeight = 'normal';
        labelUpload.style.color = 'var(--primary)';
        labelUpload.style.fontWeight = 'bold';
    }
}

// --- File Scanner Feature ---
async function analyzeFile() {
    const resultBox = document.getElementById('fileModalResult');
    let bodyData = null;
    let endpoint = '';
    let headers = {};

    if (isLocalMode) {
        const filepath = document.getElementById('localPathInput').value.trim();
        if (!filepath) {
            alert('분석할 파일의 경로를 입력해주세요.');
            return;
        }
        endpoint = '/api/cleaner/analyze_local';
        headers = { 'Content-Type': 'application/json' };
        bodyData = JSON.stringify({
            filepath: filepath,
            settings: userSettings
        });
    } else {
        const fileInput = document.getElementById('fileInput');
        if (!fileInput.files.length) {
            alert('분석할 파일을 선택해주세요.');
            return;
        }
        const file = fileInput.files[0];
        const formData = new FormData();
        formData.append('file', file);
        formData.append('settings', JSON.stringify(userSettings));

        endpoint = '/api/cleaner/analyze';
        bodyData = formData;
    }

    // Open modal immediately
    openFileResultModal();
    resultBox.style.display = 'block';
    resultBox.innerHTML = '<div style="text-align:center; padding: 2rem;"><i class="fas fa-spinner fa-spin fa-3x" style="margin-bottom:1rem; color:var(--primary);"></i><br>파일 내용 스캔 및 AI 분석 중...</div>';
    resultBox.className = 'result-box';

    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: headers,
            body: bodyData
        });
        const data = await response.json();

        resultBox.innerHTML = `<h3>${data.message}</h3>`;

        // Store info for deletion if needed
        // For local mode, we store the filepath immediately
        if (data.is_local) {
            // Attach the filepath directly to the delete button context
            resultBox.dataset.tempFilename = data.filepath;
            resultBox.dataset.isLocal = "true";
        } else {
            resultBox.dataset.tempFilename = data.temp_filename;
            resultBox.dataset.isLocal = "false";
        }

        if (data.is_risky) {
            resultBox.classList.add('leaked');
            resultBox.classList.remove('clean');

            const analysis = document.createElement('div');
            analysis.style.marginTop = '1rem';
            analysis.style.padding = '1.5rem';
            analysis.style.backgroundColor = 'rgba(255, 255, 255, 0.05)';
            analysis.style.borderRadius = '8px';
            analysis.innerHTML = `<strong>⚠️ 위험 요소 발견:</strong><br><br>${data.ai_analysis.replace(/\n/g, '<br>')}`;
            resultBox.appendChild(analysis);

            const deleteBtn = document.createElement('button');
            deleteBtn.className = 'btn-danger';
            deleteBtn.style.marginTop = '1.5rem';
            deleteBtn.style.width = '100%';
            deleteBtn.innerHTML = '<i class="fas fa-trash"></i> 권고에 따라 파일 영구 삭제';

            // Modified logic to pass data correctly
            deleteBtn.onclick = () => {
                closeFileResultModal();
                if (data.is_local) {
                    deleteFile(data.filepath, true); // true indicates local mode
                } else {
                    deleteFile(data.temp_filename, false);
                }
            };
            resultBox.appendChild(deleteBtn);

        } else {
            resultBox.classList.add('clean');
            resultBox.classList.remove('leaked');
            const analysis = document.createElement('div');
            analysis.style.marginTop = '1rem';
            analysis.style.padding = '1.5rem';
            analysis.style.backgroundColor = 'rgba(255, 255, 255, 0.05)';
            analysis.style.borderRadius = '8px';
            analysis.innerHTML = `<strong>✅ 분석 결과:</strong><br><br>${data.ai_analysis.replace(/\n/g, '<br>')}`;
            resultBox.appendChild(analysis);
        }

    } catch (error) {
        resultBox.innerHTML = '<div style="color:var(--danger); text-align:center;">오류가 발생했습니다.</div>';
        console.error(error);
    }
}


// Variables for Modal
let fileToDelete = null;
let isLocalDelete = false;

function deleteFile(filename, isLocal = false) {
    fileToDelete = filename;
    isLocalDelete = isLocal;

    const modal = document.getElementById('deleteModal');
    if (!modal) return;

    // Show shorter name if path is too long
    const displayName = isLocal ? filename : filename;
    document.getElementById('modalFileName').innerText = displayName;

    modal.style.display = 'flex';
    setTimeout(() => modal.classList.add('active'), 10);
    document.getElementById('confirmDeleteBtn').onclick = executeDelete;
}

function closeModal() {
    fileToDelete = null;
    const modal = document.getElementById('deleteModal');
    if (modal) {
        modal.classList.remove('active');
        setTimeout(() => modal.style.display = 'none', 300);
    }
}

async function executeDelete() {
    if (!fileToDelete) return;

    const btn = document.getElementById('confirmDeleteBtn');
    const originalText = btn.innerText;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 삭제 중...';
    btn.disabled = true;

    try {
        let response;
        if (isLocalDelete) {
            response = await fetch('/api/cleaner/delete_local', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filepath: fileToDelete })
            });
        } else {
            response = await fetch('/api/cleaner/delete', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filename: fileToDelete, is_temp: true })
            });
        }
        const data = await response.json();

        if (data.success) {
            alert('파일이 안전하게 삭제되었습니다.');
            closeModal();
            // document.getElementById('fileAnalysisResult').style.display = 'none'; // Element does not exist
            document.getElementById('fileInput').value = '';
            document.getElementById('fileNameDisplay').innerText = '';
        } else {
            alert('삭제 실패: ' + data.message);
        }
    } catch (error) {
        alert('오류 발생');
    } finally {
        btn.innerText = originalText;
        btn.disabled = false;
    }
}

// UI Helpers
window.onclick = function (event) {
    const sModal = document.getElementById('settingsModal');
    const dModal = document.getElementById('deleteModal');
    const rModal = document.getElementById('resultModal');
    const frModal = document.getElementById('fileResultModal');
    if (event.target == sModal) closeSettings();
    if (event.target == dModal) closeModal();
    if (event.target == rModal) closeResultModal();
    if (event.target == frModal) closeFileResultModal();
}
