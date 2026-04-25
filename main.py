import sys
from PySide6.QtWidgets import QApplication
from pet_app import PetApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    pet = PetApp()
    pet.show()
    
    sys.exit(app.exec())