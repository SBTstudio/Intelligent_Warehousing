"""小窗口中 API 表单应纵向滚动，不能压缩或盖住保存按钮。"""

import pytest

from app.db import schema


@pytest.mark.parametrize("width,height", [(1048, 550), (1248, 680)])
def test_api_fields_have_separate_rows(monkeypatch, tmp_path, width, height):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    widgets = pytest.importorskip("PySide6.QtWidgets")
    from app.ui.page_settings import PROVIDER_OPENAI, SettingsPage
    from app.ui.theme import apply_theme

    monkeypatch.setattr(schema, "DB_PATH", tmp_path / "settings.db")
    schema.init_db()
    app = widgets.QApplication.instance() or widgets.QApplication([])
    apply_theme(app)
    page = SettingsPage()
    try:
        page.resize(width, height)
        page.show()
        page.tabs.setCurrentIndex(1)
        page.cb_provider.setCurrentIndex(page.cb_provider.findData(PROVIDER_OPENAI))
        page.lbl_api_status.setText("、".join(["deepseek-flash-long-identifier"] * 8))
        for _ in range(4):
            app.processEvents()
        fields = [
            page.ed_api_base, page.cb_api_model, page.ed_api_key,
            page.sp_api_timeout, page.cb_web_search.parentWidget(),
            page.btn_test.parentWidget(), page.lbl_api_note,
        ]
        assert all(f.isVisible() for f in fields)
        for top, bottom in zip(fields, fields[1:], strict=False):
            assert top.geometry().bottom() < bottom.y()
        assert page.tabs.geometry().bottom() < page.btn_save.y()
        assert page.tabs.currentWidget().horizontalScrollBar().maximum() == 0
        assert not page.cb_model.isVisible()
        page.cb_provider.setCurrentIndex(0)
        assert page.cb_model.isVisible() and not page.api_box.isVisible()
    finally:
        page.close()
