"""
Tugas 3 - Soal 1: Notepad Clone
Mata Kuliah: Pemrograman Visual
Nama: Nayla Anugerah Nisa
NIM: F1D02310020
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QAction, QFileDialog,
    QFontDialog, QMessageBox, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QStatusBar, QToolBar
)
from PyQt5.QtGui import QKeySequence, QFont, QTextCursor
from PyQt5.QtCore import Qt


class FindReplaceDialog(QDialog):
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.setWindowTitle("Find & Replace")
        self.setFixedSize(440, 160)
        self.setModal(False)

        lbl_find    = QLabel("Find:")
        lbl_replace = QLabel("Replace:")
        self.find_input    = QLineEdit()
        self.replace_input = QLineEdit()

        btn_find_next   = QPushButton("Find Next")
        btn_replace     = QPushButton("Replace")
        btn_replace_all = QPushButton("Replace All")
        btn_close       = QPushButton("Close")

        btn_find_next.clicked.connect(self.find_next)
        btn_replace.clicked.connect(self.replace_one)
        btn_replace_all.clicked.connect(self.replace_all)
        btn_close.clicked.connect(self.close)

        row1 = QHBoxLayout()
        row1.addWidget(lbl_find)
        row1.addWidget(self.find_input)
        row2 = QHBoxLayout()
        row2.addWidget(lbl_replace)
        row2.addWidget(self.replace_input)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(btn_find_next)
        btn_layout.addWidget(btn_replace)
        btn_layout.addWidget(btn_replace_all)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)

        main_layout = QVBoxLayout()
        main_layout.addLayout(row1)
        main_layout.addLayout(row2)
        main_layout.addSpacing(8)
        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)

    def find_next(self):
        text = self.find_input.text()
        if not text:
            return
        if not self.editor.find(text):
            cursor = self.editor.textCursor()
            cursor.movePosition(QTextCursor.Start)
            self.editor.setTextCursor(cursor)
            self.editor.find(text)

    def replace_one(self):
        text = self.find_input.text()
        if not text:
            return
        cursor = self.editor.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == text:
            cursor.insertText(self.replace_input.text())
        else:
            self.find_next()

    def replace_all(self):
        text = self.find_input.text()
        if not text:
            return
        content = self.editor.toPlainText()
        count = content.count(text)
        if count:
            self.editor.setPlainText(content.replace(text, self.replace_input.text()))
            QMessageBox.information(self, "Replace All", f"{count} penggantian dilakukan.")
        else:
            QMessageBox.information(self, "Replace All", "Teks tidak ditemukan.")


class NotepadClone(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.is_modified  = False
        self.word_wrap    = True

        self._build_ui()
        self._build_menubar()
        self._build_toolbar()
        self._build_statusbar()
        self._apply_qss()

        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.cursorPositionChanged.connect(self._update_statusbar)

        # Default content matching screenshot
        self.editor.setPlainText(
            "# Nama: Nayla Anugerah Nisa\n"
            "# NIM: F1D02310020\n"
            "\n"
            "Aplikasi Notepad Clone.\n"
           
        )
        self.is_modified = False
        self._update_title()
        self._update_statusbar()

    def _build_ui(self):
        self.resize(820, 480)
        self.editor = QTextEdit()
        self.editor.setFont(QFont("Courier New", 11))
        self.editor.setLineWrapMode(QTextEdit.WidgetWidth)
        self.setCentralWidget(self.editor)

    def _build_menubar(self):
        mb = self.menuBar()

        fm = mb.addMenu("File")
        for lbl, sc, fn in [
            ("New",       QKeySequence.New,             self.new_file),
            ("Open...",   QKeySequence.Open,            self.open_file),
            (None, None, None),
            ("Save",      QKeySequence.Save,            self.save_file),
            ("Save As...",QKeySequence("Ctrl+Shift+S"), self.save_file_as),
            (None, None, None),
            ("Exit",      QKeySequence("Ctrl+Q"),       self.close),
        ]:
            if lbl is None: fm.addSeparator()
            else:
                a = QAction(lbl, self, shortcut=sc); a.triggered.connect(fn); fm.addAction(a)

        em = mb.addMenu("Edit")
        for lbl, sc, fn in [
            ("Undo",        QKeySequence.Undo,      self.editor.undo),
            ("Redo",        QKeySequence.Redo,      self.editor.redo),
            (None, None, None),
            ("Cut",         QKeySequence.Cut,       self.editor.cut),
            ("Copy",        QKeySequence.Copy,      self.editor.copy),
            ("Paste",       QKeySequence.Paste,     self.editor.paste),
            (None, None, None),
            ("Select All",  QKeySequence.SelectAll, self.editor.selectAll),
            (None, None, None),
            ("Find & Replace...", QKeySequence("Ctrl+H"), self.open_find_replace),
        ]:
            if lbl is None: em.addSeparator()
            else:
                a = QAction(lbl, self, shortcut=sc); a.triggered.connect(fn); em.addAction(a)

        fmt = mb.addMenu("Format")
        af = QAction("Font...", self); af.triggered.connect(self.choose_font); fmt.addAction(af)
        self.act_wrap = QAction("Word Wrap", self, checkable=True, checked=True)
        self.act_wrap.triggered.connect(self.toggle_word_wrap)
        fmt.addAction(self.act_wrap)

        hm = mb.addMenu("Help")
        ab = QAction("About", self); ab.triggered.connect(self.show_about); hm.addAction(ab)

    def _build_toolbar(self):
        tb = self.addToolBar("Main")
        tb.setMovable(False)
        for lbl, fn in [
            ("📄 New",   self.new_file),
            ("📂 Open",  self.open_file),
            ("💾 Save",  self.save_file),
            (None, None),
            ("✂️ Cut",   self.editor.cut),
            ("📋 Copy",  self.editor.copy),
            ("📌 Paste", self.editor.paste),
            (None, None),
            ("🔍 Find",  self.open_find_replace),
        ]:
            if lbl is None:
                tb.addSeparator()
            else:
                a = QAction(lbl, self); a.triggered.connect(fn); tb.addAction(a)

    def _build_statusbar(self):
        sb = QStatusBar()
        self.setStatusBar(sb)
        self.lbl_pos      = QLabel("Baris: 1 | Karakter: 0")
        self.lbl_encoding = QLabel("UTF-8 | Word Wrap: ON")
        sb.addWidget(self.lbl_pos)
        sb.addPermanentWidget(self.lbl_encoding)

    def _apply_qss(self):
        self.setStyleSheet("""
        QMainWindow { background: #f5f5f5; }

        /* ── Title bar window decorations: dark navy ── */
        /* (handled by OS, we set it via palette/window color) */

        /* ── MenuBar: dark navy #2e3353 ── */
        QMenuBar {
            background-color: #2e3353;
            color: #d8ddf0;
            font-family: "Segoe UI", "Arial", sans-serif;
            font-size: 13px;
            padding: 3px 0px;
        }
        QMenuBar::item {
            padding: 5px 16px;
            background: transparent;
        }
        QMenuBar::item:selected { background-color: #4a5380; }
        QMenuBar::item:pressed  { background-color: #3a4270; }

        QMenu {
            background-color: #2e3353;
            color: #d8ddf0;
            border: 1px solid #4a5380;
            font-size: 12px;
            padding: 4px 0;
        }
        QMenu::item { padding: 6px 30px 6px 16px; }
        QMenu::item:selected { background-color: #4a5380; }
        QMenu::separator { height: 1px; background: #4a5380; margin: 3px 8px; }

        /* ── Toolbar: light grey ── */
        QToolBar {
            background-color: #efefef;
            border: none;
            border-bottom: 1px solid #d5d5d5;
            padding: 4px 8px;
            spacing: 3px;
        }
        QToolBar::separator {
            width: 1px;
            background: #c5c5c5;
            margin: 2px 4px;
        }
        QToolBar QToolButton {
            background-color: #ffffff;
            color: #1a1a1a;
            border: 1px solid #cccccc;
            border-radius: 4px;
            padding: 4px 12px;
            font-family: "Segoe UI", "Arial", sans-serif;
            font-size: 12px;
            min-width: 36px;
        }
        QToolBar QToolButton:hover {
            background-color: #ddeeff;
            border-color: #88aadd;
        }
        QToolBar QToolButton:pressed {
            background-color: #bbccee;
            border-color: #5577bb;
        }

        /* ── Editor: white, monospace, bright blue selection ── */
        QTextEdit {
            background-color: #ffffff;
            color: #1e1e1e;
            border: none;
            font-family: "Courier New", "Consolas", monospace;
            font-size: 11pt;
            padding: 16px 20px;
            selection-background-color: #1a6dcc;
            selection-color: #ffffff;
        }

        /* ── Status bar: light grey ── */
        QStatusBar {
            background-color: #e8e8e8;
            color: #555555;
            font-family: "Segoe UI", "Arial", sans-serif;
            font-size: 11px;
            border-top: 1px solid #cccccc;
        }
        QStatusBar QLabel { color: #555555; padding: 2px 8px; }

        /* ── Scrollbars ── */
        QScrollBar:vertical {
            background: #f5f5f5; width: 10px; border-radius: 5px;
        }
        QScrollBar::handle:vertical {
            background: #c0c0c0; border-radius: 5px; min-height: 24px;
        }
        QScrollBar::handle:vertical:hover { background: #999; }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

        /* ── Dialogs ── */
        QDialog { background-color: #f7f7f7; }
        QDialog QLabel {
            font-family: "Segoe UI", sans-serif;
            font-size: 12px; color: #222; min-width: 60px;
        }
        QDialog QLineEdit {
            background: #fff; border: 1px solid #c0c0c0;
            border-radius: 4px; padding: 4px 8px; font-size: 12px;
        }
        QDialog QLineEdit:focus { border-color: #5588cc; }
        QDialog QPushButton {
            background-color: #4a6fa5; color: #fff; border: none;
            border-radius: 4px; padding: 5px 14px;
            font-size: 12px; min-width: 80px;
        }
        QDialog QPushButton:hover   { background-color: #3a5a90; }
        QDialog QPushButton:pressed { background-color: #2e3353; }

        QMessageBox { background-color: #f7f7f7; }
        QMessageBox QPushButton {
            background-color: #4a6fa5; color: #fff; border: none;
            border-radius: 4px; padding: 5px 18px; min-width: 70px;
        }
        QMessageBox QPushButton:hover { background-color: #3a5a90; }
        """)

    def _update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "dokumen.txt"
        star = " *" if self.is_modified else ""
        self.setWindowTitle(f"{name}{star} — Notepad")

    def _update_statusbar(self):
        chars = len(self.editor.toPlainText())
        line  = self.editor.textCursor().blockNumber() + 1
        wrap  = "ON" if self.word_wrap else "OFF"
        self.lbl_pos.setText(f"Baris: {line} | Karakter: {chars}")
        self.lbl_encoding.setText(f"UTF-8 | Word Wrap: {wrap}")

    def _on_text_changed(self):
        if not self.is_modified:
            self.is_modified = True
            self._update_title()
        self._update_statusbar()

    def _confirm_discard(self):
        if not self.is_modified:
            return True
        reply = QMessageBox.question(
            self, "Simpan Perubahan?",
            "Dokumen telah diubah.\nApakah Anda ingin menyimpan perubahan?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
        )
        if reply == QMessageBox.Save:
            return self.save_file()
        return reply == QMessageBox.Discard

    def new_file(self):
        if not self._confirm_discard(): return
        self.editor.clear()
        self.current_file = None
        self.is_modified  = False
        self._update_title(); self._update_statusbar()

    def open_file(self):
        if not self._confirm_discard(): return
        path, _ = QFileDialog.getOpenFileName(self, "Buka File", "", "Text Files (*.txt);;All Files (*.*)")
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.editor.setPlainText(f.read())
                self.current_file = path; self.is_modified = False; self._update_title()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Tidak bisa membuka file:\n{e}")

    def save_file(self):
        return self._write_file(self.current_file) if self.current_file else self.save_file_as()

    def save_file_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Simpan File", "", "Text Files (*.txt);;All Files (*.*)")
        return self._write_file(path) if path else False

    def _write_file(self, path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.toPlainText())
            self.current_file = path; self.is_modified = False; self._update_title(); return True
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Tidak bisa menyimpan:\n{e}"); return False

    def choose_font(self):
        font, ok = QFontDialog.getFont(self.editor.font(), self, "Pilih Font")
        if ok: self.editor.setFont(font)

    def toggle_word_wrap(self):
        self.word_wrap = self.act_wrap.isChecked()
        self.editor.setLineWrapMode(QTextEdit.WidgetWidth if self.word_wrap else QTextEdit.NoWrap)
        self._update_statusbar()

    def open_find_replace(self):
        FindReplaceDialog(self.editor, self).show()

    def show_about(self):
        QMessageBox.about(self, "About", "<h3>Notepad Clone v1.0</h3><p>Tugas 3 — Pemrograman Visual</p>")

    def closeEvent(self, event):
        event.accept() if self._confirm_discard() else event.ignore()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Notepad Clone")
    w = NotepadClone()
    w.show()
    sys.exit(app.exec_())