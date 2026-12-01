(() => {
const model = {"base": [12, 85, 70], "baseline": 75.78764723476546, "factors": [1.1055824847705082, 0.22716220736856485, 0.5042729479888237], "offsets": {}, "metrics": {"data": "Synthetic educational sample", "held_out_rows": 100, "models": {"linear": {"mae": 4.690460134470959, "r2": 0.8514896214539793}, "random forest": {"mae": 5.199081967205484, "r2": 0.8184184173738763}, "gradient boosting": {"mae": 5.1453560435632975, "r2": 0.8248738356279184}}, "linear_feature_importance": {"Weekly study hours": 6.405536629577073, "Attendance (%)": 1.1108537163651953, "Prior score": 8.412933472165346}, "typical_absolute_error_80th_percentile": 7.415310016611549, "unit": "points"}};
const api = "https://sangeeth-student-performance-predictor-api.onrender.com";
const form = document.querySelector('form');
const fields = [...form.querySelectorAll('input, select')];
const output = document.querySelector('#value');
const range = document.querySelector('#range');
const status = document.querySelector('#status');
const error = document.querySelector('#input-error');
const historyStatus = document.querySelector('#history-status');
const items = document.querySelector('#history-items');
const currency = model.metrics.unit === 'synthetic USD';
const format = new Intl.NumberFormat('en-US', currency
  ? {style: 'currency', currency: 'USD', maximumFractionDigits: 0}
  : {maximumFractionDigits: 1});
const sessionKey = 'prediction-session-v1';
let session;
try {
  session = localStorage.getItem(sessionKey);
  if (!session || !/^[a-f0-9]{64}$/.test(session)) {
    session = Array.from(crypto.getRandomValues(new Uint8Array(32)), n => n.toString(16).padStart(2,'0')).join('');
    localStorage.setItem(sessionKey, session);
  }
} catch {
  error.textContent = 'Enable browser storage to save and retrieve predictions.';
}
async function request(path, body) {
  if (!session) throw Error('Browser storage is unavailable.');
  const response = await fetch(api + '/history' + path, {
    method: body ? 'POST' : 'GET',
    headers: body ? {'X-Prediction-Session': session, 'Content-Type': 'application/json'} : {'X-Prediction-Session': session},
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(95000)
  });
  if (!response.ok) throw Error('Prediction service returned ' + response.status + '.');
  return response.json();
}
function showHistory(rows) {
  items.replaceChildren(...rows.map(row => {
    const li = document.createElement('li');
    li.textContent = format.format(row.prediction.estimate) + ' · ' + row.inputs.join(' / ') + ' · ' + new Date(row.created_at).toLocaleString();
    return li;
  }));
  historyStatus.textContent = rows.length ? rows.length + ' saved predictions' : 'No saved predictions yet.';
}
async function refresh() {
  historyStatus.textContent = 'Loading saved predictions…';
  try { showHistory(await request('')); }
  catch { historyStatus.textContent = 'Could not load history. Try Refresh history.'; }
}
let waiting = false;
form.addEventListener('submit', async event => {
  event.preventDefault();
  if (waiting) return;
  if (!form.checkValidity()) {
    error.textContent = 'Check the highlighted field and use a value within its allowed range.';
    form.reportValidity();
    return;
  }
  error.textContent = '';
  const submit = form.querySelector('button[type=submit]');
  submit.disabled = true;
  waiting = true;
  status.textContent = 'Calculating and saving prediction…';
  try {
    const values = fields.map(field => field.tagName === 'SELECT' ? field.value : field.valueAsNumber);
    const saved = await request('', values);
    const result = saved.prediction;
    output.textContent = format.format(result.estimate);
    range.textContent = format.format(result.estimate - result.typical_absolute_error) + ' to ' + format.format(result.estimate + result.typical_absolute_error);
    status.textContent = 'Prediction saved.';
    showHistory(saved.history);
  } catch {
    error.textContent = 'Could not save the prediction. Try again in a moment.';
    status.textContent = '';
  } finally {
    waiting = false;
    submit.disabled = false;
  }
});
document.querySelector('#retry-history').addEventListener('click',refresh);
document.querySelector('#sample').addEventListener('click', () => {form.reset(); error.textContent = ''; form.requestSubmit();});
document.querySelector('#metrics').addEventListener('click', () => {const section=document.querySelector('#evaluation');section.scrollIntoView({block:'start'});section.focus({preventScroll:true});});
refresh();
})();
