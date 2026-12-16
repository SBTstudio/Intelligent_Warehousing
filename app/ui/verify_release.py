"""离线验收实际打包的界面。调用前必须切换到临时数据库。"""

import json
import time
from pathlib import Path

from PySide6.QtCore import QEventLoop, QTimer

from app.core import realtime
from app.ui.main_window import MainWindow


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify():
    out = Path("ui-evidence")
    out.mkdir(exist_ok=True)
    realtime.save_product("QA01", "测试商品", "演示", 2, 4, 30)
    realtime.record_sale("QA01", qty=1)
    window = MainWindow()
    window.show()

    def js(script):
        result = []
        window.web.page().runJavaScript(script, result.append)
        deadline = time.monotonic() + 5
        while not result and time.monotonic() < deadline:
            wait(20)
        return result[0] if result else None

    def capture(name):
        frame = window.grab().toImage()
        check(not frame.isNull(), name)
        check(frame.save(str(out / (name + ".png"))), name)

    try:
        deadline = time.monotonic() + 35
        while not js("typeof db==='object' && db.orders===1 && db.products[0].stock===29"):
            check(time.monotonic() < deadline, "WebEngine or database bridge failed")
            wait(200)
        report = {}
        js("motionChoice('off')")
        check(js("document.getAnimations().length") == 0, "motion off")
        js("motionChoice('on')")

        for theme, width, height in [("深色", 1320, 840), ("浅色", 1120, 740)]:
            window.resize(width, height)
            js(f"change('{theme}',false)")
            wait(200)
            check(window.light == (theme == "浅色"), "theme bridge")
            for page in range(-1, 8):
                motion = js(f"go({page}); document.getAnimations().map(a=>a.animationName).join(',')")
                if page == 0:
                    check(all(k in motion for k in ("slash", "sweep", "enter")), f"missing motion: {motion}")
                wait(620)
                key = f"{width}-{page}"
                data = js("""JSON.stringify({
                  page, width:innerWidth, night:!document.body.classList.contains('day'),
                  title:document.querySelector('h1')?.innerText,
                  logo:document.querySelector('.brand img').naturalWidth,
                  nav:document.querySelectorAll('nav button').length,
                  rail:document.querySelector('aside').offsetWidth,
                  overflow:document.body.scrollWidth-innerWidth,
                  table:document.querySelector('#products')?.innerText.includes('测试商品'),
                  ticket:document.querySelector('#ticket')?.getBoundingClientRect().width,
                  metrics:document.querySelectorAll('.metric').length,
                  chart:!!document.querySelector('#chart svg'),
                  artwork:getComputedStyle(document.querySelector('.start,.hero')||document.body,'::before').backgroundImage
                })""")
                d = json.loads(data)
                report[key] = d
                check(d["page"] == page and d["nav"] == 8 and d.get("title") and d["logo"] and d["overflow"] <= 1, key)
                check(d["night"] == (theme == "深色"), key)
                if page in (-1, 0):
                    check(("night.png" if d["night"] else "day.png") in d["artwork"], key)
                if page == 0:
                    check(d["metrics"] == 4 and d["chart"], key)
                if page == 1:
                    check(d["table"] and d["ticket"] > 250, key)
                capture(key)
            js("tool(13)")
            wait(400)
            form = window.settings_page
            check(form.tabs.currentIndex() == 1 and form.isVisible(), "settings route")
            form.cb_provider.setCurrentIndex(1)
            form.lbl_api_status.setText("、".join(["deepseek-flash-long-identifier"] * 8))
            wait(400)
            fields = [
                form.ed_api_base,
                form.cb_api_model,
                form.ed_api_key,
                form.sp_api_timeout,
                form.cb_web_search.parentWidget(),
                form.btn_test.parentWidget(),
                form.lbl_api_note,
            ]
            check(all(x.isVisible() for x in fields), "hidden API fields")
            check(all(a.geometry().bottom() < b.y() for a, b in zip(fields, fields[1:], strict=False)), "overlap")
            check(form.tabs.geometry().bottom() < form.btn_save.y(), "save button")
            check(form.tabs.currentWidget().horizontalScrollBar().maximum() == 0, "horizontal overflow")
            capture(f"{width}-api")
            window.open_home()
            wait(600)
        (out / "layout.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    finally:
        window.close()
    return 0
