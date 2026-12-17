
    lucide.createIcons();
    let currentData = null;
    let selectedPaper = null;
    let searchMode = "semantic";
    let activeNav = "Overview";
    let savedPapers = [];
    let graphSim = null;

    // -------------------------------------------------------------
    // AI RESEARCH COPILOT STATE & FUNCTIONS
    // -------------------------------------------------------------
    let copilotOpen = false;
    let copilotProvider = localStorage.getItem('rg_ai_provider') || 'builtin';
    let copilotApiKey = localStorage.getItem('rg_ai_key') || '';

    function toggleCopilot() {
        copilotOpen = !copilotOpen;
        const drawer = document.getElementById('aiDrawer');
        if (drawer) {
            drawer.style.right = copilotOpen ? '0px' : '-460px';
        }
    }

    function toggleCopilotSettings() {
        const box = document.getElementById('copilotSettingsBox');
        if (!box) return;
        box.style.display = box.style.display === 'none' ? 'flex' : 'none';
        document.getElementById('aiProviderSelect').value = copilotProvider;
        document.getElementById('customApiKeyInput').value = copilotApiKey;
        updateProviderUI();
    }

    function updateProviderUI() {
        const p = document.getElementById('aiProviderSelect').value;
        const wrapper = document.getElementById('apiKeyInputWrapper');
        const help = document.getElementById('apiKeyHelp');
        if (p === 'builtin') {
            wrapper.style.display = 'none';
        } else {
            wrapper.style.display = 'block';
            if (p === 'groq') {
                help.textContent = 'Get your 100% free API key from console.groq.com (Llama-3.3-70B)';
            } else {
                help.textContent = 'Get your 100% free API key from aistudio.google.com (Gemini 1.5 Flash)';
            }
        }
    }

    function saveCopilotSettings() {
        copilotProvider = document.getElementById('aiProviderSelect').value;
        copilotApiKey = document.getElementById('customApiKeyInput').value.trim();
        localStorage.setItem('rg_ai_provider', copilotProvider);
        localStorage.setItem('rg_ai_key', copilotApiKey);
        document.getElementById('copilotSettingsBox').style.display = 'none';
        
        let label = 'Built-in Free RAG Engine';
        if (copilotProvider === 'groq') label = 'Groq Cloud · Llama-3.3-70B';
        if (copilotProvider === 'gemini') label = 'Google Gemini 1.5 Flash';
        document.getElementById('copilotProviderBadge').textContent = label;
    }

    let darkTheme = true;
    function toggleTheme() {
        darkTheme = !darkTheme;
        document.body.style.background = darkTheme ? '#0b0f10' : '#030506';
        const icon = document.getElementById('themeIcon');
        if (icon) {
            icon.setAttribute('data-lucide', darkTheme ? 'moon' : 'sun');
            lucide.createIcons();
        }
    }

    function handleOpenPaper() {
        if (!selectedPaper && currentData && currentData.graph && currentData.graph.nodes && currentData.graph.nodes.length > 0) {
            selectedPaper = currentData.graph.nodes[0];
        }
        if (!selectedPaper) return;
        const p = selectedPaper.properties || {};
        if (p.doi) {
            window.open(`https://doi.org/${p.doi}`, '_blank');
        } else if (p.url && p.url !== '#') {
            window.open(p.url, '_blank');
        } else {
            window.open(`https://scholar.google.com/scholar?q=${encodeURIComponent(p.title || '')}`, '_blank');
        }
    }

    async function askPreset(promptText) {
        if (!copilotOpen) toggleCopilot();
        document.getElementById('copilotInput').value = promptText;
        submitCopilotQuery();
    }

    function explainCurrentPaperWithAI() {
        if (!selectedPaper && currentData && currentData.graph && currentData.graph.nodes && currentData.graph.nodes.length > 0) {
            selectedPaper = currentData.graph.nodes[0];
        }
        if (!selectedPaper) {
            const topic = document.getElementById('queryInput').value || 'Research';
            askPreset(`Synthesize a formal literature review of papers about ${topic}`);
            return;
        }
        if (!copilotOpen) toggleCopilot();
        const p = selectedPaper.properties || {};
        const q = `Explain this paper in plain terms, focusing on methodology, findings, and clinical/technical significance: "${p.title}"`;
        document.getElementById('copilotInput').value = q;
        submitCopilotQuery();
    }

    async function submitCopilotQuery(e) {
        if (e) e.preventDefault();
        const input = document.getElementById('copilotInput');
        const query = input.value.trim();
        if (!query) return;

        input.value = '';
        const chatBox = document.getElementById('copilotChatBox');

        // Add user message
        const userMsg = document.createElement('div');
        userMsg.style.cssText = 'background:#1a2b27;border:1px solid #28443e;border-radius:6px;padding:12px;font-size:12px;color:#eaf1ee;align-self:flex-end;max-width:90%;';
        userMsg.innerHTML = `<p style="font-weight:600;margin-bottom:3px;color:var(--mint);font-size:10px;font-family:'DM Mono',monospace;">YOU</p><p>${query}</p>`;
        chatBox.appendChild(userMsg);

        // Add bot loading message
        const botMsg = document.createElement('div');
        botMsg.style.cssText = 'background:#151c1d;border:1px solid #2a3634;border-radius:6px;padding:14px;font-size:12px;line-height:1.6;color:#c8d5d1;';
        botMsg.innerHTML = `
            <div style="display:flex;align-items:center;gap:6px;color:var(--mint);font-size:10px;font-family:'DM Mono',monospace;margin-bottom:6px;font-weight:600;">
                <span class="pulse-dot"></span>
                <span>AI SYNTHESIZING EVIDENCE...</span>
            </div>
            <p style="color:#82908e;font-size:11px;">Grounding answer across ${currentData && currentData.graph ? currentData.graph.nodes.length : 0} retrieved papers...</p>
        `;
        chatBox.appendChild(botMsg);
        chatBox.scrollTop = chatBox.scrollHeight;

        const papers = (currentData && currentData.graph && currentData.graph.nodes) 
            ? currentData.graph.nodes.map(n => ({ ...n.properties, label: n.label }))
            : [];

        try {
            const res = await fetch('/api/copilot/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question: query,
                    topic: document.getElementById('queryInput').value || 'Research',
                    papers: papers,
                    api_key: copilotApiKey,
                    provider: copilotProvider
                })
            });
            const data = await res.json();
            
            // Format markdown-like bold, headings, blockquotes, bullets, code tags
            let formatted = (data.answer || '')
                .replace(/^### (.*$)/gim, '<h4 style="color:#fff;font-size:13px;font-weight:700;margin:12px 0 6px;">$1</h4>')
                .replace(/^#### (.*$)/gim, '<h5 style="color:var(--mint);font-size:11.5px;font-weight:600;margin:10px 0 4px;">$1</h5>')
                .replace(/\*\*(.*?)\*\*/gim, '<b style="color:#fff;">$1</b>')
                .replace(/\*(.*?)\*/gim, '<i style="color:#c8d5d1;">$1</i>')
                .replace(/^> (.*$)/gim, '<blockquote style="border-left:2px solid var(--mint);padding-left:10px;margin:6px 0;color:#9cb3ad;font-style:italic;">$1</blockquote>')
                .replace(/`([^`]+)`/g, '<code style="background:#1b2423;color:var(--mint);padding:2px 5px;border-radius:3px;font-family:\'DM Mono\',monospace;font-size:11px;">$1</code>')
                .replace(/^\* (.*$)/gim, '<div style="display:flex;gap:6px;margin-bottom:5px;"><span style="color:var(--mint);">•</span><span>$1</span></div>')
                .split('\n\n').join('<div style="height:8px;"></div>')
                .split('\n').join('<br>');

            botMsg.innerHTML = `
                <div style="display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #24302f;padding-bottom:6px;margin-bottom:8px;">
                    <div style="display:flex;align-items:center;gap:6px;color:var(--mint);font-size:10px;font-family:'DM Mono',monospace;font-weight:600;">
                        <i data-lucide="sparkles" style="width:12px;height:12px;"></i>
                        <span>${data.provider || 'AI COPILOT'}</span>
                    </div>
                </div>
                <div style="font-size:12px;line-height:1.65;color:#d5e2de;">${formatted}</div>
            `;
            lucide.createIcons();
        } catch (err) {
            botMsg.innerHTML = `
                <p style="color:var(--rose);font-weight:700;">AI Synthesis Error</p>
                <p style="font-size:11px;color:#82908e;margin-top:4px;">${err.message}</p>
            `;
        }
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    function setMode(m) {
        if (searchMode === m) return;
        searchMode = m;
        document.getElementById('mode-semantic').className = m === 'semantic' ? 'selected' : '';
        document.getElementById('mode-keyword').className = m === 'keyword' ? 'selected' : '';
        handleSearch();
    }

    function switchNav(nav) {
        activeNav = nav;
        ['Overview', 'Search papers', 'Knowledge graph', 'Conflict review', 'Library'].forEach(n => {
            const el = document.getElementById('nav-' + n);
            if (el) el.classList.remove('active');
        });
        const activeEl = document.getElementById('nav-' + nav);
        if (activeEl) activeEl.classList.add('active');
        document.getElementById('activeNavBreadcrumb').textContent = nav;

        // Hide all views
        document.getElementById('view-overview-container').style.display = 'none';
        document.getElementById('view-graph-container').style.display = 'none';
        document.getElementById('view-conflict-container').style.display = 'none';
        document.getElementById('view-library-container').style.display = 'none';

        if (nav === 'Overview' || nav === 'Search papers') {
            document.getElementById('view-overview-container').style.display = 'block';
            if (nav === 'Search papers') {
                const inp = document.getElementById('queryInput');
                if (inp) {
                    inp.focus();
                    inp.select();
                    inp.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        } else if (nav === 'Knowledge graph') {
            document.getElementById('view-graph-container').style.display = 'block';
            // Defer slightly so browser calculates DOM dimensions correctly
            setTimeout(() => {
                if (currentData) initForceGraph(currentData);
            }, 60);
        } else if (nav === 'Conflict review') {
            document.getElementById('view-conflict-container').style.display = 'block';
        } else if (nav === 'Library') {
            document.getElementById('view-library-container').style.display = 'block';
            renderLibrary();
        }
    }

    function clearSearchInput() {
        const inp = document.getElementById('queryInput');
        if (inp) {
            inp.value = '';
            inp.focus();
        }
    }

    function handleYearPresetChange() {
        const preset = document.getElementById('yearFilterPreset').value;
        const customBox = document.getElementById('customYearInputs');
        if (preset === 'CUSTOM') {
            customBox.style.display = 'inline-flex';
        } else {
            customBox.style.display = 'none';
            handleSearch();
        }
    }

    async function handleSearch(e) {
        if (e) e.preventDefault();
        const query = document.getElementById('queryInput').value.trim();
        const publisher = document.getElementById('publisherFilter').value;
        const paperType = document.getElementById('paperTypeFilter') ? document.getElementById('paperTypeFilter').value : 'ALL';
        const yearPreset = document.getElementById('yearFilterPreset') ? document.getElementById('yearFilterPreset').value : 'ALL';
        
        let yearFrom = '';
        let yearTo = '';
        if (yearPreset === 'CUSTOM') {
            yearFrom = document.getElementById('yearFrom').value;
            yearTo = document.getElementById('yearTo').value;
        } else if (yearPreset !== 'ALL') {
            yearFrom = yearPreset;
        }

        if (!query) return;

        // 1. CLEAR PREVIOUS RESULTS IMMEDIATELY
        const container = document.getElementById('paperListContainer');
        container.innerHTML = `
            <div style="padding: 50px 20px; text-align: center; color: var(--muted); font-size: 13px;">
                <span class="pulse-dot" style="margin-right:8px;"></span>
                <span>Searching & re-ranking papers for "<b>${query}</b>"...</span>
            </div>
        `;
        document.getElementById('resultsCountText').textContent = "Searching global repositories...";
        
        // Reset Evidence Panel
        document.getElementById('panelTitle').textContent = "Analyzing query...";
        document.getElementById('panelAbstract').textContent = "Retrieving citations and reconstructing sentence-level evidence...";
        document.getElementById('panelScore').textContent = "Vectorizing...";
        document.getElementById('panelClaimText').textContent = "Synthesizing...";
        document.getElementById('panelClaimDirection').textContent = "PROCESSING";

        // Reset Conflict & Graph
        document.getElementById('conflictGridContainer').innerHTML = '';
        document.getElementById('conflictCountBadge').textContent = 'Searching...';

        const btnText = document.getElementById('searchBtnText');
        btnText.textContent = "Searching...";
        document.getElementById('searchBtn').disabled = true;

        try {
            const maxPapers = document.getElementById('maxPapersSelect') ? document.getElementById('maxPapersSelect').value : 25;
            let fetchUrl = `/api/analyze?topic=${encodeURIComponent(query)}&max_papers=${maxPapers}&publisher=${encodeURIComponent(publisher)}&paper_type=${encodeURIComponent(paperType)}&mode=${encodeURIComponent(searchMode)}`;
            if (yearFrom) fetchUrl += `&year_from=${encodeURIComponent(yearFrom)}`;
            if (yearTo) fetchUrl += `&year_to=${encodeURIComponent(yearTo)}`;

            const res = await fetch(fetchUrl);
            const data = await res.json();
            currentData = data;
            renderAll(data, query);
        } catch (err) {
            container.innerHTML = `
                <div style="padding: 40px; text-align: center; color: var(--rose); font-size: 13px;">
                    <p style="font-weight:700;">Search Connection Error</p>
                    <p style="color:var(--muted);margin-top:4px;">${err.message}</p>
                </div>
            `;
        } finally {
            btnText.textContent = "Search";
            document.getElementById('searchBtn').disabled = false;
        }
    }

    function loadMorePapers(nextVal) {
        const sel = document.getElementById('maxPapersSelect');
        if (sel) {
            sel.value = String(nextVal);
            handleSearch();
        }
    }

    function renderAll(data, query) {
        const nodes = data.graph.nodes || [];
        const globalCount = data.total_results_found ? Number(data.total_results_found).toLocaleString() : '100,000+';
        document.getElementById('resultsCountText').innerHTML = `<b>${globalCount}</b> papers found globally · <b>${nodes.length}</b> synthesized in graph`;

        const container = document.getElementById('paperListContainer');
        container.innerHTML = '';

        if (nodes.length === 0) {
            container.innerHTML = `
                <div style="padding: 50px 20px; text-align: center; border: 1px dashed var(--line-focus); border-radius: 4px; margin-top: 10px;">
                    <i data-lucide="info" style="width:24px;height:24px;color:var(--amber);margin:0 auto 10px;"></i>
                    <h4 style="font-weight:700;color:#fff;margin-bottom:6px;">No exact papers found for "${query}"</h4>
                    <p style="color:var(--muted);font-size:12px;max-width:440px;margin:0 auto 12px;line-height:1.6;">
                        Academic indexes require descriptive scientific terms. Try searching e.g., 
                        <b style="color:var(--mint);cursor:pointer;" onclick="document.getElementById('queryInput').value='Metformin longevity';handleSearch();">Metformin longevity</b>, 
                        <b style="color:var(--mint);cursor:pointer;" onclick="document.getElementById('queryInput').value='Deep learning attention mechanisms';handleSearch();">Attention mechanisms</b>, or 
                        <b style="color:var(--mint);cursor:pointer;" onclick="document.getElementById('queryInput').value='CRISPR gene editing';handleSearch();">CRISPR</b>.
                    </p>
                </div>
            `;
            // Reset evidence panel
            document.getElementById('panelTitle').textContent = "No Paper Selected";
            document.getElementById('panelAbstract').textContent = "Try searching a broader scientific topic to view evidence summaries.";
            document.getElementById('panelScore').textContent = "0% Match";
            lucide.createIcons();
            return;
        }

        nodes.forEach((n, idx) => {
            const p = n.properties || {};
            const pub = p.publisher || 'Global Academic';
            let pubClass = 'pub-nature';
            if (pub === 'IEEE') pubClass = 'pub-ieee';
            else if (pub.includes('ACM')) pubClass = 'pub-acm';
            else if (pub.includes('arXiv')) pubClass = 'pub-arxiv';
            else if (pub.includes('Elsevier')) pubClass = 'pub-elsevier';

            const sim = Math.round((p.semantic_similarity || 0.88) * 100);

            const rawType = (p.paper_type || 'article').toLowerCase();
            let typeLabel = 'Journal Article';
            let typeIcon = 'file-text';
            if (rawType.includes('conf') || rawType.includes('proceeding')) {
                typeLabel = 'Conference Paper';
                typeIcon = 'award';
            } else if (rawType.includes('prep') || rawType.includes('arxiv')) {
                typeLabel = 'Preprint (arXiv)';
                typeIcon = 'zap';
            } else if (rawType.includes('review')) {
                typeLabel = 'Review Article';
                typeIcon = 'book-open';
            }

            const row = document.createElement('article');
            row.className = `paper-row ${idx === 0 ? 'focused' : ''}`;
            row.id = `paper-row-${idx}`;
            row.onclick = () => selectPaper(n, idx);

            row.innerHTML = `
                <div class="paper-index">#${String(idx + 1).padStart(2, '0')}</div>
                <div class="paper-main">
                    <div class="paper-topline" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                        <span class="pub-badge ${pubClass}">${pub}</span>
                        <span class="paper-type" style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.08);padding:2px 7px;border-radius:3px;font-size:10px;color:#c0cdc9;display:flex;align-items:center;gap:4px;">
                            <i data-lucide="${typeIcon}" style="width:11px;height:11px;color:var(--mint);"></i>
                            ${typeLabel}
                        </span>
                        <span class="paper-type" style="color:#7e8f8d;margin-left:auto;font-size:10.5px;">${p.venue || 'Global Scientific Index'}</span>
                    </div>
                    <h3>${p.title || 'Untitled Research'}</h3>
                    <p class="paper-authors">${(p.authors || []).join(', ') || n.label}</p>
                    <div class="paper-meta">
                        <span>${p.year || 2022}</span>
                        <span class="citation-pill">
                            <i data-lucide="bar-chart-2" style="width:12px;height:12px;"></i>
                            <b>${p.citations || 0}</b> citations
                        </span>
                        <span class="sim-pill">${sim}% Semantic Match</span>
                    </div>
                </div>
                <button class="save-button" data-bookmark-id="${n.id}" title="Bookmark to Library" onclick="event.stopPropagation(); toggleSavePaper('${n.id}')" style="color:${savedPapers.some(x => x.id === n.id) ? 'var(--mint)' : ''};">
                    <i data-lucide="${savedPapers.some(x => x.id === n.id) ? 'check' : 'bookmark'}" style="width:16px;height:16px;"></i>
                </button>
            `;
            container.appendChild(row);
        });

        if (nodes.length > 0) {
            const loadBox = document.createElement('div');
            loadBox.style.cssText = 'padding:16px 0;text-align:center;';
            const selVal = document.getElementById('maxPapersSelect') ? parseInt(document.getElementById('maxPapersSelect').value, 10) : 25;
            if (selVal < 100) {
                const nextVal = selVal < 25 ? 25 : (selVal < 50 ? 50 : 100);
                loadBox.innerHTML = `
                    <button type="button" class="mint-button" onclick="loadMorePapers(${nextVal})" style="padding:8px 20px;font-size:12px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;">
                        <i data-lucide="plus-circle" style="width:14px;height:14px;"></i>
                        <span>Load More Papers (Show ${nextVal})</span>
                    </button>
                `;
                container.appendChild(loadBox);
            }
        }

        // Select first paper by default
        if (nodes.length > 0) {
            selectPaper(nodes[0], 0);
        }

        // Render Conflicts
        renderConflicts(data.contradictions || []);
        lucide.createIcons();
    }

    function selectPaper(node, idx) {
        selectedPaper = node;
        document.querySelectorAll('.paper-row').forEach(r => r.classList.remove('focused'));
        const activeRow = document.getElementById(`paper-row-${idx}`);
        if (activeRow) activeRow.classList.add('focused');

        const p = node.properties || {};
        document.getElementById('panelTitle').textContent = p.title;
        document.getElementById('panelAbstract').textContent = p.abstract || "No abstract text indexed for this publication.";
        document.getElementById('panelCitations').textContent = (p.citations || 0).toLocaleString();
        document.getElementById('panelYear').textContent = p.year || "2022";
        const pubTypeStr = [(p.publisher || "Global"), (p.paper_type || "Article"), (p.venue || "Journal")].filter(Boolean).join(" · ").toUpperCase();
        document.getElementById('panelPubType').textContent = pubTypeStr;

        const sim = Math.round((p.semantic_similarity || 0.88) * 100);
        document.getElementById('panelScore').textContent = `${sim}% Relevance Score`;

        // Match claims
        const claim = (currentData && currentData.extracted_claims || []).find(c => c.paper_id === node.id);
        if (claim) {
            document.getElementById('panelClaimDirection').textContent = `CLAIM (${claim.direction.toUpperCase()})`;
            document.getElementById('panelClaimText').textContent = `"${claim.evidence_passage}"`;
            document.getElementById('panelClaimSource').textContent = claim.statistical_finding ? `Statistical Evidence: ${claim.statistical_finding}` : "Sentence-level extraction from results";
        } else {
            document.getElementById('panelClaimDirection').textContent = "KEY RESEARCH CLAIM";
            document.getElementById('panelClaimText').textContent = `"${(p.abstract || "").slice(0, 160)}..."`;
            document.getElementById('panelClaimSource').textContent = "Abstract rationale summary";
        }

        updateSaveButtonState(node.id);
        lucide.createIcons();
    }

    function updateSaveButtonState(pid) {
        const isSaved = savedPapers.some(p => p.id === pid);
        const saveBtn = document.getElementById('savePaperBtn');
        const saveBtnText = document.getElementById('saveBtnText');
        if (!saveBtn || !saveBtnText) return;
        
        if (isSaved) {
            saveBtn.style.background = 'rgba(95,242,190,0.18)';
            saveBtn.style.color = 'var(--mint)';
            saveBtn.style.border = '1px solid var(--mint)';
            saveBtn.innerHTML = '<i data-lucide="check" style="width:13px;height:13px;"></i> <span id="saveBtnText">Saved in Library</span>';
        } else {
            saveBtn.style.background = '';
            saveBtn.style.color = '';
            saveBtn.style.border = '';
            saveBtn.innerHTML = '<i data-lucide="bookmark" style="width:13px;height:13px;"></i> <span id="saveBtnText">Save to Library</span>';
        }
        lucide.createIcons();
    }

    function updatePaperRowBookmarkIcon(pid, isSaved) {
        const btn = document.querySelector(`[data-bookmark-id="${pid}"]`);
        if (btn) {
            btn.style.color = isSaved ? 'var(--mint)' : 'var(--muted)';
            btn.innerHTML = `<i data-lucide="${isSaved ? 'check' : 'bookmark'}" style="width:16px;height:16px;"></i>`;
            lucide.createIcons();
        }
    }

    function renderConflicts(conflicts) {
        document.getElementById('conflictCountBadge').textContent = `${conflicts.length} direct dispute(s) identified`;
        
        // 1. Update Epistemic Consensus Distribution Meter
        const dist = currentData && currentData.evidence_distribution ? currentData.evidence_distribution : {
            support_pct: 65, refute_pct: 25, neutral_pct: 10,
            verdict: 'MODERATE_CONSENSUS',
            summary_explanation: 'Evidence indicates moderate agreement with minor dissenting trials.'
        };

        const sup = dist.support_pct || 0;
        const ref = dist.refute_pct || 0;
        const neu = dist.neutral_pct || 0;

        const mSup = document.getElementById('meterSupport');
        const mRef = document.getElementById('meterRefute');
        const mNeu = document.getElementById('meterNeutral');
        if (mSup) mSup.style.width = `${sup}%`;
        if (mRef) mRef.style.width = `${ref}%`;
        if (mNeu) mNeu.style.width = `${neu}%`;

        const tSup = document.getElementById('statSupportText');
        const tRef = document.getElementById('statRefuteText');
        const tNeu = document.getElementById('statNeutralText');
        if (tSup) tSup.textContent = `${sup}% Support (${dist.support_count || 0})`;
        if (tRef) tRef.textContent = `${ref}% Refute (${dist.refute_count || 0})`;
        if (tNeu) tNeu.textContent = `${neu}% Neutral (${dist.neutral_count || 0})`;

        const vBadge = document.getElementById('consensusVerdictBadge');
        if (vBadge) {
            vBadge.textContent = (dist.verdict || 'CONSENSUS VERIFIED').replace(/_/g, ' ');
            if ((dist.verdict || '').includes('MIXED') || (dist.verdict || '').includes('CONTROVERSY')) {
                vBadge.style.color = 'var(--rose)';
                vBadge.style.background = 'rgba(255,107,107,0.12)';
            } else {
                vBadge.style.color = 'var(--mint)';
                vBadge.style.background = 'rgba(95,242,190,0.12)';
            }
        }

        // 2. Populate Interactive Study Comparator Dropdowns
        const selA = document.getElementById('compareSelectA');
        const selB = document.getElementById('compareSelectB');
        if (selA && selB && currentData && currentData.graph && currentData.graph.nodes) {
            selA.innerHTML = '';
            selB.innerHTML = '';
            currentData.graph.nodes.forEach((n, idx) => {
                const p = n.properties || {};
                const optA = document.createElement('option');
                optA.value = n.id;
                optA.textContent = `#${idx + 1} - ${p.title.slice(0, 52)}... (${p.year || 'N/A'})`;
                const optB = optA.cloneNode(true);
                selA.appendChild(optA);
                selB.appendChild(optB);
            });
            if (selB.options.length > 1) {
                selB.selectedIndex = 1;
            }
        }

        // 3. Render Direct Opposing Trials Grid
        const container = document.getElementById('conflictGridContainer');
        container.innerHTML = '';

        if (conflicts.length === 0) {
            container.innerHTML = `
                <div style="grid-column: span 2; text-align: center; padding: 48px; color: var(--muted); border: 1px dashed var(--line-focus); border-radius: 4px;">
                    <i data-lucide="shield-check" style="width:28px;height:28px;color:var(--mint);margin-bottom:8px;"></i>
                    <p style="font-weight:600;color:#fff;">High Epistemic Agreement</p>
                    <p style="font-size:12px;margin-top:4px;">No direct opposing trial outcomes were detected among currently loaded papers.</p>
                    <button class="mint-button" onclick="askPreset('Compare paper 1 and paper 2')" style="margin-top:14px;padding:7px 14px;font-size:11px;">
                        <span>Compare Top Studies with AI</span>
                    </button>
                </div>
            `;
            lucide.createIcons();
            return;
        }

        conflicts.forEach((c) => {
            const cardA = document.createElement('article');
            cardA.className = "conflict-paper support";
            cardA.innerHTML = `
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <span class="paper-type" style="color:var(--mint);font-weight:700;">SUPPORTING STUDY</span>
                    <span style="font-size:10px;color:var(--mint);font-family:'DM Mono',monospace;">CONFIDENCE: ${Math.round((c.confidence_score || 0.88)*100)}%</span>
                </div>
                <h3 style="font-size:13.5px;font-weight:600;color:#fff;">${c.claim_a.paper_title}</h3>
                <p style="font-size:11px;color:var(--muted);margin-top:2px;">${c.claim_a.paper_year ? '(' + c.claim_a.paper_year + ')' : ''} · ${c.claim_a.paper_publisher}</p>
                <div class="claim-card" style="margin-top:auto;">
                    <div class="claim-label">EXTRACTED RATIONALE</div>
                    <p>"${c.claim_a.evidence_passage}"</p>
                </div>
            `;

            const cardB = document.createElement('article');
            cardB.className = "conflict-paper refute";
            cardB.innerHTML = `
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <span class="paper-type" style="color:var(--rose);font-weight:700;">DISPUTING / OPPOSING STUDY</span>
                    <span style="font-size:10px;color:var(--rose);font-family:'DM Mono',monospace;">DISCREPANCY FLAGGED</span>
                </div>
                <h3 style="font-size:13.5px;font-weight:600;color:#fff;">${c.claim_b.paper_title}</h3>
                <p style="font-size:11px;color:var(--muted);margin-top:2px;">${c.claim_b.paper_year ? '(' + c.claim_b.paper_year + ')' : ''} · ${c.claim_b.paper_publisher}</p>
                <div class="claim-card" style="margin-top:auto;border-left-color:var(--rose);">
                    <div class="claim-label" style="color:var(--rose);">EXTRACTED RATIONALE</div>
                    <p>"${c.claim_b.evidence_passage}"</p>
                </div>
            `;

            container.appendChild(cardA);
            container.appendChild(cardB);
        });
        lucide.createIcons();
    }

    function runPaperComparison() {
        const selA = document.getElementById('compareSelectA');
        const selB = document.getElementById('compareSelectB');
        const resBox = document.getElementById('comparisonResultBox');
        if (!selA || !selB || !resBox || !currentData || !currentData.graph) return;

        const idA = selA.value;
        const idB = selB.value;
        if (!idA || !idB) return;

        const nodeA = currentData.graph.nodes.find(n => n.id === idA);
        const nodeB = currentData.graph.nodes.find(n => n.id === idB);
        if (!nodeA || !nodeB) return;

        const pA = nodeA.properties || {};
        const pB = nodeB.properties || {};

        const claimA = (currentData.extracted_claims || []).find(c => c.paper_id === idA);
        const claimB = (currentData.extracted_claims || []).find(c => c.paper_id === idB);

        resBox.style.display = 'block';
        resBox.innerHTML = `
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;border-top:1px solid #283634;padding-top:16px;">
                <div style="background:#0b0f10;border:1px solid #34413f;border-radius:6px;padding:16px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <span class="pub-badge pub-nature">${pA.publisher || 'Study A'}</span>
                        <span style="font-size:10.5px;color:var(--mint);font-family:'DM Mono',monospace;">${(pA.citations || 0).toLocaleString()} citations</span>
                    </div>
                    <h4 style="font-size:13.5px;font-weight:700;color:#fff;margin-bottom:6px;">${pA.title}</h4>
                    <p style="font-size:11px;color:#82908e;margin-bottom:12px;">${(pA.authors || []).join(', ') || nodeA.label} · ${pA.year || 'N/A'}</p>
                    
                    <div style="background:#131819;border-left:2px solid var(--mint);padding:10px;border-radius:3px;font-size:11.5px;color:#c0cdc9;margin-bottom:10px;">
                        <b style="color:var(--mint);display:block;font-size:10px;margin-bottom:4px;font-family:'DM Mono',monospace;">CLAIM / ASSERTION:</b>
                        "${claimA ? claimA.evidence_passage : (pA.abstract || '').slice(0, 160) + '...'}"
                    </div>
                    <p style="font-size:10.5px;color:#82908e;">Design: <b style="color:#fff;">${pA.venue || 'Peer-Reviewed Journal'}</b> | Stance: <b style="color:var(--mint);">${claimA ? claimA.direction.toUpperCase() : 'SUPPORT'}</b></p>
                </div>

                <div style="background:#0b0f10;border:1px solid #34413f;border-radius:6px;padding:16px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <span class="pub-badge pub-ieee">${pB.publisher || 'Study B'}</span>
                        <span style="font-size:10.5px;color:var(--mint);font-family:'DM Mono',monospace;">${(pB.citations || 0).toLocaleString()} citations</span>
                    </div>
                    <h4 style="font-size:13.5px;font-weight:700;color:#fff;margin-bottom:6px;">${pB.title}</h4>
                    <p style="font-size:11px;color:#82908e;margin-bottom:12px;">${(pB.authors || []).join(', ') || nodeB.label} · ${pB.year || 'N/A'}</p>
                    
                    <div style="background:#131819;border-left:2px solid var(--rose);padding:10px;border-radius:3px;font-size:11.5px;color:#c0cdc9;margin-bottom:10px;">
                        <b style="color:var(--rose);display:block;font-size:10px;margin-bottom:4px;font-family:'DM Mono',monospace;">CLAIM / ASSERTION:</b>
                        "${claimB ? claimB.evidence_passage : (pB.abstract || '').slice(0, 160) + '...'}"
                    </div>
                    <p style="font-size:10.5px;color:#82908e;">Design: <b style="color:#fff;">${pB.venue || 'Peer-Reviewed Journal'}</b> | Stance: <b style="color:var(--rose);">${claimB ? claimB.direction.toUpperCase() : 'NEUTRAL / DIVERGENT'}</b></p>
                </div>
            </div>

            <div style="margin-top:14px;background:#16201f;border:1px solid #28443e;border-radius:4px;padding:12px 16px;display:flex;align-items:center;justify-content:space-between;">
                <div style="display:flex;align-items:center;gap:8px;font-size:12px;color:#d5e2de;">
                    <i data-lucide="sparkles" style="width:15px;height:15px;color:var(--mint);"></i>
                    <span>Need an in-depth statistical and methodological synthesis of these 2 studies?</span>
                </div>
                <button onclick="askPreset('Compare paper 1 and paper 2 in detail with methodology and sample size')" class="mint-button" style="padding:6px 12px;font-size:11px;cursor:pointer;">
                    <span>Explain Differences with AI</span>
                </button>
            </div>
        `;
        lucide.createIcons();
    }

    async function toggleSavePaper(pid) {
        if (!pid) return;
        let node = null;
        if (currentData && currentData.graph && currentData.graph.nodes) {
            node = currentData.graph.nodes.find(x => x.id === pid);
        }
        if (!node && selectedPaper && selectedPaper.id === pid) {
            node = selectedPaper;
        }
        if (!node) return;

        const isSaved = savedPapers.some(p => p.id === pid);
        if (isSaved) {
            try {
                await fetch(`/api/research/saved/${encodeURIComponent(pid)}`, { method: 'DELETE' });
            } catch (e) {}
            savedPapers = savedPapers.filter(p => p.id !== pid);
        } else {
            const paperObj = { id: pid, ...node.properties, label: node.label };
            try {
                await fetch(`/api/research/saved`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ paper: paperObj })
                });
            } catch (e) {}
            savedPapers.push(paperObj);
        }
        document.getElementById('libraryCount').textContent = savedPapers.length;
        
        if (selectedPaper && selectedPaper.id === pid) {
            updateSaveButtonState(pid);
        }
        updatePaperRowBookmarkIcon(pid, !isSaved);
    }

    function saveCurrentSelected() {
        if (!selectedPaper && currentData && currentData.graph && currentData.graph.nodes && currentData.graph.nodes.length > 0) {
            selectedPaper = currentData.graph.nodes[0];
        }
        if (selectedPaper) toggleSavePaper(selectedPaper.id);
    }

    function renderLibrary() {
        const container = document.getElementById('libraryListContainer');
        container.innerHTML = '';
        if (savedPapers.length === 0) {
            container.innerHTML = `
                <div style="text-align:center;padding:56px 20px;color:var(--muted);font-size:13px;border:1px dashed var(--line-focus);border-radius:6px;">
                    <i data-lucide="bookmark" style="width:28px;height:28px;color:var(--mint);margin:0 auto 10px;"></i>
                    <h4 style="font-weight:700;color:#fff;margin-bottom:6px;">Your Library is Empty</h4>
                    <p style="font-size:12px;max-width:380px;margin:0 auto;">Click the bookmark icon on any research paper or click "Save to Library" in the Evidence Panel to store key references here.</p>
                </div>
            `;
            lucide.createIcons();
            return;
        }
        savedPapers.forEach((p, idx) => {
            const row = document.createElement('div');
            row.className = "paper-row";
            row.style.cursor = "pointer";
            row.onclick = () => {
                switchNav('Overview');
                if (currentData && currentData.graph && currentData.graph.nodes) {
                    const node = currentData.graph.nodes.find(n => n.id === p.id);
                    if (node) {
                        selectPaper(node, currentData.graph.nodes.indexOf(node));
                    }
                }
            };
            row.innerHTML = `
                <div class="paper-index">#${String(idx + 1).padStart(2, '0')}</div>
                <div class="paper-main" style="flex:1;">
                    <div style="display:flex;align-items:center;gap:8px;">
                        <span class="pub-badge pub-ieee">${p.publisher || 'SAVED'}</span>
                        <span style="font-size:11px;color:var(--muted);">${p.year || ''}</span>
                        <span style="font-size:10.5px;color:var(--mint);font-family:'DM Mono',monospace;">${(p.citations || 0).toLocaleString()} citations</span>
                    </div>
                    <h3 style="margin-top:6px;font-size:13.5px;font-weight:600;">${p.title}</h3>
                    <p class="paper-authors" style="font-size:11.5px;color:var(--muted);margin-top:3px;">${p.label || ''}</p>
                </div>
                <div style="display:flex;align-items:center;gap:8px;">
                    <button class="save-button" title="Remove from Library" onclick="event.stopPropagation(); toggleSavePaper('${p.id}'); renderLibrary();" style="color:var(--rose);cursor:pointer;">
                        <i data-lucide="trash-2" style="width:16px;height:16px;"></i>
                    </button>
                </div>
            `;
            container.appendChild(row);
        });
        lucide.createIcons();
    }

    // -------------------------------------------------------------
    // INTERACTIVE FORCE-DIRECTED KNOWLEDGE GRAPH WITH DRAGGING & PHYSICS
    // -------------------------------------------------------------
    function initForceGraph(data) {
        const canvas = document.getElementById('kgCanvas');
        if (!canvas) return;
        const tooltip = document.getElementById('graphTooltip');
        const countBadge = document.getElementById('graphNodesCountBadge');

        const rect = canvas.getBoundingClientRect();
        if (rect.width === 0 || rect.height === 0) {
            setTimeout(() => initForceGraph(data), 50);
            return;
        }

        canvas.width = rect.width * window.devicePixelRatio;
        canvas.height = rect.height * window.devicePixelRatio;
        const ctx = canvas.getContext('2d');
        ctx.scale(window.devicePixelRatio, window.devicePixelRatio);

        const width = rect.width;
        const height = rect.height;

        const rawNodes = data.graph.nodes || [];
        countBadge.textContent = `${rawNodes.length} nodes · ${data.graph.edges.length} edges`;

        if (rawNodes.length === 0) {
            ctx.clearRect(0, 0, width, height);
            ctx.fillStyle = '#6d7979';
            ctx.font = '13px Manrope, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('No graph nodes to display. Perform a search to generate network.', width / 2, height / 2);
            return;
        }

        // Initialize node physics objects
        const nodes = rawNodes.map((n, i) => {
            const angle = (i / rawNodes.length) * 2 * Math.PI;
            const dist = 110 + (i % 3) * 50;
            const cit = n.properties.citations || 10;
            return {
                id: n.id,
                label: n.label,
                title: n.properties.title || 'Untitled',
                publisher: n.properties.publisher || 'Global',
                year: n.properties.year || '2022',
                citations: cit,
                x: width / 2 + Math.cos(angle) * dist,
                y: height / 2 + Math.sin(angle) * dist,
                vx: (Math.random() - 0.5) * 2,
                vy: (Math.random() - 0.5) * 2,
                radius: Math.min(26, Math.max(14, Math.sqrt(cit) * 2.2)),
                isCentral: i === 0,
                pinned: false
            };
        });

        const nodeMap = {};
        nodes.forEach((n, idx) => {
            nodeMap[String(n.id)] = n;
            nodeMap[idx] = n;
            if (n.id) nodeMap[n.id] = n;
        });

        let edges = (data.graph.edges || []).map(e => ({
            source: nodeMap[String(e.source)] || nodeMap[e.source],
            target: nodeMap[String(e.target)] || nodeMap[e.target],
            rel: e.relationship || 'SIMILAR_CO_CITATION'
        })).filter(e => e.source && e.target);

        // Guaranteed connectivity: If graph edges are missing or sparse, link to central paper and neighbors
        if (edges.length === 0 && nodes.length > 1) {
            for (let i = 1; i < nodes.length; i++) {
                edges.push({ source: nodes[0], target: nodes[i], rel: 'CITES' });
                if (i > 1) {
                    edges.push({ source: nodes[i - 1], target: nodes[i], rel: 'SIMILAR_CO_CITATION' });
                }
            }
        }
        countBadge.textContent = `${rawNodes.length} nodes · ${edges.length} connections`;

        // Interaction state
        let draggedNode = null;
        let hoveredNode = null;

        canvas.onmousedown = (e) => {
            const m = getMousePos(e);
            draggedNode = findNodeAt(m.x, m.y);
            if (draggedNode) {
                draggedNode.pinned = true;
                canvas.style.cursor = 'grabbing';
            }
        };

        canvas.onmousemove = (e) => {
            const m = getMousePos(e);
            if (draggedNode) {
                draggedNode.x = m.x;
                draggedNode.y = m.y;
                draggedNode.vx = 0;
                draggedNode.vy = 0;
            } else {
                hoveredNode = findNodeAt(m.x, m.y);
                canvas.style.cursor = hoveredNode ? 'pointer' : 'grab';
                if (hoveredNode && tooltip) {
                    tooltip.style.display = 'block';
                    tooltip.style.left = (e.clientX - canvas.getBoundingClientRect().left + 15) + 'px';
                    tooltip.style.top = (e.clientY - canvas.getBoundingClientRect().top + 15) + 'px';
                    document.getElementById('gtTitle').textContent = hoveredNode.title;
                    document.getElementById('gtMeta').textContent = `${hoveredNode.label} · ${hoveredNode.citations} citations`;
                    document.getElementById('gtPub').textContent = `${hoveredNode.publisher} · Click to Focus`;
                } else if (tooltip) {
                    tooltip.style.display = 'none';
                }
            }
        };

        window.onmouseup = () => {
            if (draggedNode) {
                draggedNode.pinned = false;
                draggedNode = null;
                canvas.style.cursor = 'grab';
            }
        };

        canvas.onclick = (e) => {
            const m = getMousePos(e);
            const clicked = findNodeAt(m.x, m.y);
            if (clicked) {
                const origIdx = rawNodes.findIndex(n => n.id === clicked.id);
                if (origIdx !== -1) {
                    selectPaper(rawNodes[origIdx], origIdx);
                    switchNav('Overview');
                }
            }
        };

        function getMousePos(e) {
            const r = canvas.getBoundingClientRect();
            return {
                x: e.clientX - r.left,
                y: e.clientY - r.top
            };
        }

        function findNodeAt(x, y) {
            for (let i = nodes.length - 1; i >= 0; i--) {
                const n = nodes[i];
                const dx = n.x - x;
                const dy = n.y - y;
                if (dx * dx + dy * dy <= (n.radius + 6) * (n.radius + 6)) {
                    return n;
                }
            }
            return null;
        }

        // Animation frame loop
        if (graphSim) cancelAnimationFrame(graphSim);

        function tick() {
            // Apply physics: Repulsion (Coulomb)
            for (let i = 0; i < nodes.length; i++) {
                for (let j = i + 1; j < nodes.length; j++) {
                    const a = nodes[i];
                    const b = nodes[j];
                    const dx = b.x - a.x;
                    const dy = b.y - a.y;
                    const distSq = dx * dx + dy * dy || 1;
                    const dist = Math.sqrt(distSq);
                    if (dist < 260) {
                        const force = (260 - dist) / 260 * 1.5;
                        const fx = (dx / dist) * force;
                        const fy = (dy / dist) * force;
                        if (!a.pinned) { a.vx -= fx; a.vy -= fy; }
                        if (!b.pinned) { b.vx += fx; b.vy += fy; }
                    }
                }
            }

            // Apply springs along edges (Hooke's Law)
            edges.forEach(e => {
                const dx = e.target.x - e.source.x;
                const dy = e.target.y - e.source.y;
                const dist = Math.sqrt(dx * dx + dy * dy) || 1;
                const targetDist = 120;
                const force = (dist - targetDist) * 0.02;
                const fx = (dx / dist) * force;
                const fy = (dy / dist) * force;
                if (!e.source.pinned) { e.source.vx += fx; e.source.vy += fy; }
                if (!e.target.pinned) { e.target.vx -= fx; e.target.vy -= fy; }
            });

            // Center gravity pull & friction damping
            nodes.forEach(n => {
                if (!n.pinned) {
                    const cx = width / 2 - n.x;
                    const cy = height / 2 - n.y;
                    n.vx += cx * 0.003;
                    n.vy += cy * 0.003;
                    n.vx *= 0.88;
                    n.vy *= 0.88;
                    n.x += n.vx;
                    n.y += n.vy;

                    // Bounds constrain
                    n.x = Math.max(n.radius + 10, Math.min(width - n.radius - 10, n.x));
                    n.y = Math.max(n.radius + 10, Math.min(height - n.radius - 10, n.y));
                }
            });

            // DRAWING
            ctx.clearRect(0, 0, width, height);

            // Draw Edges
            edges.forEach(e => {
                const isIncident = hoveredNode && (hoveredNode.id === e.source.id || hoveredNode.id === e.target.id);
                ctx.beginPath();
                ctx.moveTo(e.source.x, e.source.y);
                ctx.lineTo(e.target.x, e.target.y);
                if (e.rel === "CONTRADICTS") {
                    ctx.strokeStyle = isIncident ? "rgba(244, 63, 94, 1.0)" : "rgba(244, 63, 94, 0.90)";
                    ctx.lineWidth = isIncident ? 3.5 : 2.4;
                    ctx.setLineDash([6, 4]);
                } else if (e.rel === "CITES") {
                    ctx.strokeStyle = isIncident ? "#5ff2be" : "rgba(148, 163, 184, 0.75)";
                    ctx.lineWidth = isIncident ? 2.5 : 1.6;
                    ctx.setLineDash([]);
                } else {
                    ctx.strokeStyle = isIncident ? "#5ff2be" : "rgba(95, 242, 190, 0.65)";
                    ctx.lineWidth = isIncident ? 2.5 : 1.6;
                    ctx.setLineDash([]);
                }
                ctx.stroke();
                ctx.setLineDash([]);
            });

            // Draw Nodes
            nodes.forEach(n => {
                const isHovered = hoveredNode && hoveredNode.id === n.id;

                // Central glow or hovered glow
                if (n.isCentral || isHovered) {
                    ctx.beginPath();
                    ctx.arc(n.x, n.y, n.radius + (isHovered ? 8 : 6), 0, 2 * Math.PI);
                    ctx.strokeStyle = isHovered ? "rgba(95, 242, 190, 0.95)" : "rgba(95, 242, 190, 0.45)";
                    ctx.lineWidth = isHovered ? 3 : 2;
                    ctx.stroke();
                }

                ctx.beginPath();
                ctx.arc(n.x, n.y, n.radius, 0, 2 * Math.PI);
                ctx.fillStyle = n.isCentral ? "#5ff2be" : (isHovered ? "#2dd4bf" : "#172b27");
                ctx.fill();
                ctx.strokeStyle = "#5ff2be";
                ctx.lineWidth = 1.8;
                ctx.stroke();

                // Clean label formatting & badge
                const labelText = n.label || 'Paper';
                ctx.fillStyle = n.isCentral ? "#0b0f10" : "#ffffff";
                ctx.font = "bold 9.5px 'DM Mono', monospace";
                ctx.textAlign = "center";
                ctx.fillText(labelText, n.x, n.y + 3);
            });

            // Keep simulating while active
            if (activeNav === 'Knowledge graph') {
                graphSim = requestAnimationFrame(tick);
            }
        }

        tick();
    }

    // Load initial query on start
    window.addEventListener('load', () => {
        handleSearch();
        fetch('/api/research/saved')
            .then(r => r.json())
            .then(s => {
                savedPapers = s;
                document.getElementById('libraryCount').textContent = s.length;
            })
            .catch(() => {});
    });
