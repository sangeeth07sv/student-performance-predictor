from html import escape

import numpy as np
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from .frontend import page


def build_lab(slug, title, labels, bounds, data, targets, defaults, unit, categories=()):
    router = APIRouter()
    train, test, y_train, y_test = train_test_split(data, targets, test_size=.2, random_state=42)
    numeric = list(range(len(bounds)))
    columns = [('numeric', SimpleImputer(), numeric)]
    if categories:
        columns.append(('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), [len(bounds)]))
    estimators = {
        'linear': LinearRegression(),
        'random forest': RandomForestRegressor(n_estimators=50, min_samples_leaf=3, random_state=42, n_jobs=1),
        'gradient boosting': GradientBoostingRegressor(n_estimators=60, random_state=42),
    }
    models = {name: make_pipeline(ColumnTransformer(columns), estimator).fit(train, y_train)
              for name, estimator in estimators.items()}
    chosen = models['linear']
    scores = {}
    for name, model in models.items():
        predictions = model.predict(test)
        scores[name] = {'mae': float(mean_absolute_error(y_test, predictions)), 'r2': float(r2_score(y_test, predictions))}
    importance = permutation_importance(chosen, test, y_test, n_repeats=4, random_state=42, scoring='neg_mean_absolute_error')
    band = float(np.quantile(np.abs(chosen.predict(test) - y_test), .8))

    @router.get(f'/api/{slug}/evaluation')
    def evaluation():
        return {'data': 'Synthetic educational sample', 'held_out_rows': len(test), 'models': scores,
                'linear_feature_importance': dict(zip(labels, importance.importances_mean.tolist())),
                'typical_absolute_error_80th_percentile': band, 'unit': unit}

    @router.post(f'/api/{slug}/predict')
    def predict(values: list[float | str]):
        if len(values) != len(labels):
            raise HTTPException(422, 'Supply one value per field.')
        for value, (minimum, maximum) in zip(values, bounds):
            if not isinstance(value, (float, int)) or not minimum <= value <= maximum:
                raise HTTPException(422, 'A number is outside its allowed range.')
        if categories and values[-1] not in categories:
            raise HTTPException(422, 'Unknown neighborhood.')
        row = np.array([values], dtype=object if categories else float)
        estimate = float(chosen.predict(row)[0])
        return {'estimate': round(estimate, 2), 'unit': unit, 'model': 'linear',
                'typical_absolute_error': round(band, 2)}

    @router.get(f'/{slug}', response_class=HTMLResponse)
    def demo():
        inputs = ''.join(f'<label>{escape(label)} <input type="number" min="{lo}" max="{hi}" step="any" value="{value}" required></label>'
                         for label, (lo, hi), value in zip(labels, bounds, defaults))
        if categories:
            inputs += '<label>Neighborhood <select>' + ''.join(f'<option>{escape(value)}</option>' for value in categories) + '</select></label>'
        return page(title, f'''<p>Run a prediction, compare three regression models and inspect held-out performance. This demo uses synthetic data.</p>
<section><form>{inputs}<button>Predict</button><button id="metrics" type="button">Show evaluation</button></form></section>
<pre id="output" role="status">Results will appear here.</pre>
<script>
const form = document.querySelector("form"), output = document.querySelector("#output");
async function request(path, options) {{
  output.textContent = "Loading…";
  try {{
    const response = await fetch("/api/{slug}/" + path, options);
    if (!response.ok) throw new Error("Request failed (" + response.status + ")");
    output.textContent = JSON.stringify(await response.json(), null, 2);
  }} catch (error) {{ output.textContent = error.message; }}
}}
form.onsubmit = event => {{
  event.preventDefault();
  const values = Array.from(form.querySelectorAll("input, select"), field => field.tagName === "SELECT" ? field.value : field.valueAsNumber);
  request("predict", {{method:"POST", headers:{{"Content-Type":"application/json"}}, body:JSON.stringify(values)}});
}};
document.querySelector("#metrics").onclick = () => request("evaluation");
</script>''')

    return router
