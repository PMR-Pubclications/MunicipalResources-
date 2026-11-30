<section class="panel" id="accounting-panel">
    <h2>5. PROJECT ACCOUNTING, PAYROLL, A/R &amp; PLAID AUTOPAY</h2>

    <div class="row-group">
        <input type="text" id="acct_project_id" value="PRJ-001" placeholder="Project ID">
        <input type="number" id="acct_contractor_wage" step="0.01" value="65.00" placeholder="Contractor Hourly Wage ($)">
        <button type="button" class="btn-crt" onclick="syncBlueprintToAccounting()">IMPORT BLUEPRINT MATERIAL &amp; LABOR</button>
    </div>

    <h3>INCIDENTALS (CLIENT LUNCH / LIABILITY), TAXES &amp; FINES</h3>
    <div class="row-group">
        <select id="acct_subcat">
            <option value="INCIDENTAL_CLIENT_LUNCH">Incidental: Client / Prospect Lunch (Liability)</option>
            <option value="INCIDENTAL_GENERAL">Incidental: Field / Operational</option>
            <option value="TAX">Tax Obligation</option>
            <option value="FINE">Regulatory / Compliance Fine</option>
            <option value="MATERIALS">Direct Material Purchase</option>
        </select>
        <input type="text" id="acct_counterparty" placeholder="Client / Vendor / Agency">
        <input type="number" id="acct_amount" step="0.01" placeholder="Amount ($)">
    </div>
    <div class="row-group">
        <input type="text" id="acct_desc" placeholder="Description / Receipt & Liability Notes">
        <button type="button" class="btn-crt" onclick="recordLedgerEntry()">POST LEDGER ITEM</button>
    </div>

    <h3>PAYROLL &amp; ACCOUNTS RECEIVABLE (INVOICES)</h3>
    <div class="row-group">
        <input type="text" id="pay_worker" placeholder="Worker / Crew Member Name">
        <input type="text" id="pay_trade" placeholder="Trade / Role">
        <input type="number" id="pay_hours" step="0.25" placeholder="Hours">
        <input type="number" id="pay_wage" step="0.01" placeholder="Hourly Rate ($)">
        <button type="button" class="btn-crt" onclick="submitPayrollRun()">RUN PAYROLL</button>
    </div>

    <div class="row-group">
        <input type="text" id="inv_id" placeholder="Invoice # (e.g. INV-1001)">
        <input type="text" id="inv_client" placeholder="Client Name">
        <input type="number" id="inv_subtotal" step="0.01" placeholder="Subtotal ($)">
        <input type="number" id="inv_tax_rate" step="0.001" value="0.085" placeholder="Tax Rate (e.g. 0.085)">
        <input type="date" id="inv_due">
        <button type="button" class="btn-crt" onclick="createArInvoice()">ISSUE A/R INVOICE</button>
    </div>

    <h3>PLAID BANK ACCOUNT BINDING &amp; AUTOMATED PAYMENTS</h3>
    <div class="row-group">
        <input type="text" id="plaid_inst" placeholder="Bank / Institution Name">
        <input type="text" id="plaid_acct_id" placeholder="Plaid Account ID">
        <input type="text" id="plaid_public_token" placeholder="Plaid Public Token">
        <input type="number" id="plaid_cap" step="100" value="5000" placeholder="Max Single Auto-Pay ($)">
        <button type="button" class="btn-crt" onclick="bindPlaidAccount()">LINK BANK ACCOUNT</button>
    </div>
    <div class="row-group">
        <select id="autopay_type">
            <option value="PAYROLL">Payroll Disbursement</option>
            <option value="CONTRACTOR">Contractor Wage Payout</option>
            <option value="SUPPLIER">Material Supplier Payment</option>
            <option value="TAX">Tax Payment</option>
            <option value="FINE">Fine Settlement</option>
        </select>
        <input type="text" id="autopay_recipient" placeholder="Recipient Legal Name">
        <input type="number" id="autopay_amount" step="0.01" placeholder="Payment Amount ($)">
        <button type="button" class="btn-crt primary" onclick="triggerPlaidAutoPay()">EXECUTE AUTOMATED ACH PAYMENT</button>
    </div>

    <pre id="acct-output" class="terminal-log">&gt; ACCOUNTING &amp; PLAID ENGINE READY.</pre>
</section>
