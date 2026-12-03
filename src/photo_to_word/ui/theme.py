def application_stylesheet() -> str:
    return """
    QMainWindow, QWidget#appRoot { background: #F5F7FA; color: #1F2937; font-family: "Microsoft YaHei UI"; font-size: 14px; }
    QFrame#surfaceCard { background: #FFFFFF; border: 1px solid #E4E9F0; border-radius: 14px; }
    QLabel#appTitle { color: #172033; font-size: 22px; font-weight: 700; }
    QLabel#surfaceTitle { color: #172033; font-size: 15px; font-weight: 700; }
    QLabel#statusHint { color: #667085; font-size: 13px; }
    QLineEdit { background: #FFFFFF; border: 1px solid #D6DCE5; border-radius: 8px; padding: 7px; min-height: 20px; }
    QRadioButton, QCheckBox { spacing: 7px; min-height: 22px; }
    QPushButton#primaryActionButton { background: #2563EB; color: white; border: 0; border-radius: 9px; font-weight: 700; padding: 10px 24px; }
    QPushButton#primaryActionButton:disabled { background: #AFC8F8; }
    QPushButton#secondaryActionButton { background: white; color: #344054; border: 1px solid #CBD5E1; border-radius: 8px; padding: 8px 16px; }
    QProgressBar { border: 1px solid #D6DCE5; border-radius: 6px; text-align: center; }
    QProgressBar::chunk { background: #3B82F6; border-radius: 5px; }
    """
