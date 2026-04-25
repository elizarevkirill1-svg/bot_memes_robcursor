import os
import random
from PySide6.QtWidgets import QLabel, QApplication
from PySide6.QtCore import Qt, QTimer, QPoint
from PySide6.QtGui import QPixmap

class MemeViewer(QLabel):
    def __init__(self, pet_widget):
        super().__init__()
        
        self.pet_widget = pet_widget
        
        # Настройка окна
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Загрузка случайного мема
        meme_path = self.get_random_meme()
        if meme_path:
            pixmap = QPixmap(meme_path)
            scaled_pixmap = pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setPixmap(scaled_pixmap)
        else:
            # Если нет мемов, показываем текстовую шутку
            self.setText("🐱 Кот-программист съел все твои баги!")
            self.setStyleSheet("""
                background-color: white;
                border: 2px solid black;
                border-radius: 10px;
                padding: 20px;
                font-size: 16px;
                font-weight: bold;
            """)
        
        self.adjustSize()
        
        # Позиционирование рядом с питомцем
        pet_pos = pet_widget.pos()
        pet_size = pet_widget.size()
        
        meme_x = pet_pos.x() + pet_size.width()
        meme_y = pet_pos.y()
        
        screen = QApplication.primaryScreen().geometry()
        if meme_x + self.width() > screen.right():
            meme_x = pet_pos.x() - self.width()
        if meme_y + self.height() > screen.bottom():
            meme_y = screen.bottom() - self.height()
        
        self.move(meme_x, meme_y)
        
        # Автоматическое закрытие
        QTimer.singleShot(3000, self.close)
        
    def get_random_meme(self):
        """Получение случайного мема из папки"""
        meme_folder = "memes"
        if os.path.exists(meme_folder):
            meme_files = [f for f in os.listdir(meme_folder) 
                         if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
            if meme_files:
                return os.path.join(meme_folder, random.choice(meme_files))
        return None