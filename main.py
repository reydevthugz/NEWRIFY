"""NEWRIFY entry point."""

import flet as ft

from app.routes.router import main

if __name__ == "__main__":
    print("Starting NEWRIFY...")
    print("Default admin credentials: username='admin', password='admin123'")
    print("Features: ML Models, Real-time News, Export, User Management, Dark Mode")
    ft.run(main)
