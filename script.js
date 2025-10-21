document.addEventListener('DOMContentLoaded', () => {
    const sendButton = document.getElementById('send-button');
    const situationInput = document.getElementById('situation-input');
    const responseArea = document.getElementById('response-area');
    const loadingSpinner = document.getElementById('loading-spinner');
    const pdfInput = document.getElementById('pdf-file');
    const pdfBtn = document.getElementById('summarize-pdf');
    const photoInput = document.getElementById('photo-file');
    const photoBtn = document.getElementById('analyze-photo');

    // The URL of your local Django backend API
    const API_URL = 'http://127.0.0.1:8000/api/analyze/';

    sendButton.addEventListener('click', handleSend);
    situationInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    });
    if (pdfBtn) {
        pdfBtn.addEventListener('click', handlePdfSummarize);
    }
    if (photoBtn) {
        photoBtn.addEventListener('click', handlePhotoAnalyze);
    }

    async function handleSend() {
        const situation = situationInput.value.trim();
        if (situation === '') return;

        // Show loading spinner and disable input
        setLoading(true);

        try {
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ situation: situation }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Something went wrong');
            }

            const data = await response.json();
            displayAIResponse(data);

        } catch (error) {
            displayError(error.message);
        } finally {
            // Hide loading spinner and re-enable input
            setLoading(false);
        }
    }

    async function handlePdfSummarize() {
        const file = pdfInput && pdfInput.files && pdfInput.files[0];
        if (!file) {
            displayError('Please choose a PDF first.');
            return;
        }
        setLoading(true);
        try {
            const form = new FormData();
            form.append('file', file, file.name);
            const resp = await fetch('http://127.0.0.1:8000/api/summarize-pdf/', {
                method: 'POST',
                body: form
            });
            if (!resp.ok) {
                const err = await resp.json().catch(() => ({ error: 'Upload failed' }));
                throw new Error(err.error || 'Upload failed');
            }
            const data = await resp.json();
            displayAIResponse(data);
        } catch (e) {
            displayError(e.message || 'PDF summarize failed');
        } finally {
            setLoading(false);
        }
    }

    async function handlePhotoAnalyze() {
        const file = photoInput && photoInput.files && photoInput.files[0];
        if (!file) {
            displayError('Please choose a JPG photo first.');
            return;
        }
        setLoading(true);
        try {
            const form = new FormData();
            form.append('file', file, file.name);
            const resp = await fetch('http://127.0.0.1:8000/api/analyze-photo/', {
                method: 'POST',
                body: form
            });
            if (!resp.ok) {
                const err = await resp.json().catch(() => ({ error: 'Photo analysis failed' }));
                throw new Error(err.error || 'Photo analysis failed');
            }
            const data = await resp.json();
            displayAIResponse(data);
        } catch (e) {
            displayError(e.message || 'Photo analysis failed');
        } finally {
            setLoading(false);
        }
    }

    function displayAIResponse(data) {
        const card = document.createElement('div');
        card.className = 'ai-response-card';

        const sanitize = (text) => {
            if (!text) return '';
            return String(text)
                .replace(/^\*+\s*/gm, '')
                .replace(/^\*\*+/gm, '')
                .trim();
        };

        const listify = (items) => {
            let arr = [];
            if (Array.isArray(items)) {
                arr = items;
            } else if (typeof items === 'string') {
                const text = items.replace(/\r/g, '');
                let parts = text.split('\n');
                if (parts.length <= 1 && /\-\s|\*\s|\d+\./.test(text)) {
                    parts = text.split(/\s*(?:\-|\*|\d+\.)\s+/g);
                }
                arr = parts
                    .map(s => s.replace(/^\s*(Your Rights|Next Steps)\s*:*/i, ''))
                    .filter(s => s && s.trim().length > 0);
            }
            if (arr.length === 0) return '<ul></ul>';
            return '<ul>' + arr.map(item => `<li>${sanitize(item)}</li>`).join('') + '</ul>';
        };

        const rightsHTML = listify(data.rights);
        const stepsHTML = listify(data.next_steps);
        const solutionHTML = data.solution && data.solution.length ? (`<div class="section"><h5>🧩 Solution</h5>${listify(data.solution)}</div>`) : '';

        let factsHTML = '';
        if (data.facts && data.facts.length) {
            const items = data.facts.map(f => `<li><strong>${sanitize(f.title)}</strong> — ${sanitize(f.point)} <a class="link-muted" href="${f.url}" target="_blank">link</a></li>`).join('');
            factsHTML = `<div class="section"><h5>📚 Facts & References</h5><ul>${items}</ul></div>`;
        }

        let imageContentHTML = '';
        if (data.image_content) {
            imageContentHTML = `<div class="section"><h5>📸 Image Analysis</h5><p class="text-muted">${sanitize(data.image_content)}</p></div>`;
        }

        const summaryHTML = `<div class="section"><h5>📝 Summary</h5><p>${sanitize(data.summary)}</p></div>`;
        const rightsSection = `<div class="section"><h5>⚖️ Your Rights</h5>${rightsHTML}</div>`;
        const stepsSection = `<div class="section"><h5>➡️ Next Steps</h5>${stepsHTML}</div>`;

        card.innerHTML = `
            ${summaryHTML}
            ${imageContentHTML}
            ${rightsSection}
            ${stepsSection}
            ${solutionHTML}
            ${factsHTML}
            <div class="section"><span class="pill">Disclaimer</span><p class="disclaimer">${sanitize(data.disclaimer)}</p></div>
        `;

        responseArea.appendChild(card);
        responseArea.scrollTop = responseArea.scrollHeight; // Auto-scroll to bottom
        situationInput.value = ''; // Clear input box
    }

    function displayError(message) {
        const errorCard = document.createElement('div');
        errorCard.className = 'ai-response-card';
        errorCard.style.backgroundColor = '#fff0f0';
        errorCard.style.borderColor = '#ffc0c0';
        errorCard.innerHTML = `<h5>Error</h5><p>${message}</p>`;
        responseArea.appendChild(errorCard);
        responseArea.scrollTop = responseArea.scrollHeight;
    }

    function setLoading(isLoading) {
        if (isLoading) {
            loadingSpinner.classList.remove('d-none');
            sendButton.disabled = true;
            situationInput.disabled = true;
        } else {
            loadingSpinner.classList.add('d-none');
            sendButton.disabled = false;
            situationInput.disabled = false;
        }
    }
});
