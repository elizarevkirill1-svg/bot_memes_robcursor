import os
import random
from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QPixmap, QMovie, QImageReader, QTransform

class PetWidget(QLabel):
    def __init__(self):
        super().__init__()
        
        # Настройка окна
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground)
        
        # Загрузка анимаций
        self.animations = {}
        self.current_animation = None
        self.animation_timer = None
        self.animation_frame = 0
        self.current_anim_name = "idle"
        
        self.load_animations()
        
        # Настройка размера и начальной анимации
        self.setFixedSize(150, 150)  # Фиксированный размер
        
        if "idle" in self.animations:
            self.set_animation("idle")
        elif self.animations:
            # Если нет idle, используем первую доступную анимацию
            first_key = list(self.animations.keys())[0]
            self.set_animation(first_key)
        
        # Позиция по центру экрана
        screen = self.screen().geometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 2
        )
        
    def load_animations(self):
        """Загрузка анимаций из файлов"""
        animation_folders = {
            "idle": "animations/idle",
            "walk": "animations/walk", 
            "grab": "animations/grab"
        }
        
        for anim_name, folder in animation_folders.items():
            if os.path.exists(folder):
                # Пытаемся найти GIF
                gif_files = [f for f in os.listdir(folder) if f.lower().endswith('.gif')]
                if gif_files:
                    movie = QMovie(os.path.join(folder, gif_files[0]))
                    movie.setCacheMode(QMovie.CacheAll)
                    self.animations[anim_name] = movie
                else:
                    # Загружаем последовательность PNG кадров
                    png_files = sorted([f for f in os.listdir(folder) 
                                      if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
                    if png_files:
                        pixmaps = []
                        for file in png_files:
                            pixmap = QPixmap(os.path.join(folder, file))
                            if not pixmap.isNull():
                                # Масштабируем до размера виджета
                                scaled_pixmap = pixmap.scaled(
                                    150, 150, 
                                    Qt.KeepAspectRatio, 
                                    Qt.SmoothTransformation
                                )
                                pixmaps.append(scaled_pixmap)
                        if pixmaps:
                            self.animations[anim_name] = pixmaps
        
    def set_animation(self, animation_name, flip_horizontal=False):
        """Установка анимации"""
        if animation_name not in self.animations:
            print(f"Анимация '{animation_name}' не найдена")
            return
            
        # Останавливаем текущую анимацию
        if self.animation_timer and self.animation_timer.isActive():
            self.animation_timer.stop()
            
        if isinstance(self.current_animation, QMovie):
            self.current_animation.stop()
            self.clear()
        
        self.current_anim_name = animation_name
        animation = self.animations[animation_name]
        
        if isinstance(animation, QMovie):
            # GIF анимация
            self.current_animation = animation
            self.setMovie(animation)
            animation.start()
        elif isinstance(animation, list) and len(animation) > 0:
            # Анимация из последовательности кадров
            self.current_animation = animation
            self.animation_frame = 0
            
            # Показываем первый кадр
            self.update_frame(animation, flip_horizontal)
            
            # Запускаем таймер для анимации
            if not self.animation_timer:
                self.animation_timer = QTimer()
                self.animation_timer.timeout.connect(
                    lambda: self.update_frame(animation, flip_horizontal)
                )
            
            self.animation_timer.start(100)  # 10 FPS
        else:
            print(f"Неверный формат анимации для '{animation_name}'")
            
    def update_frame(self, frames, flip_horizontal):
        """Обновление кадра анимации"""
        if not frames or self.current_anim_name not in self.animations:
            return
            
        # Проверяем, что текущая анимация всё ещё актуальна
        if self.animations[self.current_anim_name] != frames:
            return
            
        pixmap = frames[self.animation_frame]
        self.animation_frame = (self.animation_frame + 1) % len(frames)
        
        if flip_horizontal:
            pixmap = pixmap.transformed(QTransform().scale(-1, 1))
            
        self.setPixmap(pixmap)
        
    def stop_current_animation(self):
        """Остановка текущей анимации"""
        if self.animation_timer and self.animation_timer.isActive():
            self.animation_timer.stop()
            
        if isinstance(self.current_animation, QMovie):
            self.current_animation.stop()
            self.clear()
            
    def sizeHint(self):
        """Предпочтительный размер виджета"""
        return QSize(150, 150)