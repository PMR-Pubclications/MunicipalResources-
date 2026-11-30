<section class="panel" id="calc-panel">
    <h2>3. SCIENTIFIC &amp; SYMBOLIC CALCULUS ENGINE</h2>

    <div class="row-group">
        <label for="calc_op">MODE:</label>
        <select id="calc_op">
            <option value="EVAL" selected>Evaluate / Arithmetic / Trig</option>
            <option value="DERIVATIVE">Derivative (d/dx)</option>
            <option value="INTEGRAL">Integral (∫ dx)</option>
            <option value="LIMIT">Limit (lim)</option>
            <option value="SOLVE">Solve (= 0)</option>
        </select>

        <label for="calc_angle">ANGLE:</label>
        <select id="calc_angle">
            <option value="RAD" selected>RAD</option>
            <option value="DEG">DEG</option>
        </select>

        <label for="calc_var">VAR:</label>
        <input type="text" id="calc_var" value="x" maxlength="4" style="max-width: 60px;">
    </div>

    <div class="row-group">
        <input type="text" id="calc_expr" placeholder="e.g. sin(pi/4)^2 + cos(pi/4)^2  OR  3*x^3 - 5*x + 2">
        <button type="button" class="btn-crt primary" onclick="runCalculator()">COMPUTE</button>
    </div>

    <div class="row-group">
        <input type="text" id="calc_lower" placeholder="Lower Bound (Definite ∫)">
        <input type="text" id="calc_upper" placeholder="Upper Bound (Definite ∫)">
        <input type="text" id="calc_limit_pt" placeholder="Limit Point (e.g. 0, oo)">
        <input type="number" id="calc_order" min="1" max="10" value="1" title="Derivative Order">
    </div>

    <div class="row-group">
        <button type="button" class="btn-crt" onclick="appendCalcToken('sin(')">sin</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('cos(')">cos</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('tan(')">tan</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('asin(')">asin</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('acos(')">acos</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('atan(')">atan</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('sqrt(')">√</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('ln(')">ln</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('log(')">log10</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('pi')">π</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('e')">e</button>
        <button type="button" class="btn-crt" onclick="appendCalcToken('^')">x^y</button>
        <button type="button" class="btn-crt" onclick="clearCalcExpr()">CLR</button>
    </div>

    <pre id="calc-output" class="terminal-log">&gt; CALCULATOR READY (ARITHMETIC, TRIG, LIMITS, DERIVATIVES, INTEGRALS).</pre>
</section>
