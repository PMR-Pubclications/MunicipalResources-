<section class="panel" id="bib-panel">
    <h2>2. BOTTOM-UP VERIFICATION GATE (MIN 15 SOURCES)</h2>

    <div class="row-group">
        <label>CITATION FORMAT:</label>
        <select id="citation_style">
            <option value="MLA" selected>MLA (Default)</option>
            <option value="APA">APA</option>
            <option value="CHICAGO">Chicago</option>
            <option value="IEEE">IEEE</option>
            <option value="TURABIAN">Turabian</option>
        </select>

        <label>CROSS-REF SUBJECT:</label>
        <input type="text" id="subject_filter" placeholder="Filter by subject tag...">
        <button type="button" class="btn-crt" onclick="sendAction('compile_bib')">COMPILE BIB</button>
    </div>

    <div id="source-entry-form" class="source-box">
        <div class="row-group">
            <input type="text" id="src_subject" placeholder="Subject Tag (e.g., Ballistics)">
            <input type="text" id="src_author_last" placeholder="Author Last Name">
            <input type="text" id="src_author_first" placeholder="Author First Name">
        </div>
        <div class="row-group">
            <input type="text" id="src_title" placeholder="Source Title">
            <input type="text" id="src_publisher" placeholder="Publisher">
            <input type="text" id="src_pub_date" placeholder="Pub Date (YYYY-MM-DD)">
        </div>
        <div class="row-group">
            <input type="text" id="src_isbn" placeholder="ISBN-10 or ISBN-13 (Required)">
            <input type="text" id="src_page" placeholder="Page # (e.g., 114)">
            <input type="number" id="src_para_num" min="1" placeholder="Paragraph # on Page">
        </div>
        <div class="row-group">
            <textarea id="src_para_text" rows="2" placeholder="Exact verified paragraph text from that page..."></textarea>
        </div>
        <button type="button" class="btn-crt" onclick="addVerifiedSource()">+ ADD TO VERIFIED POOL (<span id="source-count">0</span>/15)</button>
    </div>

    <div id="verified-list" class="terminal-log">
        > 0/15 VERIFIED SOURCES LOADED. INQUIRIES LOCKED UNTIL 15 INTACT SOURCES ARE VERIFIED.
    </div>
</section>
