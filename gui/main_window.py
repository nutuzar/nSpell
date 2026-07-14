from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QListWidget, QTabWidget, QLineEdit, 
    QTextEdit, QCheckBox, QMessageBox, QFileDialog, QProgressBar, QInputDialog,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QApplication,
    QComboBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut, QFont, QColor
from core.config import settings
from core.word_engine import WordEngine
from core.srt_parser import SrtManager
from core.dictionaries import SmartDictionaries
import webbrowser
import urllib.parse
import os
import re

DARK_STYLESHEET = """
QWidget {
    background-color: #1e1e1e; color: #e0e0e0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 14px;
}
QPushButton {
    background-color: #2d2d2d; border: 1px solid #3d3d3d; border-radius: 6px; padding: 6px 12px; color: #ffffff;
}
QPushButton:hover { background-color: #3d3d3d; }
QPushButton:pressed { background-color: #007acc; border-color: #007acc; }
QPushButton:disabled { background-color: #1a1a1a; color: #555555; }
QLineEdit, QTextEdit, QListWidget, QTableWidget {
    background-color: #252526; border: 1px solid #3d3d3d; border-radius: 4px; padding: 4px; selection-background-color: #062f4a;
}
QListWidget::item, QTableWidget::item { padding: 5px; }
QListWidget::item:selected, QTableWidget::item:selected { background-color: #094771; color: white; }
QTabWidget::pane { border: 1px solid #3d3d3d; border-radius: 4px; margin-top: -1px; }
QTabBar::tab {
    background-color: #2d2d2d; border: 1px solid #3d3d3d; border-bottom-color: #3d3d3d; 
    border-top-left-radius: 4px; border-top-right-radius: 4px; min-width: 8ex; padding: 6px 16px; margin-right: 2px;
}
QTabBar::tab:selected { background-color: #1e1e1e; border-bottom-color: #1e1e1e; }
QHeaderView::section { background-color: #2d2d2d; color: white; padding: 4px; border: 1px solid #3d3d3d; }
"""

class AnalyzerThread(QThread):
    finished_signal = pyqtSignal(list)
    error_signal = pyqtSignal(str)

    def __init__(self, full_text, srt_manager, dictionaries):
        super().__init__()
        self.full_text = full_text
        self.srt_manager = srt_manager
        self.dictionaries = dictionaries

    def run(self):
        engine = WordEngine()
        try:
            errors = engine.analyze_text(self.full_text, self.srt_manager, self.dictionaries)
            self.finished_signal.emit(errors)
        except Exception as e:
            self.error_signal.emit(str(e))
        finally:
            try:
                engine.stop()
            except:
                pass

class ApiTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        title = QLabel("TMDB API Ayarları")
        font = QFont(); font.setPointSize(16); font.setBold(True); title.setFont(font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        desc = QLabel("Eğer kazıma (scraping) başarısız olursa API devreye girer. Zorunlu değildir.")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        api_layout = QHBoxLayout()
        self.api_lbl = QLabel("TMDB API Key:")
        self.api_input = QLineEdit()
        self.api_input.setText(settings.tmdb_api_key)
        self.api_input.setEchoMode(QLineEdit.EchoMode.PasswordEchoOnEdit)
        api_layout.addWidget(self.api_lbl)
        api_layout.addWidget(self.api_input)
        
        self.save_btn = QPushButton("Ayarları Kaydet")
        self.save_btn.clicked.connect(self.save_settings)
        
        self.title_lbl = title
        self.desc_lbl = desc
        
        layout.addStretch()
        layout.addWidget(self.title_lbl)
        layout.addWidget(self.desc_lbl)
        layout.addSpacing(20)
        layout.addLayout(api_layout)
        layout.addWidget(self.save_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        self.setLayout(layout)

    def save_settings(self):
        settings.tmdb_api_key = self.api_input.text().strip()
        settings.save()
        msg = "API settings saved." if settings.target_lang == "en" else "API ayarları kaydedildi."
        title = "Success" if settings.target_lang == "en" else "Başarılı"
        QMessageBox.information(self, title, msg)

    def update_ui_texts(self):
        if settings.target_lang == "en":
            self.title_lbl.setText("TMDB API Settings")
            self.desc_lbl.setText("If scraping fails, the API acts as a fallback. It is optional.")
            self.api_lbl.setText("TMDB API Key:")
            self.save_btn.setText("Save Settings")
        else:
            self.title_lbl.setText("TMDB API Ayarları")
            self.desc_lbl.setText("Eğer kazıma (scraping) başarısız olursa API devreye girer. Zorunlu değildir.")
            self.api_lbl.setText("TMDB API Key:")
            self.save_btn.setText("Ayarları Kaydet")

class AboutTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.title_lbl = QLabel("nSpell")
        font = QFont(); font.setPointSize(24); font.setBold(True); self.title_lbl.setFont(font)
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.version_lbl = QLabel("Versiyon 0.7")
        font2 = QFont(); font2.setPointSize(12); self.version_lbl.setFont(font2)
        self.version_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.dev_lbl = QLabel("Geliştirici: nutuzar")
        self.dev_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dev_lbl.setStyleSheet("color: #007acc; font-weight: bold;")
        
        layout.addStretch()
        layout.addWidget(self.title_lbl)
        layout.addWidget(self.version_lbl)
        layout.addSpacing(10)
        layout.addWidget(self.dev_lbl)
        layout.addStretch()
        self.setLayout(layout)
        
    def update_ui_texts(self):
        if settings.target_lang == "en":
            self.version_lbl.setText("Version 0.7")
            self.dev_lbl.setText("Developer: nutuzar")
        else:
            self.version_lbl.setText("Versiyon 0.7")
            self.dev_lbl.setText("Geliştirici: nutuzar")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Altyazı İmla & Gramer (Klavye Canavarı)")
        self.resize(1000, 750)
        self.setStyleSheet(DARK_STYLESHEET)
        self.setAcceptDrops(True) # Enable Drag & Drop
        
        self.srt_manager = SrtManager()
        self.dictionaries = SmartDictionaries()
        
        self.errors = []
        self.current_error_idx = -1
        self.skip_all_set = set()
        self.history = [] 
        self.is_dirty = False

        self.setup_ui()
        self.setup_shortcuts()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and urls[0].toLocalFile().endswith('.srt'):
                event.acceptProposedAction()
                return
        event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            filename = urls[0].toLocalFile()
            self._load_file(filename)

    def setup_ui(self):
        self.tabs = QTabWidget()
        
        # --- Editor Tab ---
        editor_tab = QWidget()
        layout = QVBoxLayout()

        top_layout = QHBoxLayout()
        self.btn_load = QPushButton("SRT Yükle")
        self.btn_save = QPushButton("SRT Kaydet")
        
        # Language Selector
        lang_layout = QHBoxLayout()
        lang_layout.setSpacing(0)
        self.btn_lang_tr = QPushButton("TR")
        self.btn_lang_en = QPushButton("EN")
        self.btn_lang_tr.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lang_en.setCursor(Qt.CursorShape.PointingHandCursor)
        
        self.btn_lang_tr.setFixedSize(50, 32)
        self.btn_lang_en.setFixedSize(50, 32)
        font = QFont(); font.setBold(True); font.setPointSize(12)
        self.btn_lang_tr.setFont(font)
        self.btn_lang_en.setFont(font)
        
        self.btn_lang_tr.clicked.connect(lambda: self.on_lang_changed("tr"))
        self.btn_lang_en.clicked.connect(lambda: self.on_lang_changed("en"))
        
        lang_layout.addWidget(self.btn_lang_tr)
        lang_layout.addWidget(self.btn_lang_en)
        
        self.tmdb_search_input = QLineEdit()
        self.tmdb_search_input.setPlaceholderText("Film/Dizi Adı veya IMDb ID...")
        self.tmdb_search_input.setFixedWidth(200)

        self.btn_start = QPushButton("Denetimi Başlat")
        self.btn_start.setEnabled(False)
        self.btn_save.setEnabled(False)
        
        self.btn_clear = QPushButton("Temizle")
        self.btn_clear.setStyleSheet("background-color: #d32f2f; color: white; border-color: #b71c1c;")
        
        top_layout.addWidget(self.btn_load)
        top_layout.addWidget(self.btn_save)
        top_layout.addSpacing(15)
        top_layout.addLayout(lang_layout)
        top_layout.addStretch()
        top_layout.addWidget(self.tmdb_search_input)
        top_layout.addWidget(self.btn_start)
        top_layout.addSpacing(10)
        top_layout.addWidget(self.btn_clear)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)

        # Full subtitle list on top
        self.table_subs = QTableWidget()
        self.table_subs.setColumnCount(3)
        self.table_subs.setHorizontalHeaderLabels(["#", "Zaman", "Metin"])
        self.table_subs.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table_subs.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table_subs.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table_subs.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_subs.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # Add initial drag & drop hint
        self.table_subs.insertRow(0)
        hint_item = QTableWidgetItem("Altyazı (.srt) dosyasını buraya sürükleyip bırakabilirsiniz...")
        hint_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table_subs.setItem(0, 2, hint_item)
        
        # Bottom work area
        work_layout = QHBoxLayout()
        
        left_layout = QVBoxLayout()
        left_layout.addWidget(self.table_subs, 1) # table_subs gets the stretch
        
        self.lbl_context = QLabel("Temizlenmiş Tam Metin (Bağlam):")
        left_layout.addWidget(self.lbl_context)
        self.context_box = QTextEdit()
        self.context_box.setReadOnly(True)
        self.context_box.setFixedHeight(80)
        font = QFont(); font.setPointSize(14); self.context_box.setFont(font)
        
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(10, 0, 0, 0)
        
        self.telemetry = QTextEdit()
        self.telemetry.setReadOnly(True)
        self.telemetry.setFixedHeight(140)
        self.telemetry.setPlaceholderText("Telemetri & Bilgi Ekranı...")
        # A simple style for telemetry
        self.telemetry.setStyleSheet("QTextEdit { background-color: #2b2b2b; color: #a0a0a0; font-size: 11px; border: 1px solid #444; }")
        right_layout.addWidget(self.telemetry)
        
        # Manual entry box
        self.manual_input = QLineEdit()
        self.manual_input.setPlaceholderText("Elle düzeltme için buraya yazıp Enter'a basın...")
        
        left_layout.addWidget(self.context_box)
        left_layout.addWidget(self.manual_input)

        self.lbl_suggestions = QLabel("Öneriler:")
        right_layout.addWidget(self.lbl_suggestions)
        self.list_suggestions = QListWidget()
        self.list_suggestions.setMaximumHeight(150)
        
        # Move Checkbox here
        self.chk_circumflex = QCheckBox("Şapkalı Önerileri Yoksay (a vs â)")
        self.chk_circumflex.setChecked(settings.ignore_circumflex)
        self.chk_circumflex.stateChanged.connect(self.on_circumflex_changed)
        
        right_layout.addWidget(self.list_suggestions)
        right_layout.addWidget(self.chk_circumflex)
        
        # Initial visibility of checkbox based on language
        self.chk_circumflex.setVisible(settings.target_lang != "en")

        btn_layout1 = QHBoxLayout()
        self.btn_change = QPushButton("Değiştir (Enter)")
        self.btn_change_all = QPushButton("Tümünü Değiştir")
        btn_layout1.addWidget(self.btn_change)
        btn_layout1.addWidget(self.btn_change_all)
        
        btn_layout2 = QHBoxLayout()
        self.btn_skip = QPushButton("Yoksay (Space)")
        self.btn_skip_all = QPushButton("Tümünü Yoksay")
        btn_layout2.addWidget(self.btn_skip)
        btn_layout2.addWidget(self.btn_skip_all)
        
        btn_layout3 = QHBoxLayout()
        self.btn_google = QPushButton("Google'da Ara")
        self.btn_add_dict = QPushButton("Sözlüğe Ekle (F1)")
        btn_layout3.addWidget(self.btn_google)
        btn_layout3.addWidget(self.btn_add_dict)

        self.btn_undo = QPushButton("Geri Al (Ctrl+Z)")

        right_layout.addLayout(btn_layout1)
        right_layout.addLayout(btn_layout2)
        right_layout.addLayout(btn_layout3)
        right_layout.addWidget(self.btn_undo)

        work_layout.addLayout(left_layout, 2)
        work_layout.addLayout(right_layout, 1)

        layout.addLayout(top_layout)
        layout.addWidget(self.progress_bar)
        layout.addLayout(work_layout, 1)
        editor_tab.setLayout(layout)

        self.about_tab = AboutTab()
        self.api_tab = ApiTab()
        
        self.tabs.addTab(editor_tab, "Denetleyici")
        self.tabs.addTab(self.api_tab, "API")
        self.tabs.addTab(self.about_tab, "Hakkında")
        
        self.setCentralWidget(self.tabs)
        
        self.btn_load.clicked.connect(self.load_srt)
        self.btn_save.clicked.connect(self.save_srt)
        self.btn_start.clicked.connect(self.start_analysis)
        self.btn_clear.clicked.connect(self.clear_all)
        self.btn_change.clicked.connect(self.on_change)
        self.btn_change_all.clicked.connect(self.on_change_all)
        self.btn_skip.clicked.connect(self.on_skip)
        self.btn_skip_all.clicked.connect(self.on_skip_all)
        self.btn_add_dict.clicked.connect(self.on_add_dict)
        self.btn_google.clicked.connect(self.on_google)
        self.btn_undo.clicked.connect(self.on_undo)
        
        self.manual_input.returnPressed.connect(self.on_change)
        
        # Update manual_input when a suggestion is selected (clicked or via keyboard)
        self.list_suggestions.currentItemChanged.connect(
            lambda curr, prev: self.manual_input.setText(curr.text()) if curr and curr.text() not in ["(Öneri yok)", "(No suggestion)"] else None
        )

        self.update_buttons_state(False)
        
        # Apply initial language styling and texts
        self.on_lang_changed(settings.target_lang)

    def on_circumflex_changed(self, state):
        settings.ignore_circumflex = (state == 2)
        settings.save()

    def on_lang_changed(self, lang_code):
        settings.target_lang = lang_code
        settings.save()
        
        active_style = "background-color: #007acc; color: white; border-top-left-radius: 4px; border-bottom-left-radius: 4px;" if lang_code == "tr" else "background-color: #007acc; color: white; border-top-right-radius: 4px; border-bottom-right-radius: 4px;"
        inactive_style_tr = "background-color: #3d3d3d; color: #a0a0a0; border-top-left-radius: 4px; border-bottom-left-radius: 4px; border-right: 0px;"
        inactive_style_en = "background-color: #3d3d3d; color: #a0a0a0; border-top-right-radius: 4px; border-bottom-right-radius: 4px; border-left: 0px;"
        
        if lang_code == "tr":
            self.btn_lang_tr.setStyleSheet(active_style)
            self.btn_lang_en.setStyleSheet(inactive_style_en)
            self.chk_circumflex.setVisible(True)
        else:
            self.btn_lang_tr.setStyleSheet(inactive_style_tr)
            self.btn_lang_en.setStyleSheet(active_style)
            self.chk_circumflex.setVisible(False)
            
        self.update_ui_texts()
        self.api_tab.update_ui_texts()
        self.about_tab.update_ui_texts()
        
    def update_ui_texts(self):
        is_en = (settings.target_lang == "en")
        
        self.setWindowTitle("nSpell v0.7")
        self.tabs.setTabText(0, "Checker" if is_en else "Denetleyici")
        self.tabs.setTabText(1, "API" if is_en else "API")
        self.tabs.setTabText(2, "About" if is_en else "Hakkında")
        
        self.btn_clear.setText("Clear" if is_en else "Temizle")
        self.btn_load.setText("Load SRT" if is_en else "SRT Yükle")
        self.btn_save.setText("Save SRT" if is_en else "SRT Kaydet")
        self.tmdb_search_input.setPlaceholderText("Movie/Show Name or IMDb ID..." if is_en else "Film/Dizi Adı veya IMDb ID...")
        self.btn_start.setText("Start Check" if is_en else "Denetimi Başlat")
        
        self.table_subs.setHorizontalHeaderLabels(["#", "Time", "Text"] if is_en else ["#", "Zaman", "Metin"])
        self.lbl_context.setText("Cleaned Context:" if is_en else "Temizlenmiş Tam Metin (Bağlam):")
        self.lbl_suggestions.setText("Suggestions:" if is_en else "Öneriler:")
        
        if self.table_subs.rowCount() == 1 and self.table_subs.item(0, 2) and "..." in self.table_subs.item(0, 2).text():
            self.table_subs.item(0, 2).setText("You can drag and drop a subtitle (.srt) file here..." if is_en else "Altyazı (.srt) dosyasını buraya sürükleyip bırakabilirsiniz...")
            
        self.telemetry.setPlaceholderText("Telemetry & Info..." if is_en else "Telemetri & Bilgi Ekranı...")
        self.manual_input.setPlaceholderText("Type here to edit manually and press Enter..." if is_en else "Elle düzeltme için buraya yazıp Enter'a basın...")
        self.chk_circumflex.setText("Ignore Circumflex (a vs â)" if is_en else "Şapkalı Önerileri Yoksay (a vs â)")
        
        self.btn_change.setText("Change (Enter)" if is_en else "Değiştir (Enter)")
        self.btn_change_all.setText("Change All" if is_en else "Tümünü Değiştir")
        self.btn_skip.setText("Skip (Space)" if is_en else "Yoksay (Space)")
        self.btn_skip_all.setText("Skip All" if is_en else "Tümünü Yoksay")
        self.btn_google.setText("Search on Google" if is_en else "Google'da Ara")
        self.btn_add_dict.setText("Add to Dictionary (F1)" if is_en else "Sözlüğe Ekle (F1)")
        self.btn_undo.setText("Undo (Ctrl+Z)" if is_en else "Geri Al (Ctrl+Z)")

    def update_buttons_state(self, state):
        self.btn_change.setEnabled(state)
        self.btn_change_all.setEnabled(state)
        self.btn_skip.setEnabled(state)
        self.btn_skip_all.setEnabled(state)
        self.btn_add_dict.setEnabled(state)
        self.btn_google.setEnabled(state)
        self.btn_undo.setEnabled(len(self.history) > 0)
        self.manual_input.setEnabled(state)

    def setup_shortcuts(self):
        QShortcut(QKeySequence("Space"), self).activated.connect(self.on_skip)
        QShortcut(QKeySequence("F1"), self).activated.connect(self.on_add_dict)
        QShortcut(QKeySequence("Ctrl+Z"), self).activated.connect(self.on_undo)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            if not self.manual_input.hasFocus():
                self.on_change()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        if self.is_dirty:
            is_en = (settings.target_lang == "en")
            title = "Unsaved Changes" if is_en else "Kaydedilmemiş Değişiklikler"
            msg = "You have unsaved changes. Do you want to save them before exiting?" if is_en else "Kaydedilmemiş değişiklikleriniz var. Çıkmadan önce kaydetmek ister misiniz?"
            reply = QMessageBox.question(self, title, msg, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel)
            
            if reply == QMessageBox.StandardButton.Yes:
                self.save_srt(auto=True)
                event.accept()
            elif reply == QMessageBox.StandardButton.Cancel:
                event.ignore()
            else:
                event.accept()
        else:
            event.accept()

    def clear_all(self):
        if self.is_dirty:
            is_en = (settings.target_lang == "en")
            title = "Unsaved Changes" if is_en else "Kaydedilmemiş Değişiklikler"
            msg = "You have unsaved changes. Do you want to save them before clearing?" if is_en else "Kaydedilmemiş değişiklikleriniz var. Temizlemeden önce kaydetmek ister misiniz?"
            reply = QMessageBox.question(self, title, msg, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel)
            if reply == QMessageBox.StandardButton.Yes:
                self.save_srt(auto=True)
            elif reply == QMessageBox.StandardButton.Cancel:
                return

        self.srt_manager.subs = []
        self.errors = []
        self.current_error_idx = -1
        self.history = []
        self.skip_all_set.clear()
        
        self.table_subs.setRowCount(0)
        self.table_subs.insertRow(0)
        is_en = (settings.target_lang == "en")
        hint_text = "You can drag and drop a subtitle (.srt) file here..." if is_en else "Altyazı (.srt) dosyasını buraya sürükleyip bırakabilirsiniz..."
        hint_item = QTableWidgetItem(hint_text)
        hint_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table_subs.setItem(0, 2, hint_item)
        
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%p%")
        
        self.tmdb_search_input.clear()
        self.context_box.clear()
        self.telemetry.clear()
        self.manual_input.clear()
        self.list_suggestions.clear()
        
        self.btn_start.setEnabled(False)
        self.btn_save.setEnabled(False)
        self.update_buttons_state(False)
        self.is_dirty = False
        
        msg = "Ready for a new file." if is_en else "Yeni dosya için hazır."
        self.telemetry.append(f"<span style='color:#73d216;'>{msg}</span>")

    def load_srt(self):
        filename, _ = QFileDialog.getOpenFileName(self, "SRT Seç", "", "Subtitle Files (*.srt)")
        if filename:
            self._load_file(filename)

    def _load_file(self, filename):
        try:
            self.srt_manager.load(filename)
            self.populate_table()
            base = os.path.basename(filename)
            name = os.path.splitext(base)[0]
            name = name.replace('.', ' ').replace('_', ' ')
            name = re.split(r'\b(19\d{2}|20\d{2})\b', name)[0]
            name = re.split(r'\bS\d{2}E\d{2}\b', name, flags=re.IGNORECASE)[0]
            name = name.strip(' -')
            self.tmdb_search_input.setText(name)

            self.btn_start.setEnabled(True)
            self.btn_save.setEnabled(True)
        except Exception as e:
            title = "Hata" if settings.target_lang == "tr" else "Error"
            msg = f"SRT yüklenirken hata oluştu:\n{e}" if settings.target_lang == "tr" else f"Error loading SRT:\n{e}"
            QMessageBox.critical(self, title, msg)

    def populate_table(self):
        self.table_subs.setRowCount(0)
        self.table_subs.setRowCount(len(self.srt_manager.subs))
        for i, sub in enumerate(self.srt_manager.subs):
            item_id = QTableWidgetItem(str(sub.index))
            item_time = QTableWidgetItem(f"{sub.start} --> {sub.end}")
            item_text = QTableWidgetItem(sub.text.replace('\n', ' '))
            
            self.table_subs.setItem(i, 0, item_id)
            self.table_subs.setItem(i, 1, item_time)
            self.table_subs.setItem(i, 2, item_text)
            
    def refresh_table_row(self, row_index):
        sub = self.srt_manager.subs[row_index]
        self.table_subs.item(row_index, 2).setText(sub.text.replace('\n', ' '))

    def save_srt(self, auto=False):
        if not auto:
            filename, _ = QFileDialog.getSaveFileName(self, "SRT Kaydet" if settings.target_lang == "tr" else "Save SRT", self.srt_manager.filename, "Subtitle Files (*.srt)")
            if not filename:
                return
            self.srt_manager.filename = filename

        if self.srt_manager.filename:
            self.srt_manager.save(self.srt_manager.filename)
            self.is_dirty = False
            title = "Kaydedildi" if settings.target_lang == "tr" else "Saved"
            msg = "Altyazı başarıyla kaydedildi." if settings.target_lang == "tr" else "Subtitle saved successfully."
            if not auto:
                QMessageBox.information(self, title, msg)

    def start_analysis(self):
        movie_name = self.tmdb_search_input.text().strip()
        
        is_tr = (settings.target_lang == "tr")
        self.telemetry.clear()
        
        msg_local_dict = f"Yerel sözlük yüklendi: {len(self.dictionaries.whitelist)} adet yer/özel isim." if is_tr else f"Local dictionary loaded: {len(self.dictionaries.whitelist)} places/names."
        self.telemetry.append(msg_local_dict)
        
        if movie_name:
            self.progress_bar.setFormat("TMDB Karakterleri Çekiliyor..." if is_tr else "Fetching TMDB Characters...")
            msg_search = f"TMDB'de aranıyor: {movie_name}..." if is_tr else f"Searching on TMDB: {movie_name}..."
            self.telemetry.append(msg_search)
            QApplication.processEvents() 
            
            chars, official_title, media_type = self.dictionaries.fetch_tmdb_characters(movie_name)
            if chars:
                char_str = ", ".join([c.title() for c in chars])
                if is_tr:
                    suffix = "filminden" if media_type == "movie" else "dizisinden"
                    self.telemetry.append(f"<span style='color:#73d216;'>Başarılı!</span> <b>{official_title}</b> {suffix} {len(chars)} Karakter eklendi:<br>{char_str}")
                else:
                    suffix = "movie" if media_type == "movie" else "TV show"
                    self.telemetry.append(f"<span style='color:#73d216;'>Success!</span> <b>{official_title}</b> {len(chars)} Characters added from the {suffix}:<br>{char_str}")
            else:
                msg_fail = f"<span style='color:#ef2929;'>Bulunamadı.</span> Sadece yerel sözlük kullanılacak." if is_tr else f"<span style='color:#ef2929;'>Not found.</span> Only local dictionary will be used."
                self.telemetry.append(msg_fail)

        msg_wait = "Word ile Denetim Yapılıyor... Lütfen Bekleyin." if is_tr else "Checking with Word... Please wait."
        self.telemetry.append(msg_wait)
        self.progress_bar.setFormat(msg_wait)
        
        self.btn_start.setEnabled(False)
        self.btn_load.setEnabled(False)
        self.setAcceptDrops(False)
        self.progress_bar.setRange(0, 0)
        
        self.thread = AnalyzerThread(self.srt_manager.full_text, self.srt_manager, self.dictionaries)
        self.thread.finished_signal.connect(self.on_analysis_finished)
        self.thread.error_signal.connect(self.on_analysis_error)
        self.thread.start()

    def on_analysis_finished(self, errors):
        self.progress_bar.setRange(0, len(errors))
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%v / %m Hata")
        
        self.errors = errors
        self.current_error_idx = -1
        self.skip_all_set = set()
        self.history = []
        
        self.btn_start.setEnabled(True)
        self.btn_load.setEnabled(True)
        self.setAcceptDrops(True)
        
        self.show_next_error()

    def on_analysis_error(self, err_msg):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        is_tr = (settings.target_lang == "tr")
        self.progress_bar.setFormat("Denetim Başarısız" if is_tr else "Check Failed")
        self.btn_start.setEnabled(True)
        self.btn_load.setEnabled(True)
        self.setAcceptDrops(True)
        
        if "imla hatası" in err_msg or "spelling errors" in err_msg:
            title = "Yanlış Dil Seçimi?" if is_tr else "Wrong Language?"
            QMessageBox.warning(self, title, err_msg)
        else:
            title = "Word Hatası" if is_tr else "Word COM Error"
            msg = f"Word entegrasyonunda hata:\n{err_msg}" if is_tr else f"Word integration error:\n{err_msg}"
            QMessageBox.critical(self, title, msg)

    def show_next_error(self):
        # Clear highlights in table
        if self.current_error_idx >= 0 and self.current_error_idx < len(self.errors):
            prev_err = self.errors[self.current_error_idx]
            self._color_table_row(prev_err.sub_index, QColor(0,0,0,0)) # Clear color

        self.current_error_idx += 1
        
        while self.current_error_idx < len(self.errors):
            err = self.errors[self.current_error_idx]
            if err.original_word.lower() not in self.skip_all_set and not self.dictionaries.is_whitelisted(err.original_word):
                break
            self.current_error_idx += 1

        self.progress_bar.setValue(self.current_error_idx)

        if self.current_error_idx >= len(self.errors):
            self.finish_checking()
            return

        err = self.errors[self.current_error_idx]
        
        # Highlight in context box
        context = err.context_text
        highlighted = context.replace(err.original_word, f"<span style='color:#ff6b6b; font-weight:bold;'>{err.original_word}</span>")
        self.context_box.setHtml(highlighted)
        
        # Scroll table to row and highlight
        self.table_subs.selectRow(err.sub_index)
        self._color_table_row(err.sub_index, QColor("#3a1b1b")) # Reddish dark background
        
        self.list_suggestions.clear()
        if err.suggestions:
            self.list_suggestions.addItems(err.suggestions)
            self.list_suggestions.setCurrentRow(0)
        else:
            no_sugg = "(No suggestion)" if settings.target_lang == "en" else "(Öneri yok)"
            self.list_suggestions.addItem(no_sugg)

        self.manual_input.setText(err.original_word)
        self.update_buttons_state(True)
        
        # If user starts typing, they are likely aiming at the manual input box.
        # It's better to keep focus on manual input or list.
        self.manual_input.setFocus()

    def _color_table_row(self, row, color):
        for col in range(self.table_subs.columnCount()):
            item = self.table_subs.item(row, col)
            if item:
                item.setBackground(color)

    def finish_checking(self):
        self.update_buttons_state(False)
        is_tr = (settings.target_lang == "tr")
        
        if self.is_dirty and self.srt_manager.filename:
            self.save_srt(auto=True)
            msg_save = f"Altyazı otomatik olarak kaydedildi." if is_tr else f"Subtitle auto-saved."
            self.telemetry.append(f"<span style='color:#3465a4;'>{msg_save}</span>")

        msg_finish = "<span style='color:#73d216; font-weight:bold;'>Denetim Tamamlandı.</span>" if is_tr else "<span style='color:#73d216; font-weight:bold;'>Check Completed.</span>"
        self.telemetry.append(msg_finish)
        
        self.context_box.clear()
        self.list_suggestions.clear()
        self.manual_input.clear()
        title = "Bitti" if is_tr else "Done"
        msg = "Tüm hatalar denetlendi ve dosya otomatik kaydedildi." if is_tr else "All errors checked and file auto-saved."
        QMessageBox.information(self, title, msg)

    def _save_history_state(self):
        if self.current_error_idx < len(self.errors):
            err = self.errors[self.current_error_idx]
            sub_text_backup = self.srt_manager.subs[err.sub_index].text
            self.history.append((self.current_error_idx, err.sub_index, sub_text_backup))

    def on_change(self):
        if self.current_error_idx >= len(self.errors): return
        
        err = self.errors[self.current_error_idx]
        new_word = ""
        manual_text = self.manual_input.text().strip()
        
        # If user changed the word in the manual box, use it
        if manual_text and manual_text != err.original_word:
            new_word = manual_text
        else:
            item = self.list_suggestions.currentItem()
            if not item or item.text() in ["(Öneri yok)", "(No suggestion)"]:
                self.on_skip()
                return
            new_word = item.text()

        self._save_history_state()
        self.srt_manager.apply_correction(err.sub_index, err.original_word, new_word)
        self.refresh_table_row(err.sub_index)
        self.is_dirty = True
        
        self.show_next_error()

    def on_change_all(self):
        if self.current_error_idx >= len(self.errors): return
        err = self.errors[self.current_error_idx]
        new_word = ""
        manual_text = self.manual_input.text().strip()
        
        if manual_text and manual_text != err.original_word:
            new_word = manual_text
        else:
            item = self.list_suggestions.currentItem()
            if not item or item.text() == "(Öneri yok)": return
            new_word = item.text()

        self._save_history_state()
        old_word = err.original_word
        
        # Current one
        self.srt_manager.apply_correction(err.sub_index, old_word, new_word)
        self.refresh_table_row(err.sub_index)
        
        # Future ones
        for i in range(self.current_error_idx + 1, len(self.errors)):
            if self.errors[i].original_word == old_word:
                self.srt_manager.apply_correction(self.errors[i].sub_index, old_word, new_word)
                self.refresh_table_row(self.errors[i].sub_index)
        
        self.skip_all_set.add(old_word.lower())
        self.is_dirty = True
        self.show_next_error()

    def on_skip(self):
        if self.current_error_idx >= len(self.errors): return
        self._save_history_state()
        self.show_next_error()

    def on_skip_all(self):
        if self.current_error_idx >= len(self.errors): return
        self._save_history_state()
        err = self.errors[self.current_error_idx]
        self.skip_all_set.add(err.original_word.lower())
        self.show_next_error()

    def on_add_dict(self):
        if self.current_error_idx >= len(self.errors): return
        self._save_history_state()
        err = self.errors[self.current_error_idx]
        self.dictionaries.add_to_whitelist(err.original_word)
        self.show_next_error()

    def on_google(self):
        if self.current_error_idx >= len(self.errors): return
        err = self.errors[self.current_error_idx]
        url = f"https://www.google.com/search?q={urllib.parse.quote(err.original_word)}+ne+demek"
        webbrowser.open(url)

    def on_undo(self):
        if not self.history: return
        
        last_err_idx, sub_index, sub_text_backup = self.history.pop()
        self.srt_manager.subs[sub_index].text = sub_text_backup
        self.refresh_table_row(sub_index)
        self.is_dirty = True
        
        err = self.errors[last_err_idx]
        if err.original_word.lower() in self.skip_all_set:
            self.skip_all_set.remove(err.original_word.lower())
            
        # Clean current highlight before reverting
        if self.current_error_idx >= 0 and self.current_error_idx < len(self.errors):
            self._color_table_row(self.errors[self.current_error_idx].sub_index, QColor(0,0,0,0))
            
        self.current_error_idx = last_err_idx - 1 
        self.update_buttons_state(True)
        self.show_next_error()
