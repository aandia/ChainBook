# Minimal placeholder dashboard (Flask) to verify app runs
from flask import Flask, jsonify, render_template_string

def start_dashboard(results):
    realized_df, open_df, summary = results
    app = Flask(__name__)

    @app.route("/api/summary")
    def api_summary():
        return jsonify(summary)

    @app.route("/")
    def index():
        html = """
        <html><head><title>ChainBook</title></head>
        <body style="font-family:Arial, sans-serif; padding:20px">
            <h1>ChainBook v0.1</h1>
            <p>Resumen rápido:</p>
            <pre id="sum"></pre>
            <script>
            fetch('/api/summary').then(r=>r.json()).then(d=>{
                document.getElementById('sum').innerText = JSON.stringify(d, null, 2);
            })
            </script>
        </body></html>
        """
        return render_template_string(html)

    app.run(host="127.0.0.1", port=5000, debug=False)
