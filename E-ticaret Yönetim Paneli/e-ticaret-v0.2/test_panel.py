from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
import store


def test_panel():
    with TemporaryDirectory() as tmp, patch.object(store,"DB",Path(tmp)/"test.db"):
        assert store.DB.parent == Path(tmp) and not store.DB.exists()
        a = AppTest.from_file("app.py",default_timeout=15).run()
        assert not a.exception
        for language in ["Türkçe","English"]:
            a.sidebar.selectbox[0].select(language).run()
            a.toggle[0].set_value(language=="English").run()
            for i in [0,2,3,1]:
                a.radio[0].set_value(i).run()
                assert not a.exception, a.exception
        a.text_input[0].set_value("Test")
        a.button[0].click().run()
        assert store.query("SELECT name FROM products WHERE id=106")[0]["name"]=="Test"
        a.text_input[1].set_value("Updated")
        a.button[1].click().run()
        store.initialize()
        assert store.query("SELECT name FROM products WHERE id=106")[0]["name"]=="Updated"
        a.checkbox(key="confirm-106").check().run()
        a.button(key="delete-106").click().run()
        assert len(store.query("SELECT * FROM products WHERE archived=0"))==5
        store.update_status("#SIP-5041","Kargoda")
        a = AppTest.from_file("app.py").run()
        assert not a.exception
        assert store.query("SELECT status FROM orders WHERE code='#SIP-5041'")[0]["status"]=="Kargoda"
        print("PASS")


if __name__=="__main__":
    test_panel()
