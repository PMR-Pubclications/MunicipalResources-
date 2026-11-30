<section class="panel" id="workspace-panel">
    <h2>1. DOCUMENT, PDF & 3D XYZ SPATIAL ENGINE</h2>

    <div class="row-group">
        <label>CLOUD URI (STREAM DIRECT — NO DOWNLOAD):</label>
        <input type="text" id="cloud_uri" placeholder="cloud://trust-vault/projects/case_01.docx">
        <button type="button" class="btn-crt" onclick="sendAction('load_cloud_doc')">STREAM LOAD</button>
    </div>

    <div class="row-group">
        <label>OUTPUT FORMAT:</label>
        <select id="doc_type">
            <option value="pdf" selected>PDF (Flattened + Certified Signature)</option>
            <option value="docx">Document (.DOCX)</option>
            <option value="xlsx">Spreadsheet (.XLSX)</option>
            <option value="pptx">Presentation (.PPTX)</option>
        </select>

        <label>PAGE SIZE:</label>
        <select id="page_size">
            <option value="LETTER" selected>Letter (8.5 x 11 in)</option>
            <option value="LEGAL">Legal (8.5 x 14 in)</option>
            <option value="A4">A4 (210 x 297 mm)</option>
            <option value="TABLOID">Tabloid (11 x 17 in)</option>
        </select>
    </div>

    <div class="row-group margins-grid">
        <label>MARGINS (IN):</label>
        <input type="number" id="margin_top" step="0.1" value="1.0" title="Top Margin">
        <input type="number" id="margin_bottom" step="0.1" value="1.0" title="Bottom Margin">
        <input type="number" id="margin_left" step="0.1" value="1.0" title="Left Margin">
        <input type="number" id="margin_right" step="0.1" value="1.0" title="Right Margin">
    </div>

    <div class="row-group">
        <label>DOCUMENT / SPREADSHEET / SLIDE CONTENT:</label>
        <textarea id="doc_body" rows="7" placeholder="Enter or dictate content via voice/external keyboard..."></textarea>
    </div>

    <div class="row-group checkbox-row">
        <label><input type="checkbox" id="pdf_flatten" checked> FLATTEN PDF LAYERS</label>
        <label><input type="checkbox" id="pdf_cert_sign" checked> APPLY CERTIFIED SIGNATURE & METADATA</label>
    </div>

    <hr class="crt-divider">

    <h3>3D XYZ SPACE & PERSPECTIVE RENDERER</h3>
    <div class="row-group xyz-grid">
        <input type="number" id="coord_x" step="0.01" placeholder="X-Axis (m)">
        <input type="number" id="coord_y" step="0.01" placeholder="Y-Axis (m)">
        <input type="number" id="coord_z" step="0.01" placeholder="Z-Axis (m)">
        <input type="number" id="cam_fov" step="1" value="60" placeholder="FOV (deg)">
    </div>

    <div class="row-group">
        <input type="text" id="scene_prompt" placeholder="3D scene geometry / spatial reconstruction parameters...">
        <select id="export_3d_format">
            <option value="STL" selected>3D Mesh (.STL)</option>
            <option value="PNG">2D Render (.PNG)</option>
            <option value="JPEG">2D Render (.JPEG)</option>
        </select>
        <button type="button" class="btn-crt" onclick="sendAction('render_3d')">RENDER & EXPORT</button>
    </div>

    <div class="action-bar">
        <button type="button" class="btn-crt primary" onclick="sendAction('dual_save')">[SAVE: DEVICE + CLOUD SIMULTANEOUSLY]</button>
    </div>

    <pre id="console-output" class="terminal-log">> SYSTEM READY. AWAITING INPUT...</pre>
</section>
