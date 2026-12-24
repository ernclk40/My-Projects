"""MatchPulse AI - Flask web uygulaması.

Çalıştırma:  python app.py   ->  http://127.0.0.1:5002
"""
import threading

from flask import Flask, jsonify, render_template, request

from src.service import MatchPulseService

from auth import install

app = Flask(__name__)
install(app)
app.json.ensure_ascii = False
svc = MatchPulseService()
_lock = threading.Lock()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/info")
def info():
    return jsonify(svc.info())


@app.get("/api/teams")
def teams():
    return jsonify(svc.teams())


@app.get("/api/predict")
def predict():
    home, away = request.args.get("home", ""), request.args.get("away", "")
    try:
        return jsonify(svc.predict(home, away))
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.get("/api/team/<team>")
def team(team):
    if team not in svc.all_teams:
        return jsonify({"error": "Bilinmeyen takım"}), 404
    return jsonify(svc.team_detail(team))


@app.get("/api/elo")
def elo():
    return jsonify(svc.elo_table())


@app.get("/api/standings")
def standings():
    return jsonify(svc.standings())


@app.get("/api/metrics")
def metrics():
    return jsonify(svc.metrics)


from src.tracking import fixtures, ledger


@app.route("/api/history", methods=["GET", "POST"])
def history():
    pair = None
    if request.method == "POST":
        pair = request.form.get("home"), request.form.get("away")
    try:
        service = svc
        return jsonify(rows=ledger(app.instance_path, service, pair), fixtures=fixtures(service))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400


@app.post("/api/refresh")
def refresh():
    """Güncel sezonu indirir, modeli yeniden eğitir ve servisi yeniden yükler."""
    global svc
    from src import download, train
    from src.config import CURRENT_SEASON
    with _lock:
        try:
            download.download([CURRENT_SEASON])
            try:
                download.refresh_fixtures()
            except Exception:
                app.logger.warning("Fikstür yenilenemedi")
            train.main()
            svc = MatchPulseService()
        except Exception as e:  # noqa: BLE001
            return jsonify({"ok": False, "error": str(e)}), 500
    return jsonify({"ok": True, **svc.info()})


if __name__ == "__main__":
    app.run(debug=False, port=5002)


