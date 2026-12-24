"""Start the local app or reuse the running server."""
import http.client
import webbrowser

HOST = "127.0.0.1"
PORT = 5002
URL = f"http://{HOST}:{PORT}/"


def running():
    client = http.client.HTTPConnection(HOST, PORT, timeout=4)
    try:
        client.request("GET", "/login")
        response = client.getresponse()
        if response.status == 200 and b"MatchPulse AI v0.4" in response.read(8192):
            return True
        raise SystemExit("5002 portunu başka bir uygulama kullanıyor.")
    except ConnectionRefusedError:
        return False
    finally:
        client.close()


def main():
    if running():
        webbrowser.open(URL)
        return
    from werkzeug.serving import make_server
    from app import app
    with make_server(HOST, PORT, app, threaded=True) as server:
        print(f"{URL}  Uygulamayı durdurmak için bu pencereyi kapatın.")
        webbrowser.open(URL)
        server.serve_forever()


if __name__ == "__main__":
    main()
