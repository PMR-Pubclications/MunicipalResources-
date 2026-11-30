function appendCalcToken(token) {
    const input = document.getElementById('calc_expr');
    input.value += token;
    input.focus();
}

function clearCalcExpr() {
    document.getElementById('calc_expr').value = '';
    document.getElementById('calc-output').textContent = '> CLEARED.';
}

async function runCalculator() {
    const out = document.getElementById('calc-output');
    const payload = {
        action: 'scientific_calc',
        expression: document.getElementById('calc_expr').value.trim(),
        operation: document.getElementById('calc_op').value,
        angle_mode: document.getElementById('calc_angle').value,
        variable: document.getElementById('calc_var').value.trim() || 'x',
        lower_bound: document.getElementById('calc_lower').value.trim() || null,
        upper_bound: document.getElementById('calc_upper').value.trim() || null,
        limit_point: document.getElementById('calc_limit_pt').value.trim() || null,
        order: parseInt(document.getElementById('calc_order').value || '1', 10)
    };

    if (!payload.expression) {
        out.textContent = '> ERROR: ENTER AN EXPRESSION FIRST.';
        return;
    }

    out.textContent = `> COMPUTING [${payload.operation}]...`;
    try {
        const res = await fetch('api_bridge.php', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        out.textContent = JSON.stringify(data, null, 2);
    } catch (err) {
        out.textContent = `> ERROR: ${err.message}`;
    }
}
