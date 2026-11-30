<section class="panel" id="blueprint-panel">
    <h2>4. BLUEPRINT MATERIAL, COST &amp; CREW ESTIMATOR</h2>

    <div class="row-group">
        <input type="text" id="bp_id" value="BP-001" placeholder="Blueprint ID">
        <input type="number" id="bp_days" step="0.5" min="0.5" value="10" placeholder="Duration (Days)">
        <input type="number" id="bp_hrs_day" step="0.5" min="1" max="24" value="8" placeholder="Hours / Day">
        <input type="number" id="bp_labor_rate" step="0.01" min="0" value="0" placeholder="Labor $/Hr (Optional)">
    </div>

    <div class="row-group">
        <input type="text" id="bp_item_name" placeholder="Material / Component Name">
        <input type="text" id="bp_trade" value="General" placeholder="Crew Trade (e.g. Framing, Masonry)">
        <input type="text" id="bp_unit" value="sq_ft" placeholder="Unit (sq_ft, cu_ft, lf, ea)">
    </div>

    <div class="row-group">
        <input type="number" id="bp_len" step="0.01" value="0" placeholder="Length">
        <input type="number" id="bp_wid" step="0.01" value="0" placeholder="Width">
        <input type="number" id="bp_hgt" step="0.01" value="0" placeholder="Height / Thickness">
        <input type="number" id="bp_qty" step="0.01" placeholder="Exact Qty (Overrides LxWxH)">
    </div>

    <div class="row-group">
        <input type="number" id="bp_scale" step="0.01" value="1.0" placeholder="Blueprint Scale">
        <input type="number" id="bp_waste" step="0.01" value="0.10" placeholder="Waste % (e.g. 0.10 = 10%)">
        <input type="number" id="bp_unit_cost" step="0.01" value="0" placeholder="Unit Material Cost ($)">
        <input type="number" id="bp_hrs_unit" step="0.01" value="0.25" placeholder="Labor Hrs / Unit">
    </div>

    <div class="row-group">
        <button type="button" class="btn-crt" onclick="addBlueprintItem()">+ ADD BLUEPRINT ITEM</button>
        <button type="button" class="btn-crt primary" onclick="runBlueprintEstimate()">CALCULATE MATERIAL, COST &amp; CREW</button>
    </div>

    <pre id="bp-output" class="terminal-log">&gt; BLUEPRINT ESTIMATOR READY. ADD ITEMS AND SET PROJECT DURATION.</pre>
</section>
