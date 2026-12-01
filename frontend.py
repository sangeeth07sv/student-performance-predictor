from html import escape


def page(title, content):
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{escape(title)}</title>
<style>body{{margin:0;background:#101820;color:#e7edf2;font:16px system-ui}}main{{max-width:840px;margin:auto;padding:48px 22px}}a{{color:#81e6bd}}h1{{font-size:clamp(2rem,6vw,3.6rem);line-height:1.05}}p{{line-height:1.6;color:#b5c3ce}}section,pre{{background:#192731;border:1px solid #334856;border-radius:12px;padding:20px;overflow:auto}}textarea{{box-sizing:border-box;width:100%;min-height:110px;margin:12px 0;padding:14px;background:#101820;color:#fff;border:1px solid #607788;border-radius:8px;font:inherit}}label{{display:block;margin:12px 0}}button{{background:#81e6bd;color:#10251e;border:0;border-radius:7px;padding:10px 15px;font:inherit;font-weight:bold;cursor:pointer;margin:4px 6px 4px 0}}li{{margin:10px 0}}</style>
<main><nav><a href="/">AI Engineering Labs</a></nav><h1>{escape(title)}</h1>{content}</main></html>"""


def demo(title, endpoint, description, sample, threshold=False):
    controls = '<label>Review threshold <input id="threshold" type="number" min="0" max="1" step="0.05" value="0.65" required></label>' if threshold else ""
    return page(title, f'''<p>{description}</p><section><form><label for="text">Sample input</label><textarea id="text" minlength="3" maxlength="{2000 if threshold else 500}" required>{escape(sample)}</textarea>{controls}<button type="submit">Run demo</button><button id="eval" type="button">Show evaluation</button></form></section><pre id="result" role="status">Results will appear here.</pre>
<script>
const output = document.querySelector("#result");
async function run(url, options) {{
  output.textContent = "Running…";
  try {{
    const response = await fetch(url, options);
    if (!response.ok) throw new Error("Request failed (" + response.status + ")");
    const data = await response.json();
    output.textContent = JSON.stringify(data, null, 2);
  }} catch (error) {{ output.textContent = error.message; }}
}}
document.querySelector("form").onsubmit = (event) => {{
  event.preventDefault();
  const payload = {{text: document.querySelector("#text").value}};
  const threshold = document.querySelector("#threshold");
  if (threshold) payload.threshold = Number(threshold.value);
  run("/api/{endpoint}", {{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify(payload)}});
}};
document.querySelector("#eval").onclick = () => run("/api/{endpoint}/evaluate");
</script>''')
