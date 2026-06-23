"""
mediassist V2 启动入口
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from core.database import init_db, rebuild_kb_fts
from core.data_service import data_service
from ui.main_window import MainWindow


def main():
    # 初始化数据库
    init_db()

    # 预加载知识库并构建FTS5全文索引
    data_service.load_all()
    try:
        rebuild_kb_fts(
            data_service.diseases,
            data_service.medicines,
            data_service.symptoms
        )
    except Exception as e:
        print(f"FTS5 index build skipped: {e}")

    # 启动GUI
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
