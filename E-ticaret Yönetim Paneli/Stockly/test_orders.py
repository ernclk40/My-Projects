import tempfile, json
from pathlib import Path
from unittest.mock import patch, MagicMock
import app, store

def test_orders():
    with tempfile.TemporaryDirectory() as folder, patch.object(store,'DB',Path(folder)/'test.db'):
        store.initialize()
        store.initialize()
        code=store.create_order('Test',101,2)
        assert code=='#SIP-5045'
        def counts():
            return tuple(store.query("SELECT stock,sold,revenue FROM products WHERE id=101")[0].values())
        assert counts()==(22,144,144*1850)
        assert app.state()['orders'][0]['quantity']==2
        try:
            store.create_order('Test',101,23)
            raise AssertionError
        except store.StockError:
            pass
        assert len(app.state()['orders'])==5
        before=sum(app.state()['week'].values())
        for _ in range(2):
            store.update_status(code,store.STATUSES[-1])
        assert counts()==(24,142,142*1850)
        assert sum(app.state()['week'].values())==before-3700
        store.update_status(code,store.STATUSES[1])
        assert counts()==(22,144,144*1850)
        with patch.object(app,'api_key',return_value='mock'),patch('urllib.request.urlopen') as send:
            send.return_value.__enter__.return_value.read.return_value=b'{"steps":[{"content":[{"type":"text","text":"OK"}]}]}'
            assert app.gemini(dict(offset=0,en=False,question='stok'))=='OK'
            assert json.loads(send.call_args.args[0].data)['model']=='gemini-3.5-flash-lite'
        print('PASS')

if __name__=='__main__':
    test_orders()
