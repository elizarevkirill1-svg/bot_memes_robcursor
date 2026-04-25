import random
import sys
import os
from PySide6.QtCore import QTimer, Qt, QPoint
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction
from pet_widget import PetWidget
from meme_viewer import MemeViewer

class PetApp(PetWidget):
    def __init__(self):
        super().__init__()
        
        # Таймеры для AI питомца
        self.idle_timer = QTimer()
        self.idle_timer.timeout.connect(self.perform_random_action)
        self.idle_timer.start(5000)  # Каждые 5 секунд
        
        self.walk_timer = QTimer()
        self.walk_timer.timeout.connect(self.walk_around)
        
        self.grab_mouse_timer = QTimer()
        self.grab_mouse_timer.timeout.connect(self.update_mouse_grab)
        
        self.meme_timer = QTimer()
        self.meme_timer.timeout.connect(self.show_random_meme)
        
        # Состояния
        self.current_action = "idle"
        self.walk_direction = QPoint(1, 0)
        self.grab_steps = 0
        self.max_grab_steps = 50
        self.is_grabbing = False
        
        # Системный трей
        self.setup_system_tray()
        
        # Начальная анимация
        self.set_animation("idle")
        
    def setup_system_tray(self):
        """Настройка иконки в трее"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Создайте свою иконку для трея
        # self.tray_icon.setIcon(QIcon("pet_icon.png"))
        
        tray_menu = QMenu()
        
        action_walk = QAction("Гулять", self)
        action_walk.triggered.connect(self.start_walking)
        tray_menu.addAction(action_walk)
        
        action_meme = QAction("Показать мем", self)
        action_meme.triggered.connect(self.show_random_meme)
        tray_menu.addAction(action_meme)
        
        action_grab = QAction("Схватить мышь", self)
        action_grab.triggered.connect(self.start_grabbing_mouse)
        tray_menu.addAction(action_grab)
        
        tray_menu.addSeparator()
        
        action_quit = QAction("Выход", self)
        action_quit.triggered.connect(self.quit_app)
        tray_menu.addAction(action_quit)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
    def perform_random_action(self):
        """Случайное действие питомца"""
        if self.current_action != "idle":
            return
            
        action = random.choice(["walk", "meme", "grab", "idle"])
        
        if action == "walk":
            self.start_walking()
        elif action == "meme":
            self.show_random_meme()
        elif action == "grab":
            self.start_grabbing_mouse()
            
    def start_walking(self):
        """Начать ходьбу"""
        if self.current_action != "idle":
            return
            
        self.current_action = "walk"
        self.idle_timer.stop()
        
        # Случайное направление
        directions = [
            QPoint(1, 0), QPoint(-1, 0),
            QPoint(0, 1), QPoint(0, -1),
            QPoint(1, 1), QPoint(-1, -1)
        ]
        self.walk_direction = random.choice(directions)
        self.walk_steps = random.randint(20, 60)
        
        self.set_animation("walk", self.walk_direction.x() < 0)
        self.walk_timer.start(50)
        
    def walk_around(self):
        """Движение питомца"""
        screen = self.screen().geometry()
        current_pos = self.pos()
        
        # Обновление позиции
        new_x = current_pos.x() + self.walk_direction.x() * 5
        new_y = current_pos.y() + self.walk_direction.y() * 5
        
        # Проверка границ экрана
        if new_x < screen.left() or new_x > screen.right() - self.width():
            self.walk_direction.setX(-self.walk_direction.x())
            new_x = current_pos.x() + self.walk_direction.x() * 5
            
        if new_y < screen.top() or new_y > screen.bottom() - self.height():
            self.walk_direction.setY(-self.walk_direction.y())
            new_y = current_pos.y() + self.walk_direction.y() * 5
        
        self.move(new_x, new_y)
        
        # Обновление направления спрайта
        self.set_animation("walk", self.walk_direction.x() < 0)
        
        self.walk_steps -= 1
        if self.walk_steps <= 0:
            self.stop_walking()
            
    def stop_walking(self):
        """Остановка ходьбы"""
        self.walk_timer.stop()
        self.current_action = "idle"
        self.set_animation("idle")
        self.idle_timer.start(5000)
        
    def start_grabbing_mouse(self):
        """Начать захват мыши"""
        if self.current_action != "idle":
            return
            
        self.current_action = "grab"
        self.is_grabbing = True
        self.grab_steps = 0
        self.idle_timer.stop()
        
        self.set_animation("grab")
        self.grab_mouse_timer.start(50)
        
    def update_mouse_grab(self):
        """Обновление позиции мыши при захвате"""
        if not self.is_grabbing:
            return
            
        cursor_pos = QCursor.pos()
        pet_pos = self.pos()
        
        # Вычисляем направление к курсору
        dx = cursor_pos.x() - pet_pos.x()
        dy = cursor_pos.y() - pet_pos.y()
        
        # Нормализуем вектор
        distance = (dx**2 + dy**2)**0.5
        if distance > 0:
            dx = dx / distance * 8
            dy = dy / distance * 8
            
        # Плавное перемещение курсора
        new_cursor_x = cursor_pos.x() + dx
        new_cursor_y = cursor_pos.y() + dy
        
        # Перемещаем питомца к курсору
        pet_new_x = pet_pos.x() + dx * 0.5
        pet_new_y = pet_pos.y() + dy * 0.5
        
        # Проверка границ
        screen = self.screen().geometry()
        pet_new_x = max(screen.left(), min(pet_new_x, screen.right() - self.width()))
        pet_new_y = max(screen.top(), min(pet_new_y, screen.bottom() - self.height()))
        
        self.move(int(pet_new_x), int(pet_new_y))
        QCursor.setPos(int(new_cursor_x), int(new_cursor_y))
        
        self.grab_steps += 1
        if self.grab_steps >= self.max_grab_steps:
            self.stop_grabbing_mouse()
            
    def stop_grabbing_mouse(self):
        """Остановка захвата мыши"""
        self.grab_mouse_timer.stop()
        self.is_grabbing = False
        self.current_action = "idle"
        self.set_animation("idle")
        self.idle_timer.start(5000)
        
    def show_random_meme(self):
        """Показать случайный мем"""
        if self.current_action != "idle":
            return
            
        self.current_action = "showing_meme"
        meme_viewer = MemeViewer(self)
        meme_viewer.show()
        
        # Возвращаемся в idle через некоторое время
        QTimer.singleShot(3000, self.return_to_idle)
        
    def return_to_idle(self):
        """Вернуться в состояние покоя"""
        self.current_action = "idle"
        self.set_animation("idle")
        self.idle_timer.start(5000)
        
    def quit_app(self):
        """Закрытие приложения"""
        self.tray_icon.hide()
        sys.exit()
        
    def mousePressEvent(self, event):
        """Обработка клика по питомцу"""
        if event.button() == Qt.LeftButton:
            self.show_random_meme()
        elif event.button() == Qt.RightButton:
            self.start_grabbing_mouse()