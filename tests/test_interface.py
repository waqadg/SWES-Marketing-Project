import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
def test_end_to_end_ui(tmp_path,monkeypatch):
    monkeypatch.setenv('SWES_DATA_DIR',str(tmp_path))
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=30).run()
    assert not at.exception
    at.radio(key='page').set_value('Client Discovery').run()
    at.button[0].click().run()
    assert not at.exception and at.success
    at.radio(key='page').set_value('Pending Human Approvals').run()
    at.button[0].click().run()
    assert not at.exception
    at.radio(key='page').set_value('Communication Center').run()
    at.button[0].click().run()
    assert not at.exception
    at.radio(key='page').set_value('Pending Human Approvals').run()
    at.button[0].click().run()
    assert not at.exception
    for page in at.radio(key='page').options:
        at.radio(key='page').set_value(page).run()
        assert not at.exception,page
