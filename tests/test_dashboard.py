import pytest
from streamlit.testing.v1 import AppTest


@pytest.mark.parametrize("org,rate", [("Direct mapped","20.00%"),("Fully associative","40.00%")])
def test_dashboard(org, rate):
    app = AppTest.from_file("../dashboard/app.py", default_timeout=30).run()
    assert not app.exception and app.metric[1].value == "480"
    app.selectbox[0].select(8).run()
    app.selectbox[1].select(4).run()
    app.radio[0].set_value(org).run()
    app.selectbox[-1].select("Custom").run()
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert app.metric[4].value == rate
    assert len(app.get("download_button")) == 5
    assert app.dataframe[0].value["Address"].tolist() == ["0x0","0x4","0x0","0x8","0x0"]
    app.text_area[0].set_value("-1").run()
    app.button[0].click().run()
    assert app.error and not app.metric
