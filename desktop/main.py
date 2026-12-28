import sys
import webbrowser
import requests
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QApplication, QListWidget, QListWidgetItem,
                               QMenu, QStyle, QSystemTrayIcon)

API = "http://127.0.0.1:8000/opportunities"

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)  # closing the window keeps Edith in the tray

window = QListWidget()
window.setWindowTitle("Edith")
window.resize(700, 500)
window.setWordWrap(True)

icon = app.style().standardIcon(QStyle.SP_FileDialogInfoView)
tray = QSystemTrayIcon(icon)
tray.setToolTip("Edith")
seen = None

def refresh():
    global seen
    try:
        response = requests.get(API, timeout=10)
        response.raise_for_status()
        jobs = response.json()
    except requests.RequestException:
        tray.setToolTip("Edith: backend not reachable")
        return

    window.clear()
    for job in jobs:
        item = QListWidgetItem(
            f"{job['title']}\n{job['company'] or 'Unknown'} | {', '.join(job['matches'])}\n")
        item.setData(Qt.UserRole, job["url"])
        window.addItem(item)

    ids = {job["id"] for job in jobs}
    if seen is not None and ids - seen:
        tray.showMessage("Edith", f"{len(ids - seen)} new matches")
    seen = ids if seen is None else seen | ids
    tray.setToolTip(f"Edith: {len(jobs)} matches")

def show_window():
    refresh()
    window.show()
    window.raise_()
    window.activateWindow()

def open_job(item):
    url = item.data(Qt.UserRole)
    if url.startswith(("https://", "http://")):
        webbrowser.open(url)

menu = QMenu()
menu.addAction("Open digest", show_window)
menu.addAction("Refresh", refresh)
menu.addAction("Quit", app.quit)
tray.setContextMenu(menu)
tray.activated.connect(
    lambda reason: show_window() if reason == QSystemTrayIcon.Trigger else None)
window.itemDoubleClicked.connect(open_job)

timer = QTimer()
timer.timeout.connect(refresh)
timer.start(10 * 60 * 1000)  # every 10 minutes
QTimer.singleShot(20000, refresh)
tray.show()
show_window()
sys.exit(app.exec())