"""Theme definitions for WiFi Security Analyzer."""

# ─── Color Palette ────────────────────────────────────────────────────────────
BG_DARKEST   = "#060B14"   # deepest background
BG_DARK      = "#0D1626"   # main background
BG_MID       = "#0F2037"   # card / panel background
BG_LIGHT     = "#162840"   # hover / highlight bg
BORDER       = "#1A3A5C"   # subtle borders
ACCENT_CYAN  = "#00D4FF"   # primary accent
ACCENT_GREEN = "#00FF9C"   # success / safe
ACCENT_RED   = "#FF3C5A"   # danger / threat
ACCENT_ORANGE= "#FF8C00"   # warning / moderate
ACCENT_PURPLE= "#A855F7"   # info / special
TEXT_PRIMARY = "#E2F0FF"   # main text
TEXT_SECONDARY="#7BA5CC"   # subdued text
TEXT_DIM     = "#3D6080"   # very dim text

SIDEBAR_WIDTH = 220

# ─── Main Stylesheet ──────────────────────────────────────────────────────────
MAIN_STYLE = f"""
/* ── Global ── */
QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_PRIMARY};
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 13px;
}}
QMainWindow {{
    background-color: {BG_DARKEST};
}}

/* ── Scroll bars ── */
QScrollBar:vertical {{
    background: {BG_DARKEST};
    width: 8px;
    margin: 0;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {ACCENT_CYAN};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background: {BG_DARKEST};
    height: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {BORDER};
    border-radius: 4px;
}}

/* ── Push Buttons ── */
QPushButton {{
    background-color: transparent;
    border: 1px solid {BORDER};
    color: {TEXT_PRIMARY};
    padding: 9px 22px;
    border-radius: 6px;
    font-family: 'Consolas';
    font-size: 13px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: {BG_LIGHT};
    border-color: {ACCENT_CYAN};
    color: {ACCENT_CYAN};
}}
QPushButton:pressed {{
    background-color: {ACCENT_CYAN}22;
}}

/* ── Inputs ── */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {BG_DARKEST};
    border: 1px solid {BORDER};
    color: {TEXT_PRIMARY};
    padding: 8px 12px;
    border-radius: 6px;
    font-family: 'Consolas';
    font-size: 13px;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {ACCENT_CYAN};
}}

/* ── Combo boxes ── */
QComboBox {{
    background-color: {BG_DARKEST};
    border: 1px solid {BORDER};
    color: {TEXT_PRIMARY};
    padding: 5px 10px;
    border-radius: 6px;
}}
QComboBox:hover {{
    border-color: {ACCENT_CYAN};
}}
QComboBox QAbstractItemView {{
    background-color: {BG_MID};
    border: 1px solid {BORDER};
    selection-background-color: {ACCENT_CYAN}33;
}}

/* ── Labels ── */
QLabel {{
    color: {TEXT_PRIMARY};
    background: transparent;
}}

/* ── GroupBox ── */
QGroupBox {{
    border: 1px solid {BORDER};
    border-radius: 8px;
    margin-top: 12px;
    padding: 10px;
    color: {TEXT_SECONDARY};
    font-weight: bold;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    color: {ACCENT_CYAN};
}}

/* ── Tables ── */
QTableWidget {{
    background-color: {BG_DARKEST};
    alternate-background-color: {BG_MID};
    border: 1px solid {BORDER};
    gridline-color: {BORDER};
    border-radius: 6px;
}}
QTableWidget::item {{
    padding: 7px 10px;
    font-size: 12px;
}}
QTableWidget::item:selected {{
    background-color: {ACCENT_CYAN}33;
    color: {ACCENT_CYAN};
}}
QHeaderView::section {{
    background-color: {BG_MID};
    color: {ACCENT_CYAN};
    border: none;
    border-bottom: 1px solid {BORDER};
    padding: 8px 12px;
    font-weight: bold;
    font-size: 12px;
}}

/* ── Progress bars ── */
QProgressBar {{
    background-color: {BG_DARKEST};
    border: 1px solid {BORDER};
    border-radius: 5px;
    text-align: center;
    color: transparent;
    height: 8px;
}}
QProgressBar::chunk {{
    border-radius: 5px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT_CYAN}, stop:1 {ACCENT_PURPLE});
}}

/* ── Sliders ── */
QSlider::groove:horizontal {{
    background: {BG_DARKEST};
    height: 6px;
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {ACCENT_CYAN};
    width: 14px;
    height: 14px;
    border-radius: 7px;
    margin: -4px 0;
}}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT_CYAN}, stop:1 {ACCENT_PURPLE});
    border-radius: 3px;
}}

/* ── ToolTips ── */
QToolTip {{
    background-color: {BG_MID};
    border: 1px solid {ACCENT_CYAN};
    color: {TEXT_PRIMARY};
    padding: 4px 8px;
    border-radius: 4px;
}}

/* ── CheckBox ── */
QCheckBox {{
    color: {TEXT_PRIMARY};
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1px solid {BORDER};
    border-radius: 4px;
    background: {BG_DARKEST};
}}
QCheckBox::indicator:checked {{
    background: {ACCENT_GREEN};
    border-color: {ACCENT_GREEN};
}}
"""

SIDEBAR_STYLE = f"""
QWidget#Sidebar {{
    background-color: {BG_DARKEST};
    border-right: 1px solid {BORDER};
}}
QPushButton#NavBtn {{
    background: transparent;
    border: none;
    border-left: 3px solid transparent;
    color: {TEXT_SECONDARY};
    text-align: left;
    padding: 13px 16px 13px 20px;
    font-size: 13px;
    border-radius: 0px;
}}
QPushButton#NavBtn:hover {{
    background: {BG_LIGHT};
    color: {TEXT_PRIMARY};
    border-left-color: {ACCENT_CYAN}88;
}}
QPushButton#NavBtn[active="true"] {{
    background: {BG_MID};
    color: {ACCENT_CYAN};
    border-left-color: {ACCENT_CYAN};
    font-weight: bold;
}}
"""

TERMINAL_STYLE = f"""
QPlainTextEdit#Terminal {{
    background-color: {BG_DARKEST};
    color: {ACCENT_GREEN};
    border: 1px solid {BORDER};
    border-radius: 6px;
    font-family: 'Consolas', monospace;
    font-size: 11px;
    padding: 8px;
}}
"""

CARD_STYLE = f"""
QFrame#Card {{
    background-color: {BG_MID};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
"""

DANGER_BTN = f"""
QPushButton {{
    background: transparent;
    border: 1px solid {ACCENT_RED};
    color: {ACCENT_RED};
    padding: 8px 20px;
    border-radius: 6px;
    font-weight: bold;
}}
QPushButton:hover {{
    background: {ACCENT_RED}22;
}}
QPushButton:pressed {{
    background: {ACCENT_RED}44;
}}
"""

SUCCESS_BTN = f"""
QPushButton {{
    background: transparent;
    border: 1px solid {ACCENT_GREEN};
    color: {ACCENT_GREEN};
    padding: 8px 20px;
    border-radius: 6px;
    font-weight: bold;
}}
QPushButton:hover {{
    background: {ACCENT_GREEN}22;
}}
"""

PRIMARY_BTN = f"""
QPushButton {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {ACCENT_CYAN}CC, stop:1 {ACCENT_PURPLE}CC);
    border: none;
    color: #000;
    padding: 10px 26px;
    border-radius: 6px;
    font-weight: bold;
    font-size: 13px;
}}
QPushButton:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {ACCENT_CYAN}, stop:1 {ACCENT_PURPLE});
}}
QPushButton:pressed {{
    opacity: 0.8;
}}
"""
