document.getElementById("searchInput")?.addEventListener("keydown", function (e) {
    if (e.key === "Enter") performSearch();
});

document.querySelectorAll(".search-hints em").forEach(function (el) {
    el.addEventListener("click", function () {
        document.getElementById("searchInput").value = el.textContent;
        performSearch();
    });
});

async function scanDrive() {
    var scanBtn = document.getElementById("scanBtn");
    var scanStatus = document.getElementById("scanStatus");
    var scanText = document.getElementById("scanText");
    var indexInfo = document.getElementById("indexInfo");

    scanBtn.disabled = true;
    scanBtn.textContent = "Skeniranje...";
    scanStatus.classList.remove("hidden");
    scanText.textContent = "Skeniranje foldera 'biologija'... Ovo moze potrajati jer AI analizira svaki dokument.";

    try {
        var response = await fetch("/scan");
        var data = await response.json();

        if (data.error && data.documents_indexed === 0) {
            scanText.textContent = data.error;
            return;
        }

        document.getElementById("docCount").textContent = data.documents_indexed;
        document.getElementById("imgCount").textContent = data.images_found;
        document.getElementById("defCount").textContent = data.definitions_found;
        indexInfo.classList.remove("hidden");

        scanText.textContent =
            "Gotovo! " + data.documents_indexed + " dokumenata, " +
            data.images_found + " slika, " + data.definitions_found + " definicija u bazi.";

        setTimeout(function () { scanStatus.classList.add("hidden"); }, 4000);
    } catch (err) {
        scanText.textContent = "Greska pri skeniranju. Pokusajte ponovo.";
        console.error(err);
    } finally {
        scanBtn.disabled = false;
        scanBtn.innerHTML =
            '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">' +
            '<path d="M21 12a9 9 0 11-3.36-7.02"/><polyline points="21 3 21 9 15 9"/></svg> Skeniraj Drive';
    }
}

async function performSearch() {
    var query = document.getElementById("searchInput").value.trim();
    if (!query) return;

    var results = document.getElementById("results");
    var resultsHeader = document.getElementById("resultsHeader");
    var definitionCards = document.getElementById("definitionCards");
    var imagesSection = document.getElementById("imagesSection");
    var imageGrid = document.getElementById("imageGrid");
    var noResults = document.getElementById("noResults");

    results.classList.remove("hidden");
    noResults.classList.add("hidden");
    imagesSection.classList.add("hidden");
    resultsHeader.innerHTML = '<div class="alert-content"><div class="spinner"></div><span>Pretrazujem...</span></div>';
    definitionCards.innerHTML = "";
    imageGrid.innerHTML = "";

    try {
        var response = await fetch("/search?q=" + encodeURIComponent(query));
        var data = await response.json();

        definitionCards.innerHTML = "";
        imageGrid.innerHTML = "";

        var totalSections = (data.sections || []).length;
        var totalIllustrations = (data.illustrations || []).length;
        var totalAll = data.total_results + totalSections + totalIllustrations;

        if (totalAll === 0 && data.total_images === 0) {
            resultsHeader.textContent = 'Nema rezultata za "' + data.query + '"';
            noResults.classList.remove("hidden");
            return;
        }

        resultsHeader.textContent =
            "Pronadjeno " + data.total_results + " rezultat(a) i " +
            data.total_images + " slika za \"" + data.query + "\"";

        // Render each definition result
        var allImages = [];
        data.results.forEach(function (r) {
            var card = createAiCard(r.id, r.term, r.definition, r.explanation, r.related_terms, r.pages_text);

            // Source info
            var source = document.createElement("div");
            source.className = "result-source";
            var sourceIcon = r.source_type === "image"
                ? '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg> '
                : '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg> ';
            var sourceLabel = r.source_type === "image" ? "Iz slike: " : "";
            source.innerHTML = sourceIcon + sourceLabel +
                escapeHtml(r.document_name) +
                (r.page_numbers.length && r.source_type !== "image" ? ' <span class="page-badge">str. ' + r.page_numbers.join(", ") + '</span>' : '');
            card.appendChild(source);

            // Show images linked to this definition
            if (r.images && r.images.length > 0) {
                var imgRow = document.createElement("div");
                imgRow.className = "def-images";
                r.images.forEach(function (img) {
                    var imgEl = document.createElement("img");
                    imgEl.src = "/image/" + img.id;
                    imgEl.alt = img.name;
                    imgEl.title = img.name;
                    imgEl.className = "def-thumb";
                    imgEl.onclick = function () { openModal("/image/" + img.id, img.name); };
                    imgRow.appendChild(imgEl);
                });
                card.appendChild(imgRow);
                r.images.forEach(function (img) { allImages.push(img); });
            }

            definitionCards.appendChild(card);
        });

        // ── Render granular SECTIONS (resources mode) ──
        if (data.sections && data.sections.length > 0) {
            var secHeader = document.createElement("h3");
            secHeader.className = "section-header";
            secHeader.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg> Pronadjene sekcije iz udzbenika (' + data.sections.length + ')';
            definitionCards.appendChild(secHeader);
            data.sections.forEach(function(s) {
                var secCard = document.createElement("div");
                secCard.className = "ai-card section-card";
                var typeBadge = s.type === "definition" ? "Definicija" : s.type === "exercise" ? "Vezba" : "Info";
                secCard.innerHTML = '<div class="ai-card-header"><span class="ai-badge" style="background:#dcfce7;color:#16a34a;">' + typeBadge + '</span></div>' +
                    '<h3>' + escapeHtml(s.title) + '</h3>' +
                    '<p class="definition-text">' + escapeHtml(s.content) + '</p>';
                if (s.keywords && s.keywords.length > 0) {
                    var kwDiv = document.createElement("div");
                    kwDiv.className = "related-section";
                    kwDiv.innerHTML = '<span class="related-label">Kljucne reci:</span><div class="tags">' +
                        s.keywords.map(function(k) { return '<span class="tag">' + escapeHtml(k) + '</span>'; }).join('') + '</div>';
                    secCard.appendChild(kwDiv);
                }
                var srcDiv = document.createElement("div");
                srcDiv.className = "result-source";
                srcDiv.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg> ' +
                    escapeHtml(s.image_name) + ' <img src="/image/' + s.image_id + '" class="def-thumb-mini" onclick="openModal(\'/image/' + s.image_id + '\', \'' + escapeAttr(s.image_name) + '\')">';
                secCard.appendChild(srcDiv);
                definitionCards.appendChild(secCard);
            });
        }

        // ── Render ILLUSTRATIONS (resources mode) ──
        if (data.illustrations && data.illustrations.length > 0) {
            var illHeader = document.createElement("h3");
            illHeader.className = "section-header";
            illHeader.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg> Pronadjene ilustracije (' + data.illustrations.length + ')';
            definitionCards.appendChild(illHeader);
            data.illustrations.forEach(function(il) {
                var illCard = document.createElement("div");
                illCard.className = "ai-card illustration-card";
                var illType = il.type === "lifecycle" ? "Zivotni ciklus" : il.type === "cross_section" ? "Presek" : il.type === "classification" ? "Klasifikacija" : il.type === "photo" ? "Fotografija" : "Dijagram";
                illCard.innerHTML = '<div class="ai-card-header"><span class="ai-badge" style="background:#fef3c7;color:#d97706;">' + illType + '</span></div>' +
                    '<h3>' + escapeHtml(il.title) + '</h3>' +
                    '<p class="definition-text">' + escapeHtml(il.description) + '</p>';
                if (il.keywords && il.keywords.length > 0) {
                    var kwDiv2 = document.createElement("div");
                    kwDiv2.className = "related-section";
                    kwDiv2.innerHTML = '<span class="related-label">Kljucne reci:</span><div class="tags">' +
                        il.keywords.map(function(k) { return '<span class="tag">' + escapeHtml(k) + '</span>'; }).join('') + '</div>';
                    illCard.appendChild(kwDiv2);
                }
                // Show cropped illustration + full page image
                var illImgRow = document.createElement("div");
                illImgRow.className = "illustration-images";
                // Cropped illustration
                var croppedImg = document.createElement("img");
                croppedImg.src = "/illustration-image/" + il.id;
                croppedImg.alt = il.title;
                croppedImg.className = "ill-cropped";
                croppedImg.title = "Kropovana ilustracija";
                croppedImg.onclick = function() { openModal("/illustration-image/" + il.id, il.title); };
                illImgRow.appendChild(croppedImg);
                // Full page image (smaller)
                var fullImg = document.createElement("img");
                fullImg.src = "/image/" + il.image_id;
                fullImg.alt = il.image_name;
                fullImg.className = "ill-full-page";
                fullImg.title = "Cela strana — klikni za uvecanje";
                fullImg.onclick = function() { openModal("/image/" + il.image_id, il.image_name); };
                illImgRow.appendChild(fullImg);
                illCard.appendChild(illImgRow);
                definitionCards.appendChild(illCard);
            });
        }

        // Extra images from name matching
        var extraImgs = (data.extra_images || []);
        var allImgList = allImages.concat(extraImgs);

        if (allImgList.length > 0) {
            imagesSection.classList.remove("hidden");
            allImgList.forEach(function (img) {
                var card = document.createElement("div");
                card.className = "image-card";
                card.onclick = function () { openModal("/image/" + img.id, img.name); };

                var imgEl = document.createElement("img");
                imgEl.src = "/image/" + img.id;
                imgEl.alt = img.name;
                imgEl.loading = "lazy";
                imgEl.onerror = function () {
                    this.src = "data:image/svg+xml," + encodeURIComponent(
                        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="140" fill="%23f3f4f6">' +
                        '<rect width="200" height="140"/><text x="100" y="75" text-anchor="middle" fill="%239ca3af" font-size="13">Slika</text></svg>');
                };

                var nameEl = document.createElement("div");
                nameEl.className = "image-name";
                nameEl.textContent = img.name;

                card.appendChild(imgEl);
                card.appendChild(nameEl);

                if (img.description) {
                    var descEl = document.createElement("div");
                    descEl.className = "image-desc";
                    descEl.textContent = img.description;
                    card.appendChild(descEl);
                }

                imageGrid.appendChild(card);
            });
        }

    } catch (err) {
        resultsHeader.textContent = "Greska pri pretrazivanju.";
        console.error(err);
    }
}

function createAiCard(defId, term, definition, explanation, relatedTerms, pagesText) {
    var card = document.createElement("div");
    card.className = "ai-card";
    if (defId) card.dataset.defId = defId;

    card.innerHTML =
        '<div class="ai-card-header"><span class="ai-badge">' +
        '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">' +
        '<path d="M12 2a7 7 0 017 7c0 2.5-1.3 4.7-3.2 6H8.2C6.3 13.7 5 11.5 5 9a7 7 0 017-7z"/>' +
        '<line x1="9" y1="18" x2="15" y2="18"/><line x1="10" y1="21" x2="14" y2="21"/></svg> Definicija</span></div>' +
        '<h3>' + escapeHtml(term) + '</h3>' +
        '<p class="definition-text">' + escapeHtml(definition || "") + '</p>';

    if (explanation) {
        var expEl = document.createElement("div");
        expEl.className = "explanation-text";
        expEl.textContent = explanation;
        card.appendChild(expEl);
    }

    if (pagesText && pagesText.length > 0) {
        var ctxDiv = document.createElement("div");
        ctxDiv.className = "context-section";
        ctxDiv.innerHTML = '<span class="related-label">Iz dokumenta:</span>';
        pagesText.forEach(function (p) {
            var pDiv = document.createElement("div");
            pDiv.className = "result-paragraph";
            pDiv.innerHTML = '<span class="page-badge">Str. ' + p.page + '</span> ' + highlightTerms(p.text, term);
            ctxDiv.appendChild(pDiv);
        });
        card.appendChild(ctxDiv);
    }

    if (relatedTerms && relatedTerms.length > 0) {
        var relDiv = document.createElement("div");
        relDiv.className = "related-section";
        relDiv.innerHTML = '<span class="related-label">Povezani pojmovi:</span><div class="tags"></div>';
        var tagsDiv = relDiv.querySelector(".tags");
        relatedTerms.forEach(function (t) {
            var tag = document.createElement("span");
            tag.className = "tag";
            tag.textContent = t;
            tag.onclick = function () {
                document.getElementById("searchInput").value = t;
                performSearch();
            };
            tagsDiv.appendChild(tag);
        });
        card.appendChild(relDiv);
    }

    // Action buttons (edit / delete)
    if (defId) {
        var actions = document.createElement("div");
        actions.className = "card-actions";

        var editBtn = document.createElement("button");
        editBtn.className = "btn-action btn-edit";
        editBtn.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg> Izmeni';
        editBtn.onclick = function (e) { e.stopPropagation(); startEdit(card, defId, term, definition, explanation); };

        var deleteBtn = document.createElement("button");
        deleteBtn.className = "btn-action btn-delete";
        deleteBtn.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/></svg> Obrisi';
        deleteBtn.onclick = function (e) { e.stopPropagation(); deleteDefinition(card, defId, term); };

        actions.appendChild(editBtn);
        actions.appendChild(deleteBtn);
        card.appendChild(actions);
    }

    return card;
}

function startEdit(card, defId, term, definition, explanation) {
    // Replace card content with edit form
    var existing = card.querySelector(".edit-form");
    if (existing) return; // already editing

    var form = document.createElement("div");
    form.className = "edit-form";
    form.innerHTML =
        '<div class="edit-field"><label>Pojam:</label><input type="text" class="edit-input" id="editTerm' + defId + '" value="' + escapeAttr(term) + '"></div>' +
        '<div class="edit-field"><label>Definicija:</label><textarea class="edit-textarea" id="editDef' + defId + '" rows="3">' + escapeHtml(definition) + '</textarea></div>' +
        '<div class="edit-field"><label>Objasnjenje:</label><textarea class="edit-textarea" id="editExp' + defId + '" rows="3">' + escapeHtml(explanation) + '</textarea></div>' +
        '<div class="edit-buttons">' +
        '<button class="btn-action btn-save" onclick="saveEdit(' + defId + ')">Sacuvaj</button>' +
        '<button class="btn-action btn-cancel" onclick="cancelEdit(this)">Otkazi</button>' +
        '</div>';

    card.appendChild(form);
    card.classList.add("editing");
}

async function saveEdit(defId) {
    var term = document.getElementById("editTerm" + defId).value.trim();
    var definition = document.getElementById("editDef" + defId).value.trim();
    var explanation = document.getElementById("editExp" + defId).value.trim();

    if (!term || !definition) {
        alert("Pojam i definicija su obavezni!");
        return;
    }

    try {
        var response = await fetch("/definition/" + defId, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ term: term, definition: definition, explanation: explanation })
        });
        var data = await response.json();
        if (data.status === "ok") {
            // Re-search to refresh results
            performSearch();
        } else {
            alert("Greska: " + (data.error || "Nepoznata greska"));
        }
    } catch (err) {
        alert("Greska pri cuvanju.");
        console.error(err);
    }
}

function cancelEdit(btn) {
    var card = btn.closest(".ai-card");
    var form = card.querySelector(".edit-form");
    if (form) form.remove();
    card.classList.remove("editing");
}

async function deleteDefinition(card, defId, term) {
    if (!confirm('Obrisati definiciju za "' + term + '"?')) return;

    try {
        var response = await fetch("/definition/" + defId, { method: "DELETE" });
        var data = await response.json();
        if (data.status === "ok") {
            card.style.transition = "opacity 0.3s, transform 0.3s";
            card.style.opacity = "0";
            card.style.transform = "scale(0.95)";
            setTimeout(function () { card.remove(); }, 300);
        } else {
            alert("Greska: " + (data.error || "Nepoznata greska"));
        }
    } catch (err) {
        alert("Greska pri brisanju.");
        console.error(err);
    }
}

function highlightTerms(text, query) {
    var safe = escapeHtml(text);
    var words = query.toLowerCase().split(/\s+/);
    words.forEach(function (word) {
        if (word.length < 2) return;
        var escaped = word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        var re = new RegExp("(" + escaped + ")", "gi");
        safe = safe.replace(re, "<mark>$1</mark>");
    });
    return safe;
}

function openModal(src, caption) {
    document.getElementById("modalImage").src = src;
    document.getElementById("modalCaption").textContent = caption || "";
    document.getElementById("imageModal").classList.remove("hidden");
    document.body.style.overflow = "hidden";
}

function closeModal(event) {
    if (event && event.target !== event.currentTarget) return;
    document.getElementById("imageModal").classList.add("hidden");
    document.body.style.overflow = "";
}

document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeModal();
});

function escapeHtml(text) {
    var div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function escapeAttr(text) {
    return text.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/'/g, "&#39;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
