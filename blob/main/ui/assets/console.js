const verifiedSources = [];

function logConsole(msg) {
    const out = document.getElementById('console-output');
    out.textContent += `\n> ${msg}`;
    out.scrollTop = out.scrollHeight;
}

function addVerifiedSource() {
    const src = {
        subject_tag: document.getElementById('src_subject').value.trim(),
        author_last: document.getElementById('src_author_last').value.trim(),
        author_first: document.getElementById('src_author_first').value.trim(),
        title: document.getElementById('src_title').value.trim(),
        publisher: document.getElementById('src_publisher').value.trim(),
        publication_date: document.getElementById('src_pub_date').value.trim(),
        isbn: document.getElementById('src_isbn').value.trim(),
        page_number: document.getElementById('src_page').value.trim(),
        paragraph_number: parseInt(document.getElementById('src_para_num').value, 10),
        paragraph_text: document.getElementById('src_para_text').value.trim()
    };

    if (!src.isbn || !src.publication_date || !src.page_number || !src.paragraph_number || !src.paragraph_text) {
        logConsole('REJECTED: ISBN, Publication Date, Page #, Paragraph #, and Paragraph Text are all required.');
        return;
    }

    verifiedSources.push(src);
    document.getElementById('source-count').textContent = verifiedSources.length;
    const list = document.getElementById('verified-list');
    list.textContent = verifiedSources.map((s, i) =>
        `[${i + 1}] ${s.author_last}, ${s.author_first} | "${s.title}" (${s.publication_date}) | ISBN: ${s.isbn} | p.${s.page_number}, par.${s.paragraph_number} [${s.subject_tag}]`
    ).join('\n');
}

async function sendAction(action) {
    const payload = {
        action,
        cloud_uri: document.getElementById('cloud_uri').value.trim(),
        doc_type: document.getElementById('doc_type').value,
        page_size: document.getElementById('page_size').value,
        margins: {
            top: parseFloat(document.getElementById('margin_top').value),
            bottom: parseFloat(document.getElementById('margin_bottom').value),
            left: parseFloat(document.getElementById('margin_left').value),
            right: parseFloat(document.getElementById('margin_right').value)
        },
        content: document.getElementById('doc_body').value,
        pdf_flatten: document.getElementById('pdf_flatten').checked,
        pdf_cert_sign: document.getElementById('pdf_cert_sign').checked,
        spatial_3d: {
            x: parseFloat(document.getElementById('coord_x').value || 0),
            y: parseFloat(document.getElementById('coord_y').value || 0),
            z: parseFloat(document.getElementById('coord_z').value || 0),
            fov: parseFloat(document.getElementById('cam_fov').value || 60),
            prompt: document.getElementById('scene_prompt').value.trim(),
            export_format: document.getElementById('export_3d_format').value // STL, PNG, or JPEG
        },
        citation_style: document.getElementById('citation_style').value,
        subject_filter: document.getElementById('subject_filter').value.trim(),
        sources: verifiedSources
    };

    logConsole(`DISPATCHING [${action.toUpperCase()}]...`);
    try {
        const res = await fetch('api_bridge.php', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        logConsole(JSON.stringify(data, null, 2));
    } catch (err) {
        logConsole(`ERROR: ${err.message}`);
    }
}

// External Keyboard Shortcuts (F2 = Voice Engine, Ctrl+S = Dual Save, Ctrl+B = Compile Bib)
document.addEventListener('keydown', (e) => {
    if (e.key === 'F2') {
        e.preventDefault();
        sendAction('hw_voice_stream');
    } else if (e.ctrlKey && e.key.toLowerCase() === 's') {
        e.preventDefault();
        sendAction('dual_save');
    } else if (e.ctrlKey && e.key.toLowerCase() === 'b') {
        e.preventDefault();
        sendAction('compile_bib');
    }
});

document.getElementById('btn-voice-cmd').addEventListener('click', () => sendAction('hw_voice_stream'));

<div class="row-group checkbox-row">
    <label>
        <input type="checkbox" id="pdf_flatten_and_sign" checked>
        ATOMIC FLATTEN + CERTIFIED SIGNATURE (SIMULTANEOUS ON EXPORT/SAVE)
    </label>
</div>

