# main.py — Matrix Browser v4 (для Windows, стабильно)
import sys
import os

# 🔧 Для Windows: убираем возможные конфликты
os.environ["QTWEBENGINE_DISABLE_SANDBOX"] = "1"

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QLineEdit, QToolBar,
    QTabWidget, QDockWidget, QPlainTextEdit, QWidget,
    QProgressBar
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from PySide6.QtCore import Qt, QUrl, QTimer
from PySide6.QtGui import QAction


class PrivacyBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Matrix Browser — Enter the Code")
        self.resize(1400, 900)

        # 🖤 Стиль Matrix
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #000; }
            QLineEdit {
                background: #000; color: #0f0; padding: 12px;
                border: 1px solid #0f0; border-radius: 6px;
                font: bold 14px 'Courier New'; selection-background-color: #0f0;
            }
            QLineEdit:focus {
                border: 2px solid #0f0; box-shadow: 0 0 15px rgba(0, 255, 0, 0.4);
            }
            QToolBar {
                background: #000; border: none; spacing: 10px; padding: 10px;
            }
            QTabWidget::pane { border: none; }
            QTabBar::tab {
                background: #000; color: #555; padding: 8px 16px;
                border: 1px solid #0f0; margin-right: 2px;
                border-top-left-radius: 6px; border-top-right-radius: 6px;
            }
            QTabBar::tab:selected {
                background: #000; color: #0f0; border-bottom: 2px solid #000;
            }
            QProgressBar {
                border: 1px solid #0f0; border-radius: 4px;
                background: #000; height: 5px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ff00, stop:1 #00aa00);
            }
        """)

        # === Профиль: инкогнито + User-Agent для Windows ===
        self.profile = QWebEngineProfile.defaultProfile()
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
        self.profile.clearHttpCache()

        # 🌐 User-Agent как у Chrome на Windows (лучше для совместимости)
        self.profile.setHttpUserAgent(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.6367.60 Safari/537.36"
        )

        # === Вкладки ===
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.setCentralWidget(self.tabs)

        # === Панель инструментов ===
        toolbar = QToolBar()
        self.addToolBar(toolbar)

        self.back_btn = QAction("←", self)
        self.back_btn.triggered.connect(self.go_back)
        toolbar.addAction(self.back_btn)

        self.forward_btn = QAction("→", self)
        self.forward_btn.triggered.connect(self.go_forward)
        toolbar.addAction(self.forward_btn)

        self.reload_btn = QAction("⟳", self)
        self.reload_btn.triggered.connect(self.reload_page)
        toolbar.addAction(self.reload_btn)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("ENTER URL >")
        self.url_bar.returnPressed.connect(self.load_url)
        toolbar.addWidget(self.url_bar)

        # === Прогресс-бар ===
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.hide()
        self.statusBar().addWidget(self.progress_bar, 1)

        # === DevTools — консоль Matrix ===
        self.dev_dock = QDockWidget("DevTools — System Access")
        self.dev_area = QPlainTextEdit()
        self.dev_area.setReadOnly(True)
        self.dev_area.setStyleSheet("""
            background: #000; color: #0f0; font: 12px 'Courier New';
            border: 2px solid #0f0; padding: 10px;
        """)
        self.dev_area.setPlainText(">>> INITIALIZING MATRIX...\n> Engine ready.\n> F12: Open console\n")
        self.dev_dock.setWidget(self.dev_area)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.dev_dock)
        self.dev_dock.hide()

        # F12 — включить DevTools
        self.dev_shortcut = QAction("F12", self)
        self.dev_shortcut.setShortcut("F12")
        self.dev_shortcut.triggered.connect(self.toggle_devtools)
        self.addAction(self.dev_shortcut)

        # Первая вкладка
        self.add_new_tab()

        # Фокус на адресную строку после запуска
        QTimer.singleShot(300, self.url_bar.setFocus)

    def add_new_tab(self, url=None):
        browser = QWebEngineView()
        page = QWebEnginePage(self.profile, browser)
        browser.setPage(page)

        # Сигналы
        page.urlChanged.connect(lambda url: self.update_url(url))
        page.loadProgress.connect(self.update_progress)
        page.loadFinished.connect(self.finish_progress)
        page.titleChanged.connect(lambda title: self.update_tab_title(browser, title))

        index = self.tabs.addTab(browser, "Loading...")
        self.tabs.setCurrentIndex(index)

        if url:
            browser.setUrl(QUrl(url))
        else:
            browser.setUrl(QUrl("https://www.google.com"))

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)
        else:
            self.add_new_tab()

    def update_tab_title(self, browser, title):
        index = self.tabs.indexOf(browser)
        self.tabs.setTabText(index, title[:15])

    def go_back(self):
        browser = self.tabs.currentWidget()
        if browser:
            browser.page().triggerAction(QWebEnginePage.Back)

    def go_forward(self):
        browser = self.tabs.currentWidget()
        if browser:
            browser.page().triggerAction(QWebEnginePage.Forward)

    def reload_page(self):
        browser = self.tabs.currentWidget()
        if browser:
            browser.reload()

    def update_url(self, url):
        self.url_bar.setText(url.toString())

    def load_url(self):
        url = self.url_bar.text()
        browser = self.tabs.currentWidget()
        if browser:
            if not url.startswith("http://") and not url.startswith("https://"):
                url = "https://" + url
            browser.setUrl(QUrl(url))
            if self.dev_dock.isVisible():
                self.dev_area.appendPlainText(f"> REQUEST: {url}")

    def update_progress(self, progress):
        self.progress_bar.setValue(progress)
        if not self.progress_bar.isVisible():
            self.progress_bar.show()

    def finish_progress(self):
        self.progress_bar.hide()
        self.progress_bar.setValue(0)
        self.dev_area.appendPlainText("> Page loaded.")

    def toggle_devtools(self):
        if self.dev_dock.isVisible():
            self.dev_dock.hide()
        else:
            self.dev_dock.show()
            self.dev_area.appendPlainText(">>> ACCESS GRANTED\n> Target: " + self.url_bar.text())


# === Запуск ===
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Matrix Browser")
    window = PrivacyBrowser()
    window.show()
    sys.exit(app.exec())
