from pathlib import Path
import json
import secrets
from flask import abort, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


def install(app):
    account = Path(app.instance_path) / "account.json"
    account.parent.mkdir(exist_ok=True, parents=True)
    app.secret_key = secrets.token_bytes(32)
    app.config.update(SESSION_COOKIE_NAME="matchpulse03", SESSION_COOKIE_SAMESITE="Strict",
                      TRUSTED_HOSTS=["localhost", "127.0.0.1"])

    @app.before_request
    def protect():
        if request.endpoint == "static":
            return
        if request.method == "POST":
            token = request.headers.get("X-CSRF-Token") or request.form.get("csrf")
            if not token or token != session.get("csrf"):
                abort(403)
        if request.endpoint != "login" and not session.get("user"):
            if request.path.startswith("/api/"):
                return jsonify(error="Giriş gerekli"), 401
            return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if session.get("user"):
            return redirect(url_for("index"))
        session.setdefault("csrf", secrets.token_hex(24))
        setup = not account.exists()
        error = None
        name = request.form.get("username", "").strip()
        if request.method == "POST":
            password = request.form.get("password", "")
            if setup:
                if not 2 <= len(name) <= 40 or not 10 <= len(password) <= 128:
                    error = "Kullanıcı adı 2–40, parola 10–128 karakter olmalı."
                elif password != request.form.get("confirm"):
                    error = "Parolalar eşleşmiyor."
                else:
                    data = dict(name=name, hash=generate_password_hash(password))
                    try:
                        with account.open("x", encoding="utf8") as f:
                            json.dump(data, f)
                    except FileExistsError:
                        return redirect(url_for("login"))
            else:
                data = json.loads(account.read_text(encoding="utf8"))
                if not check_password_hash(data["hash"], password) or name != data["name"]:
                    error = "Kullanıcı adı veya parola hatalı."
            if not error:
                session.clear()
                session.update(user=name, csrf=secrets.token_hex(24))
                return redirect(url_for("index"))
        return render_template("login.html", setup=setup, error=error, name=name)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))
