"""Mở giao diện không cần trình duyệt và bấm thử từng chức năng."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


def click(app, label):
    next(b for b in app.button if b.label == label).click()
    app.run()
    assert not app.exception


def test_all_five_functions():
    app = AppTest.from_file(APP, default_timeout=120).run()
    assert not app.exception
    app.selectbox[0].select("Small example (5 customers on a line)").run()
    assert any("not loaded yet" in c.value for c in app.caption)
    click(app, "Load sample")
    assert "5 customers" in app.subheader[0].value
    app.text_input[0].input("2 3 4 5 1").run()
    assert any("Customer 1 is served late" in e.value for e in app.error)
    click(app, "Plan routes")
    assert [m.value for m in app.metric[:2]] == ["1", "24.0"]
    assert any(s.label == "Show" for s in app.selectbox)
    click(app, "Compare")
    assert list(app.session_state.comparison["vehicles"][:2]) == [2, 1]
    click(app, "Apply changes")


def test_buttons_open_the_next_tab():
    app = AppTest.from_file(APP, default_timeout=120).run()
    click(app, "Apply and go to Plan routes")
    assert app.session_state.tab == "3 Plan routes"
    click(app, "Plan routes")
    plan = app.session_state.plan
    click(app, "Go to Draw routes")
    assert app.session_state.tab == "4 Draw routes"
    click(app, "Go to Compare algorithms")
    assert app.session_state.tab == "5 Compare algorithms"
    click(app, "Go to Plan routes")
    assert app.session_state.tab == "3 Plan routes"
    click(app, "Apply and go to Plan routes")            # không sửa dữ liệu thì kết quả còn nguyên
    assert app.session_state.plan is plan
    app.number_input[0].set_value(30)
    click(app, "Apply and go to Plan routes")
    assert app.session_state.problem.vehicles == 30 and "plan" not in app.session_state
