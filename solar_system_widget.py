import ctypes
from ctypes import wintypes
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import webbrowser

winreg = __import__("winreg") if sys.platform == "win32" else None
try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

from PyQt6.QtCore import Qt, QTimer, QPoint, QPointF, QRect, QRectF, pyqtSignal
from PyQt6.QtGui import (
    QAction, QActionGroup, QColor, QCursor, QFont, QFontMetrics,
    QGuiApplication, QIcon, QLinearGradient, QPainter, QPainterPath,
    QPen, QPixmap, QRadialGradient,
)
from PyQt6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QMenu, QPushButton, QSystemTrayIcon, QVBoxLayout, QWidget,
)

# ==============================================================================
#  Localization (Russian, Ukrainian, English, Spanish)
# ==============================================================================

LANGUAGES = [("ru", "Русский"), ("uk", "Українська"), ("en", "English"), ("es", "Español")]

TRANSLATIONS = {
    "ru": {
        "tray_tooltip": "Солнечная система HUD", "tray_center": "По центру экрана",
        "tray_dock": "Спрятать / Показать от края", "tray_top": "Поверх всех окон",
        "tray_pause": "Пауза орбит", "tray_events": "Космические явления",
        "tray_autostart": "Автозапуск Windows", "tray_lang": "Язык",
        "tray_open_cfg": "Открыть solar_config.json", "tray_reload": "Перезагрузить конфиг", "tray_exit": "Выход",
        "weekdays": ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"],
        "sec_suffix": "с", "on": "ВКЛ", "off": "ВЫКЛ", "battery": "Батарея",
        "save": "Сохранить", "cancel": "Отмена", "reset": "Сбросить", "not_set": "не задан",
        "planet_mercury": "Меркурий", "desc_mercury": "Терминал", "planet_venus": "Венера", "desc_venus": "Браузер",
        "planet_earth": "Земля", "desc_earth": "Проводник", "planet_mars": "Марс", "desc_mars": "Диспетчер задач",
        "planet_jupiter": "Юпитер", "desc_jupiter": "Медиа и громкость ПК", "planet_saturn": "Сатурн", "desc_saturn": "Инструменты Windows 11",
        "planet_uranus": "Уран", "desc_uranus": "Скриншот", "planet_neptune": "Нептун", "desc_neptune": "Питание и сессия ПК",
        "sun_title": "Солнце • Космический центр", "sun_hover_sub": "CPU {cpu:.0f}% • RAM {ram}% • Тяни или кликни",
        "sun_hover_loc": "{loc} ({utc}) • CPU {cpu:.0f}% • RAM {ram}%",
        "sun_hud_title": "Солнце • {date} • {wd}", "sun_dock_hide": "Спрятать в край экрана", "sun_dock_show": "Развернуть всю систему",
        "sun_pause": "Поставить орбиты на паузу", "sun_resume": "Возобновить орбиты", "sun_cfg": "Настроить solar_config.json", "sun_exit": "Выйти из программы",
        "hover_mars": "{label} • CPU {cpu:.0f}%", "hover_earth_loc": "{label} • {loc} ({utc}, {t})",
        "jup_title": "Юпитер • Аудио-центр", "jup_sub": "Управление звуком и медиа",
        "jup_play": "Пауза / Воспроизведение", "jup_next": "Следующий трек", "jup_prev": "Предыдущий трек",
        "jup_vup": "Громкость +", "jup_vdn": "Громкость −", "jup_mute": "Без звука (Mute)",
        "sat_title": "Сатурн • Система", "sat_sub": "Быстрые утилиты Windows 11",
        "sat_set": "Параметры Windows", "sat_clip": "Ножницы / Скриншот", "sat_calc": "Калькулятор", "sat_note": "Блокнот", "sat_cpl": "Панель управления",
        "nep_title": "Нептун • Сессия ПК", "nep_sub": "Питание и управление экраном",
        "nep_desk": "Свернуть окна (Рабочий стол)", "nep_lock": "Заблокировать ПК", "nep_sleep": "Спящий режим", "nep_dock": "Спрятать систему в край", "nep_exit": "Закрыть виджет",
        "pm_open": "Открыть планету", "pm_show": "Показать открытую планету", "pm_loc": "Выбрать местоположение",
        "pm_rename": "Изменить название", "pm_path": "Путь для открытия", "pm_view": "Вид внутри круга",
        "pm_reset": "Сбросить до изначальных", "pm_close": "Закрыть отдельную планету", "pm_sub_path": "Путь: {cmd}",
        "mode_btn": "Кнопка", "mode_cpu": "CPU %", "mode_ram": "RAM %",
        "dlg_name_title": "{planet} • Название", "dlg_name_sub": "Введите новое название для кнопки планеты:",
        "dlg_path_title": "{planet} • Путь / URL", "dlg_path_sub": "Укажите путь к .exe, ярлыку, папке или https://...",
        "presets_title": "{planet} • Путь открытия", "presets_sub": "Выберите готовый вариант или укажите свой",
        "pick_file": "Выбрать файл (.exe / ярлык)…", "pick_folder": "Выбрать папку…", "pick_manual": "Ввести путь или URL вручную…",
        "fd_file_title": "Выберите программу, ярлык или файл", "fd_file_filter": "Программы и ярлыки (*.exe *.lnk *.url *.bat *.cmd);;Все файлы (*.*)", "fd_dir_title": "Выберите папку для открытия",
        "graph_title": "{planet} • Вид круга", "graph_sub": "Что показывать при открытии планеты",
        "graph_btn": "Большая кнопка (без графика)", "graph_cpu": "Живой график CPU %", "graph_ram": "Живой график RAM %",
        "globe_title": "Земля • Выбор местоположения", "globe_hint": "Крутите 3D-шар мышью • Наведите на страну • Клик — флажок и часовой пояс",
        "globe_none": "Местоположение не выбрано — нажмите на любую страну на глобусе", "globe_sel": "📍 {name}   •   {utc}   •   Местное время: {time}",
        "pr_wt": "Терминал", "pr_exp": "Проводник", "pr_tm": "Диспетчер задач", "pr_set": "Параметры Win", "pr_clip": "Скриншот",
        "pr_calc": "Калькулятор", "pr_note": "Блокнот", "pr_cpl": "Панель управл.", "pr_dl": "Загрузки", "pr_bin": "Корзина",
        "pr_ggl": "Google", "pr_yt": "YouTube", "pr_stm": "Steam", "pr_spt": "Spotify",
    },
    "uk": {
        "tray_tooltip": "Сонячна система HUD", "tray_center": "По центру екрана",
        "tray_dock": "Сховати / Показати від краю", "tray_top": "Поверх усіх вікон",
        "tray_pause": "Пауза орбіт", "tray_events": "Космічні явища",
        "tray_autostart": "Автозапуск Windows", "tray_lang": "Мова",
        "tray_open_cfg": "Відкрити solar_config.json", "tray_reload": "Перезавантажити конфіг", "tray_exit": "Вихід",
        "weekdays": ["Понеділок", "Вівторок", "Середа", "Четвер", "П'ятниця", "Субота", "Неділя"],
        "sec_suffix": "с", "on": "УВІМК", "off": "ВИМК", "battery": "Батарея",
        "save": "Зберегти", "cancel": "Скасувати", "reset": "Скинути", "not_set": "не задано",
        "planet_mercury": "Меркурій", "desc_mercury": "Термінал", "planet_venus": "Венера", "desc_venus": "Браузер",
        "planet_earth": "Земля", "desc_earth": "Провідник", "planet_mars": "Марс", "desc_mars": "Диспетчер завдань",
        "planet_jupiter": "Юпітер", "desc_jupiter": "Медіа та гучність ПК", "planet_saturn": "Сатурн", "desc_saturn": "Інструменти Windows 11",
        "planet_uranus": "Уран", "desc_uranus": "Знімок екрана", "planet_neptune": "Нептун", "desc_neptune": "Живлення та сесія ПК",
        "sun_title": "Сонце • Космічний центр", "sun_hover_sub": "CPU {cpu:.0f}% • RAM {ram}% • Тягни або клікни",
        "sun_hover_loc": "{loc} ({utc}) • CPU {cpu:.0f}% • RAM {ram}%",
        "sun_hud_title": "Сонце • {date} • {wd}", "sun_dock_hide": "Сховати в край екрана", "sun_dock_show": "Розгорнути всю систему",
        "sun_pause": "Призупинити орбіти", "sun_resume": "Відновити орбіти", "sun_cfg": "Налаштувати solar_config.json", "sun_exit": "Вийти з програми",
        "hover_mars": "{label} • CPU {cpu:.0f}%", "hover_earth_loc": "{label} • {loc} ({utc}, {t})",
        "jup_title": "Юпітер • Аудіо-центр", "jup_sub": "Керування звуком та медіа",
        "jup_play": "Пауза / Відтворення", "jup_next": "Наступний трек", "jup_prev": "Попередній трек",
        "jup_vup": "Гучність +", "jup_vdn": "Гучність −", "jup_mute": "Без звуку (Mute)",
        "sat_title": "Сатурн • Система", "sat_sub": "Швидкі утиліти Windows 11",
        "sat_set": "Параметри Windows", "sat_clip": "Ножиці / Скріншот", "sat_calc": "Калькулятор", "sat_note": "Блокнот", "sat_cpl": "Панель керування",
        "nep_title": "Нептун • Сесія ПК", "nep_sub": "Живлення та керування екраном",
        "nep_desk": "Згорнути вікна (Робочий стіл)", "nep_lock": "Заблокувати ПК", "nep_sleep": "Сплячий режим", "nep_dock": "Сховати систему в край", "nep_exit": "Закрити віджет",
        "pm_open": "Відкрити планету", "pm_show": "Показати відкриту планету", "pm_loc": "Вибрати місцезнаходження",
        "pm_rename": "Змінити назву", "pm_path": "Шлях для відкриття", "pm_view": "Вигляд усередині кола",
        "pm_reset": "Скинути до початкових", "pm_close": "Закрити окрему планету", "pm_sub_path": "Шлях: {cmd}",
        "mode_btn": "Кнопка", "mode_cpu": "CPU %", "mode_ram": "RAM %",
        "dlg_name_title": "{planet} • Назва", "dlg_name_sub": "Введіть нову назву для кнопки планети:",
        "dlg_path_title": "{planet} • Шлях / URL", "dlg_path_sub": "Вкажіть шлях до .exe, ярлика, папки або https://...",
        "presets_title": "{planet} • Шлях відкриття", "presets_sub": "Виберіть готовий варіант або вкажіть свій",
        "pick_file": "Вибрати файл (.exe / ярлик)…", "pick_folder": "Вибрати папку…", "pick_manual": "Ввести шлях або URL вручну…",
        "fd_file_title": "Виберіть програму, ярлик або файл", "fd_file_filter": "Програми та ярлики (*.exe *.lnk *.url *.bat *.cmd);;Усі файли (*.*)", "fd_dir_title": "Виберіть папку для відкриття",
        "graph_title": "{planet} • Вигляд кола", "graph_sub": "Що показувати при відкритті планети",
        "graph_btn": "Велика кнопка (без графіка)", "graph_cpu": "Живий графік CPU %", "graph_ram": "Живий графік RAM %",
        "globe_title": "Земля • Вибір місцезнаходження", "globe_hint": "Крутіть 3D-кулю мишею • Наведіть на країну • Клік — прапорець і часовий пояс",
        "globe_none": "Місцезнаходження не вибрано — натисніть на будь-яку країну на глобусі", "globe_sel": "📍 {name}   •   {utc}   •   Місцевий час: {time}",
        "pr_wt": "Термінал", "pr_exp": "Провідник", "pr_tm": "Диспетчер завдань", "pr_set": "Параметри Win", "pr_clip": "Скріншот",
        "pr_calc": "Калькулятор", "pr_note": "Блокнот", "pr_cpl": "Панель керув.", "pr_dl": "Завантаження", "pr_bin": "Кошик",
        "pr_ggl": "Google", "pr_yt": "YouTube", "pr_stm": "Steam", "pr_spt": "Spotify",
    },
    "en": {
        "tray_tooltip": "Solar System Desktop HUD", "tray_center": "Center on screen",
        "tray_dock": "Dock / Undock from edge", "tray_top": "Always on top",
        "tray_pause": "Pause orbits", "tray_events": "Cosmic events",
        "tray_autostart": "Windows Autostart", "tray_lang": "Language",
        "tray_open_cfg": "Open solar_config.json", "tray_reload": "Reload config", "tray_exit": "Exit",
        "weekdays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "sec_suffix": "s", "on": "ON", "off": "OFF", "battery": "Battery",
        "save": "Save", "cancel": "Cancel", "reset": "Reset", "not_set": "not set",
        "planet_mercury": "Mercury", "desc_mercury": "Terminal", "planet_venus": "Venus", "desc_venus": "Browser",
        "planet_earth": "Earth", "desc_earth": "File Explorer", "planet_mars": "Mars", "desc_mars": "Task Manager",
        "planet_jupiter": "Jupiter", "desc_jupiter": "Media & Volume", "planet_saturn": "Saturn", "desc_saturn": "Windows 11 Tools",
        "planet_uranus": "Uranus", "desc_uranus": "Screenshot", "planet_neptune": "Neptune", "desc_neptune": "Power & Session",
        "sun_title": "Sun • Cosmic Hub", "sun_hover_sub": "CPU {cpu:.0f}% • RAM {ram}% • Drag or click",
        "sun_hover_loc": "{loc} ({utc}) • CPU {cpu:.0f}% • RAM {ram}%",
        "sun_hud_title": "Sun • {date} • {wd}", "sun_dock_hide": "Dock to screen edge", "sun_dock_show": "Expand full system",
        "sun_pause": "Pause orbits", "sun_resume": "Resume orbits", "sun_cfg": "Edit solar_config.json", "sun_exit": "Quit application",
        "hover_mars": "{label} • CPU {cpu:.0f}%", "hover_earth_loc": "{label} • {loc} ({utc}, {t})",
        "jup_title": "Jupiter • Audio Hub", "jup_sub": "Media & volume controls",
        "jup_play": "Play / Pause", "jup_next": "Next track", "jup_prev": "Previous track",
        "jup_vup": "Volume +", "jup_vdn": "Volume −", "jup_mute": "Mute audio",
        "sat_title": "Saturn • System", "sat_sub": "Quick Windows 11 utilities",
        "sat_set": "Windows Settings", "sat_clip": "Snipping Tool", "sat_calc": "Calculator", "sat_note": "Notepad", "sat_cpl": "Control Panel",
        "nep_title": "Neptune • PC Session", "nep_sub": "Power & desktop controls",
        "nep_desk": "Show Desktop (Win+D)", "nep_lock": "Lock PC", "nep_sleep": "Sleep Mode", "nep_dock": "Hide to screen edge", "nep_exit": "Close widget",
        "pm_open": "Open planet", "pm_show": "Focus open planet", "pm_loc": "Choose location",
        "pm_rename": "Rename button", "pm_path": "Launch path", "pm_view": "Inside view",
        "pm_reset": "Reset to defaults", "pm_close": "Close detached planet", "pm_sub_path": "Path: {cmd}",
        "mode_btn": "Button", "mode_cpu": "CPU %", "mode_ram": "RAM %",
        "dlg_name_title": "{planet} • Name", "dlg_name_sub": "Enter a new label for this planet button:",
        "dlg_path_title": "{planet} • Path / URL", "dlg_path_sub": "Enter path to .exe, shortcut, folder or https://...",
        "presets_title": "{planet} • Launch Path", "presets_sub": "Pick a preset or choose a custom path",
        "pick_file": "Browse file (.exe / shortcut)…", "pick_folder": "Browse folder…", "pick_manual": "Enter path or URL manually…",
        "fd_file_title": "Select program, shortcut or file", "fd_file_filter": "Programs & shortcuts (*.exe *.lnk *.url *.bat *.cmd);;All files (*.*)", "fd_dir_title": "Select folder to open",
        "graph_title": "{planet} • Sphere View", "graph_sub": "Choose what to display inside the detached planet",
        "graph_btn": "Big button (no graph)", "graph_cpu": "Live CPU % graph", "graph_ram": "Live RAM % graph",
        "globe_title": "Earth • Choose Location", "globe_hint": "Drag 3D globe • Hover a country • Click to pin flag & timezone",
        "globe_none": "No location selected — click any country on the globe", "globe_sel": "📍 {name}   •   {utc}   •   Local time: {time}",
        "pr_wt": "Terminal", "pr_exp": "Explorer", "pr_tm": "Task Manager", "pr_set": "Win Settings", "pr_clip": "Screenshot",
        "pr_calc": "Calculator", "pr_note": "Notepad", "pr_cpl": "Control Panel", "pr_dl": "Downloads", "pr_bin": "Recycle Bin",
        "pr_ggl": "Google", "pr_yt": "YouTube", "pr_stm": "Steam", "pr_spt": "Spotify",
    },
    "es": {
        "tray_tooltip": "Sistema Solar HUD", "tray_center": "Centrar en pantalla",
        "tray_dock": "Ocultar / Mostrar del borde", "tray_top": "Siempre visible",
        "tray_pause": "Pausar órbitas", "tray_events": "Eventos cósmicos",
        "tray_autostart": "Inicio con Windows", "tray_lang": "Idioma",
        "tray_open_cfg": "Abrir solar_config.json", "tray_reload": "Recargar config", "tray_exit": "Salir",
        "weekdays": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
        "sec_suffix": "s", "on": "SÍ", "off": "NO", "battery": "Batería",
        "save": "Guardar", "cancel": "Cancelar", "reset": "Restablecer", "not_set": "sin definir",
        "planet_mercury": "Mercurio", "desc_mercury": "Terminal", "planet_venus": "Venus", "desc_venus": "Navegador",
        "planet_earth": "Tierra", "desc_earth": "Explorador", "planet_mars": "Marte", "desc_mars": "Admin. de tareas",
        "planet_jupiter": "Júpiter", "desc_jupiter": "Media y volumen", "planet_saturn": "Saturno", "desc_saturn": "Herramientas Win 11",
        "planet_uranus": "Urano", "desc_uranus": "Captura", "planet_neptune": "Neptuno", "desc_neptune": "Energía y sesión",
        "sun_title": "Sol • Centro Cósmico", "sun_hover_sub": "CPU {cpu:.0f}% • RAM {ram}% • Arrastra o haz clic",
        "sun_hover_loc": "{loc} ({utc}) • CPU {cpu:.0f}% • RAM {ram}%",
        "sun_hud_title": "Sol • {date} • {wd}", "sun_dock_hide": "Ocultar en el borde", "sun_dock_show": "Expandir todo el sistema",
        "sun_pause": "Pausar órbitas", "sun_resume": "Reanudar órbitas", "sun_cfg": "Editar solar_config.json", "sun_exit": "Salir del programa",
        "hover_mars": "{label} • CPU {cpu:.0f}%", "hover_earth_loc": "{label} • {loc} ({utc}, {t})",
        "jup_title": "Júpiter • Audio", "jup_sub": "Control multimedia y volumen",
        "jup_play": "Reproducir / Pausar", "jup_next": "Siguiente pista", "jup_prev": "Pista anterior",
        "jup_vup": "Volumen +", "jup_vdn": "Volumen −", "jup_mute": "Silenciar (Mute)",
        "sat_title": "Saturno • Sistema", "sat_sub": "Utilidades rápidas de Windows 11",
        "sat_set": "Configuración Win", "sat_clip": "Recortes / Captura", "sat_calc": "Calculadora", "sat_note": "Bloc de notas", "sat_cpl": "Panel de control",
        "nep_title": "Neptuno • Sesión PC", "nep_sub": "Energía y control de pantalla",
        "nep_desk": "Mostrar escritorio (Win+D)", "nep_lock": "Bloquear PC", "nep_sleep": "Modo suspensión", "nep_dock": "Ocultar en el borde", "nep_exit": "Cerrar widget",
        "pm_open": "Abrir planeta", "pm_show": "Mostrar planeta abierto", "pm_loc": "Elegir ubicación",
        "pm_rename": "Cambiar nombre", "pm_path": "Ruta de apertura", "pm_view": "Vista interior",
        "pm_reset": "Restablecer valores", "pm_close": "Cerrar planeta suelto", "pm_sub_path": "Ruta: {cmd}",
        "mode_btn": "Botón", "mode_cpu": "CPU %", "mode_ram": "RAM %",
        "dlg_name_title": "{planet} • Nombre", "dlg_name_sub": "Escribe un nuevo nombre para el botón del planeta:",
        "dlg_path_title": "{planet} • Ruta / URL", "dlg_path_sub": "Indica ruta a .exe, acceso directo, carpeta o https://...",
        "presets_title": "{planet} • Ruta de apertura", "presets_sub": "Elige una opción o indica tu ruta",
        "pick_file": "Elegir archivo (.exe / acceso)…", "pick_folder": "Elegir carpeta…", "pick_manual": "Introducir ruta o URL manual…",
        "fd_file_title": "Seleccionar programa, acceso directo o archivo", "fd_file_filter": "Programas y accesos (*.exe *.lnk *.url *.bat *.cmd);;Todos (*.*)", "fd_dir_title": "Seleccionar carpeta",
        "graph_title": "{planet} • Vista interior", "graph_sub": "Qué mostrar al abrir el planeta",
        "graph_btn": "Botón grande (sin gráfico)", "graph_cpu": "Gráfico en vivo CPU %", "graph_ram": "Gráfico en vivo RAM %",
        "globe_title": "Tierra • Elegir ubicación", "globe_hint": "Gira el globo 3D • Pasa sobre un país • Clic para poner bandera y zona horaria",
        "globe_none": "Sin ubicación — haz clic en cualquier país del globo", "globe_sel": "📍 {name}   •   {utc}   •   Hora local: {time}",
        "pr_wt": "Terminal", "pr_exp": "Explorador", "pr_tm": "Admin. tareas", "pr_set": "Config. Win", "pr_clip": "Captura",
        "pr_calc": "Calculadora", "pr_note": "Bloc notas", "pr_cpl": "Panel control", "pr_dl": "Descargas", "pr_bin": "Papelera",
        "pr_ggl": "Google", "pr_yt": "YouTube", "pr_stm": "Steam", "pr_spt": "Spotify",
    },
}


def tr(lang: str, key: str, **kwargs) -> str:
    val = TRANSLATIONS.get(lang, TRANSLATIONS["ru"]).get(key, TRANSLATIONS["ru"].get(key, key))
    if kwargs and isinstance(val, str):
        try: return val.format(**kwargs)
        except Exception: return val
    return val


def is_default_planet_label(pid: str, current_label: str) -> bool:
    """Checks whether the label matches one of the built-in localized defaults."""
    return (not current_label) or any(current_label == tbl.get(f"desc_{pid}") for tbl in TRANSLATIONS.values())


COUNTRY_NAMES = {
    "alaska": ("Аляска (США)", "Аляска (США)", "Alaska (USA)", "Alaska (EE. UU.)"),
    "canada": ("Канада", "Канада", "Canada", "Canadá"), "greenland": ("Гренландия", "Гренландія", "Greenland", "Groenlandia"),
    "usa": ("США", "США", "United States", "Estados Unidos"), "mexico": ("Мексика", "Мексика", "Mexico", "México"),
    "cuba": ("Куба", "Куба", "Cuba", "Cuba"), "central_am": ("Центральная Америка", "Центральна Америка", "Central America", "América Central"),
    "colombia": ("Колумбия", "Колумбія", "Colombia", "Colombia"), "venezuela": ("Венесуэла", "Венесуела", "Venezuela", "Venezuela"),
    "guyanas": ("Гайана и Суринам", "Гаяна і Суринам", "Guyana & Suriname", "Guyana y Surinam"), "ecuador": ("Эквадор", "Еквадор", "Ecuador", "Ecuador"),
    "peru": ("Перу", "Перу", "Peru", "Perú"), "brazil": ("Бразилия", "Бразилія", "Brazil", "Brasil"),
    "bolivia": ("Боливия", "Болівія", "Bolivia", "Bolivia"), "paraguay": ("Парагвай", "Парагвай", "Paraguay", "Paraguay"),
    "uruguay": ("Уругвай", "Уругвай", "Uruguay", "Uruguay"), "argentina": ("Аргентина", "Аргентина", "Argentina", "Argentina"),
    "chile": ("Чили", "Чилі", "Chile", "Chile"), "iceland": ("Исландия", "Ісландія", "Iceland", "Islandia"),
    "ireland": ("Ирландия", "Ірландія", "Ireland", "Irlanda"), "uk": ("Великобритания", "Велика Британія", "United Kingdom", "Reino Unido"),
    "portugal": ("Португалия", "Португалія", "Portugal", "Portugal"), "spain": ("Испания", "Іспанія", "Spain", "España"),
    "france": ("Франция", "Франція", "France", "Francia"), "benelux": ("Бенилюкс", "Бенілюкс", "Benelux", "Benelux"),
    "switzerland": ("Швейцария", "Швейцарія", "Switzerland", "Suiza"), "italy": ("Италия", "Італія", "Italy", "Italia"),
    "germany": ("Германия", "Німеччина", "Germany", "Alemania"), "denmark": ("Дания", "Данія", "Denmark", "Dinamarca"),
    "norway": ("Норвегия", "Норвегія", "Norway", "Noruega"), "sweden": ("Швеция", "Швеція", "Sweden", "Suecia"),
    "finland": ("Финляндия", "Фінляндія", "Finland", "Finlandia"), "austria": ("Австрия", "Австрія", "Austria", "Austria"),
    "czechia": ("Чехия", "Чехія", "Czechia", "Chequia"), "poland": ("Польша", "Польща", "Poland", "Polonia"),
    "slovakia": ("Словакия", "Словаччина", "Slovakia", "Eslovaquia"), "hungary": ("Венгрия", "Угорщина", "Hungary", "Hungría"),
    "baltics": ("Балтия", "Балтія", "Baltic States", "Países Bálticos"), "belarus": ("Беларусь", "Білорусь", "Belarus", "Bielorrusia"),
    "ukraine": ("Украина", "Україна", "Ukraine", "Ucrania"), "moldova": ("Молдова", "Молдова", "Moldova", "Moldavia"),
    "romania": ("Румыния", "Румунія", "Romania", "Rumanía"), "bulgaria": ("Болгария", "Болгарія", "Bulgaria", "Bulgaria"),
    "greece": ("Греция", "Греція", "Greece", "Grecia"), "balkans": ("Балканы", "Балкани", "Balkans", "Balcanes"),
    "morocco": ("Марокко", "Марокко", "Morocco", "Marruecos"), "algeria": ("Алжир", "Алжир", "Algeria", "Argelia"),
    "tunisia": ("Тунис", "Туніс", "Tunisia", "Túnez"), "libya": ("Ливия", "Лівія", "Libya", "Libia"),
    "egypt": ("Египет", "Єгипет", "Egypt", "Egipto"), "mauritania": ("Мавритания и Сенегал", "Мавританія і Сенегал", "Mauritania & Senegal", "Mauritania y Senegal"),
    "mali": ("Мали", "Малі", "Mali", "Malí"), "niger": ("Нигер", "Нігер", "Niger", "Níger"),
    "chad": ("Чад", "Чад", "Chad", "Chad"), "sudan": ("Судан", "Судан", "Sudan", "Sudán"),
    "ssudan": ("Южный Судан", "Південний Судан", "South Sudan", "Sudán del Sur"), "ethiopia": ("Эфиопия", "Ефіопія", "Ethiopia", "Etiopía"),
    "somalia": ("Сомали", "Сомалі", "Somalia", "Somalia"), "west_africa": ("Западная Африка", "Західна Африка", "West Africa", "África Occidental"),
    "central_africa": ("Центральная Африка", "Центральна Африка", "Central Africa", "África Central"), "kenya": ("Кения", "Кенія", "Kenya", "Kenia"),
    "tanzania": ("Танзания", "Танзанія", "Tanzania", "Tanzania"), "angola": ("Ангола", "Ангола", "Angola", "Angola"),
    "zambia_zim": ("Замбия и Зимбабве", "Замбія і Зімбабве", "Zambia & Zimbabwe", "Zambia y Zimbabue"), "mozambique": ("Мозамбик", "Мозамбік", "Mozambique", "Mozambique"),
    "namibia": ("Намибия", "Намібія", "Namibia", "Namibia"), "botswana": ("Ботсвана", "Ботсвана", "Botswana", "Botsuana"),
    "south_africa": ("ЮАР", "ПАР", "South Africa", "Sudáfrica"), "madagascar": ("Мадагаскар", "Мадагаскар", "Madagascar", "Madagascar"),
    "turkey": ("Турция", "Туреччина", "Turkey", "Turquía"), "levant": ("Ближний Восток", "Близький Схід", "Middle East", "Oriente Medio"),
    "saudi": ("Саудовская Аравия", "Саудівська Аравія", "Saudi Arabia", "Arabia Saudita"), "yemen_oman": ("Йемен и Оман", "Ємен і Оман", "Yemen & Oman", "Yemen y Omán"),
    "iran": ("Иран", "Іран", "Iran", "Irán"), "afghanistan": ("Афганистан", "Афганістан", "Afghanistan", "Afganistán"),
    "pakistan": ("Пакистан", "Пакистан", "Pakistan", "Pakistán"), "kazakhstan": ("Казахстан", "Казахстан", "Kazakhstan", "Kazajistán"),
    "central_asia": ("Средняя Азия", "Середня Азія", "Central Asia", "Asia Central"), "russia": ("Россия", "Росія", "Russia", "Rusia"),
    "mongolia": ("Монголия", "Монголія", "Mongolia", "Mongolia"), "china": ("Китай", "Китай", "China", "China"),
    "india": ("Индия", "Індія", "India", "India"), "se_asia": ("Юго-Восточная Азия", "Південно-Східна Азія", "Southeast Asia", "Sudeste Asiático"),
    "skorea": ("Южная Корея", "Південна Корея", "South Korea", "Corea del Sur"), "nkorea": ("КНДР", "КНДР", "North Korea", "Corea del Norte"),
    "japan": ("Япония", "Японія", "Japan", "Japón"), "philippines": ("Филиппины", "Філіппіни", "Philippines", "Filipinas"),
    "indonesia": ("Индонезия", "Індонезія", "Indonesia", "Indonesia"), "png": ("Папуа — Новая Гвинея", "Папуа — Нова Гвінея", "Papua New Guinea", "Papúa Nueva Guinea"),
    "australia": ("Австралия", "Австралія", "Australia", "Australia"), "new_zealand": ("Новая Зеландия", "Нова Зеландія", "New Zealand", "Nueva Zelanda"),
    "antarctica": ("Антарктида", "Антарктида", "Antarctica", "Antártida"),
}


def country_name(cid: str, lang: str, fallback: str = "") -> str:
    tup = COUNTRY_NAMES.get(cid)
    return tup[{"ru": 0, "uk": 1, "en": 2, "es": 3}.get(lang, 0)] if tup else fallback


# ==============================================================================
#  Windows 11 Autostart, Click-Through Toggle & Win32 API Helpers
# ==============================================================================

APP_RUN_NAME = "SolarSystemHUD"
REG_RUN_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
REG_APPROVED_PATH = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"


def get_autostart_command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    py_exe = Path(sys.executable)
    pyw_exe = py_exe.with_name("pythonw.exe")
    return f'"{pyw_exe if pyw_exe.exists() else py_exe}" "{Path(__file__).resolve()}"'


def is_autostart_enabled() -> bool:
    if sys.platform != "win32" or winreg is None: return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, APP_RUN_NAME)
    except OSError:
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_APPROVED_PATH, 0, winreg.KEY_READ) as key:
            data, _ = winreg.QueryValueEx(key, APP_RUN_NAME)
            if isinstance(data, (bytes, bytearray)) and len(data) >= 1:
                return (data[0] & 1) == 0
    except OSError:
        return True
    return True


def set_autostart(enabled: bool):
    if sys.platform != "win32" or winreg is None: return
    try:
        if enabled:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH) as key:
                winreg.SetValueEx(key, APP_RUN_NAME, 0, winreg.REG_SZ, get_autostart_command())
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_APPROVED_PATH) as key:
                winreg.SetValueEx(key, APP_RUN_NAME, 0, winreg.REG_BINARY, b"\x02" + b"\x00" * 11)
        else:
            for reg_path in (REG_RUN_PATH, REG_APPROVED_PATH):
                try:
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE) as key:
                        winreg.DeleteValue(key, APP_RUN_NAME)
                except FileNotFoundError:
                    pass
    except OSError:
        pass


def set_win32_click_through(widget: QWidget, transparent: bool):
    """Toggles WS_EX_TRANSPARENT without recreating or flickering the window."""
    if sys.platform != "win32": return
    try:
        hwnd = int(widget.winId())
        GWL_EXSTYLE, WS_EX_TRANSPARENT = -20, 0x00000020
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        new_style = (style | WS_EX_TRANSPARENT) if transparent else (style & ~WS_EX_TRANSPARENT)
        if new_style != style:
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_style)
    except Exception:
        pass


class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD), ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64), ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64), ("sullAvailExtendedVirtual", ctypes.c_uint64),
    ]


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_ubyte), ("BatteryFlag", ctypes.c_ubyte), ("BatteryLifePercent", ctypes.c_ubyte),
        ("SystemStatusFlag", ctypes.c_ubyte), ("BatteryLifeTime", wintypes.DWORD), ("BatteryFullLifeTime", wintypes.DWORD),
    ]


class SystemMonitor:
    def __init__(self):
        self._prev_idle = self._prev_kernel = self._prev_user = 0
        self.cpu_percent, self.ram_percent, self.ram_used_gb, self.ram_total_gb = 0.0, 0, 0.0, 0.0
        self.battery_percent, self.battery_charging = None, False
        self.cpu_history, self.ram_history = [0.0] * 32, [0.0] * 32
        self.update()

    def update(self):
        if sys.platform != "win32": return
        try:
            idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
            if ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
                iv = (idle.dwHighDateTime << 32) | idle.dwLowDateTime
                kv = (kernel.dwHighDateTime << 32) | kernel.dwLowDateTime
                uv = (user.dwHighDateTime << 32) | user.dwLowDateTime
                if self._prev_kernel or self._prev_user:
                    total = (kv - self._prev_kernel) + (uv - self._prev_user)
                    if total > 0: self.cpu_percent = max(0.0, min(100.0, (total - (iv - self._prev_idle)) * 100.0 / total))
                self._prev_idle, self._prev_kernel, self._prev_user = iv, kv, uv
        except Exception: pass
        try:
            mem = MEMORYSTATUSEX(); mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
                self.ram_percent, self.ram_total_gb = int(mem.dwMemoryLoad), mem.ullTotalPhys / (1024 ** 3)
                self.ram_used_gb = (mem.ullTotalPhys - mem.ullAvailPhys) / (1024 ** 3)
        except Exception: pass
        try:
            pwr = SYSTEM_POWER_STATUS()
            if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(pwr)):
                if pwr.BatteryLifePercent <= 100 and (pwr.BatteryFlag & 128) == 0:
                    self.battery_percent, self.battery_charging = int(pwr.BatteryLifePercent), pwr.ACLineStatus == 1
                else: self.battery_percent = None
        except Exception: pass
        self.cpu_history = (self.cpu_history + [self.cpu_percent])[-36:]
        self.ram_history = (self.ram_history + [float(self.ram_percent)])[-36:]


def send_vk(vk_code: int):
    if sys.platform == "win32":
        ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0); ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)


def win_launch(target: str):
    """Launches executables, .lnk/.url shortcuts, folders, shell: targets, and URLs reliably on Windows 11."""
    if not target: return
    exp = os.path.expandvars(target.strip().strip('"'))
    if not exp: return

    # Auto-prepend https:// if user entered a bare domain (e.g. youtube.com or www.google.com)
    if (
        "." in exp and " " not in exp and "://" not in exp
        and "\\" not in exp and "/" not in exp
        and not exp.startswith(("ms-", "shell:"))
        and not os.path.exists(exp)
        and not exp.lower().endswith((".exe", ".bat", ".cmd", ".lnk", ".url", ".py", ".txt"))
    ):
        exp = "https://" + exp
    elif "/" in exp and "://" not in exp and "\\" not in exp and not os.path.exists(exp) and "." in exp.split("/")[0]:
        exp = "https://" + exp

    try:
        if exp.startswith(("http://", "https://")):
            webbrowser.open(exp)
        elif exp.startswith(("ms-", "steam:", "spotify:", "tg:", "discord:")):
            os.startfile(exp)
        elif exp.startswith("shell:"):
            subprocess.Popen(["explorer.exe", exp])
        elif exp in ("wt.exe", "terminal"):
            try: subprocess.Popen(["wt.exe"])
            except FileNotFoundError: subprocess.Popen(["powershell.exe"])
        else:
            os.startfile(exp)
    except Exception:
        try:
            if sys.platform == "win32":
                ctypes.windll.shell32.ShellExecuteW(None, "open", exp, None, None, 1)
            else:
                subprocess.Popen(exp, shell=True)
        except Exception:
            pass


def show_desktop_toggle():
    if sys.platform == "win32":
        for k, fl in ((0x5B, 0), (0x44, 0), (0x44, 2), (0x5B, 2)):
            ctypes.windll.user32.keybd_event(k, 0, fl, 0)


def get_tz_datetime(tz_name: str | None = None, fallback_offset: float = 0.0) -> tuple[datetime, str]:
    """Returns (datetime, 'UTC+X') for the given timezone or local PC time if tz_name is None."""
    if not tz_name:
        dt_now = datetime.now().astimezone()
    else:
        dt_now = None
        if ZoneInfo is not None:
            try: dt_now = datetime.now(ZoneInfo(tz_name))
            except Exception: dt_now = None
        if dt_now is None:
            dt_now = datetime.now(timezone(timedelta(hours=fallback_offset)))

    off_sec = dt_now.utcoffset().total_seconds() if dt_now.utcoffset() else 0.0
    off_h = off_sec / 3600.0
    if abs(off_h - round(off_h)) < 0.01:
        hi = int(round(off_h)); utc_str = f"UTC+{hi}" if hi >= 0 else f"UTC{hi}"
    else:
        sign, ah = ("+" if off_h >= 0 else "-"), abs(off_h)
        utc_str = f"UTC{sign}{int(ah)}:{int(round((ah - int(ah)) * 60)):02d}"
    return dt_now, utc_str


def format_tz_info(tz_name: str, fallback_offset: float) -> tuple[str, str]:
    dt_now, utc_str = get_tz_datetime(tz_name, fallback_offset)
    return utc_str, dt_now.strftime("%H:%M")

if getattr(sys, "frozen", False):
    _CFG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "SolarSystemHUD"
    _CFG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH = _CFG_DIR / "solar_config.json"
else:
    CONFIG_PATH = Path(__file__).resolve().parent / "solar_config.json"

SINGLE_BUTTON_PLANETS = ("mercury", "venus", "earth", "mars", "uranus")
DEFAULT_ACTIONS = {
    "mercury": {"label": "Терминал", "cmd": "wt.exe", "graph": "none"},
    "venus":   {"label": "Браузер", "cmd": "https://www.google.com", "graph": "none"},
    "earth":   {"label": "Проводник", "cmd": "explorer.exe", "graph": "none"},
    "mars":    {"label": "Диспетчер задач", "cmd": "taskmgr.exe", "graph": "cpu"},
    "uranus":  {"label": "Скриншот", "cmd": "ms-screenclip:", "graph": "none"},
}
PATH_PRESETS = [
    ("pr_wt", "wt.exe", "WT"), ("pr_exp", "explorer.exe", "FILE"), ("pr_tm", "taskmgr.exe", "SYS"),
    ("pr_set", "ms-settings:", "SET"), ("pr_clip", "ms-screenclip:", "CLIP"), ("pr_calc", "calc.exe", "CALC"),
    ("pr_note", "notepad.exe", "NOTE"), ("pr_cpl", "control.exe", "CPL"), ("pr_dl", "shell:Downloads", "DIR"),
    ("pr_bin", "shell:RecycleBinFolder", "BIN"), ("pr_ggl", "https://www.google.com", "WEB"),
    ("pr_yt", "https://www.youtube.com", "YT"), ("pr_stm", "steam://open/main", "APP"), ("pr_spt", "spotify:", "MUS"),
]
DEFAULT_CONFIG = {
    "language": "ru", "autostart_initialized": False, "always_on_top": True,
    "use_24h": True, "show_seconds": False, "orbit_speed": 1.0, "paused": False,
    "cosmic_events": True, "docked": False, "dock_edge": None, "dock_screen_index": 0,
    "sun_pos": None, "earth_location": None, "actions": DEFAULT_ACTIONS,
}


def load_config() -> dict:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            for k, v in data.items():
                if k == "actions" and isinstance(v, dict):
                    for pid, pcfg in v.items():
                        if pid in cfg["actions"] and isinstance(pcfg, dict): cfg["actions"][pid].update(pcfg)
                        else: cfg["actions"][pid] = pcfg
                else: cfg[k] = v
        except Exception: pass
    else: save_config(cfg)
    if cfg.get("language") not in TRANSLATIONS: cfg["language"] = "ru"
    return cfg


def save_config(cfg: dict):
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception: pass


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 + 2.70158 * ((t - 1.0) ** 3) + 1.70158 * ((t - 1.0) ** 2)


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


_GLOW_SPRITE_CACHE = {}


def get_glow_sprite(color: QColor) -> QPixmap:
    """Returns a cached 64x64 soft radial glow QPixmap to avoid per-frame QRadialGradient overhead."""
    key = color.rgb() & 0xFFFFFF
    pm = _GLOW_SPRITE_CACHE.get(key)
    if pm is None:
        pm = QPixmap(64, 64)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QRadialGradient(32, 32, 32)
        c0 = QColor(color); c0.setAlpha(255)
        c1 = QColor(color); c1.setAlpha(105)
        c2 = QColor(color); c2.setAlpha(0)
        g.setColorAt(0.0, c0); g.setColorAt(0.45, c1); g.setColorAt(1.0, c2)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(g); p.drawEllipse(0, 0, 64, 64)
        p.end()
        _GLOW_SPRITE_CACHE[key] = pm
    return pm


def draw_fast_curved_trail(painter: QPainter, pts: list, max_len: float, head_r: float, color: QColor, alpha_max: int, light_scale: float = 0.0):
    """High-FPS curved luminous trail using polyline paths and a cached QPixmap light aura."""
    if len(pts) < 2 or max_len <= 1.0 or alpha_max <= 1:
        return
    sampled, acc = [pts[0]], 0.0
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.01:
            continue
        if acc + seg >= max_len:
            frac = (max_len - acc) / seg
            sampled.append((x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac))
            break
        sampled.append((x1, y1))
        acc += seg

    n = len(sampled)
    if n < 2:
        return

    painter.save()
    if light_scale > 0.0:
        mid = sampled[n // 2]
        lr = max_len * 0.65 + head_r * light_scale
        sprite = get_glow_sprite(color)
        painter.setOpacity((alpha_max / 255.0) * 0.36)
        painter.drawPixmap(QRectF(mid[0] - lr, mid[1] - lr, lr * 2.0, lr * 2.0), sprite, QRectF(0, 0, 64, 64))

    bands = 5
    for b in range(bands - 1, -1, -1):
        i0 = int((b / bands) * (n - 1))
        i1 = int(((b + 1) / bands) * (n - 1))
        if i1 <= i0:
            continue
        frac = 1.0 - (b / bands)
        path = QPainterPath()
        path.moveTo(sampled[i0][0], sampled[i0][1])
        for k in range(i0 + 1, i1 + 1):
            path.lineTo(sampled[k][0], sampled[k][1])

        w_outer = max(1.4, head_r * 2.2 * frac)
        c_out = QColor(color); c_out.setAlpha(int(alpha_max * 0.42 * (frac ** 1.3)))
        painter.setOpacity(1.0)
        painter.setPen(QPen(c_out, w_outer, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        w_core = max(0.8, head_r * 0.95 * frac)
        c_core = QColor(color).lighter(125); c_core.setAlpha(int(alpha_max * 0.85 * (frac ** 1.2)))
        painter.setPen(QPen(c_core, w_core, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPath(path)

    painter.restore()


# ==============================================================================
#  Vector World Map & 3D Earth Globe Widget
# ==============================================================================

RAW_WORLD_COUNTRIES = [
    ("alaska", "America/Anchorage", -9, [[(-168, 66), (-162, 70), (-141, 70), (-141, 60), (-131, 55), (-140, 59), (-152, 60), (-162, 55), (-166, 60)]]),
    ("canada", "America/Toronto", -5, [[(-141, 60), (-141, 70), (-125, 70), (-110, 74), (-92, 74), (-80, 72), (-65, 62), (-56, 52), (-61, 46), (-67, 45), (-75, 45), (-83, 42), (-89, 48), (-95, 49), (-123, 49), (-131, 55)]]),
    ("greenland", "America/Nuuk", -2, [[(-53, 60), (-57, 73), (-68, 77), (-45, 83), (-20, 81), (-18, 71), (-33, 68), (-43, 60)]]),
    ("usa", "America/New_York", -5, [[(-124, 49), (-95, 49), (-89, 48), (-83, 42), (-75, 45), (-67, 45), (-70, 42), (-75, 35), (-81, 25), (-83, 29), (-90, 29), (-97, 26), (-106, 32), (-117, 32), (-122, 37), (-124, 43)]]),
    ("mexico", "America/Mexico_City", -6, [[(-117, 32), (-106, 32), (-97, 26), (-96, 19), (-90, 21), (-87, 21), (-88, 18), (-92, 15), (-105, 20), (-110, 24), (-114, 29)]]),
    ("cuba", "America/Havana", -5, [[(-84.9, 21.8), (-82.0, 23.1), (-77.5, 21.5), (-74.2, 20.2), (-77.5, 19.9), (-82.5, 22.2)]]),
    ("central_am", "America/Guatemala", -6, [[(-92, 15), (-88, 18), (-84, 15), (-83, 10), (-78, 8), (-82, 8), (-87, 12)]]),
    ("colombia", "America/Bogota", -5, [[(-78, 8), (-72, 12), (-70, 6), (-67, 2), (-70, -4), (-78, 1)]]),
    ("venezuela", "America/Caracas", -4, [[(-72, 12), (-62, 10), (-60, 6), (-65, 1), (-67, 2), (-70, 6)]]),
    ("guyanas", "America/Guyana", -4, [[(-60, 6), (-52, 5), (-54, 2), (-59, 1)]]),
    ("ecuador", "America/Guayaquil", -5, [[(-78, 1), (-75, 0), (-76, -5), (-81, -4), (-80, 0)]]),
    ("peru", "America/Lima", -5, [[(-81, -4), (-76, -5), (-70, -4), (-69, -12), (-70, -18), (-76, -15), (-81, -6)]]),
    ("brazil", "America/Sao_Paulo", -3, [[(-70, -4), (-67, 2), (-65, 1), (-59, 1), (-52, 5), (-49, 0), (-35, -6), (-39, -15), (-46, -24), (-53, -33), (-58, -30), (-54, -25), (-58, -20), (-60, -14), (-65, -10), (-69, -12)]]),
    ("bolivia", "America/La_Paz", -4, [[(-69, -12), (-65, -10), (-60, -14), (-58, -20), (-62, -22), (-68, -22), (-70, -18)]]),
    ("paraguay", "America/Asuncion", -4, [[(-62, -22), (-58, -20), (-54, -25), (-58, -27), (-61, -24)]]),
    ("uruguay", "America/Montevideo", -3, [[(-58, -30), (-53, -33), (-55, -35), (-58, -34)]]),
    ("argentina", "America/Argentina/Buenos_Aires", -3, [[(-68, -22), (-62, -22), (-58, -27), (-58, -34), (-57, -38), (-65, -43), (-68, -55), (-73, -52), (-70, -35), (-69, -27)]]),
    ("chile", "America/Santiago", -4, [[(-70, -18), (-68, -22), (-69, -27), (-70, -35), (-73, -52), (-68, -55), (-75, -52), (-74, -42), (-72, -33), (-71, -22)]]),
    ("iceland", "Atlantic/Reykjavik", 0, [[(-24, 65), (-19, 66), (-14, 65), (-16, 63), (-23, 64)]]),
    ("ireland", "Europe/Dublin", 0, [[(-10.2, 54.0), (-7.2, 55.3), (-6.0, 53.3), (-8.5, 51.5), (-10.0, 52.3)]]),
    ("uk", "Europe/London", 0, [[(-6.0, 58.6), (-2.0, 57.6), (1.7, 52.5), (1.3, 51.1), (-5.5, 50.1), (-4.0, 53.3), (-5.5, 56.0)]]),
    ("portugal", "Europe/Lisbon", 0, [[(-8.9, 41.9), (-6.2, 41.9), (-7.4, 37.2), (-9.4, 38.7)]]),
    ("spain", "Europe/Madrid", 1, [[(-9.2, 43.4), (-1.8, 43.3), (3.3, 42.4), (-0.4, 38.0), (-5.6, 36.0), (-7.4, 37.2), (-6.2, 41.9), (-8.9, 41.9)]]),
    ("france", "Europe/Paris", 1, [[(-4.7, 48.4), (2.5, 51.1), (8.2, 49.0), (6.1, 46.2), (7.5, 43.8), (3.3, 42.4), (-1.8, 43.3), (-1.2, 46.2)]]),
    ("benelux", "Europe/Brussels", 1, [[(2.5, 51.1), (4.8, 53.4), (7.1, 53.2), (6.1, 49.5), (4.2, 50.0)]]),
    ("switzerland", "Europe/Zurich", 1, [[(6.1, 46.2), (8.5, 47.7), (10.4, 46.8), (8.9, 45.9), (7.1, 45.9)]]),
    ("italy", "Europe/Rome", 1, [[(7.5, 43.8), (10.4, 46.8), (13.8, 46.5), (13.8, 44.5), (18.4, 40.1), (15.7, 38.0), (12.4, 41.8), (9.8, 44.1)]]),
    ("germany", "Europe/Berlin", 1, [[(6.1, 49.5), (7.1, 53.2), (9.0, 55.0), (14.2, 53.9), (14.8, 50.9), (12.1, 50.3), (13.0, 47.7), (8.5, 47.7), (8.2, 49.0)]]),
    ("denmark", "Europe/Copenhagen", 1, [[(8.2, 55.0), (10.6, 57.7), (12.6, 55.8), (10.5, 54.8)]]),
    ("norway", "Europe/Oslo", 1, [[(5.0, 60.0), (8.5, 63.5), (17.0, 69.5), (29.0, 71.0), (28.0, 69.0), (20.0, 68.5), (12.0, 63.0), (11.5, 59.0), (8.0, 58.0)]]),
    ("sweden", "Europe/Stockholm", 1, [[(11.5, 59.0), (12.0, 63.0), (20.0, 68.5), (24.0, 65.8), (18.5, 60.5), (16.5, 56.0), (12.8, 55.4)]]),
    ("finland", "Europe/Helsinki", 2, [[(20.0, 68.5), (28.0, 70.0), (30.5, 66.0), (27.8, 60.5), (21.5, 60.5), (24.0, 65.8)]]),
    ("austria", "Europe/Vienna", 1, [[(10.4, 46.8), (13.0, 47.7), (14.0, 48.6), (17.0, 48.0), (16.0, 46.8), (13.8, 46.5)]]),
    ("czechia", "Europe/Prague", 1, [[(12.1, 50.3), (14.8, 50.9), (18.8, 49.5), (16.9, 48.7), (14.0, 48.6)]]),
    ("poland", "Europe/Warsaw", 1, [[(14.2, 53.9), (19.6, 54.4), (23.5, 54.0), (24.0, 51.5), (22.5, 49.5), (18.8, 49.5), (14.8, 50.9)]]),
    ("slovakia", "Europe/Bratislava", 1, [[(16.9, 48.7), (18.8, 49.5), (22.5, 49.5), (22.2, 48.2), (18.0, 47.8)]]),
    ("hungary", "Europe/Budapest", 1, [[(16.0, 46.8), (17.0, 48.0), (22.2, 48.2), (21.2, 46.1), (18.0, 45.9)]]),
    ("baltics", "Europe/Vilnius", 2, [[(21.0, 56.0), (24.5, 59.5), (28.0, 59.0), (28.0, 56.0), (23.5, 54.0), (21.0, 55.0)]]),
    ("belarus", "Europe/Minsk", 3, [[(23.5, 54.0), (28.0, 56.0), (32.5, 53.8), (32.0, 52.3), (28.0, 51.5), (24.0, 51.5)]]),
    ("ukraine", "Europe/Kyiv", 2, [[(22.2, 48.2), (22.5, 49.5), (24.0, 51.5), (28.0, 51.5), (32.0, 52.3), (34.5, 51.8), (38.0, 50.5), (40.2, 49.6), (38.2, 47.1), (36.5, 45.3), (33.5, 44.4), (29.6, 45.2), (28.2, 46.4), (26.6, 48.3), (24.5, 47.9)]]),
    ("moldova", "Europe/Chisinau", 2, [[(26.6, 48.3), (28.2, 46.4), (29.6, 45.2), (28.4, 45.5), (26.7, 47.2)]]),
    ("romania", "Europe/Bucharest", 2, [[(20.3, 46.1), (22.2, 48.2), (26.6, 48.3), (29.6, 45.2), (28.5, 43.7), (22.6, 44.2)]]),
    ("bulgaria", "Europe/Sofia", 2, [[(22.6, 44.2), (28.5, 43.7), (27.9, 42.0), (22.9, 41.5)]]),
    ("greece", "Europe/Athens", 2, [[(20.0, 39.8), (22.9, 41.5), (26.2, 40.9), (24.0, 38.0), (22.5, 36.5), (20.6, 38.5)]]),
    ("balkans", "Europe/Belgrade", 1, [[(13.8, 46.5), (16.0, 46.8), (20.3, 46.1), (22.6, 44.2), (22.9, 41.5), (19.5, 40.2), (17.0, 43.2), (14.5, 45.0)]]),
    ("morocco", "Africa/Casablanca", 1, [[(-13.0, 27.6), (-5.5, 35.9), (-2.0, 35.1), (-5.0, 31.0), (-9.8, 29.8)]]),
    ("algeria", "Africa/Algiers", 1, [[(-5.0, 31.0), (-2.0, 35.1), (8.6, 37.0), (9.5, 30.2), (11.5, 24.0), (4.0, 19.5), (-4.8, 25.0), (-8.6, 27.2)]]),
    ("tunisia", "Africa/Tunis", 1, [[(8.6, 37.0), (11.1, 36.8), (11.5, 33.1), (9.5, 30.2), (8.0, 33.0)]]),
    ("libya", "Africa/Tripoli", 2, [[(9.5, 30.2), (11.5, 33.1), (20.0, 32.0), (25.0, 31.6), (25.0, 20.0), (15.0, 22.5), (11.5, 24.0)]]),
    ("egypt", "Africa/Cairo", 2, [[(25.0, 31.6), (34.2, 31.2), (35.5, 22.0), (25.0, 22.0)]]),
    ("mauritania", "Africa/Nouakchott", 0, [[(-17.0, 21.0), (-13.0, 27.6), (-8.6, 27.2), (-5.5, 16.0), (-12.0, 13.0), (-17.5, 14.7)]]),
    ("mali", "Africa/Bamako", 0, [[(-8.6, 27.2), (-4.8, 25.0), (4.0, 19.5), (4.0, 15.0), (-5.5, 10.5), (-11.5, 12.5), (-5.5, 16.0)]]),
    ("niger", "Africa/Niamey", 1, [[(4.0, 19.5), (11.5, 24.0), (15.0, 22.5), (13.5, 14.0), (4.0, 13.5), (4.0, 15.0)]]),
    ("chad", "Africa/Ndjamena", 1, [[(15.0, 22.5), (24.0, 20.0), (23.0, 10.0), (15.0, 8.0), (13.5, 14.0)]]),
    ("sudan", "Africa/Khartoum", 2, [[(25.0, 22.0), (35.5, 22.0), (38.5, 18.0), (35.0, 10.0), (24.0, 10.0), (24.0, 20.0)]]),
    ("ssudan", "Africa/Juba", 2, [[(24.0, 10.0), (35.0, 10.0), (35.5, 4.5), (27.5, 4.5)]]),
    ("ethiopia", "Africa/Addis_Ababa", 3, [[(35.0, 10.0), (39.0, 14.5), (43.0, 11.5), (48.0, 8.0), (41.0, 4.0), (35.5, 4.5)]]),
    ("somalia", "Africa/Mogadishu", 3, [[(43.0, 11.5), (51.3, 11.9), (48.0, 5.0), (41.0, -1.5), (41.0, 4.0), (48.0, 8.0)]]),
    ("west_africa", "Africa/Lagos", 1, [[(-16.0, 12.0), (-5.5, 10.5), (4.0, 13.5), (13.5, 14.0), (15.0, 8.0), (9.5, 4.0), (2.0, 6.2), (-7.5, 4.5), (-13.5, 7.5)]]),
    ("central_africa", "Africa/Kinshasa", 1, [[(9.5, 4.0), (15.0, 8.0), (24.0, 10.0), (27.5, 4.5), (30.5, -4.0), (29.0, -12.0), (22.0, -11.0), (12.0, -6.0), (9.5, 0.5)]]),
    ("kenya", "Africa/Nairobi", 3, [[(34.0, 4.5), (41.0, 4.0), (41.0, -1.5), (39.5, -4.6), (34.0, -1.0)]]),
    ("tanzania", "Africa/Dar_es_Salaam", 3, [[(30.5, -1.0), (34.0, -1.0), (39.5, -4.6), (40.5, -10.5), (34.5, -11.5), (30.5, -8.0)]]),
    ("angola", "Africa/Luanda", 1, [[(12.0, -6.0), (22.0, -11.0), (24.0, -17.5), (12.0, -17.3)]]),
    ("zambia_zim", "Africa/Lusaka", 2, [[(22.0, -11.0), (29.0, -12.0), (33.0, -14.0), (33.0, -21.5), (25.5, -22.2), (24.0, -17.5)]]),
    ("mozambique", "Africa/Maputo", 2, [[(33.0, -11.5), (40.5, -10.5), (40.5, -16.0), (35.5, -21.0), (32.8, -26.8), (32.0, -22.0), (33.0, -14.0)]]),
    ("namibia", "Africa/Windhoek", 2, [[(12.0, -17.3), (24.0, -17.5), (20.0, -22.0), (20.0, -28.5), (16.5, -28.6), (14.5, -22.5)]]),
    ("botswana", "Africa/Gaborone", 2, [[(20.0, -18.0), (25.5, -18.0), (29.0, -22.2), (25.5, -25.8), (20.0, -26.5)]]),
    ("south_africa", "Africa/Johannesburg", 2, [[(16.5, -28.6), (20.0, -26.5), (29.0, -22.2), (32.8, -26.8), (28.0, -33.0), (18.4, -34.4)]]),
    ("madagascar", "Indian/Antananarivo", 3, [[(49.2, -12.0), (50.4, -15.5), (47.0, -25.0), (43.5, -24.8), (44.5, -17.0)]]),
    ("turkey", "Europe/Istanbul", 3, [[(26.2, 40.9), (36.0, 41.8), (43.5, 41.0), (44.5, 37.2), (36.0, 36.2), (27.5, 36.8)]]),
    ("levant", "Asia/Jerusalem", 2, [[(34.2, 31.2), (36.0, 36.2), (42.0, 37.0), (48.0, 30.0), (39.0, 29.0), (35.0, 29.5)]]),
    ("saudi", "Asia/Riyadh", 3, [[(35.0, 29.5), (39.0, 29.0), (48.0, 30.0), (51.0, 24.0), (55.5, 22.0), (46.0, 17.0), (43.0, 16.5), (39.0, 21.5)]]),
    ("yemen_oman", "Asia/Muscat", 4, [[(43.0, 16.5), (46.0, 17.0), (55.5, 22.0), (59.8, 22.5), (54.0, 17.0), (45.0, 12.8), (43.3, 13.0)]]),
    ("iran", "Asia/Tehran", 3.5, [[(44.5, 37.2), (48.5, 38.5), (54.0, 37.0), (61.0, 36.5), (61.5, 25.2), (56.5, 27.0), (48.0, 30.0), (44.5, 34.0)]]),
    ("afghanistan", "Asia/Kabul", 4.5, [[(61.0, 36.5), (71.5, 38.0), (74.0, 37.2), (69.5, 32.0), (62.5, 29.5), (61.0, 32.0)]]),
    ("pakistan", "Asia/Karachi", 5, [[(61.5, 25.2), (62.5, 29.5), (69.5, 32.0), (74.0, 37.2), (76.0, 34.5), (71.0, 28.0), (68.0, 23.8)]]),
    ("kazakhstan", "Asia/Almaty", 5, [[(46.5, 45.5), (51.0, 51.5), (68.0, 54.8), (85.0, 50.0), (80.0, 42.2), (69.0, 41.2), (56.0, 45.0), (52.5, 40.5)]]),
    ("central_asia", "Asia/Tashkent", 5, [[(52.5, 40.5), (56.0, 45.0), (69.0, 41.2), (80.0, 42.2), (74.0, 37.2), (61.0, 36.5), (54.0, 37.0)]]),
    ("russia", "Europe/Moscow", 3, [[(28.0, 59.0), (30.5, 66.0), (28.0, 70.0), (45.0, 68.5), (68.0, 73.0), (105.0, 77.0), (140.0, 73.0), (179.0, 67.0), (170.0, 60.0), (160.0, 54.0), (142.0, 53.0), (135.0, 43.0), (120.0, 53.0), (96.0, 51.0), (85.0, 50.0), (68.0, 54.8), (51.0, 51.5), (46.5, 45.5), (44.5, 41.5), (38.2, 47.1), (40.2, 49.6), (34.5, 51.8), (32.0, 52.3), (28.0, 56.0)]]),
    ("mongolia", "Asia/Ulaanbaatar", 8, [[(87.8, 49.2), (96.0, 51.0), (119.5, 49.8), (116.0, 44.5), (104.0, 41.8), (90.0, 45.0)]]),
    ("china", "Asia/Shanghai", 8, [[(74.0, 37.2), (80.0, 42.2), (87.8, 49.2), (90.0, 45.0), (104.0, 41.8), (116.0, 44.5), (119.5, 49.8), (134.5, 48.0), (130.5, 42.5), (124.0, 40.0), (121.0, 37.5), (122.0, 31.0), (118.0, 24.5), (108.0, 21.5), (102.0, 22.0), (97.5, 28.0), (88.0, 27.5), (79.0, 31.5), (76.0, 34.5)]]),
    ("india", "Asia/Kolkata", 5.5, [[(68.0, 23.8), (71.0, 28.0), (76.0, 34.5), (79.0, 31.5), (88.0, 27.5), (97.0, 28.0), (93.0, 22.5), (88.5, 21.6), (80.5, 13.0), (77.5, 8.1), (73.0, 18.0)]]),
    ("se_asia", "Asia/Bangkok", 7, [[(92.5, 21.0), (97.5, 28.0), (102.0, 22.0), (108.0, 21.5), (109.2, 13.0), (105.0, 8.6), (103.8, 1.3), (99.0, 7.5), (98.5, 14.0), (94.2, 16.0)]]),
    ("skorea", "Asia/Seoul", 9, [[(126.2, 37.8), (128.5, 38.4), (129.5, 35.1), (126.5, 34.4)]]),
    ("nkorea", "Asia/Pyongyang", 9, [[(124.2, 40.0), (130.5, 42.5), (128.5, 38.4), (125.0, 37.9)]]),
    ("japan", "Asia/Tokyo", 9, [[(141.5, 45.4), (145.5, 43.3), (141.0, 38.0), (139.8, 35.2), (131.0, 33.5), (130.5, 31.3), (136.5, 37.0), (140.2, 41.5)]]),
    ("philippines", "Asia/Manila", 8, [[(120.0, 18.4), (122.3, 17.5), (126.2, 7.0), (122.0, 6.8), (120.2, 14.0)]]),
    ("indonesia", "Asia/Jakarta", 7, [[(95.3, 5.5), (105.5, -5.8), (114.5, -8.5), (106.0, -7.2)], [(109.0, 1.5), (118.5, 4.5), (118.0, -3.5), (110.0, -3.2)], [(131.0, -1.0), (141.0, -2.5), (141.0, -8.5), (134.0, -4.5)]]),
    ("png", "Pacific/Port_Moresby", 10, [[(141.0, -2.5), (148.0, -6.5), (150.5, -10.5), (141.0, -8.5)]]),
    ("australia", "Australia/Sydney", 10, [[(114.0, -22.0), (122.0, -17.0), (131.0, -12.0), (136.8, -12.4), (142.5, -10.8), (149.0, -20.0), (153.6, -28.2), (149.8, -37.5), (140.0, -38.0), (129.0, -31.8), (115.2, -34.2)]]),
    ("new_zealand", "Pacific/Auckland", 12, [[(173.0, -34.5), (178.5, -37.7), (172.0, -43.5), (166.5, -46.2), (171.0, -41.0), (175.0, -38.5)]]),
    ("antarctica", "Antarctica/McMurdo", 12, [[(-180, -72), (-135, -74), (-90, -73), (-60, -64), (-30, -72), (0, -70), (45, -68), (90, -67), (135, -67), (170, -72), (180, -72), (180, -88), (-180, -88)]]),
]


def _subdivide_ring(ring: list, max_deg: float = 6.5) -> list:
    out, n = [], len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        steps = max(1, int(math.ceil(math.hypot(x2 - x1, y2 - y1) / max_deg)))
        for s in range(steps): t = s / steps; out.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return out


def _point_in_ring(lon: float, lat: float, ring: list) -> bool:
    inside, n, j = False, len(ring), len(ring) - 1
    for i in range(n):
        xi, yi = ring[i]; xj, yj = ring[j]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-9) + xi): inside = not inside
        j = i
    return inside


def _build_country_cache() -> list:
    cache = []
    for cid, tz, offset, polys in RAW_WORLD_COUNTRIES:
        sub_polys_3d, raw_polys, min_lon, max_lon, min_lat, max_lat = [], [], 180.0, -180.0, 90.0, -90.0
        for poly in polys:
            raw_polys.append(poly); pts_pre = []
            for lon, lat in _subdivide_ring(poly, 6.0):
                min_lon, max_lon, min_lat, max_lat = min(min_lon, lon), max(max_lon, lon), min(min_lat, lat), max(max_lat, lat)
                phi = math.radians(lat); pts_pre.append((math.cos(phi), math.sin(phi), math.radians(lon)))
            sub_polys_3d.append(pts_pre)
        cache.append({"id": cid, "tz": tz, "offset": offset, "polys_pre": sub_polys_3d, "raw_polys": raw_polys, "bbox": (min_lon, max_lon, min_lat, max_lat), "is_ice": cid in ("antarctica", "greenland")})
    return cache


WORLD_COUNTRIES = _build_country_cache()


class EarthGlobeWidget(QWidget):
    location_selected = pyqtSignal(dict)
    closed_signal = pyqtSignal()

    def __init__(self, main_widget, initial_location: dict | None = None):
        super().__init__(None)
        self.main_widget = main_widget
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setMouseTracking(True); self.W, self.H, self.CX, self.CY, self.R = 560, 600, 280.0, 276.0, 212.0; self.setFixedSize(self.W, self.H)
        self.rot_lon, self.rot_lat, self.vel_lon, self.vel_lat = 30.0, 44.0, 0.0, 0.0; self.selected_loc = initial_location
        if initial_location: self.rot_lon, self.rot_lat = float(initial_location.get("lon", 30.0)), clamp(float(initial_location.get("lat", 44.0)), -72.0, 72.0)
        self.hovered_country = None; self.close_hover = self.reset_hover = self.dragging_globe = self.dragging_window = self.drag_moved = False
        self.drag_start_pos, self.last_mouse_pos, self.win_drag_offset = QPoint(), QPointF(), QPoint()
        self._anim_t, self._closing, self._last_time = 0.0, False, time.perf_counter()
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(16)

    def show_centered_near(self, anchor: QPoint):
        avail = (QGuiApplication.screenAt(anchor) or QGuiApplication.primaryScreen()).availableGeometry()
        self.move(int(clamp(anchor.x() - self.W // 2, avail.left() + 10, avail.right() - self.W - 10)),
                  int(clamp(anchor.y() - self.H // 2, avail.top() + 10, avail.bottom() - self.H - 10)))
        self.show(); self.activateWindow(); self.setFocus()

    def close_animated(self): self._closing = True
    def _close_btn_rect(self) -> QRectF: return QRectF(self.W - 52, 18, 30, 30)
    def _reset_btn_rect(self) -> QRectF: return QRectF(self.W - 124, self.H - 54, 102, 30)

    def _tick(self):
        now = time.perf_counter(); dt = min(0.05, now - self._last_time); self._last_time = now
        if self._closing:
            self._anim_t = max(0.0, self._anim_t - dt * 5.8)
            if self._anim_t <= 0.01: self._timer.stop(); self.closed_signal.emit(); self.close(); return
        else: self._anim_t = min(1.0, self._anim_t + dt * 4.2)
        if not self.dragging_globe:
            self.rot_lon = ((self.rot_lon + self.vel_lon * dt + 180.0) % 360.0) - 180.0; self.rot_lat = clamp(self.rot_lat + self.vel_lat * dt, -76.0, 76.0)
            self.vel_lon *= math.exp(-3.8 * dt); self.vel_lat *= math.exp(-4.2 * dt)
            if abs(self.vel_lon) < 1.2 and self.hovered_country is None and self.selected_loc is None: self.rot_lon = ((self.rot_lon + 4.5 * dt + 180.0) % 360.0) - 180.0
        self.update()

    def _screen_to_geo(self, pos: QPointF):
        nx, ny = (pos.x() - self.CX) / self.R, (self.CY - pos.y()) / self.R
        if nx * nx + ny * ny > 1.0: return None
        nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny)); lat0, lon0 = math.radians(self.rot_lat), math.radians(self.rot_lon); cl0, sl0 = math.cos(lat0), math.sin(lat0)
        return ((math.degrees(lon0 + math.atan2(nx, -ny * sl0 + nz * cl0)) + 180.0) % 360.0) - 180.0, math.degrees(math.asin(clamp(ny * cl0 + nz * sl0, -1.0, 1.0)))

    def _find_country_at(self, lon: float, lat: float):
        for c in WORLD_COUNTRIES:
            mlo, xlo, mla, xla = c["bbox"]
            if mlo <= lon <= xlo and mla <= lat <= xla and any(_point_in_ring(lon, lat, r) for r in c["raw_polys"]): return c
        return None

    def mouseMoveEvent(self, event):
        pos = event.position()
        if self.dragging_window: self.move(QCursor.pos() - self.win_drag_offset); return
        if self.dragging_globe:
            if (QCursor.pos() - self.drag_start_pos).manhattanLength() > 4: self.drag_moved = True
            dx, dy = pos.x() - self.last_mouse_pos.x(), pos.y() - self.last_mouse_pos.y(); self.last_mouse_pos = pos
            dlon, dlat = -dx * 0.42, dy * 0.42; self.rot_lon = ((self.rot_lon + dlon + 180.0) % 360.0) - 180.0; self.rot_lat = clamp(self.rot_lat + dlat, -76.0, 76.0)
            self.vel_lon, self.vel_lat = dlon * 45.0, dlat * 45.0; return
        self.close_hover = self._close_btn_rect().contains(pos); self.reset_hover = bool(self.selected_loc) and self._reset_btn_rect().contains(pos)
        geo = self._screen_to_geo(pos)
        if geo is not None: self.hovered_country = self._find_country_at(*geo); self.setCursor(Qt.CursorShape.PointingHandCursor if self.hovered_country else Qt.CursorShape.OpenHandCursor)
        else: self.hovered_country = None; self.setCursor(Qt.CursorShape.PointingHandCursor if (self.close_hover or self.reset_hover) else Qt.CursorShape.ArrowCursor)

    def leaveEvent(self, event):
        if not self.dragging_globe and not self.dragging_window: self.hovered_country = None; self.close_hover = self.reset_hover = False

    def mousePressEvent(self, event):
        pos = event.position()
        if event.button() == Qt.MouseButton.RightButton: self.close_animated(); return
        if event.button() != Qt.MouseButton.LeftButton: return
        if self._close_btn_rect().contains(pos): self.close_animated(); return
        if self.selected_loc and self._reset_btn_rect().contains(pos): self.selected_loc = None; self.location_selected.emit({}); return
        if math.hypot(pos.x() - self.CX, pos.y() - self.CY) <= self.R + 6.0:
            self.dragging_globe, self.drag_moved, self.drag_start_pos, self.last_mouse_pos = True, False, QCursor.pos(), pos
            self.vel_lon = self.vel_lat = 0.0; self.setCursor(Qt.CursorShape.ClosedHandCursor)
        else: self.dragging_window, self.win_drag_offset = True, QCursor.pos() - self.pos()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.dragging_window: self.dragging_window = False; return
            if self.dragging_globe:
                self.dragging_globe = False; self.setCursor(Qt.CursorShape.OpenHandCursor)
                if not self.drag_moved:
                    geo = self._screen_to_geo(event.position())
                    if geo is not None:
                        country = self._find_country_at(*geo)
                        if country is not None:
                            loc = {"id": country["id"], "tz": country["tz"], "offset": country["offset"], "lon": round(geo[0], 2), "lat": round(geo[1], 2)}
                            self.selected_loc = loc; self.location_selected.emit(loc)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape: self.close_animated()

    def _project_3d(self, cp, sp, lam, cl0, sl0, lon0):
        dl = lam - lon0; cdl = math.cos(dl)
        return cp * math.sin(dl), cl0 * sp - sl0 * cp * cdl, sl0 * sp + cl0 * cp * cdl

    def _clip_poly_horizon(self, pts_3d: list) -> list:
        clipped, n = [], len(pts_3d)
        for i in range(n):
            p1, p2 = pts_3d[i], pts_3d[(i + 1) % n]; in1, in2 = p1[2] >= 0.0, p2[2] >= 0.0
            if in1 and in2: clipped.append(p2)
            elif in1 != in2:
                t = p1[2] / ((p1[2] - p2[2]) or 1e-9); xi, yi = p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]); norm = math.hypot(xi, yi) or 1.0
                clipped.append((xi / norm, yi / norm, 0.0))
                if not in1: clipped.append(p2)
        return clipped

    def paintEvent(self, event):
        lang = self.main_widget.lang(); painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing); painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        prog = ease_out_back(self._anim_t) if not self._closing else ease_out_cubic(self._anim_t)
        painter.save(); painter.setOpacity(ease_out_cubic(self._anim_t)); painter.translate(self.W / 2.0, self.H / 2.0); sc = 0.86 + 0.14 * prog; painter.scale(sc, sc); painter.translate(-self.W / 2.0, -self.H / 2.0)
        card = QRectF(8, 8, self.W - 16, self.H - 16); bg = QLinearGradient(card.topLeft(), card.bottomRight()); bg.setColorAt(0.0, QColor(11, 16, 34, 240)); bg.setColorAt(1.0, QColor(6, 9, 20, 244))
        painter.setPen(QPen(QColor(88, 205, 255, 165), 1.3)); painter.setBrush(bg); painter.drawRoundedRect(card, 22, 22)
        painter.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold)); painter.setPen(QColor(242, 247, 255)); painter.drawText(QRectF(26, 18, 390, 24), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, tr(lang, "globe_title"))
        painter.setFont(QFont("Segoe UI", 8)); painter.setPen(QColor(135, 215, 255, 210)); painter.drawText(QRectF(26, 40, 450, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, tr(lang, "globe_hint"))
        cb = self._close_btn_rect(); painter.setPen(QPen(QColor(255, 110, 110, 190 if self.close_hover else 95), 1.1)); painter.setBrush(QColor(255, 85, 85, 65 if self.close_hover else 22)); painter.drawRoundedRect(cb, 9, 9)
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold)); painter.setPen(QColor(255, 230, 230)); painter.drawText(cb, Qt.AlignmentFlag.AlignCenter, "✕")

        c = QPointF(self.CX, self.CY); atmo = QRadialGradient(c, self.R * 1.18); atmo.setColorAt(0.76, QColor(72, 195, 255, 105)); atmo.setColorAt(0.90, QColor(56, 175, 255, 42)); atmo.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(atmo); painter.drawEllipse(c, self.R * 1.18, self.R * 1.18)
        ocean = QRadialGradient(QPointF(self.CX - self.R * 0.36, self.CY - self.R * 0.36), self.R * 1.48); ocean.setColorAt(0.0, QColor(42, 138, 228)); ocean.setColorAt(0.55, QColor(18, 78, 165)); ocean.setColorAt(1.0, QColor(7, 26, 74))
        painter.setBrush(ocean); painter.drawEllipse(c, self.R, self.R)

        globe_clip = QPainterPath(); globe_clip.addEllipse(c, self.R, self.R); painter.save(); painter.setClipPath(globe_clip, Qt.ClipOperation.IntersectClip)
        lat0, lon0 = math.radians(self.rot_lat), math.radians(self.rot_lon); cl0, sl0 = math.cos(lat0), math.sin(lat0)
        painter.setPen(QPen(QColor(135, 215, 255, 34), 0.8)); painter.setBrush(Qt.BrushStyle.NoBrush)
        for lat_deg in range(-60, 90, 30):
            phi = math.radians(lat_deg); cp, sp = math.cos(phi), math.sin(phi); path, started = QPainterPath(), False
            for lon_deg in range(-180, 186, 6):
                x, y, z = self._project_3d(cp, sp, math.radians(lon_deg), cl0, sl0, lon0)
                if z >= 0.0: pt = QPointF(self.CX + x * self.R, self.CY - y * self.R); (path.moveTo(pt) if not started else path.lineTo(pt)); started = True
                else: started = False
            painter.drawPath(path)
        for lon_deg in range(-180, 180, 30):
            lam = math.radians(lon_deg); path, started = QPainterPath(), False
            for lat_deg in range(-84, 88, 6):
                phi = math.radians(lat_deg); x, y, z = self._project_3d(math.cos(phi), math.sin(phi), lam, cl0, sl0, lon0)
                if z >= 0.0: pt = QPointF(self.CX + x * self.R, self.CY - y * self.R); (path.moveTo(pt) if not started else path.lineTo(pt)); started = True
                else: started = False
            painter.drawPath(path)

        hovered_paths, selected_paths = [], []; sel_id = self.selected_loc.get("id") if self.selected_loc else None
        for country in WORLD_COUNTRIES:
            is_hov, is_sel = (self.hovered_country is country), (sel_id == country["id"])
            for pts_pre in country["polys_pre"]:
                pts_3d = [self._project_3d(cp, sp, lam, cl0, sl0, lon0) for cp, sp, lam in pts_pre]
                if not any(pt[2] >= 0.0 for pt in pts_3d): continue
                clipped = self._clip_poly_horizon(pts_3d)
                if len(clipped) < 3: continue
                path = QPainterPath()
                for idx, (x, y, _) in enumerate(clipped):
                    pt = QPointF(self.CX + x * self.R, self.CY - y * self.R); (path.moveTo(pt) if idx == 0 else path.lineTo(pt))
                path.closeSubpath()
                if is_hov: hovered_paths.append(path)
                elif is_sel: selected_paths.append(path)
                fill = (QColor(225, 246, 255, 240) if is_hov else QColor(208, 232, 248, 215)) if country["is_ice"] else (QColor(68, 178, 128, 235) if is_hov else (QColor(58, 156, 114, 225) if is_sel else QColor(42, 118, 86, 215)))
                painter.setPen(QPen(QColor(145, 225, 195, 140), 0.95)); painter.setBrush(fill); painter.drawPath(path)

        for path in selected_paths: painter.setPen(QPen(QColor(255, 215, 95, 220), 2.0)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawPath(path)
        for path in hovered_paths: painter.setPen(QPen(QColor(95, 245, 255, 95), 4.5)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawPath(path); painter.setPen(QPen(QColor(175, 252, 255, 245), 2.1)); painter.drawPath(path)

        rim_shade = QRadialGradient(QPointF(self.CX + self.R * 0.42, self.CY + self.R * 0.42), self.R * 1.25); rim_shade.setColorAt(0.0, QColor(3, 8, 22, 125)); rim_shade.setColorAt(0.60, QColor(3, 8, 22, 35)); rim_shade.setColorAt(1.0, QColor(3, 8, 22, 0))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(rim_shade); painter.drawEllipse(c, self.R, self.R)
        fresnel = QRadialGradient(c, self.R); fresnel.setColorAt(0.84, QColor(110, 220, 255, 0)); fresnel.setColorAt(0.97, QColor(110, 220, 255, 95)); fresnel.setColorAt(1.0, QColor(180, 240, 255, 150))
        painter.setBrush(fresnel); painter.drawEllipse(c, self.R, self.R); painter.restore()

        if self.selected_loc:
            slon, slat = math.radians(self.selected_loc["lon"]), math.radians(self.selected_loc["lat"])
            fx, fy, fz = self._project_3d(math.cos(slat), math.sin(slat), slon, cl0, sl0, lon0)
            if fz >= 0.02: self._draw_flag_pin(painter, QPointF(self.CX + fx * self.R, self.CY - fy * self.R), self.selected_loc, clamp(fz * 2.5, 0.25, 1.0), lang)

        if self.hovered_country is not None and not self.dragging_globe:
            utc_s, loc_t = format_tz_info(self.hovered_country["tz"], self.hovered_country["offset"])
            htext = f"{country_name(self.hovered_country['id'], lang)}  •  {utc_s} ({loc_t})"; painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            tw = QFontMetrics(painter.font()).horizontalAdvance(htext) + 22
            hrect = QRectF(clamp(QCursor.pos().x() - self.x() - tw / 2.0, 22, self.W - tw - 22), clamp(QCursor.pos().y() - self.y() - 42, 62, self.H - 102), tw, 28)
            painter.setPen(QPen(QColor(100, 235, 255, 200), 1.1)); painter.setBrush(QColor(9, 15, 32, 232)); painter.drawRoundedRect(hrect, 8, 8); painter.setPen(QColor(242, 250, 255)); painter.drawText(hrect, Qt.AlignmentFlag.AlignCenter, htext)

        footer = QRectF(22, self.H - 58, self.W - 44, 38); painter.setPen(QPen(QColor(88, 205, 255, 85), 1.0)); painter.setBrush(QColor(255, 255, 255, 10)); painter.drawRoundedRect(footer, 11, 11)
        if self.selected_loc:
            utc_s, loc_t = format_tz_info(self.selected_loc["tz"], self.selected_loc["offset"])
            cname = country_name(self.selected_loc.get("id", ""), lang, self.selected_loc.get("name", ""))
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold)); painter.setPen(QColor(255, 232, 150))
            painter.drawText(QRectF(footer.x() + 14, footer.y(), footer.width() - 126, footer.height()), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, tr(lang, "globe_sel", name=cname, utc=utc_s, time=loc_t))
            rb = self._reset_btn_rect(); painter.setPen(QPen(QColor(255, 120, 120, 190 if self.reset_hover else 110), 1.0)); painter.setBrush(QColor(255, 95, 95, 65 if self.reset_hover else 24))
            painter.drawRoundedRect(rb, 8, 8); painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold)); painter.setPen(QColor(255, 228, 228)); painter.drawText(rb, Qt.AlignmentFlag.AlignCenter, tr(lang, "reset"))
        else: painter.setFont(QFont("Segoe UI", 9)); painter.setPen(QColor(185, 210, 240, 205)); painter.drawText(footer, Qt.AlignmentFlag.AlignCenter, tr(lang, "globe_none"))
        painter.restore()

    def _draw_flag_pin(self, painter: QPainter, base: QPointF, loc: dict, vis: float, lang: str):
        painter.save(); painter.setOpacity(vis)
        glow = QRadialGradient(base, 14); glow.setColorAt(0.0, QColor(255, 210, 85, 190)); glow.setColorAt(1.0, QColor(255, 150, 30, 0))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(glow); painter.drawEllipse(base, 14, 14); painter.setBrush(QColor(255, 235, 145)); painter.drawEllipse(base, 3.3, 3.3)
        top = QPointF(base.x(), base.y() - 26.0); painter.setPen(QPen(QColor(245, 248, 255), 1.8)); painter.drawLine(base, top)
        flag = QPainterPath(); flag.moveTo(top); flag.cubicTo(QPointF(top.x() + 7, top.y() - 2), QPointF(top.x() + 13, top.y() + 4), QPointF(top.x() + 20, top.y() + 2))
        flag.lineTo(QPointF(top.x() + 18, top.y() + 12)); flag.cubicTo(QPointF(top.x() + 12, top.y() + 14), QPointF(top.x() + 6, top.y() + 9), QPointF(top.x(), top.y() + 11)); flag.closeSubpath()
        painter.setPen(QPen(QColor(255, 240, 175), 0.9)); painter.setBrush(QColor(255, 92, 74)); painter.drawPath(flag)
        utc_s, loc_t = format_tz_info(loc["tz"], loc["offset"])
        tz_txt = f"{country_name(loc.get('id', ''), lang, loc.get('name', ''))} • {utc_s} ({loc_t})"; painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        tw = QFontMetrics(painter.font()).horizontalAdvance(tz_txt) + 16
        brect = QRectF(clamp(base.x() + 14, 18, self.W - tw - 18), clamp(top.y() - 6, 62, self.H - 96), tw, 24)
        painter.setPen(QPen(QColor(255, 205, 90, 215), 1.1)); painter.setBrush(QColor(12, 16, 32, 234)); painter.drawRoundedRect(brect, 7, 7); painter.setPen(QColor(255, 244, 205)); painter.drawText(brect, Qt.AlignmentFlag.AlignCenter, tz_txt)
        painter.restore()

class CosmicInputDialog(QWidget):
    def __init__(self, title: str, subtitle: str, initial_text: str, accent: QColor, lang: str, on_confirm):
        super().__init__(None)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.accent, self.on_confirm = accent, on_confirm; self._anim_t, self._closing, self._last_time = 0.0, False, time.perf_counter(); self.setFixedSize(360, 176)
        root = QVBoxLayout(self); root.setContentsMargins(24, 22, 24, 22); root.setSpacing(8)
        lt = QLabel(title); lt.setStyleSheet("color:#f4f7ff;font-family:'Segoe UI';font-size:14px;font-weight:bold;background:transparent;")
        ls = QLabel(subtitle); ls.setStyleSheet(f"color:{accent.lighter(135).name()};font-family:'Segoe UI';font-size:11px;background:transparent;")
        root.addWidget(lt); root.addWidget(ls)
        self.edit = QLineEdit(initial_text)
        self.edit.setStyleSheet(f"QLineEdit{{background:rgba(255,255,255,16);color:#f5f8ff;border:1px solid rgba({accent.red()},{accent.green()},{accent.blue()},150);border-radius:8px;padding:7px 10px;font-family:'Segoe UI';font-size:12px;}} QLineEdit:focus{{border:1.5px solid {accent.lighter(120).name()};background:rgba(255,255,255,24);}}")
        self.edit.returnPressed.connect(self._confirm); root.addWidget(self.edit)
        brow = QHBoxLayout(); brow.setSpacing(8); brow.addStretch()
        bc = QPushButton(tr(lang, "cancel")); bc.setCursor(Qt.CursorShape.PointingHandCursor); bc.clicked.connect(lambda: setattr(self, "_closing", True))
        bc.setStyleSheet("QPushButton{background:rgba(255,255,255,16);color:#cfd8ec;border:1px solid rgba(255,255,255,45);border-radius:8px;padding:6px 14px;font-family:'Segoe UI';font-size:11px;font-weight:600;} QPushButton:hover{background:rgba(255,255,255,32);}")
        bo = QPushButton(tr(lang, "save")); bo.setCursor(Qt.CursorShape.PointingHandCursor); bo.clicked.connect(self._confirm)
        bo.setStyleSheet(f"QPushButton{{background:rgba({accent.red()},{accent.green()},{accent.blue()},75);color:#fff;border:1px solid {accent.lighter(120).name()};border-radius:8px;padding:6px 16px;font-family:'Segoe UI';font-size:11px;font-weight:bold;}} QPushButton:hover{{background:rgba({accent.red()},{accent.green()},{accent.blue()},125);}}")
        brow.addWidget(bc); brow.addWidget(bo); root.addLayout(brow)
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(16)

    def show_near(self, anchor: QPoint):
        av = (QGuiApplication.screenAt(anchor) or QGuiApplication.primaryScreen()).availableGeometry()
        self.move(int(clamp(anchor.x() - self.width() // 2, av.left() + 10, av.right() - self.width() - 10)), int(clamp(anchor.y() - self.height() // 2, av.top() + 10, av.bottom() - self.height() - 10)))
        self.show(); self.raise_(); self.activateWindow(); self.edit.setFocus(); self.edit.selectAll()

    def _confirm(self):
        if self.edit.text().strip() and self.on_confirm: self.on_confirm(self.edit.text().strip())
        self._closing = True

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape: self._closing = True

    def _tick(self):
        now = time.perf_counter(); dt = min(0.05, now - self._last_time); self._last_time = now
        if self._closing:
            self._anim_t = max(0.0, self._anim_t - dt * 7.0)
            if self._anim_t <= 0.01: self._timer.stop(); self.close(); return
        else: self._anim_t = min(1.0, self._anim_t + dt * 6.0)
        self.setWindowOpacity(ease_out_cubic(self._anim_t)); self.update()

    def paintEvent(self, event):
        painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing); card = QRectF(8, 8, self.width() - 16, self.height() - 16)
        for i in range(3):
            g = QColor(self.accent); g.setAlpha(26 - i * 7); painter.setPen(QPen(g, 2 + i * 2)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawRoundedRect(card.adjusted(-i, -i, i, i), 16, 16)
        bg = QLinearGradient(card.topLeft(), card.bottomRight()); bg.setColorAt(0.0, QColor(14, 19, 36, 244)); bg.setColorAt(1.0, QColor(8, 11, 22, 248))
        painter.setPen(QPen(self.accent, 1.3)); painter.setBrush(bg); painter.drawRoundedRect(card, 14, 14)


class CosmicPopup(QWidget):
    closed_signal = pyqtSignal()

    def __init__(self, title: str, subtitle: str, accent: QColor, items: list, columns: int = 1, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); self.setMouseTracking(True)
        self.title, self.subtitle, self.accent, self.items, self.columns = title, subtitle, accent, items, max(1, columns)
        self.hover_vals, self.hovered_idx = [0.0] * len(items), -1
        self.padding, self.header_h, self.row_h, self.row_gap, self.col_gap = 16, 52, (34 if self.columns > 1 else 38), 6, 8
        rows = math.ceil(len(items) / self.columns)
        self.card_w, self.card_h = (418 if self.columns > 1 else 302), self.padding * 2 + self.header_h + rows * (34 if self.columns > 1 else 38) + max(0, rows - 1) * self.row_gap
        self.resize(self.card_w + 24, self.card_h + 24)
        self._anim_t, self._closing, self._last_time = 0.0, False, time.perf_counter()
        self._follow_active = self._open_on_left = False; self._fx = self._fy = self._target_x = self._target_y = 0.0
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(16)

    def _compute_pos(self, anchor: QPoint, allow_flip: bool) -> tuple[int, int]:
        av = (QGuiApplication.screenAt(anchor) or QGuiApplication.primaryScreen()).availableGeometry()
        if allow_flip: self._open_on_left = (anchor.x() + 18 + self.width() > av.right())
        x = (anchor.x() - self.width() - 16) if self._open_on_left else (anchor.x() + 16)
        if self._open_on_left and x < av.left() + 8 and anchor.x() + 16 + self.width() <= av.right(): x = anchor.x() + 16
        elif not self._open_on_left and x + self.width() > av.right() - 8 and anchor.x() - self.width() - 16 >= av.left(): x = anchor.x() - self.width() - 16
        return int(clamp(x, av.left() + 8, av.right() - self.width() - 8)), int(clamp(anchor.y() - self.height() // 2, av.top() + 8, av.bottom() - self.height() - 8))

    def show_near(self, anchor: QPoint):
        x, y = self._compute_pos(anchor, True); self._fx = self._target_x = float(x); self._fy = self._target_y = float(y); self._follow_active = True
        self.move(x, y); self.show(); self.activateWindow(); self.setFocus()

    def update_target_anchor(self, anchor: QPoint):
        if self._follow_active and not self._closing:
            tx, ty = self._compute_pos(anchor, False); self._target_x, self._target_y = float(tx), float(ty)

    def close_animated(self): self._closing = True

    def _tick(self):
        now = time.perf_counter(); dt = min(0.05, now - self._last_time); self._last_time = now
        if self._closing:
            self._anim_t = max(0.0, self._anim_t - dt * 6.8)
            if self._anim_t <= 0.01: self._timer.stop(); self.closed_signal.emit(); self.close(); return
        else:
            self._anim_t = min(1.0, self._anim_t + dt * 5.4)
            if self._follow_active:
                k = min(1.0, dt * 14.0); self._fx += (self._target_x - self._fx) * k; self._fy += (self._target_y - self._fy) * k
                nx, ny = int(round(self._fx)), int(round(self._fy))
                if nx != self.x() or ny != self.y(): self.move(nx, ny)
        for i in range(len(self.hover_vals)): self.hover_vals[i] += ((1.0 if i == self.hovered_idx else 0.0) - self.hover_vals[i]) * min(1.0, dt * 16.0)
        self.update()

    def _row_rect(self, idx: int) -> QRectF:
        iw = self.card_w - self.padding * 2
        if self.columns == 1: return QRectF(12 + self.padding, 12 + self.padding + self.header_h + idx * (self.row_h + self.row_gap), iw, self.row_h)
        if self.items[idx].get("span_full"): return QRectF(12 + self.padding, 12 + self.padding + self.header_h + math.ceil(idx / self.columns) * (self.row_h + self.row_gap), iw, self.row_h)
        col, row = idx % self.columns, idx // self.columns; cw = (iw - self.col_gap * (self.columns - 1)) / self.columns
        return QRectF(12 + self.padding + col * (cw + self.col_gap), 12 + self.padding + self.header_h + row * (self.row_h + self.row_gap), cw, self.row_h)

    def mouseMoveEvent(self, event):
        self.hovered_idx = next((i for i in range(len(self.items)) if self._row_rect(i).contains(event.position())), -1)
        self.setCursor(Qt.CursorShape.PointingHandCursor if self.hovered_idx != -1 else Qt.CursorShape.ArrowCursor)

    def leaveEvent(self, event): self.hovered_idx = -1; self.setCursor(Qt.CursorShape.ArrowCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            for i, item in enumerate(self.items):
                if self._row_rect(i).contains(event.position()):
                    cb = item.get("callback")
                    if item.get("defer_callback", False):
                        # Hide immediately so child input/file dialogs never race with closing fade or focus
                        self._timer.stop()
                        self.hide()
                        self.closed_signal.emit()
                        self.close()
                        if cb: QTimer.singleShot(20, cb)
                    else:
                        if item.get("close_on_click", True): self.close_animated()
                        if cb: cb()
                    return
        elif event.button() == Qt.MouseButton.RightButton: self.close_animated()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape: self.close_animated()

    def changeEvent(self, event):
        if event.type() == event.Type.ActivationChange and not self.isActiveWindow(): self.close_animated()
        super().changeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing); painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        prog = ease_out_back(self._anim_t) if not self._closing else ease_out_cubic(self._anim_t)
        am, cx, cy, sc = ease_out_cubic(self._anim_t), self.width() / 2.0, self.height() / 2.0, 0.86 + 0.14 * prog
        painter.save(); painter.setOpacity(am); painter.translate(cx, cy + (1.0 - am) * 14.0); painter.scale(sc, sc); painter.translate(-cx, -cy)
        card = QRectF(12, 12, self.card_w, self.card_h)
        for i in range(3):
            glow = QColor(self.accent); glow.setAlpha(28 - i * 8); painter.setPen(QPen(glow, 3 + i * 3)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawRoundedRect(card.adjusted(-i, -i, i, i), 18, 18)
        bg = QLinearGradient(card.topLeft(), card.bottomRight()); bg.setColorAt(0.0, QColor(14, 19, 36, 240)); bg.setColorAt(1.0, QColor(8, 11, 22, 244))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(bg); painter.drawRoundedRect(card, 16, 16)
        neb = QRadialGradient(card.topLeft() + QPointF(48, 34), 190); c1 = QColor(self.accent); c1.setAlpha(46); neb.setColorAt(0.0, c1); neb.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(neb); painter.drawRoundedRect(card, 16, 16)
        b1 = QColor(self.accent); b1.setAlpha(185); br = QLinearGradient(card.topLeft(), card.bottomRight()); br.setColorAt(0.0, b1); br.setColorAt(1.0, QColor(140, 180, 255, 65))
        painter.setPen(QPen(br, 1.3)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawRoundedRect(card, 16, 16)
        painter.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold)); painter.setPen(QColor(245, 248, 255)); painter.drawText(QRectF(card.x() + 16, card.y() + 14, self.card_w - 32, 22), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.title)
        painter.setFont(QFont("Segoe UI", 8)); sc_c = QColor(self.accent).lighter(135); sc_c.setAlpha(215); painter.setPen(sc_c); painter.drawText(QRectF(card.x() + 16, card.y() + 35, self.card_w - 32, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.subtitle)
        ly = card.y() + 58; lg = QLinearGradient(card.x() + 16, ly, card.right() - 16, ly); lg.setColorAt(0.0, b1); lg.setColorAt(1.0, QColor(255, 255, 255, 10)); painter.setPen(QPen(lg, 1.0)); painter.drawLine(QPointF(card.x() + 16, ly), QPointF(card.right() - 16, ly))
        for i, item in enumerate(self.items):
            r, hv = self._row_rect(i), self.hover_vals[i]; is_d = item.get("danger", False); ba = QColor(255, 92, 92) if is_d else self.accent
            if hv > 0.01: t = QColor(ba); t.setAlpha(int(hv * 44)); painter.setBrush(t)
            else: painter.setBrush(QColor(255, 255, 255, 11))
            edge = QColor(ba); edge.setAlpha(int(36 + hv * 170)); painter.setPen(QPen(edge, 1.0)); painter.drawRoundedRect(r, 10, 10)
            if hv > 0.02: bc = QColor(ba); bc.setAlpha(int(hv * 230)); painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(bc); painter.drawRoundedRect(QRectF(r.x() + 4, r.y() + 7, 3, r.height() - 14), 1.5, 1.5)
            painter.setFont(QFont("Segoe UI", 9 if self.columns == 1 else 8, QFont.Weight.DemiBold)); painter.setPen(QColor(255, 225, 225) if is_d else QColor(238, 244, 255))
            painter.drawText(QRectF(r.x() + 12 + hv * 4, r.y(), r.width() - (54 if self.columns > 1 else 78), r.height()), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, item["text"])
            if item.get("badge"):
                painter.setFont(QFont("Segoe UI", 7 if self.columns > 1 else 8)); painter.setPen(QColor(175, 195, 230, int(170 + hv * 85)))
                painter.drawText(QRectF(r.x(), r.y(), r.width() - 10, r.height()), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, item["badge"])
        painter.restore()


class DetachedPlanetWidget(QWidget):
    closed_signal = pyqtSignal(str)

    def __init__(self, planet_meta: dict, main_widget):
        super().__init__(None)
        self.meta, self.pid, self.main_widget, self.cfg, self.sys_mon = planet_meta, planet_meta["id"], main_widget, main_widget.cfg, main_widget.sys_mon
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | (Qt.WindowType.WindowStaysOnTopHint if self.cfg.get("always_on_top", True) else Qt.WindowType(0))
        self.setWindowFlags(flags); self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); self.setMouseTracking(True)
        self.SIZE, self.CENTER, self.PLANET_R = 240, 120.0, 50.0; self.resize(self.SIZE, self.SIZE)
        self.spin_phase = self.ring_angle = self.intro_t = self.hover_t = self.drag_vis = 0.0; self.trail_retract = 1.0
        self.closing = self.hovered = self.dragging = self.drag_moved = False; self.drag_scale, self.scale_spring, self.pulses, self.world_hist = 1.0, None, [], []
        self.drag_start_cursor = self.drag_offset = self._prev_center = QPoint(); self._last_time = time.perf_counter()
        self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(16)

    def show_at(self, global_center: QPoint):
        av = (QGuiApplication.screenAt(global_center) or QGuiApplication.primaryScreen()).availableGeometry()
        x, y = int(clamp(global_center.x() - self.CENTER, av.left() + 10, av.right() - self.SIZE - 10)), int(clamp(global_center.y() - self.CENTER, av.top() + 10, av.bottom() - self.SIZE - 10))
        self.move(x, y); self._prev_center = QPoint(int(x + self.CENTER), int(y + self.CENTER)); self.show()

    def close_animated(self): self.closing = True
    def pulse_attention(self): self.pulses.append({"t": 0.0}); self.raise_()

    def _tick(self):
        now = time.perf_counter(); dt = min(0.05, now - self._last_time); self._last_time = now
        if self.closing:
            self.intro_t = max(0.0, self.intro_t - dt * 5.2)
            if self.intro_t <= 0.01: self._timer.stop(); self.closed_signal.emit(self.pid); self.close(); return
        else: self.intro_t = min(1.0, self.intro_t + dt * 3.8)
        if self.dragging and self.drag_moved: self.scale_spring = None; self.drag_scale += (0.90 - self.drag_scale) * min(1.0, dt * 14.0)
        elif self.scale_spring is not None:
            self.scale_spring["t"] += dt / 0.42; u, s0 = self.scale_spring["t"], self.scale_spring["start"]
            if u < 0.58: self.drag_scale = s0 + (1.01 - s0) * ease_out_cubic(u / 0.58)
            elif u < 1.0: p = (u - 0.58) / 0.42; self.drag_scale = 1.01 - 0.01 * (p * p * (3.0 - 2.0 * p))
            else: self.drag_scale, self.scale_spring = 1.0, None
        else: self.drag_scale += (1.0 - self.drag_scale) * min(1.0, dt * 12.0)

        drag_active = self.dragging and self.drag_moved
        self.drag_vis += ((1.0 if drag_active else 0.0) - self.drag_vis) * min(1.0, dt * (12.0 if drag_active else 6.0))
        if drag_active:
            self.move(QCursor.pos() - self.drag_offset)
            gx, gy = self.x() + self.CENTER, self.y() + self.CENTER
            step_d = math.hypot(gx - self._prev_center.x(), gy - self._prev_center.y())
            self._prev_center = QPoint(int(gx), int(gy))
            if step_d > 1.2:
                self.trail_retract = min(1.0, self.trail_retract + dt * 14.0)
                if not self.world_hist or math.hypot(gx - self.world_hist[0][0], gy - self.world_hist[0][1]) > 2.2:
                    self.world_hist.insert(0, (gx, gy)); self.world_hist = self.world_hist[:16]
            else:
                # Smoothly retract trail into the planet when held still
                self.trail_retract = max(0.0, self.trail_retract - dt * 5.8)
                if len(self.world_hist) > 1: self.world_hist.pop()
        else:
            self.trail_retract = max(0.0, self.trail_retract - dt * 5.5)
            if self.world_hist:
                if len(self.world_hist) > 1: self.world_hist.pop()
                else: self.world_hist.clear()
        self.spin_phase = (self.spin_phase + dt * 0.42) % 1.0; self.ring_angle = (self.ring_angle + dt * 28.0) % 360.0
        self.hover_t += ((1.0 if (self.hovered or self.dragging) else 0.0) - self.hover_t) * min(1.0, dt * 12.0)
        self.pulses = [p for p in self.pulses if (p.__setitem__("t", p["t"] + dt * 1.8) or True) and p["t"] < 1.0]
        self.update()

    def mouseMoveEvent(self, event):
        if self.dragging:
            if (QCursor.pos() - self.drag_start_cursor).manhattanLength() > 4: self.drag_moved = True
            return
        self.hovered = math.hypot(event.position().x() - self.CENTER, event.position().y() - self.CENTER) <= self.PLANET_R + 14.0
        self.setCursor(Qt.CursorShape.PointingHandCursor if self.hovered else Qt.CursorShape.ArrowCursor)

    def leaveEvent(self, event):
        if not self.dragging: self.hovered = False; self.setCursor(Qt.CursorShape.ArrowCursor)

    def mousePressEvent(self, event):
        if math.hypot(event.position().x() - self.CENTER, event.position().y() - self.CENTER) > self.PLANET_R + 14.0: return
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging, self.drag_moved, self.scale_spring, self.world_hist = True, False, None, [(self.x() + self.CENTER, self.y() + self.CENTER)]
            self.drag_start_cursor = QCursor.pos(); self.drag_offset = self.drag_start_cursor - self.pos()
            self._prev_center = QPoint(int(self.x() + self.CENTER), int(self.y() + self.CENTER)); self.setCursor(Qt.CursorShape.ClosedHandCursor)
        elif event.button() == Qt.MouseButton.RightButton:
            self.main_widget.open_single_planet_menu(self.pid, self.pos() + QPoint(int(self.CENTER), int(self.CENTER)), from_detached=True)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False; self.setCursor(Qt.CursorShape.PointingHandCursor if self.hovered else Qt.CursorShape.ArrowCursor)
            if self.drag_moved: self.scale_spring = {"t": 0.0, "start": self.drag_scale}
            else:
                self.pulses.append({"t": 0.0}); cmd = self.cfg.get("actions", {}).get(self.pid, {}).get("cmd", "")
                if cmd: win_launch(cmd)

    def paintEvent(self, event):
        lang = self.main_widget.lang(); painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing); painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        prog = ease_out_back(self.intro_t) if not self.closing else ease_out_cubic(self.intro_t)
        r = self.PLANET_R * (0.2 + 0.8 * prog) * self.drag_scale * (1.0 + self.hover_t * 0.06); c = QPointF(self.CENTER, self.CENTER)
        painter.save(); painter.setOpacity(ease_out_cubic(self.intro_t))
        if self.drag_vis > 0.01 and self.trail_retract > 0.02 and len(self.world_hist) >= 2:
            local_pts = [(self.CENTER, self.CENTER)] + [(gx - self.x(), gy - self.y()) for gx, gy in self.world_hist]
            draw_fast_curved_trail(painter, local_pts, 64.0 * self.trail_retract, r * 0.65, self.meta["glow"], int(125 * ease_out_cubic(self.drag_vis) * self.trail_retract), light_scale=1.1)
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor(255, 255, 255, 2)); painter.drawEllipse(c, self.PLANET_R + 14.0, self.PLANET_R + 14.0)
        glow_r = r * (1.58 + self.hover_t * 0.14); glow = QRadialGradient(c, glow_r); gc = QColor(self.meta["glow"]); gc.setAlpha(int(95 + self.hover_t * 70))
        glow.setColorAt(0.0, gc); glow.setColorAt(0.55, QColor(gc.red(), gc.green(), gc.blue(), int(32 + self.hover_t * 35))); glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(glow); painter.drawEllipse(c, glow_r, glow_r)
        if 1.0 - ease_out_cubic(self.drag_vis) > 0.02:
            painter.save(); painter.translate(c); painter.rotate(self.ring_angle); rc = QColor(self.meta["glow"]); rc.setAlpha(int((110 + self.hover_t * 110) * (1.0 - ease_out_cubic(self.drag_vis))))
            painter.setPen(QPen(rc, 1.8)); painter.setBrush(Qt.BrushStyle.NoBrush); rr = r + 8.5
            for k in range(3): painter.drawArc(QRectF(-rr, -rr, rr * 2, rr * 2), k * 120 * 16, 72 * 16)
            painter.restore()
        sphere = QRadialGradient(QPointF(self.CENTER - r * 0.35, self.CENTER - r * 0.35), r * 1.45)
        sphere.setColorAt(0.0, self.meta["color1"].lighter(128)); sphere.setColorAt(0.58, self.meta["color1"]); sphere.setColorAt(1.0, self.meta["color2"].darker(155))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(sphere); painter.drawEllipse(c, r, r)
        clip = QPainterPath(); clip.addEllipse(c, r, r); painter.save(); painter.setClipPath(clip, Qt.ClipOperation.IntersectClip)
        span = r * 2.6; shift_x = (self.spin_phase * span) % span
        for off in (-span, 0.0, span):
            fx = self.CENTER - span * 0.5 + shift_x + off
            if self.pid == "earth": painter.setBrush(QColor(46, 178, 92, 165)); painter.drawEllipse(QPointF(fx, self.CENTER - r * 0.12), r * 0.45, r * 0.30); painter.drawEllipse(QPointF(fx + r * 0.65, self.CENTER + r * 0.25), r * 0.34, r * 0.24); painter.setBrush(QColor(255, 255, 255, 95)); painter.drawEllipse(QPointF(fx + r * 0.25, self.CENTER - r * 0.42), r * 0.52, r * 0.14)
            elif self.pid == "mars": painter.setBrush(QColor(115, 32, 18, 120)); painter.drawEllipse(QPointF(fx, self.CENTER + r * 0.15), r * 0.38, r * 0.22); painter.setBrush(QColor(255, 245, 235, 110)); painter.drawEllipse(QPointF(self.CENTER, self.CENTER - r * 0.88), r * 0.44, r * 0.20)
            elif self.pid == "venus": painter.setBrush(QColor(255, 244, 200, 85)); painter.drawEllipse(QPointF(fx, self.CENTER - r * 0.22), r * 0.72, r * 0.20); painter.drawEllipse(QPointF(fx + r * 0.4, self.CENTER + r * 0.28), r * 0.65, r * 0.16)
            elif self.pid == "mercury": painter.setBrush(QColor(82, 76, 72, 120)); painter.drawEllipse(QPointF(fx, self.CENTER - r * 0.1), r * 0.18, r * 0.18); painter.drawEllipse(QPointF(fx + r * 0.55, self.CENTER + r * 0.24), r * 0.14, r * 0.14)
            elif self.pid == "uranus": painter.setBrush(QColor(210, 252, 255, 75)); painter.drawEllipse(QPointF(fx, self.CENTER - r * 0.18), r * 0.75, r * 0.14)
        shadow = QRadialGradient(QPointF(self.CENTER + r * 0.42, self.CENTER + r * 0.42), r * 1.18); shadow.setColorAt(0.0, QColor(4, 6, 18, 130)); shadow.setColorAt(0.6, QColor(4, 6, 18, 40)); shadow.setColorAt(1.0, QColor(4, 6, 18, 0))
        painter.setBrush(shadow); painter.drawEllipse(c, r, r)
        gm = self.cfg.get("actions", {}).get(self.pid, {}).get("graph", "none"); lbl = self.main_widget.planet_action_label(self.pid)
        if gm in ("cpu", "ram"):
            painter.setBrush(QColor(8, 12, 26, 165)); painter.drawEllipse(c, r * 0.88, r * 0.88); rc = QColor(self.meta["glow"]); rc.setAlpha(155); painter.setPen(QPen(rc, 1.1)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawEllipse(c, r * 0.88, r * 0.88)
            data = self.sys_mon.cpu_history if gm == "cpu" else self.sys_mon.ram_history; vn = self.sys_mon.cpu_percent if gm == "cpu" else float(self.sys_mon.ram_percent)
            gx, gy, gw, gh = c.x() - r * 0.68, c.y() - r * 0.10, r * 1.36, r * 0.54; painter.setPen(QPen(QColor(255, 255, 255, 26), 0.7)); painter.drawLine(QPointF(gx, gy + gh * 0.5), QPointF(gx + gw, gy + gh * 0.5)); painter.drawLine(QPointF(gx, gy + gh), QPointF(gx + gw, gy + gh))
            if len(data) >= 2:
                lp, fp = QPainterPath(), QPainterPath()
                for i, v in enumerate(data):
                    px, py = gx + (i / (len(data) - 1)) * gw, gy + gh - (clamp(v, 0.0, 100.0) / 100.0) * gh
                    if i == 0: lp.moveTo(px, py); fp.moveTo(px, gy + gh); fp.lineTo(px, py)
                    else: lp.lineTo(px, py); fp.lineTo(px, py)
                fp.lineTo(gx + gw, gy + gh); fp.closeSubpath(); fg = QLinearGradient(gx, gy, gx, gy + gh); fc = QColor(self.meta["glow"]); fc.setAlpha(135); fg.setColorAt(0.0, fc); fg.setColorAt(1.0, QColor(fc.red(), fc.green(), fc.blue(), 10))
                painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(fg); painter.drawPath(fp); painter.setPen(QPen(self.meta["glow"].lighter(130), 2.0)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawPath(lp)
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold)); painter.setPen(self.meta["glow"].lighter(140)); painter.drawText(QRectF(c.x() - r, c.y() - r * 0.68, r * 2, 16), Qt.AlignmentFlag.AlignCenter, f"{'CPU' if gm == 'cpu' else 'RAM'}  {vn:.0f}%")
            painter.setFont(QFont("Segoe UI", 7)); painter.setPen(QColor(220, 232, 250, 200)); painter.drawText(QRectF(c.x() - r * 0.72, c.y() + r * 0.50, r * 1.44, 16), Qt.AlignmentFlag.AlignCenter, lbl)
        else:
            pill = QRectF(c.x() - r * 0.78, c.y() - 19.0, r * 1.56, 38.0)
            painter.setPen(QPen(QColor(self.meta["glow"].red(), self.meta["glow"].green(), self.meta["glow"].blue(), int(130 + self.hover_t * 100)), 1.2)); painter.setBrush(QColor(8, 12, 24, int(165 + self.hover_t * 40))); painter.drawRoundedRect(pill, 12, 12)
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold)); painter.setPen(QColor(248, 251, 255)); painter.drawText(QRectF(pill.x() + 6, pill.y() + 2, pill.width() - 12, 18), Qt.AlignmentFlag.AlignCenter, lbl)
            painter.setFont(QFont("Segoe UI", 7)); painter.setPen(self.meta["glow"].lighter(135)); painter.drawText(QRectF(pill.x() + 6, pill.y() + 19, pill.width() - 12, 14), Qt.AlignmentFlag.AlignCenter, tr(lang, f"planet_{self.pid}"))
        painter.restore()
        for pulse in self.pulses:
            pt = ease_out_cubic(pulse["t"]); pr = r + pt * 36.0; pc = QColor(self.meta["glow"]); pc.setAlpha(int((1.0 - pt) * 210))
            painter.setPen(QPen(pc, 2.5 * (1.0 - pt) + 0.5)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawEllipse(c, pr, pr)
        painter.restore()


# ==============================================================================
#  Full-Screen Multi-Monitor Cosmic Events Overlay (Meteors, Giant Meteors)
# ==============================================================================

METEOR_COLORS = [
    QColor(255, 52, 52), QColor(255, 212, 64), QColor(255, 138, 36), QColor(255, 245, 72),
    QColor(218, 56, 224), QColor(168, 108, 255), QColor(48, 235, 212), QColor(38, 148, 255),
]


class CosmicFieldOverlay(QWidget):
    """Virtual-desktop overlay across all monitors for meteors, swarms, giant meteors, vapor trails & catch/throw."""

    def __init__(self, solar_widget):
        super().__init__(None)
        self.solar, self.cfg = solar_widget, solar_widget.cfg
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | (Qt.WindowType.WindowStaysOnTopHint if self.cfg.get("always_on_top", True) else Qt.WindowType(0))
        self.setWindowFlags(flags); self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); self.setMouseTracking(True)
        self._vrect = QRect(); self._sync_virtual_geometry(); self._click_through = True
        self.rng = random.Random(); self.meteors, self.vapor, self.sparks, self.debris = [], [], [], []
        self.next_event_timer = self.rng.uniform(5.0, 10.0); self.grabbed_meteor = None; self.throw_samples = []
        self._last_time = time.perf_counter(); self._timer = QTimer(self); self._timer.timeout.connect(self._tick); self._timer.start(16)
        self.show(); set_win32_click_through(self, True)

    def _sync_virtual_geometry(self):
        scr = QGuiApplication.primaryScreen()
        if scr is not None:
            vr = scr.virtualGeometry()
            if vr != self._vrect: self._vrect = vr; self.setGeometry(vr)

    def clear_all(self):
        self.meteors.clear(); self.vapor.clear(); self.sparks.clear(); self.debris.clear()
        self.grabbed_meteor = None; self._set_click_through(True)

    def _set_click_through(self, transparent: bool):
        if transparent != self._click_through: self._click_through = transparent; set_win32_click_through(self, transparent)

    def _find_meteor_near(self, global_pt: QPointF):
        best, best_d = None, 32.0
        for m in self.meteors:
            d = math.hypot(global_pt.x() - m["x"], global_pt.y() - m["y"])
            if d <= max(24.0, m["r"] + 16.0) and d < best_d: best_d, best = d, m
        return best

    def _make_meteor(self, gx: float, gy: float, vx: float, vy: float, r: float, col: QColor) -> dict:
        return {"x": gx, "y": gy, "vx": vx, "vy": vy, "r": r, "rot": self.rng.uniform(0.0, math.tau),
                "vrot": self.rng.uniform(-4.0, 4.0) if r < 7.0 else self.rng.uniform(-1.6, 1.6),
                "verts": [(i / 7.0 * math.tau, self.rng.uniform(0.72, 1.24)) for i in range(7)],
                "color": col, "history": [(gx, gy)], "vapor_acc": 0.0, "grabbed": False, "trail_retract": 1.0}

    def _spawn_cosmic_event(self):
        vr = self._vrect
        if vr.width() <= 0 or vr.height() <= 0: return
        rng = self.rng; from_top = rng.random() < 0.5
        max_left_y = vr.top() + vr.height() * 0.80
        if from_top:
            sx, sy = rng.uniform(vr.left() + 40.0, vr.right() - 80.0), vr.top() - 30.0
            tx, ty = sx + rng.uniform(-0.35, 0.85) * vr.height(), vr.bottom() + 60.0
        else:
            sx, sy = vr.left() - 30.0, rng.uniform(vr.top() + 30.0, max_left_y - 10.0)
            tx, ty = vr.right() + 60.0, sy + rng.uniform(-0.20, 0.65) * vr.height()

        dx, dy = tx - sx, ty - sy; dist = math.hypot(dx, dy) or 1.0; ux, uy = dx / dist, dy / dist; nx, ny = -uy, ux
        roll = rng.random()
        if roll < 0.08:
            # Rare giant meteor nearly the size of Neptune (r ~ 8.2..9.8)
            spd = rng.uniform(82.0, 125.0)
            self.meteors.append(self._make_meteor(sx, sy, ux * spd, uy * spd, rng.uniform(8.2, 9.8), rng.choice(METEOR_COLORS)))
        elif roll < 0.19:
            # Rare large swarm (6..12)
            base_speed = rng.uniform(115.0, 180.0); swarm_col = rng.choice(METEOR_COLORS)
            for _ in range(rng.randint(6, 12)):
                lat_off, lon_off = rng.uniform(-95.0, 95.0), rng.uniform(-165.0, 20.0)
                mx0, my0 = sx + nx * lat_off + ux * lon_off, sy + ny * lat_off + uy * lon_off
                if not from_top: my0 = min(my0, max_left_y)
                spd, aj = base_speed * rng.uniform(0.86, 1.14), rng.uniform(-0.09, 0.09); ca, sa = math.cos(aj), math.sin(aj)
                self.meteors.append(self._make_meteor(mx0, my0, (ux * ca - uy * sa) * spd, (ux * sa + uy * ca) * spd, rng.uniform(2.0, 4.2), swarm_col if rng.random() < 0.72 else rng.choice(METEOR_COLORS)))
        elif roll < 0.45:
            # Small swarm (2..5)
            base_speed = rng.uniform(120.0, 190.0); swarm_col = rng.choice(METEOR_COLORS)
            for _ in range(rng.randint(2, 5)):
                lat_off, lon_off = rng.uniform(-65.0, 65.0), rng.uniform(-100.0, 20.0)
                mx0, my0 = sx + nx * lat_off + ux * lon_off, sy + ny * lat_off + uy * lon_off
                if not from_top: my0 = min(my0, max_left_y)
                spd, aj = base_speed * rng.uniform(0.88, 1.12), rng.uniform(-0.08, 0.08); ca, sa = math.cos(aj), math.sin(aj)
                self.meteors.append(self._make_meteor(mx0, my0, (ux * ca - uy * sa) * spd, (ux * sa + uy * ca) * spd, rng.uniform(2.2, 4.6), swarm_col if rng.random() < 0.72 else rng.choice(METEOR_COLORS)))
        else:
            # Regular single meteor
            spd = rng.uniform(115.0, 192.0)
            self.meteors.append(self._make_meteor(sx, sy, ux * spd, uy * spd, rng.uniform(3.0, 6.4), rng.choice(METEOR_COLORS)))

    def _spawn_sun_sparks(self, ix: float, iy: float, nx: float, ny: float):
        base_ang = math.atan2(ny, nx)
        for _ in range(self.rng.randint(14, 22)):
            ang, spd = base_ang + self.rng.uniform(-1.35, 1.35), self.rng.uniform(75.0, 225.0)
            col = self.rng.choice([QColor(255, 250, 215), QColor(255, 205, 85), QColor(255, 125, 30)])
            self.sparks.append({"x": ix, "y": iy, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd, "life": 0.0, "max_life": self.rng.uniform(0.45, 0.85), "size": self.rng.uniform(1.4, 2.8), "color": col})

    def _spawn_planet_debris(self, ix: float, iy: float, nx: float, ny: float, p_color: QColor, count_range=(4, 6)):
        base_ang = math.atan2(ny, nx)
        for _ in range(self.rng.randint(*count_range)):
            ang, spd = base_ang + self.rng.uniform(-1.15, 1.15), self.rng.uniform(45.0, 140.0)
            self.debris.append({"x": ix, "y": iy, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd, "rot": self.rng.uniform(0.0, math.tau),
                                "vrot": self.rng.uniform(-8.0, 8.0), "size": self.rng.uniform(1.3, 2.6),
                                "verts": [(k / 5.0 * math.tau, self.rng.uniform(0.65, 1.25)) for k in range(5)],
                                "life": 0.0, "max_life": self.rng.uniform(0.85, 1.45), "color": p_color.darker(135)})

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            g_pos = QPointF(QCursor.pos()); m = self._find_meteor_near(g_pos)
            if m is not None:
                self.grabbed_meteor = m; m["grabbed"] = True; m["vx"] = m["vy"] = 0.0
                self.throw_samples = [(g_pos.x(), g_pos.y(), time.perf_counter())]; self.setCursor(Qt.CursorShape.ClosedHandCursor)

    def mouseMoveEvent(self, event):
        if self.grabbed_meteor is not None:
            now, gp = time.perf_counter(), QCursor.pos()
            self.grabbed_meteor["x"], self.grabbed_meteor["y"] = float(gp.x()), float(gp.y())
            self.throw_samples = [s for s in self.throw_samples + [(float(gp.x()), float(gp.y()), now)] if now - s[2] <= 0.10]

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.grabbed_meteor is not None:
            m = self.grabbed_meteor; m["grabbed"] = False; self.grabbed_meteor = None
            now = time.perf_counter(); samples = [s for s in self.throw_samples if now - s[2] <= 0.10]
            if len(samples) >= 2:
                dt_s = max(0.016, samples[-1][2] - samples[0][2])
                vx, vy = clamp((samples[-1][0] - samples[0][0]) / dt_s, -720.0, 720.0), clamp((samples[-1][1] - samples[0][1]) / dt_s, -720.0, 720.0)
                if math.hypot(vx, vy) < 25.0: vx, vy = 90.0, 60.0
            else: vx, vy = 120.0, 80.0
            m["vx"], m["vy"] = vx, vy; self.setCursor(Qt.CursorShape.ArrowCursor)

    def _tick(self):
        self._sync_virtual_geometry(); now = time.perf_counter(); dt = min(0.05, now - self._last_time); self._last_time = now
        g_cur = QPointF(QCursor.pos()); near_m = self.grabbed_meteor is not None or (self._find_meteor_near(g_cur) is not None)
        self._set_click_through(not near_m)
        if self.grabbed_meteor is not None:
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.grabbed_meteor["x"], self.grabbed_meteor["y"] = g_cur.x(), g_cur.y()
            self.throw_samples = [s for s in self.throw_samples + [(g_cur.x(), g_cur.y(), now)] if now - s[2] <= 0.10]
        elif near_m: self.setCursor(Qt.CursorShape.OpenHandCursor)

        if self.cfg.get("cosmic_events", True):
            self.next_event_timer -= dt
            if self.next_event_timer <= 0.0:
                self._spawn_cosmic_event(); self.next_event_timer = self.rng.uniform(20.0, 44.0)

        sun_gx, sun_gy, sun_r, dock_rect, vis_planets, vis_asteroids = self.solar.get_global_bodies()
        vr = self._vrect; alive_meteors = []

        for m in self.meteors:
            old_x, old_y = m["x"], m["y"]
            if not m["grabbed"]:
                for p, px, py, pr in vis_planets:
                    dx, dy = px - m["x"], py - m["y"]; d = math.hypot(dx, dy)
                    if pr < d < pr * 5.0 + 28.0:
                        grav = (p["radius"] ** 1.85) * 68.0
                        acc = min(400.0, grav / max(d * d, (pr * 1.4) ** 2))
                        m["vx"] += (dx / d) * acc * dt; m["vy"] += (dy / d) * acc * dt
                m["x"] += m["vx"] * dt; m["y"] += m["vy"] * dt

            m["rot"] = (m["rot"] + m["vrot"] * dt) % math.tau
            moved_d = math.hypot(m["x"] - old_x, m["y"] - old_y)

            # Retract meteor trail smoothly when held stationary; expand when moving
            if m["grabbed"] and moved_d < 1.2:
                m["trail_retract"] = max(0.0, m["trail_retract"] - dt * 5.8)
                if len(m["history"]) > 1:
                    m["history"].pop()
            else:
                m["trail_retract"] = min(1.0, m["trail_retract"] + dt * 12.0)
                if math.hypot(m["x"] - m["history"][0][0], m["y"] - m["history"][0][1]) >= 2.2:
                    m["history"].insert(0, (m["x"], m["y"]))
                    max_pts = int(14 + m["r"] * 4.5)
                    if len(m["history"]) > max_pts: m["history"] = m["history"][:max_pts]

            m["vapor_acc"] += moved_d
            if m["vapor_acc"] >= 16.0:
                m["vapor_acc"] = 0.0
                self.vapor.append({"x": m["x"], "y": m["y"], "vx": self.rng.uniform(-5.0, 5.0), "vy": self.rng.uniform(-5.0, 5.0),
                                   "r": m["r"] * 1.45, "color": m["color"], "life": 0.0, "max_life": 4.0})

            if not m["grabbed"] and (m["x"] < vr.left() - 220 or m["x"] > vr.right() + 220 or m["y"] < vr.top() - 220 or m["y"] > vr.bottom() + 220):
                continue

            if vis_asteroids and math.hypot(m["x"] - sun_gx, m["y"] - sun_gy) < 260.0:
                corridor_r = max(24.0, m["r"] * 6.5)
                for a, agx, agy, asz in vis_asteroids:
                    adx, ady = agx - m["x"], agy - m["y"]; adist = math.hypot(adx, ady)
                    if adist <= m["r"] + asz + 1.2:
                        if m["r"] > asz * 1.12:
                            a["respawn_t"] = self.rng.uniform(18.0, 30.0)
                            self._spawn_planet_debris(agx, agy, adx / (adist or 1.0), ady / (adist or 1.0), QColor(180, 172, 164), count_range=(2, 3))
                        else:
                            a["vx"] += m["vx"] * 0.25; a["vy"] += m["vy"] * 0.25
                    elif adist < corridor_r:
                        nx_a, ny_a = adx / (adist or 1.0), ady / (adist or 1.0)
                        push = (1.0 - adist / corridor_r) * 165.0 * dt
                        a["vx"] += nx_a * push * 8.0; a["vy"] += ny_a * push * 8.0

            sdx, sdy = m["x"] - sun_gx, m["y"] - sun_gy; sdist = math.hypot(sdx, sdy)
            if sdist <= sun_r + m["r"]:
                nx, ny = (sdx / sdist, sdy / sdist) if sdist > 0.01 else (1.0, 0.0)
                ix, iy = sun_gx + nx * sun_r, sun_gy + ny * sun_r
                if dock_rect is None or dock_rect.contains(int(ix), int(iy)):
                    self._spawn_sun_sparks(ix, iy, nx, ny)
                    if self.grabbed_meteor is m: self.grabbed_meteor = None
                    continue

            hit_body = False
            for p, px, py, pr in vis_planets:
                for moon, mx, my, mrad in p.get("_global_moons", []):
                    mdx, mdy = m["x"] - mx, m["y"] - my; mdist = math.hypot(mdx, mdy)
                    if mdist <= mrad + m["r"] + 2.5:
                        dur = self.rng.uniform(2.0, 4.0)
                        moon["knock_t"] = moon["knock_dur"] = dur
                        moon["vx"] = (m["vx"] if abs(m["vx"]) > 5 else mdx * 12.0) * 0.42 + self.rng.uniform(-24.0, 24.0)
                        moon["vy"] = (m["vy"] if abs(m["vy"]) > 5 else mdy * 12.0) * 0.42 + self.rng.uniform(-24.0, 24.0)
                        self._spawn_planet_debris(mx, my, mdx / (mdist or 1.0), mdy / (mdist or 1.0), moon["color1"], count_range=(2, 4))
                        hit_body = True; break
                if hit_body: break

                pdx, pdy = m["x"] - px, m["y"] - py; pdist = math.hypot(pdx, pdy)
                if pdist <= pr + m["r"]:
                    nx, ny = (pdx / pdist, pdy / pdist) if pdist > 0.01 else (1.0, 0.0)
                    p["impact_slow_t"] = 3.2; p["vx"] += m["vx"] * 0.06; p["vy"] += m["vy"] * 0.06
                    p["scars"].append({"lon0": math.asin(clamp(nx * 0.85, -0.92, 0.92)) - p["spin_phase"] * math.tau,
                                       "lat_y": clamp(ny * 0.78, -0.78, 0.78), "r": clamp((m["r"] / max(pr, 4.0)) * 0.72, 0.30, 0.85),
                                       "t": 18.0, "max_t": 18.0})
                    p["waves"].append({"nx": nx * 0.72, "ny": ny * 0.72, "t": 0.0, "max_t": 0.75})
                    debris_rng = (6, 9) if m["r"] > 7.5 else (4, 6)
                    self._spawn_planet_debris(px + nx * pr, py + ny * pr, nx, ny, p["color1"], count_range=debris_rng)
                    hit_body = True; break

            if hit_body:
                if self.grabbed_meteor is m: self.grabbed_meteor = None
                continue
            alive_meteors.append(m)

        self.meteors = alive_meteors
        self.vapor = [v for v in self.vapor if (v.__setitem__("life", v["life"] + dt) or v.__setitem__("x", v["x"] + v["vx"] * dt) or v.__setitem__("y", v["y"] + v["vy"] * dt) or True) and v["life"] < v["max_life"]]
        self.sparks = [s for s in self.sparks if (s.__setitem__("life", s["life"] + dt) or s.__setitem__("vx", s["vx"] * math.exp(-2.8 * dt)) or s.__setitem__("vy", s["vy"] * math.exp(-2.8 * dt)) or s.__setitem__("x", s["x"] + s["vx"] * dt) or s.__setitem__("y", s["y"] + s["vy"] * dt) or True) and s["life"] < s["max_life"]]
        self.debris = [d for d in self.debris if (d.__setitem__("life", d["life"] + dt) or d.__setitem__("vx", d["vx"] * math.exp(-1.6 * dt)) or d.__setitem__("vy", d["vy"] * math.exp(-1.6 * dt)) or d.__setitem__("x", d["x"] + d["vx"] * dt) or d.__setitem__("y", d["y"] + d["vy"] * dt) or d.__setitem__("rot", (d["rot"] + d["vrot"] * dt) % math.tau) or True) and d["life"] < d["max_life"]]
        self.update()

    def paintEvent(self, event):
        if not (self.meteors or self.vapor or self.sparks or self.debris):
            return
        painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        ox, oy = self._vrect.x(), self._vrect.y()

        for v in self.vapor:
            p = v["life"] / v["max_life"]; vr = v["r"] * (1.0 + 3.4 * p); op = ((1.0 - p) ** 1.6) * 0.14
            if op <= 0.005: continue
            painter.setOpacity(op)
            painter.drawPixmap(QRectF(v["x"] - ox - vr, v["y"] - oy - vr, vr * 2.0, vr * 2.0), get_glow_sprite(v["color"]), QRectF(0, 0, 64, 64))
        painter.setOpacity(1.0)

        for m in self.meteors:
            mx, my = m["x"] - ox, m["y"] - oy
            if m["trail_retract"] > 0.02 and len(m["history"]) >= 2:
                local_hist = [(mx, my)] + [(hx - ox, hy - oy) for hx, hy in m["history"]]
                draw_fast_curved_trail(painter, local_hist, (26.0 + m["r"] * 17.5) * m["trail_retract"], m["r"] * 0.90, m["color"], int(160 * m["trail_retract"]), light_scale=2.0)

            painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor(255, 255, 255, 2))
            painter.drawEllipse(QPointF(mx, my), max(20.0, m["r"] + 12.0), max(20.0, m["r"] + 12.0))

            poly = QPainterPath()
            for idx, (a, mul) in enumerate(m["verts"]):
                px, py = mx + math.cos(a + m["rot"]) * m["r"] * mul, my + math.sin(a + m["rot"]) * m["r"] * mul
                if idx == 0: poly.moveTo(px, py)
                else: poly.lineTo(px, py)
            poly.closeSubpath()
            painter.setPen(QPen(m["color"].lighter(125), 1.4))
            painter.setBrush(QColor(72, 64, 62))
            painter.drawPath(poly)

        for s in self.sparks:
            frac = 1.0 - (s["life"] / s["max_life"]); col = QColor(s["color"]); col.setAlpha(int(frac * 245))
            painter.setPen(QPen(col, s["size"] * frac, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            sx, sy = s["x"] - ox, s["y"] - oy; painter.drawLine(QPointF(sx, sy), QPointF(sx - s["vx"] * 0.035, sy - s["vy"] * 0.035))

        for d in self.debris:
            frac = 1.0 - (d["life"] / d["max_life"]); painter.save(); painter.setOpacity(frac); dx, dy = d["x"] - ox, d["y"] - oy
            poly = QPainterPath()
            for idx, (a, mul) in enumerate(d["verts"]):
                px, py = dx + math.cos(a + d["rot"]) * d["size"] * mul, dy + math.sin(a + d["rot"]) * d["size"] * mul
                if idx == 0: poly.moveTo(px, py)
                else: poly.lineTo(px, py)
            poly.closeSubpath(); painter.setPen(QPen(QColor(185, 165, 150, 180), 0.6)); painter.setBrush(d["color"]); painter.drawPath(poly); painter.restore()

class SolarSystemWidget(QWidget):
    WINDOW_SIZE = 800
    CENTER = 400
    SUN_RADIUS = 36.8
    SUN_HIT_RADIUS = 48.0
    DOCK_SNAP_DIST = 30
    UNDOCK_THRESHOLD = 40

    def __init__(self):
        super().__init__()
        self.cfg = load_config()
        self.sys_mon = SystemMonitor()

        if not self.cfg.get("autostart_initialized", False):
            set_autostart(True); self.cfg["autostart_initialized"] = True; save_config(self.cfg)
        elif is_autostart_enabled():
            set_autostart(True)

        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | (Qt.WindowType.WindowStaysOnTopHint if self.cfg.get("always_on_top", True) else Qt.WindowType(0))
        self.setWindowFlags(flags); self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True); self.resize(self.WINDOW_SIZE, self.WINDOW_SIZE)

        self.planets = [
            {"id": "mercury", "orbit": 71.8, "radius": 6.2, "period": 9.8, "angle": 0.6, "spin_phase": 0.1, "spin_speed": 0.22,
             "color1": QColor(222, 214, 204), "color2": QColor(115, 108, 102), "glow": QColor(210, 200, 185), "dock_visible": True},
            {"id": "venus", "orbit": 104.3, "radius": 8.7, "period": 16.2, "angle": 2.4, "spin_phase": 0.4, "spin_speed": -0.16,
             "color1": QColor(255, 230, 175), "color2": QColor(196, 128, 56), "glow": QColor(255, 200, 120), "dock_visible": True},
            {"id": "earth", "orbit": 140.2, "radius": 10.1, "period": 26.0, "angle": 4.1, "spin_phase": 0.2, "spin_speed": 0.35,
             "color1": QColor(72, 168, 255), "color2": QColor(24, 86, 178), "glow": QColor(88, 210, 255), "dock_visible": False,
             "moons": [{"orbit": 17.5, "radius": 2.7, "period": 4.6, "angle": 0.9, "color1": QColor(232, 238, 245), "color2": QColor(135, 142, 155), "craters": True}]},
            {"id": "mars", "orbit": 174.4, "radius": 7.9, "period": 36.5, "angle": 1.3, "spin_phase": 0.7, "spin_speed": 0.32,
             "color1": QColor(238, 114, 72), "color2": QColor(138, 44, 24), "glow": QColor(255, 112, 74), "dock_visible": False,
             "moons": [{"orbit": 13.2, "radius": 1.6, "period": 2.6, "angle": 0.3, "color1": QColor(202, 170, 155), "color2": QColor(108, 82, 72)},
                       {"orbit": 17.0, "radius": 1.3, "period": 4.1, "angle": 3.7, "color1": QColor(186, 160, 148), "color2": QColor(96, 76, 68)}]},
            {"id": "jupiter", "orbit": 229.1, "radius": 17.6, "period": 58.0, "angle": 5.2, "spin_phase": 0.5, "spin_speed": 0.55,
             "color1": QColor(244, 216, 178), "color2": QColor(168, 96, 56), "glow": QColor(245, 190, 130), "dock_visible": False,
             "moons": [{"orbit": 24.2, "radius": 2.3, "period": 3.8, "angle": 0.4, "color1": QColor(255, 224, 110), "color2": QColor(198, 118, 36), "glow": QColor(255, 195, 75)},
                       {"orbit": 29.4, "radius": 2.1, "period": 5.6, "angle": 2.4, "color1": QColor(235, 244, 255), "color2": QColor(148, 172, 202), "glow": QColor(185, 225, 255)},
                       {"orbit": 35.0, "radius": 2.7, "period": 8.2, "angle": 4.5, "color1": QColor(208, 194, 178), "color2": QColor(118, 108, 96)},
                       {"orbit": 40.8, "radius": 2.4, "period": 11.5, "angle": 1.4, "color1": QColor(162, 146, 134), "color2": QColor(82, 72, 66)}]},
            {"id": "saturn", "orbit": 275.3, "radius": 14.1, "period": 78.0, "angle": 3.3, "spin_phase": 0.3, "spin_speed": 0.48,
             "color1": QColor(248, 228, 174), "color2": QColor(178, 144, 86), "glow": QColor(245, 220, 155), "dock_visible": False, "rings": True,
             "moons": [{"orbit": 29.8, "radius": 1.7, "period": 4.2, "angle": 1.1, "color1": QColor(242, 250, 255), "color2": QColor(158, 194, 217), "glow": QColor(205, 240, 255)},
                       {"orbit": 36.2, "radius": 2.8, "period": 7.6, "angle": 4.2, "color1": QColor(255, 195, 108), "color2": QColor(184, 106, 34), "glow": QColor(255, 174, 66)}]},
            {"id": "uranus", "orbit": 309.5, "radius": 10.5, "period": 104.0, "angle": 0.2, "spin_phase": 0.8, "spin_speed": -0.34,
             "color1": QColor(156, 242, 250), "color2": QColor(58, 162, 182), "glow": QColor(125, 236, 255), "dock_visible": False, "ice_ring": True,
             "moons": [{"orbit": 21.5, "radius": 1.9, "period": 5.4, "angle": 2.2, "color1": QColor(198, 240, 248), "color2": QColor(96, 148, 162)}]},
            {"id": "neptune", "orbit": 338.6, "radius": 10.1, "period": 130.0, "angle": 4.8, "spin_phase": 0.6, "spin_speed": 0.40,
             "color1": QColor(86, 152, 255), "color2": QColor(24, 58, 162), "glow": QColor(80, 145, 255), "dock_visible": False,
             "moons": [{"orbit": 20.5, "radius": 2.2, "period": -5.0, "angle": 0.7, "color1": QColor(228, 220, 242), "color2": QColor(122, 114, 152), "glow": QColor(175, 185, 255)}]},
        ]
        for p in self.planets:
            p["off_x"] = p["off_y"] = p["vx"] = p["vy"] = p["impact_slow_t"] = 0.0
            p["scars"], p["waves"], p["world_hist"] = [], [], []
            for m in p.get("moons", []):
                m["off_x"] = m["off_y"] = m["vx"] = m["vy"] = m["knock_t"] = 0.0
                m["knock_dur"] = 3.0

        rng = random.Random(42)
        self.asteroids = [
            {"r": rng.uniform(188.0, 207.0), "angle": rng.uniform(0.0, math.tau),
             "speed": rng.uniform(0.065, 0.118), "size": rng.uniform(0.95, 2.55),
             "alpha": rng.randint(115, 210), "off_x": 0.0, "off_y": 0.0, "vx": 0.0, "vy": 0.0,
             "respawn_t": 0.0, "color": rng.choice([QColor(188, 180, 170), QColor(158, 148, 138), QColor(208, 196, 180)])}
            for _ in range(115)
        ]

        self.intro_t = self.sun_hover = self.drag_vis = 0.0
        self.drag_orbit_mult = self.system_scale = self.trail_retract = 1.0
        self.planet_hover = {p["id"]: 0.0 for p in self.planets}
        self.planet_speed_mult = {p["id"]: 1.0 for p in self.planets}
        self.hovered_target = self.active_popup = self.menu_tracked_planet_id = self.active_dialog = self.globe_widget = self.scale_spring = self.dock_preview = self.snap_anim = None
        self.click_pulses, self.detached_planets, self.sun_world_hist = [], {}, []
        self.dragging = self.drag_moved = False
        self.drag_start_cursor = self.drag_offset = QPoint()

        self.is_docked = bool(self.cfg.get("docked", False))
        self.dock_edge = self.cfg.get("dock_edge", None)
        self.docked_screen_rect = None
        self.dock_blend = 1.0 if self.is_docked else 0.0

        self._restore_position()
        self._prev_sun_global = self.pos() + QPoint(self.CENTER, self.CENTER)
        self._smooth_mdx = self._smooth_mdy = 0.0
        self._init_tray()
        self.field_overlay = CosmicFieldOverlay(self)

        self._last_time, self._sys_timer = time.perf_counter(), 0.0
        self.timer = QTimer(self); self.timer.timeout.connect(self._tick); self.timer.start(16)

    def lang(self) -> str: return self.cfg.get("language", "ru")

    def planet_action_label(self, pid: str) -> str:
        cur = self.cfg.get("actions", {}).get(pid, {}).get("label", "")
        return tr(self.lang(), f"desc_{pid}") if is_default_planet_label(pid, cur) else cur

    def get_sun_datetime(self) -> tuple[datetime, str, str | None]:
        """Returns (datetime, utc_str, country_id_or_None) synced to selected Earth timezone."""
        loc = self.cfg.get("earth_location")
        if loc and loc.get("tz"):
            dt_now, utc_s = get_tz_datetime(loc["tz"], loc.get("offset", 0.0))
            return dt_now, utc_s, loc.get("id")
        dt_now, utc_s = get_tz_datetime(None, 0.0)
        return dt_now, utc_s, None

    def get_global_bodies(self):
        sun_gx, sun_gy = float(self.x() + self.CENTER), float(self.y() + self.CENTER)
        sun_r = self.SUN_RADIUS * self.system_scale
        dock_rect = self.docked_screen_rect if (self.dock_blend > 0.05 and self.docked_screen_rect is not None) else None
        vis_planets = []
        for idx, p in enumerate(self.planets):
            px, py, vis = self._planet_screen_pos(p, idx)
            if vis < 0.35: continue
            gx, gy = self.x() + px, self.y() + py
            if dock_rect is not None and not dock_rect.contains(int(gx), int(gy)): continue
            hv = self.planet_hover[p["id"]]
            pr = p["radius"] * self.system_scale * (1.0 + hv * 0.30) * (0.4 + 0.6 * vis)
            g_moons = []
            for m in p.get("moons", []):
                mr = m["orbit"] * self.system_scale * (1.0 + hv * 0.22)
                mrad = m["radius"] * self.system_scale * (1.0 + hv * 0.15)
                g_moons.append((m, gx + math.cos(m["angle"]) * mr + m["off_x"], gy + math.sin(m["angle"]) * mr + m["off_y"], mrad))
            p["_global_moons"] = g_moons
            vis_planets.append((p, gx, gy, pr))

        vis_asteroids = []
        if self.dock_blend < 0.85 and self.intro_t > 0.4:
            for a in self.asteroids:
                if a["respawn_t"] > 0.0: continue
                r = a["r"] * self.system_scale * (1.0 - 0.14 * self.dock_blend)
                agx, agy = sun_gx + math.cos(a["angle"]) * r + a["off_x"], sun_gy + math.sin(a["angle"]) * r + a["off_y"]
                if dock_rect is not None and not dock_rect.contains(int(agx), int(agy)): continue
                vis_asteroids.append((a, agx, agy, a["size"] * self.system_scale))
        return sun_gx, sun_gy, sun_r, dock_rect, vis_planets, vis_asteroids

    def _restore_position(self):
        screens = QGuiApplication.screens()
        if not screens: return
        sp = self.cfg.get("sun_pos")
        if self.is_docked and self.dock_edge in ("left", "right", "top", "bottom"):
            idx = self.cfg.get("dock_screen_index", 0)
            srect = (screens[idx] if 0 <= idx < len(screens) else screens[0]).geometry()
            self.docked_screen_rect = srect
            sx, sy = self._calc_dock_sun_coords(self.dock_edge, srect, QPoint(sp[0], sp[1]) if sp else srect.center())
            self.move(sx - self.CENTER, sy - self.CENTER); return
        if sp and len(sp) == 2 and QGuiApplication.screenAt(QPoint(int(sp[0]), int(sp[1]))) is not None:
            self.move(int(sp[0]) - self.CENTER, int(sp[1]) - self.CENTER); return
        c = QGuiApplication.primaryScreen().availableGeometry().center(); self.move(c.x() - self.CENTER, c.y() - self.CENTER)

    def _save_position(self):
        sg = self.pos() + QPoint(self.CENTER, self.CENTER)
        self.cfg["sun_pos"], self.cfg["docked"], self.cfg["dock_edge"] = [sg.x(), sg.y()], self.is_docked, self.dock_edge
        if self.docked_screen_rect is not None:
            for i, s in enumerate(QGuiApplication.screens()):
                if s.geometry() == self.docked_screen_rect: self.cfg["dock_screen_index"] = i; break
        save_config(self.cfg)

    def _find_screen_for_point(self, pt: QPoint):
        scr = QGuiApplication.screenAt(pt)
        if scr is not None: return scr
        return min(QGuiApplication.screens(), key=lambda s: (pt.x() - clamp(pt.x(), s.geometry().left(), s.geometry().right())) ** 2 + (pt.y() - clamp(pt.y(), s.geometry().top(), s.geometry().bottom())) ** 2)

    @staticmethod
    def _is_outer_edge(edge: str, srect: QRect, sun_pt: QPoint) -> bool:
        px, py = int(clamp(sun_pt.x(), srect.left() + 20, srect.right() - 20)), int(clamp(sun_pt.y(), srect.top() + 20, srect.bottom() - 20))
        return QGuiApplication.screenAt({"left": QPoint(srect.left() - 24, py), "right": QPoint(srect.right() + 24, py), "top": QPoint(px, srect.top() - 24), "bottom": QPoint(px, srect.bottom() + 24)}[edge]) is None

    def _detect_dock_candidate(self, sun_pt: QPoint, allow_internal: bool):
        g = self._find_screen_for_point(sun_pt).geometry()
        cands = [("left", 0 if (sun_pt.x() <= g.left() and self._is_outer_edge("left", g, sun_pt)) else abs(sun_pt.x() - g.left()), g),
                 ("right", 0 if (sun_pt.x() >= g.left() + g.width() and self._is_outer_edge("right", g, sun_pt)) else abs(sun_pt.x() - (g.left() + g.width())), g),
                 ("top", 0 if (sun_pt.y() <= g.top() and self._is_outer_edge("top", g, sun_pt)) else abs(sun_pt.y() - g.top()), g),
                 ("bottom", 0 if (sun_pt.y() >= g.top() + g.height() and self._is_outer_edge("bottom", g, sun_pt)) else abs(sun_pt.y() - (g.top() + g.height())), g)]
        valid = [(e, d, r) for e, d, r in cands if d <= self.DOCK_SNAP_DIST and (allow_internal or self._is_outer_edge(e, r, sun_pt))]
        return (lambda item: (item[0], item[2]))(min(valid, key=lambda x: x[1])) if valid else None

    def _calc_dock_sun_coords(self, edge: str, srect: QRect, sun_pt: QPoint) -> tuple[int, int]:
        m = 65
        if edge == "left": return srect.left(), int(clamp(sun_pt.y(), srect.top() + m, srect.top() + srect.height() - m))
        if edge == "right": return srect.left() + srect.width(), int(clamp(sun_pt.y(), srect.top() + m, srect.top() + srect.height() - m))
        if edge == "top": return int(clamp(sun_pt.x(), srect.left() + m, srect.left() + srect.width() - m)), srect.top()
        return int(clamp(sun_pt.x(), srect.left() + m, srect.left() + srect.width() - m)), srect.top() + srect.height()

    def _clamp_to_outer_edges(self, sun_pt: QPoint) -> QPoint:
        g = self._find_screen_for_point(sun_pt).geometry(); x, y = sun_pt.x(), sun_pt.y()
        if x < g.left() and self._is_outer_edge("left", g, sun_pt): x = g.left()
        if x > g.left() + g.width() and self._is_outer_edge("right", g, sun_pt): x = g.left() + g.width()
        if y < g.top() and self._is_outer_edge("top", g, sun_pt): y = g.top()
        if y > g.top() + g.height() and self._is_outer_edge("bottom", g, sun_pt): y = g.top() + g.height()
        return QPoint(x, y)

    def dock_to_nearest_edge(self):
        sun_pt = self.pos() + QPoint(self.CENTER, self.CENTER); g = self._find_screen_for_point(sun_pt).geometry()
        edge = min([("left", abs(sun_pt.x() - g.left())), ("right", abs(sun_pt.x() - (g.left() + g.width()))), ("top", abs(sun_pt.y() - g.top())), ("bottom", abs(sun_pt.y() - (g.top() + g.height())))], key=lambda item: item[1])[0]
        tx, ty = self._calc_dock_sun_coords(edge, g, sun_pt); self.is_docked, self.dock_edge, self.docked_screen_rect = True, edge, g
        self.snap_anim = {"start": self.pos(), "end": QPoint(tx - self.CENTER, ty - self.CENTER), "t": 0.0}; self._save_position()

    def undock_to_screen_center(self):
        c = self._find_screen_for_point(self.pos() + QPoint(self.CENTER, self.CENTER)).availableGeometry().center()
        self.is_docked, self.dock_edge = False, None; self.snap_anim = {"start": self.pos(), "end": QPoint(c.x() - self.CENTER, c.y() - self.CENTER), "t": 0.0}; self._save_position()

    def _init_tray(self):
        pm = QPixmap(32, 32); pm.fill(Qt.GlobalColor.transparent); p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QRadialGradient(16, 16, 15); g.setColorAt(0.0, QColor(255, 250, 210)); g.setColorAt(0.55, QColor(255, 165, 45)); g.setColorAt(1.0, QColor(255, 90, 0, 0))
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(g); p.drawEllipse(1, 1, 30, 30); p.end()
        self.tray = QSystemTrayIcon(QIcon(pm), self); menu = QMenu(); menu.aboutToShow.connect(self._sync_tray_states)
        self.act_center = QAction(self); self.act_center.triggered.connect(self.undock_to_screen_center); menu.addAction(self.act_center)
        self.act_dock = QAction(self); self.act_dock.triggered.connect(self._toggle_dock); menu.addAction(self.act_dock)
        self.act_top = QAction(self, checkable=True); self.act_top.triggered.connect(self._toggle_always_on_top); menu.addAction(self.act_top)
        self.act_pause = QAction(self, checkable=True); self.act_pause.triggered.connect(self._toggle_pause); menu.addAction(self.act_pause)
        self.act_events = QAction(self, checkable=True); self.act_events.triggered.connect(self._toggle_cosmic_events); menu.addAction(self.act_events)
        self.act_autostart = QAction(self, checkable=True); self.act_autostart.triggered.connect(self._toggle_autostart); menu.addAction(self.act_autostart)
        menu.addSeparator(); self.lang_menu = QMenu(menu); self.lang_group = QActionGroup(self); self.lang_group.setExclusive(True); self.lang_actions = {}
        for code, native_name in LANGUAGES:
            act = QAction(native_name, self, checkable=True); act.triggered.connect(lambda checked, c=code: self._set_language(c))
            self.lang_group.addAction(act); self.lang_menu.addAction(act); self.lang_actions[code] = act
        menu.addMenu(self.lang_menu); menu.addSeparator()
        self.act_cfg = QAction(self); self.act_cfg.triggered.connect(lambda: win_launch(str(CONFIG_PATH))); menu.addAction(self.act_cfg)
        self.act_reload = QAction(self); self.act_reload.triggered.connect(self._reload_config); menu.addAction(self.act_reload)
        menu.addSeparator(); self.act_exit = QAction(self); self.act_exit.triggered.connect(self._quit_app); menu.addAction(self.act_exit)
        self.tray.setContextMenu(menu); self.tray.activated.connect(self._on_tray_activated); self._retranslate_tray(); self._sync_tray_states(); self.tray.show()

    def _sync_tray_states(self):
        self.act_top.setChecked(self.cfg.get("always_on_top", True)); self.act_pause.setChecked(self.cfg.get("paused", False))
        self.act_events.setChecked(self.cfg.get("cosmic_events", True)); self.act_autostart.setChecked(is_autostart_enabled())

    def _retranslate_tray(self):
        l = self.lang(); self.tray.setToolTip(tr(l, "tray_tooltip"))
        for act, k in ((self.act_center, "tray_center"), (self.act_dock, "tray_dock"), (self.act_top, "tray_top"), (self.act_pause, "tray_pause"),
                       (self.act_events, "tray_events"), (self.act_autostart, "tray_autostart"), (self.act_cfg, "tray_open_cfg"), (self.act_reload, "tray_reload"), (self.act_exit, "tray_exit")):
            act.setText(tr(l, k))
        self.lang_menu.setTitle(tr(l, "tray_lang"))
        for code, act in self.lang_actions.items(): act.setChecked(code == l)

    def _set_language(self, code: str):
        if code not in TRANSLATIONS: return
        self.cfg["language"] = code; save_config(self.cfg); self._retranslate_tray()
        if self.active_popup is not None: self.active_popup.close_animated()
        if self.globe_widget is not None: self.globe_widget.update()
        for w in self.detached_planets.values(): w.update()
        self.update()

    def _toggle_cosmic_events(self):
        val = not self.cfg.get("cosmic_events", True); self.cfg["cosmic_events"] = val; self.act_events.setChecked(val); save_config(self.cfg)
        if not val: self.field_overlay.clear_all()
        else: self.field_overlay.next_event_timer = self.field_overlay.rng.uniform(2.0, 5.0)

    def _toggle_autostart(self): set_autostart(not is_autostart_enabled()); self.act_autostart.setChecked(is_autostart_enabled())

    def _quit_app(self):
        for w in list(self.detached_planets.values()) + [self.globe_widget, self.field_overlay]:
            if w is not None:
                try: w.close()
                except Exception: pass
        QApplication.instance().quit()

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick): self.raise_(); self.activateWindow()

    def _toggle_dock(self):
        if self.is_docked:
            sun_pt = self.pos() + QPoint(self.CENTER, self.CENTER); g = self._find_screen_for_point(sun_pt).availableGeometry(); tx, ty = sun_pt.x(), sun_pt.y()
            if self.dock_edge == "left": tx = g.left() + 190
            elif self.dock_edge == "right": tx = g.left() + g.width() - 190
            elif self.dock_edge == "top": ty = g.top() + 190
            elif self.dock_edge == "bottom": ty = g.top() + g.height() - 190
            self.is_docked, self.dock_edge = False, None; self.snap_anim = {"start": self.pos(), "end": QPoint(tx - self.CENTER, ty - self.CENTER), "t": 0.0}; self._save_position()
        else: self.dock_to_nearest_edge()

    def _toggle_always_on_top(self):
        val = not self.cfg.get("always_on_top", True); self.cfg["always_on_top"] = val; self.act_top.setChecked(val); save_config(self.cfg)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, val); self.show()
        for w in list(self.detached_planets.values()) + [self.field_overlay]:
            w.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, val); w.show()
        set_win32_click_through(self.field_overlay, self.field_overlay._click_through)

    def _toggle_pause(self): val = not self.cfg.get("paused", False); self.cfg["paused"] = val; self.act_pause.setChecked(val); save_config(self.cfg)
    def _reload_config(self): self.cfg = load_config(); self._retranslate_tray(); self._sync_tray_states()

    # --------------------------------------------------------------------------
    #  Main 60 FPS Loop (Synchronized Drag + Retracting Trails + Asteroid Physics)
    # --------------------------------------------------------------------------

    def _tick(self):
        now = time.perf_counter(); dt = min(0.05, now - self._last_time); self._last_time = now
        self._sys_timer += dt
        if self._sys_timer >= 0.85: self._sys_timer = 0.0; self.sys_mon.update()
        if self.intro_t < 1.0: self.intro_t = min(1.0, self.intro_t + dt * 0.85)

        target_dock = 1.0 if self.is_docked else 0.0
        if abs(self.dock_blend - target_dock) > 0.001:
            step = dt * 4.5
            self.dock_blend = min(target_dock, self.dock_blend + step) if self.dock_blend < target_dock else max(target_dock, self.dock_blend - step)

        if self.dragging:
            g_cur = QCursor.pos()
            if (g_cur - self.drag_start_cursor).manhattanLength() > 4: self.drag_moved = True
            if self.drag_moved:
                raw_sun = g_cur - self.drag_offset + QPoint(self.CENTER, self.CENTER)
                allow_internal = bool(QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier)
                if self.is_docked and self.docked_screen_rect is not None and self.dock_edge:
                    g = self.docked_screen_rect
                    pull = {"left": raw_sun.x() - g.left(), "right": (g.left() + g.width()) - raw_sun.x(), "top": raw_sun.y() - g.top(), "bottom": (g.top() + g.height()) - raw_sun.y()}[self.dock_edge]
                    if pull >= self.UNDOCK_THRESHOLD or (pull <= -self.UNDOCK_THRESHOLD and not self._is_outer_edge(self.dock_edge, g, raw_sun)):
                        self.is_docked, self.dock_edge = False, None; clamped = self._clamp_to_outer_edges(raw_sun)
                        self.move(clamped.x() - self.CENTER, clamped.y() - self.CENTER)
                    else:
                        sx, sy = self._calc_dock_sun_coords(self.dock_edge, g, raw_sun); self.move(sx - self.CENTER, sy - self.CENTER)
                    self.dock_preview = None
                else:
                    clamped = self._clamp_to_outer_edges(raw_sun); self.move(clamped.x() - self.CENTER, clamped.y() - self.CENTER)
                    self.dock_preview = self._detect_dock_candidate(raw_sun, allow_internal)
        elif self.snap_anim is not None:
            self.snap_anim["t"] += dt * 4.6; t = ease_out_cubic(self.snap_anim["t"])
            sx, sy = self.snap_anim["start"].x(), self.snap_anim["start"].y(); ex, ey = self.snap_anim["end"].x(), self.snap_anim["end"].y()
            self.move(int(sx + (ex - sx) * t), int(sy + (ey - sy) * t))
            if self.snap_anim["t"] >= 1.0: self.move(ex, ey); self.snap_anim = None

        if self.dragging and self.drag_moved:
            self.scale_spring = None; self.system_scale += (0.90 - self.system_scale) * min(1.0, dt * 14.0)
        elif self.scale_spring is not None:
            self.scale_spring["t"] += dt / 0.42; u, s0 = self.scale_spring["t"], self.scale_spring["start"]
            if u < 0.58: self.system_scale = s0 + (1.01 - s0) * ease_out_cubic(u / 0.58)
            elif u < 1.0: p = (u - 0.58) / 0.42; self.system_scale = 1.01 - 0.01 * (p * p * (3.0 - 2.0 * p))
            else: self.system_scale, self.scale_spring = 1.0, None
        else: self.system_scale += (1.0 - self.system_scale) * min(1.0, dt * 12.0)

        drag_active = self.dragging and self.drag_moved
        self.drag_vis += ((1.0 if drag_active else 0.0) - self.drag_vis) * min(1.0, dt * (12.0 if drag_active else 6.0))
        self.drag_orbit_mult += ((0.0 if drag_active else 1.0) - self.drag_orbit_mult) * min(1.0, dt * (22.0 if drag_active else 6.5))

        cur_sun_global = self.pos() + QPoint(self.CENTER, self.CENTER)
        raw_dx = clamp(float(cur_sun_global.x() - self._prev_sun_global.x()), -55.0, 55.0)
        raw_dy = clamp(float(cur_sun_global.y() - self._prev_sun_global.y()), -55.0, 55.0)
        self._prev_sun_global = cur_sun_global

        f_k = min(1.0, dt * 22.0)
        self._smooth_mdx += (raw_dx - self._smooth_mdx) * f_k
        self._smooth_mdy += (raw_dy - self._smooth_mdy) * f_k

        sun_moving = drag_active and (math.hypot(raw_dx, raw_dy) > 1.2)
        if sun_moving:
            self.trail_retract = min(1.0, self.trail_retract + dt * 14.0)
            sgx, sgy = float(cur_sun_global.x()), float(cur_sun_global.y())
            if not self.sun_world_hist or math.hypot(sgx - self.sun_world_hist[0][0], sgy - self.sun_world_hist[0][1]) > 2.2:
                self.sun_world_hist.insert(0, (sgx, sgy)); self.sun_world_hist = self.sun_world_hist[:20]
        else:
            # Retract trails smoothly back into the Sun & planets when held stationary or released
            self.trail_retract = max(0.0, self.trail_retract - dt * 5.8)
            if self.sun_world_hist:
                if len(self.sun_world_hist) > 1: self.sun_world_hist.pop()
                else: self.sun_world_hist.clear()

        paused = self.cfg.get("paused", False); speed_global = 0.0 if paused else float(self.cfg.get("orbit_speed", 1.0))

        for idx, p in enumerate(self.planets):
            pid = p["id"]; is_hov, is_tracked = (self.hovered_target == pid), (self.menu_tracked_planet_id == pid)
            self.planet_hover[pid] += ((1.0 if (is_hov or is_tracked) else 0.0) - self.planet_hover[pid]) * min(1.0, dt * 13.0)
            if p["impact_slow_t"] > 0.0: p["impact_slow_t"] = max(0.0, p["impact_slow_t"] - dt)
            impact_mult = 1.0 - 0.45 * (p["impact_slow_t"] / 3.2) if p["impact_slow_t"] > 0.0 else 1.0
            p["scars"] = [sc for sc in p["scars"] if (sc.__setitem__("t", sc["t"] - dt) or True) and sc["t"] > 0.0]
            p["waves"] = [wv for wv in p["waves"] if (wv.__setitem__("t", wv["t"] + dt) or True) and wv["t"] < wv["max_t"]]

            sm_target = (0.04 if is_tracked else (0.08 if is_hov else 1.0)) * impact_mult
            self.planet_speed_mult[pid] += (sm_target - self.planet_speed_mult[pid]) * min(1.0, dt * 12.0)

            if abs(self._smooth_mdx) > 0.02 or abs(self._smooth_mdy) > 0.02:
                gain = 0.52 + 0.42 * (p["orbit"] / 338.6)
                p["off_x"] -= self._smooth_mdx * gain; p["off_y"] -= self._smooth_mdy * gain
            max_off = 18.0 + p["orbit"] * 0.065; off_len = math.hypot(p["off_x"], p["off_y"])
            if off_len > max_off: p["off_x"] *= max_off / off_len; p["off_y"] *= max_off / off_len

            stiffness, damping = (28.0, 8.5) if drag_active else (68.0, 9.8)
            p["vx"] += (-stiffness * p["off_x"] - damping * p["vx"]) * dt; p["vy"] += (-stiffness * p["off_y"] - damping * p["vy"]) * dt
            p["off_x"] += p["vx"] * dt; p["off_y"] += p["vy"] * dt

            omega = (math.tau / p["period"]) * speed_global * self.planet_speed_mult[pid] * self.drag_orbit_mult
            p["angle"] = (p["angle"] + omega * dt) % math.tau
            if not paused: p["spin_phase"] = (p["spin_phase"] + p["spin_speed"] * dt) % 1.0

            px, py, _ = self._planet_screen_pos(p, idx); pgx, pgy = self.x() + px, self.y() + py
            if sun_moving:
                if not p["world_hist"] or math.hypot(pgx - p["world_hist"][0][0], pgy - p["world_hist"][0][1]) > 2.2:
                    p["world_hist"].insert(0, (pgx, pgy))
                    p["world_hist"] = p["world_hist"][:16]
            elif p["world_hist"]:
                if len(p["world_hist"]) > 1:
                    p["world_hist"].pop()
                else:
                    p["world_hist"].clear()

            # Moon orbits & 2-4s knock-off-orbit spring recovery
            for m in p.get("moons", []):
                m_slow = 0.25 if m["knock_t"] > 0.0 else 1.0
                m["angle"] = (m["angle"] + (math.tau / m["period"]) * speed_global * (0.35 + 0.65 * self.drag_orbit_mult) * m_slow * dt) % math.tau
                if m["knock_t"] > 0.0:
                    m["knock_t"] = max(0.0, m["knock_t"] - dt)
                    progress = 1.0 - (m["knock_t"] / max(0.1, m["knock_dur"]))
                    k_pull = 3.0 + 48.0 * (progress ** 2)
                    damp = 2.4 + 6.5 * progress
                    m["vx"] += (-k_pull * m["off_x"] - damp * m["vx"]) * dt
                    m["vy"] += (-k_pull * m["off_y"] - damp * m["vy"]) * dt
                    m["off_x"] += m["vx"] * dt
                    m["off_y"] += m["vy"] * dt
                    ml = math.hypot(m["off_x"], m["off_y"])
                    if ml > m["orbit"] * 1.9:
                        m["off_x"] *= (m["orbit"] * 1.9) / ml
                        m["off_y"] *= (m["orbit"] * 1.9) / ml
                elif abs(m["off_x"]) > 0.05 or abs(m["off_y"]) > 0.05 or abs(m["vx"]) > 0.1:
                    m["vx"] += (-55.0 * m["off_x"] - 10.5 * m["vx"]) * dt
                    m["vy"] += (-55.0 * m["off_y"] - 10.5 * m["vy"]) * dt
                    m["off_x"] += m["vx"] * dt
                    m["off_y"] += m["vy"] * dt
                else:
                    m["off_x"] = m["off_y"] = m["vx"] = m["vy"] = 0.0

        # Asteroid belt: orbital motion, drag inertia physics, corridor parting & respawn
        ast_stiff, ast_damp = (26.0, 8.2) if drag_active else (44.0, 7.8)
        for a in self.asteroids:
            if a["respawn_t"] > 0.0:
                a["respawn_t"] = max(0.0, a["respawn_t"] - dt)
                if a["respawn_t"] == 0.0:
                    a["off_x"] = a["off_y"] = a["vx"] = a["vy"] = 0.0
                continue
            if not paused:
                a["angle"] = (a["angle"] + a["speed"] * speed_global * self.drag_orbit_mult * dt) % math.tau
            if abs(self._smooth_mdx) > 0.02 or abs(self._smooth_mdy) > 0.02:
                a["off_x"] -= self._smooth_mdx * 0.72
                a["off_y"] -= self._smooth_mdy * 0.72
            al = math.hypot(a["off_x"], a["off_y"])
            if al > 32.0:
                a["off_x"] *= 32.0 / al
                a["off_y"] *= 32.0 / al
            if abs(a["off_x"]) > 0.01 or abs(a["off_y"]) > 0.01 or abs(a["vx"]) > 0.05 or abs(a["vy"]) > 0.05:
                a["vx"] += (-ast_stiff * a["off_x"] - ast_damp * a["vx"]) * dt
                a["vy"] += (-ast_stiff * a["off_y"] - ast_damp * a["vy"]) * dt
                a["off_x"] += a["vx"] * dt
                a["off_y"] += a["vy"] * dt
            else:
                a["off_x"] = a["off_y"] = a["vx"] = a["vy"] = 0.0

        self.sun_hover += ((1.0 if (self.hovered_target == "sun" or self.dragging) else 0.0) - self.sun_hover) * min(1.0, dt * 12.0)
        self.click_pulses = [pl for pl in self.click_pulses if (pl.__setitem__("t", pl["t"] + dt * 1.9) or True) and pl["t"] < 1.0]

        if self.active_popup is not None and self.menu_tracked_planet_id is not None:
            for idx, pl in enumerate(self.planets):
                if pl["id"] == self.menu_tracked_planet_id:
                    px, py, _ = self._planet_screen_pos(pl, idx)
                    self.active_popup.update_target_anchor(QPoint(int(round(self.x() + px)), int(round(self.y() + py))))
                    break
        self.update()

    # --------------------------------------------------------------------------
    #  Geometry, Hit-Testing, Mouse & Menu Actions
    # --------------------------------------------------------------------------

    def _planet_screen_pos(self, p: dict, idx: int) -> tuple[float, float, float]:
        local_intro = ease_out_back(clamp((self.intro_t * 1.35) - idx * 0.055, 0.0, 1.0))
        vis = 1.0 if p["dock_visible"] else (1.0 - ease_out_cubic(self.dock_blend))
        r = p["orbit"] * local_intro * self.system_scale * (1.0 if p["dock_visible"] else (1.0 - 0.14 * self.dock_blend))
        return self.CENTER + math.cos(p["angle"]) * r + p["off_x"] * vis, self.CENTER + math.sin(p["angle"]) * r + p["off_y"] * vis, vis

    def _is_point_visible_on_dock(self, local_pt: QPointF) -> bool:
        return self.docked_screen_rect.contains(QPoint(int(self.x() + local_pt.x()), int(self.y() + local_pt.y()))) if (self.dock_blend > 0.01 and self.docked_screen_rect is not None) else True

    def _hit_test(self, pos: QPointF):
        if not self._is_point_visible_on_dock(pos):
            return None
        if math.hypot(pos.x() - self.CENTER, pos.y() - self.CENTER) <= self.SUN_HIT_RADIUS * self.system_scale:
            return "sun"
        for idx, p in enumerate(self.planets):
            px, py, vis = self._planet_screen_pos(p, idx)
            if vis >= 0.25 and math.hypot(pos.x() - px, pos.y() - py) <= max(14.5, p["radius"] * self.system_scale + 9.5):
                return p["id"]
        return None

    def mouseMoveEvent(self, event):
        if self.dragging:
            if (QCursor.pos() - self.drag_start_cursor).manhattanLength() > 4:
                self.drag_moved = True
            return
        target = self._hit_test(event.position())
        self.hovered_target = target
        self.setCursor(Qt.CursorShape.OpenHandCursor if target == "sun" else (Qt.CursorShape.PointingHandCursor if target else Qt.CursorShape.ArrowCursor))

    def leaveEvent(self, event):
        if not self.dragging:
            self.hovered_target = None
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def mousePressEvent(self, event):
        target = self._hit_test(event.position())
        if event.button() == Qt.MouseButton.LeftButton:
            if target == "sun":
                self.dragging, self.drag_moved, self.snap_anim, self.scale_spring = True, False, None, None
                self.sun_world_hist = [(self.x() + self.CENTER, self.y() + self.CENTER)]
                for idx, p in enumerate(self.planets):
                    px, py, _ = self._planet_screen_pos(p, idx)
                    p["world_hist"] = [(self.x() + px, self.y() + py)]
                self.drag_start_cursor = QCursor.pos()
                self.drag_offset = self.drag_start_cursor - self.pos()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                return
            if target is not None:
                self._trigger_planet_left_click(target)
                return
        elif event.button() == Qt.MouseButton.RightButton:
            if target == "sun":
                self._open_sun_hud()
            elif target in SINGLE_BUTTON_PLANETS:
                idx, planet = next((i, p) for i, p in enumerate(self.planets) if p["id"] == target)
                px, py, _ = self._planet_screen_pos(planet, idx)
                self._spawn_pulse(px, py, planet["glow"], planet["radius"] + 34.0)
                self.open_single_planet_menu(target, QPoint(int(self.x() + px), int(self.y() + py)), from_detached=False)
            elif target is not None:
                self._trigger_planet_left_click(target)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            if not self.drag_moved:
                self.dock_preview = None
                self._spawn_pulse(self.CENTER, self.CENTER, QColor(255, 195, 75), 80.0)
                self._open_sun_hud()
                return
            self.scale_spring = {"t": 0.0, "start": self.system_scale}
            if self.dock_preview is not None:
                edge, rect = self.dock_preview
                self.dock_preview = None
                tx, ty = self._calc_dock_sun_coords(edge, rect, self.pos() + QPoint(self.CENTER, self.CENTER))
                self.is_docked, self.dock_edge, self.docked_screen_rect = True, edge, rect
                self.snap_anim = {"start": self.pos(), "end": QPoint(tx - self.CENTER, ty - self.CENTER), "t": 0.0}
            self._save_position()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._hit_test(event.position()) == "sun":
            self.dragging = False
            self.scale_spring = {"t": 0.0, "start": self.system_scale}
            self._toggle_dock()

    def _spawn_pulse(self, x: float, y: float, color: QColor, max_r: float = 48.0):
        self.click_pulses.append({"x": x, "y": y, "t": 0.0, "color": color, "max_r": max_r})

    def _on_popup_closed(self, popup):
        if self.active_popup is popup:
            self.active_popup = self.menu_tracked_planet_id = None

    def _show_popup(self, title: str, subtitle: str, accent: QColor, items: list, anchor: QPoint, columns: int = 1, track_pid: str | None = None):
        old = self.active_popup
        self.active_popup = None
        if old is not None:
            try: old.close()
            except Exception: pass
        self.menu_tracked_planet_id = track_pid
        popup = CosmicPopup(title, subtitle, accent, items, columns=columns)
        popup.closed_signal.connect(lambda p=popup: self._on_popup_closed(p))
        self.active_popup = popup
        popup.show_near(anchor)

    def _trigger_planet_left_click(self, pid: str):
        l = self.lang()
        idx, planet = next((i, p) for i, p in enumerate(self.planets) if p["id"] == pid)
        px, py, _ = self._planet_screen_pos(planet, idx)
        self._spawn_pulse(px, py, planet["glow"], planet["radius"] + 36.0)
        global_anchor = QPoint(int(self.x() + px), int(self.y() + py))

        if pid in SINGLE_BUTTON_PLANETS:
            cmd = self.cfg.get("actions", {}).get(pid, {}).get("cmd", "")
            if cmd: win_launch(cmd)
            return

        if pid == "jupiter":
            items = [
                {"text": tr(l, "jup_play"), "badge": "MEDIA", "callback": lambda: send_vk(0xB3), "close_on_click": False},
                {"text": tr(l, "jup_next"), "badge": "NEXT", "callback": lambda: send_vk(0xB0), "close_on_click": False},
                {"text": tr(l, "jup_prev"), "badge": "PREV", "callback": lambda: send_vk(0xB1), "close_on_click": False},
                {"text": tr(l, "jup_vup"), "badge": "VOL+", "callback": lambda: send_vk(0xAF), "close_on_click": False},
                {"text": tr(l, "jup_vdn"), "badge": "VOL-", "callback": lambda: send_vk(0xAE), "close_on_click": False},
                {"text": tr(l, "jup_mute"), "badge": "MUTE", "callback": lambda: send_vk(0xAD), "close_on_click": False},
            ]
            self._show_popup(tr(l, "jup_title"), tr(l, "jup_sub"), planet["glow"], items, global_anchor, track_pid=pid)
        elif pid == "saturn":
            items = [
                {"text": tr(l, "sat_set"), "badge": "Win+I", "callback": lambda: win_launch("ms-settings:")},
                {"text": tr(l, "sat_clip"), "badge": "CLIP", "callback": lambda: win_launch("ms-screenclip:")},
                {"text": tr(l, "sat_calc"), "badge": "CALC", "callback": lambda: win_launch("calc.exe")},
                {"text": tr(l, "sat_note"), "badge": "NOTE", "callback": lambda: win_launch("notepad.exe")},
                {"text": tr(l, "sat_cpl"), "badge": "CPL", "callback": lambda: win_launch("control.exe")},
            ]
            self._show_popup(tr(l, "sat_title"), tr(l, "sat_sub"), planet["glow"], items, global_anchor, track_pid=pid)
        elif pid == "neptune":
            items = [
                {"text": tr(l, "nep_desk"), "badge": "Win+D", "callback": show_desktop_toggle},
                {"text": tr(l, "nep_lock"), "badge": "LOCK", "callback": lambda: ctypes.windll.user32.LockWorkStation() if sys.platform == "win32" else None},
                {"text": tr(l, "nep_sleep"), "badge": "SLEEP", "callback": lambda: ctypes.windll.powrprof.SetSuspendState(0, 1, 0) if sys.platform == "win32" else None},
                {"text": tr(l, "nep_dock"), "badge": "DOCK", "callback": self._toggle_dock},
                {"text": tr(l, "nep_exit"), "badge": "EXIT", "danger": True, "callback": self._quit_app},
            ]
            self._show_popup(tr(l, "nep_title"), tr(l, "nep_sub"), planet["glow"], items, global_anchor, track_pid=pid)

    def _current_planet_global_anchor(self, pid: str, fallback: QPoint) -> QPoint:
        for idx, p in enumerate(self.planets):
            if p["id"] == pid:
                px, py, _ = self._planet_screen_pos(p, idx)
                return QPoint(int(self.x() + px), int(self.y() + py))
        return fallback

    def open_single_planet_menu(self, pid: str, anchor: QPoint, from_detached: bool = False):
        l = self.lang(); planet = next(p for p in self.planets if p["id"] == pid)
        pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
        label, pname, cmd = self.planet_action_label(pid), tr(l, f"planet_{pid}"), pcfg.get("cmd", "")
        graph_names = {"none": tr(l, "mode_btn"), "cpu": tr(l, "mode_cpu"), "ram": tr(l, "mode_ram")}
        short_cmd = (cmd[:24] + "…") if len(cmd) > 25 else cmd; track = None if from_detached else pid
        items = [{"text": tr(l, "pm_open") if pid not in self.detached_planets else tr(l, "pm_show"), "badge": "ORBIT+",
                  "callback": lambda: self._open_detached_planet(pid, self._current_planet_global_anchor(pid, anchor))}]
        if pid == "earth":
            loc = self.cfg.get("earth_location")
            items.append({
                "text": tr(l, "pm_loc"),
                "badge": country_name(loc.get("id", ""), l, loc.get("name", ""))[:10] if loc else "3D",
                "defer_callback": True,
                "callback": lambda: self._open_earth_globe(self._current_planet_global_anchor(pid, anchor)),
            })
        items.extend([
            {"text": tr(l, "pm_rename"), "badge": "NAME", "defer_callback": True, "callback": lambda: self._edit_planet_name(pid, self._current_planet_global_anchor(pid, anchor))},
            {"text": tr(l, "pm_path"), "badge": "PATH ▸", "defer_callback": True, "callback": lambda: self._open_path_presets_menu(pid, self._current_planet_global_anchor(pid, anchor), track)},
            {"text": tr(l, "pm_view"), "badge": graph_names.get(pcfg.get("graph", "none"), tr(l, "mode_btn")), "defer_callback": True, "callback": lambda: self._open_graph_mode_menu(pid, self._current_planet_global_anchor(pid, anchor), track)},
            {"text": tr(l, "pm_reset"), "badge": "RESET", "callback": lambda: self._reset_planet_defaults(pid)},
        ])
        if from_detached and pid in self.detached_planets:
            items.append({"text": tr(l, "pm_close"), "badge": "CLOSE", "danger": True, "callback": lambda: self.detached_planets[pid].close_animated()})
        self._show_popup(f"{pname} • {label}", tr(l, "pm_sub_path", cmd=short_cmd or tr(l, "not_set")), planet["glow"], items, anchor, track_pid=track)

    def _open_earth_globe(self, anchor: QPoint):
        if self.globe_widget is not None: self.globe_widget.raise_(); self.globe_widget.activateWindow(); return
        globe = EarthGlobeWidget(self, self.cfg.get("earth_location"))
        globe.location_selected.connect(self._on_earth_location_selected)
        globe.closed_signal.connect(lambda: setattr(self, "globe_widget", None))
        self.globe_widget = globe; globe.show_centered_near(anchor)

    def _on_earth_location_selected(self, loc: dict):
        self.cfg["earth_location"] = loc if loc else None; save_config(self.cfg)

    def _open_detached_planet(self, pid: str, anchor: QPoint):
        if pid in self.detached_planets: self.detached_planets[pid].pulse_attention(); return
        w = DetachedPlanetWidget(next(p for p in self.planets if p["id"] == pid), self)
        w.closed_signal.connect(lambda closed_id: self.detached_planets.pop(closed_id, None))
        self.detached_planets[pid] = w; w.show_at(anchor + QPoint(50, -30))

    def _edit_planet_name(self, pid: str, anchor: QPoint):
        l = self.lang(); planet = next(p for p in self.planets if p["id"] == pid)
        pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
        def on_save(new_name: str): pcfg["label"] = new_name; save_config(self.cfg)
        dlg = CosmicInputDialog(tr(l, "dlg_name_title", planet=tr(l, f"planet_{pid}")), tr(l, "dlg_name_sub"), self.planet_action_label(pid), planet["glow"], l, on_save)
        self.active_dialog = dlg; dlg.show_near(anchor)

    def _open_path_presets_menu(self, pid: str, anchor: QPoint, track_pid: str | None = None):
        l = self.lang(); planet = next(p for p in self.planets if p["id"] == pid)
        pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
        def apply_preset(new_label: str, new_cmd: str):
            pcfg["cmd"] = new_cmd
            if is_default_planet_label(pid, pcfg.get("label", "")): pcfg["label"] = new_label
            save_config(self.cfg)
        items = [{"text": tr(l, pk), "badge": b, "callback": lambda lbl=tr(l, pk), c=pc: apply_preset(lbl, c)} for pk, pc, b in PATH_PRESETS]
        items.append({"text": tr(l, "pick_file"), "badge": "FILE", "defer_callback": True, "callback": lambda: self._pick_file_for_planet(pid)})
        items.append({"text": tr(l, "pick_folder"), "badge": "DIR", "defer_callback": True, "callback": lambda: self._pick_folder_for_planet(pid)})
        items.append({"text": tr(l, "pick_manual"), "badge": "CUSTOM", "span_full": True, "defer_callback": True, "callback": lambda: self._edit_planet_path_manual(pid, anchor)})
        self._show_popup(tr(l, "presets_title", planet=tr(l, f"planet_{pid}")), tr(l, "presets_sub"), planet["glow"], items, anchor, columns=2, track_pid=track_pid)

    def _pick_file_for_planet(self, pid: str):
        l = self.lang()
        dlg = QFileDialog(None, tr(l, "fd_file_title"))
        dlg.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        dlg.setOption(QFileDialog.Option.DontResolveSymlinks, True)
        dlg.setFileMode(QFileDialog.FileMode.ExistingFile)
        dlg.setNameFilter(tr(l, "fd_file_filter"))
        if dlg.exec() and dlg.selectedFiles():
            path = dlg.selectedFiles()[0]
            pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
            pcfg["cmd"] = path
            if is_default_planet_label(pid, pcfg.get("label", "")):
                pcfg["label"] = Path(path).stem
            save_config(self.cfg)

    def _pick_folder_for_planet(self, pid: str):
        l = self.lang()
        dlg = QFileDialog(None, tr(l, "fd_dir_title"))
        dlg.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        dlg.setFileMode(QFileDialog.FileMode.Directory)
        dlg.setOption(QFileDialog.Option.ShowDirsOnly, True)
        if dlg.exec() and dlg.selectedFiles():
            path = dlg.selectedFiles()[0]
            pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
            pcfg["cmd"] = path
            if is_default_planet_label(pid, pcfg.get("label", "")):
                pcfg["label"] = Path(path).name or path
            save_config(self.cfg)

    def _edit_planet_path_manual(self, pid: str, anchor: QPoint):
        l = self.lang(); planet = next(p for p in self.planets if p["id"] == pid)
        pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
        def on_save(new_cmd: str):
            pcfg["cmd"] = new_cmd
            save_config(self.cfg)
        dlg = CosmicInputDialog(tr(l, "dlg_path_title", planet=tr(l, f"planet_{pid}")), tr(l, "dlg_path_sub"), pcfg.get("cmd", ""), planet["glow"], l, on_save)
        self.active_dialog = dlg; dlg.show_near(anchor)

    def _open_graph_mode_menu(self, pid: str, anchor: QPoint, track_pid: str | None = None):
        l = self.lang(); planet = next(p for p in self.planets if p["id"] == pid)
        pcfg = self.cfg.setdefault("actions", {}).setdefault(pid, json.loads(json.dumps(DEFAULT_ACTIONS[pid])))
        def set_mode(mode: str): pcfg["graph"] = mode; save_config(self.cfg)
        cur = pcfg.get("graph", "none")
        items = [{"text": tr(l, "graph_btn"), "badge": "✓" if cur == "none" else "BTN", "callback": lambda: set_mode("none")},
                 {"text": tr(l, "graph_cpu"), "badge": "✓" if cur == "cpu" else "CPU", "callback": lambda: set_mode("cpu")},
                 {"text": tr(l, "graph_ram"), "badge": "✓" if cur == "ram" else "RAM", "callback": lambda: set_mode("ram")}]
        self._show_popup(tr(l, "graph_title", planet=tr(l, f"planet_{pid}")), tr(l, "graph_sub"), planet["glow"], items, anchor, track_pid=track_pid)

    def _reset_planet_defaults(self, pid: str):
        if pid in DEFAULT_ACTIONS:
            self.cfg.setdefault("actions", {})[pid] = json.loads(json.dumps(DEFAULT_ACTIONS[pid]))
            if pid == "earth": self.cfg["earth_location"] = None
            save_config(self.cfg)
            idx, planet = next((i, p) for i, p in enumerate(self.planets) if p["id"] == pid)
            px, py, _ = self._planet_screen_pos(planet, idx); self._spawn_pulse(px, py, planet["glow"], planet["radius"] + 38.0)

    def _open_sun_hud(self):
        l = self.lang(); self.sys_mon.update()
        dt_sun, utc_s, cid = self.get_sun_datetime()
        wd = TRANSLATIONS.get(l, TRANSLATIONS["ru"])["weekdays"][dt_sun.weekday()]
        bat = f" • {tr(l, 'battery')} {self.sys_mon.battery_percent}%{'⚡' if self.sys_mon.battery_charging else ''}" if self.sys_mon.battery_percent is not None else ""
        loc_prefix = f"{country_name(cid, l)} ({utc_s}) • " if cid else ""
        sub = f"{loc_prefix}CPU {self.sys_mon.cpu_percent:.0f}% • RAM {self.sys_mon.ram_percent}%{bat}"
        sun_global = self.pos() + QPoint(self.CENTER, self.CENTER)
        if self.is_docked and self.docked_screen_rect is not None:
            g = self.docked_screen_rect
            if self.dock_edge == "left": sun_global.setX(g.left() + 30)
            elif self.dock_edge == "right": sun_global.setX(g.left() + g.width() - 30)
            elif self.dock_edge == "top": sun_global.setY(g.top() + 30)
            elif self.dock_edge == "bottom": sun_global.setY(g.top() + g.height() - 30)
        items = [
            {"text": tr(l, "sun_dock_show") if self.is_docked else tr(l, "sun_dock_hide"), "badge": "2xCLK", "callback": self._toggle_dock},
            {"text": tr(l, "tray_center"), "badge": "HOME", "callback": self.undock_to_screen_center},
            {"text": tr(l, "sun_resume") if self.cfg.get("paused") else tr(l, "sun_pause"), "badge": "ORBIT", "callback": self._toggle_pause},
            {"text": tr(l, "tray_events"), "badge": tr(l, "on") if self.cfg.get("cosmic_events", True) else tr(l, "off"), "callback": self._toggle_cosmic_events},
            {"text": tr(l, "tray_top"), "badge": tr(l, "on") if self.cfg.get("always_on_top", True) else tr(l, "off"), "callback": self._toggle_always_on_top},
            {"text": tr(l, "tray_autostart"), "badge": tr(l, "on") if is_autostart_enabled() else tr(l, "off"), "callback": self._toggle_autostart},
            {"text": tr(l, "sun_cfg"), "badge": "JSON", "callback": lambda: win_launch(str(CONFIG_PATH))},
            {"text": tr(l, "sun_exit"), "badge": "EXIT", "danger": True, "callback": self._quit_app},
        ]
        self._show_popup(tr(l, "sun_hud_title", date=dt_sun.strftime("%d.%m.%Y"), wd=wd), sub, QColor(255, 185, 70), items, sun_global)

    # --------------------------------------------------------------------------
    #  Rendering
    # --------------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        now_sec = time.perf_counter()

        painter.save()
        if self.dock_blend > 0.01 and self.docked_screen_rect is not None:
            painter.setClipRect(QRectF(self.docked_screen_rect.x() - self.x(), self.docked_screen_rect.y() - self.y(),
                                       self.docked_screen_rect.width(), self.docked_screen_rect.height()))
        if self.dock_preview is not None:
            self._draw_dock_preview(painter, *self.dock_preview)

        orbit_vis = 1.0 - ease_out_cubic(self.drag_vis)
        if orbit_vis > 0.01:
            self._draw_orbits(painter, orbit_vis)
        if self.drag_vis > 0.01 and self.trail_retract > 0.02:
            self._draw_sun_trail(painter)
        if self.dock_blend < 0.98:
            self._draw_asteroids(painter)

        self._draw_sun(painter, now_sec)
        for idx, p in enumerate(self.planets):
            if self.drag_vis > 0.01 and self.trail_retract > 0.02:
                self._draw_planet_trail(painter, p, idx)
            self._draw_planet(painter, p, idx, now_sec)

        for pulse in self.click_pulses:
            t = ease_out_cubic(pulse["t"]); r = 7.0 + t * pulse["max_r"]; c = QColor(pulse["color"]); c.setAlpha(int((1.0 - t) * 210))
            painter.setPen(QPen(c, 2.2 * (1.0 - t) + 0.5)); painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(pulse["x"], pulse["y"]), r, r)

        painter.restore()
        if self.hovered_target and not self.dragging:
            self._draw_hover_badge(painter)

    def _draw_dock_preview(self, painter: QPainter, edge: str, srect: QRect):
        lx, ly, lw, lh = srect.x() - self.x(), srect.y() - self.y(), srect.width(), srect.height()
        painter.setPen(QPen(QColor(110, 210, 255, 145), 3.0))
        if edge == "left": painter.drawLine(QPointF(lx + 1.5, 44), QPointF(lx + 1.5, self.WINDOW_SIZE - 44))
        elif edge == "right": painter.drawLine(QPointF(lx + lw - 1.5, 44), QPointF(lx + lw - 1.5, self.WINDOW_SIZE - 44))
        elif edge == "top": painter.drawLine(QPointF(44, ly + 1.5), QPointF(self.WINDOW_SIZE - 44, ly + 1.5))
        else: painter.drawLine(QPointF(44, ly + lh - 1.5), QPointF(self.WINDOW_SIZE - 44, ly + lh - 1.5))

    def _draw_orbits(self, painter: QPainter, orbit_vis: float):
        for idx, p in enumerate(self.planets):
            local_intro = ease_out_back(clamp((self.intro_t * 1.35) - idx * 0.055, 0.0, 1.0))
            vis = (1.0 if p["dock_visible"] else (1.0 - ease_out_cubic(self.dock_blend))) * orbit_vis
            if vis <= 0.01 or local_intro <= 0.05: continue
            r = p["orbit"] * local_intro * self.system_scale * (1.0 if p["dock_visible"] else (1.0 - 0.14 * self.dock_blend))
            hv = self.planet_hover[p["id"]]; base_alpha = int((26 + hv * 65) * vis)
            orbit_c = QColor(175, 210, 255, base_alpha)
            if hv > 0.05:
                g = p["glow"]
                orbit_c = QColor(int(175 + (g.red() - 175) * hv), int(210 + (g.green() - 210) * hv), int(255 + (g.blue() - 255) * hv), base_alpha)
            painter.setPen(QPen(orbit_c, 1.0 + hv * 0.7)); painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(self.CENTER, self.CENTER), r, r)
            wake_deg, steps, angle_deg = 48.0, 8, -math.degrees(p["angle"])
            for s in range(steps):
                frac = 1.0 - s / steps; wc = QColor(p["glow"]); wc.setAlpha(int((85 + hv * 95) * frac * vis))
                painter.setPen(QPen(wc, (1.5 + hv * 1.0) * frac))
                painter.drawArc(QRectF(self.CENTER - r, self.CENTER - r, r * 2, r * 2), int((angle_deg + s * wake_deg / steps) * 16), int((wake_deg / steps) * 16))

    def _draw_sun_trail(self, painter: QPainter):
        if len(self.sun_world_hist) < 2: return
        local_pts = [(self.CENTER, self.CENTER)] + [(gx - self.x(), gy - self.y()) for gx, gy in self.sun_world_hist]
        draw_fast_curved_trail(painter, local_pts, 118.0 * self.system_scale * self.trail_retract, self.SUN_RADIUS * self.system_scale * 0.85,
                               QColor(255, 180, 68), int(115 * ease_out_cubic(self.drag_vis) * self.trail_retract), light_scale=2.2)

    def _draw_planet_trail(self, painter: QPainter, p: dict, idx: int):
        px, py, vis_p = self._planet_screen_pos(p, idx)
        if vis_p <= 0.02 or len(p["world_hist"]) < 2: return
        local_pts = [(px, py)] + [(gx - self.x(), gy - self.y()) for gx, gy in p["world_hist"]]
        sf = (p["radius"] / 6.2) ** 1.32
        draw_fast_curved_trail(painter, local_pts, (18.0 + sf * 15.0) * self.system_scale * self.trail_retract, p["radius"] * self.system_scale * 0.85,
                               p["glow"], int(125 * ease_out_cubic(self.drag_vis) * vis_p * self.trail_retract), light_scale=0.6)

    def _draw_asteroids(self, painter: QPainter):
        vis = (1.0 - ease_out_cubic(self.dock_blend)) * ease_out_cubic(clamp((self.intro_t - 0.25) / 0.75, 0.0, 1.0))
        if vis <= 0.02: return
        painter.setPen(Qt.PenStyle.NoPen)
        for a in self.asteroids:
            if a["respawn_t"] > 0.0: continue
            r = a["r"] * self.system_scale * (1.0 - 0.14 * self.dock_blend)
            ax, ay = self.CENTER + math.cos(a["angle"]) * r + a["off_x"], self.CENTER + math.sin(a["angle"]) * r + a["off_y"]
            c = QColor(a["color"]); c.setAlpha(int(a["alpha"] * vis)); painter.setBrush(c)
            sz = a["size"] * self.system_scale; painter.drawEllipse(QPointF(ax, ay), sz, sz * 0.8)

    def _draw_sun(self, painter: QPainter, now_sec: float):
        l = self.lang()
        sun_scale = ease_out_back(clamp(self.intro_t * 1.8, 0.0, 1.0))
        pulse = math.sin(now_sec * 2.2) * 0.5 + 0.5
        r = self.SUN_RADIUS * sun_scale * self.system_scale * (1.0 + self.sun_hover * 0.06)
        c_pt = QPointF(self.CENTER, self.CENTER)

        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor(255, 200, 100, 2))
        painter.drawEllipse(c_pt, self.SUN_HIT_RADIUS * self.system_scale, self.SUN_HIT_RADIUS * self.system_scale)

        corona_r = r * (1.72 + pulse * 0.12 + self.sun_hover * 0.16)
        corona = QRadialGradient(c_pt, corona_r)
        corona.setColorAt(0.0, QColor(255, 215, 110, 175)); corona.setColorAt(0.42, QColor(255, 145, 32, int(95 + self.sun_hover * 45)))
        corona.setColorAt(0.75, QColor(255, 75, 10, 26)); corona.setColorAt(1.0, QColor(255, 50, 0, 0))
        painter.setBrush(corona); painter.drawEllipse(c_pt, corona_r, corona_r)

        painter.save(); painter.translate(c_pt); painter.rotate(now_sec * 14.0)
        for i in range(6):
            painter.setPen(QPen(QColor(255, 195, 75, 45 + int(self.sun_hover * 40)), 1.7)); painter.setBrush(Qt.BrushStyle.NoBrush)
            rr = r + 4.2 + (i % 2) * 3.0; painter.drawArc(QRectF(-rr, -rr, rr * 2, rr * 2), i * 60 * 16, 26 * 16)
        painter.restore()

        photo = QRadialGradient(QPointF(self.CENTER - r * 0.22, self.CENTER - r * 0.22), r * 1.18)
        photo.setColorAt(0.0, QColor(255, 252, 224)); photo.setColorAt(0.45, QColor(255, 208, 86))
        photo.setColorAt(0.82, QColor(252, 128, 28)); photo.setColorAt(1.0, QColor(218, 66, 8))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(photo); painter.drawEllipse(c_pt, r, r)

        inner_shade = QRadialGradient(c_pt, r * 0.85)
        inner_shade.setColorAt(0.0, QColor(72, 22, 0, 95)); inner_shade.setColorAt(0.7, QColor(72, 22, 0, 35)); inner_shade.setColorAt(1.0, QColor(72, 22, 0, 0))
        painter.setBrush(inner_shade); painter.drawEllipse(c_pt, r * 0.85, r * 0.85)

        dt_sun, _, cid = self.get_sun_datetime()
        time_str = dt_sun.strftime("%H:%M" if self.cfg.get("use_24h", True) else "%I:%M")
        tx_off = ty_off = 0.0
        if self.dock_blend > 0.05 and self.dock_edge:
            shift = 12.8 * ease_out_cubic(self.dock_blend)
            if self.dock_edge == "left": tx_off = shift
            elif self.dock_edge == "right": tx_off = -shift
            elif self.dock_edge == "top": ty_off = shift
            elif self.dock_edge == "bottom": ty_off = -shift

        # Show translated country name above the time on Sun hover (when selected on Earth)
        if self.sun_hover > 0.15 and cid:
            cname = country_name(cid, l)
            f_c = QFont("Segoe UI", 6 if self.dock_blend > 0.5 else 7, QFont.Weight.Bold)
            painter.setFont(f_c)
            elided = QFontMetrics(f_c).elidedText(cname, Qt.TextElideMode.ElideRight, int(r * 1.65))
            c_rect = QRectF(self.CENTER - r + tx_off, self.CENTER - 23 + ty_off, r * 2, 12)
            painter.setPen(QColor(65, 16, 0, int(self.sun_hover * 185)))
            painter.drawText(c_rect.translated(0, 1.0), Qt.AlignmentFlag.AlignCenter, elided)
            painter.setPen(QColor(255, 248, 215, int(self.sun_hover * 235)))
            painter.drawText(c_rect, Qt.AlignmentFlag.AlignCenter, elided)

        painter.setFont(QFont("Bahnschrift", 11 if self.dock_blend < 0.5 else 9, QFont.Weight.Bold))
        text_rect = QRectF(self.CENTER - r + tx_off, self.CENTER - 11 + ty_off, r * 2, 20)
        painter.setPen(QColor(65, 16, 0, 200)); painter.drawText(text_rect.translated(0, 1.3), Qt.AlignmentFlag.AlignCenter, time_str)
        painter.setPen(QColor(255, 252, 240)); painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, time_str)

        if self.cfg.get("show_seconds", False) or self.sun_hover > 0.15:
            sub_txt = dt_sun.strftime("%S") + tr(l, "sec_suffix") if self.cfg.get("show_seconds") else dt_sun.strftime("%d.%m")
            painter.setFont(QFont("Segoe UI", 7, QFont.Weight.DemiBold))
            painter.setPen(QColor(255, 242, 205, 225 if self.cfg.get("show_seconds") else int(self.sun_hover * 230)))
            painter.drawText(QRectF(self.CENTER - r + tx_off, self.CENTER + 7 + ty_off, r * 2, 13), Qt.AlignmentFlag.AlignCenter, sub_txt)

        if self.sun_hover > 0.02:
            painter.setPen(QPen(QColor(255, 240, 185, int(self.sun_hover * 175)), 1.3, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawEllipse(c_pt, r + 5.5, r + 5.5)

    def _draw_planet(self, painter: QPainter, p: dict, idx: int, now_sec: float):
        px, py, vis = self._planet_screen_pos(p, idx)
        if vis <= 0.02: return
        hv = self.planet_hover[p["id"]]
        r = p["radius"] * self.system_scale * (1.0 + hv * 0.30) * (0.4 + 0.6 * vis)
        center = QPointF(px, py); dx, dy = self.CENTER - px, self.CENTER - py
        dist = math.hypot(dx, dy) or 1.0; sun_ux, sun_uy = dx / dist, dy / dist

        sun_light_boost = 0.0
        if self.drag_vis > 0.05 and self.trail_retract > 0.05 and len(self.sun_world_hist) >= 2:
            wx, wy = self.sun_world_hist[-1][0] - self.sun_world_hist[0][0], self.sun_world_hist[-1][1] - self.sun_world_hist[0][1]
            wl = math.hypot(wx, wy)
            if wl > 2.0:
                dot = ((px - self.CENTER) * wx + (py - self.CENTER) * wy) / (dist * wl)
                if dot > 0.25: sun_light_boost = (dot - 0.25) * 0.75 * self.drag_vis * self.trail_retract * min(1.0, wl / 65.0)

        painter.save(); painter.setOpacity(vis)
        hit_r = max(14.5, r + 9.0)
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor(255, 255, 255, 2)); painter.drawEllipse(center, hit_r, hit_r)

        glow_r = r * (2.0 + hv * 0.7 + sun_light_boost * 0.45)
        glow_grad = QRadialGradient(center, glow_r); gc = QColor(p["glow"])
        if sun_light_boost > 0.05:
            gc = QColor(int(clamp(gc.red() + (255 - gc.red()) * sun_light_boost * 0.6, 0, 255)),
                        int(clamp(gc.green() + (205 - gc.green()) * sun_light_boost * 0.6, 0, 255)),
                        int(clamp(gc.blue() + (100 - gc.blue()) * sun_light_boost * 0.4, 0, 255)))
        gc.setAlpha(int(65 + hv * 115 + sun_light_boost * 55))
        glow_grad.setColorAt(0.0, gc); gc_mid = QColor(gc); gc_mid.setAlpha(int(20 + hv * 45)); glow_grad.setColorAt(0.55, gc_mid); glow_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(glow_grad); painter.drawEllipse(center, glow_r, glow_r)

        if p.get("rings"): self._draw_saturn_rings(painter, center, r, now_sec, front=False)
        elif p.get("ice_ring"): self._draw_uranus_ring(painter, center, r, now_sec, front=False)

        lit_center = QPointF(px + sun_ux * r * 0.42, py + sun_uy * r * 0.42)
        sphere_grad = QRadialGradient(lit_center, r * 1.45)
        sphere_grad.setColorAt(0.0, p["color1"].lighter(122)); sphere_grad.setColorAt(0.58, p["color1"]); sphere_grad.setColorAt(1.0, p["color2"].darker(150))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(sphere_grad); painter.drawEllipse(center, r, r)

        clip_path = QPainterPath(); clip_path.addEllipse(center, r, r)
        painter.save(); painter.setClipPath(clip_path, Qt.ClipOperation.IntersectClip)

        pid, spin, span = p["id"], p["spin_phase"], r * 2.5
        shift_x = (spin * span) % span
        for offset in (-span, 0.0, span):
            fx = px - span * 0.5 + shift_x + offset
            if pid == "mercury": painter.setBrush(QColor(82, 76, 72, 115)); painter.drawEllipse(QPointF(fx, py - r * 0.15), r * 0.22, r * 0.22); painter.drawEllipse(QPointF(fx + r * 0.52, py + r * 0.28), r * 0.16, r * 0.16)
            elif pid == "venus": painter.setBrush(QColor(255, 245, 210, 95)); painter.drawEllipse(QPointF(fx, py - r * 0.25), r * 0.78, r * 0.22); painter.drawEllipse(QPointF(fx + r * 0.42, py + r * 0.28), r * 0.65, r * 0.18)
            elif pid == "earth":
                painter.setBrush(QColor(46, 178, 88, 190)); painter.drawEllipse(QPointF(fx, py - r * 0.14), r * 0.46, r * 0.32); painter.drawEllipse(QPointF(fx + r * 0.62, py + r * 0.24), r * 0.36, r * 0.26)
                cx_c = px - span * 0.5 + ((spin * 1.35 * span) % span) + offset; painter.setBrush(QColor(255, 255, 255, 118))
                painter.drawEllipse(QPointF(cx_c + r * 0.15, py - r * 0.44), r * 0.55, r * 0.15); painter.drawEllipse(QPointF(cx_c - r * 0.35, py + r * 0.40), r * 0.42, r * 0.12)
            elif pid == "mars": painter.setBrush(QColor(115, 32, 18, 125)); painter.drawEllipse(QPointF(fx, py + r * 0.12), r * 0.40, r * 0.24); painter.drawEllipse(QPointF(fx + r * 0.65, py - r * 0.22), r * 0.26, r * 0.18)
            elif pid == "jupiter": painter.setBrush(QColor(214, 72, 48, 215)); painter.drawEllipse(QPointF(fx + r * 0.2, py + r * 0.28), r * 0.28, r * 0.17); painter.setBrush(QColor(255, 238, 212, 95)); painter.drawEllipse(QPointF(fx - r * 0.35, py - r * 0.35), r * 0.48, r * 0.12)
            elif pid == "saturn": painter.setBrush(QColor(255, 244, 210, 75)); painter.drawEllipse(QPointF(fx, py - r * 0.30), r * 0.55, r * 0.11)
            elif pid == "uranus": painter.setBrush(QColor(215, 252, 255, 85)); painter.drawEllipse(QPointF(fx, py - r * 0.20), r * 0.62, r * 0.13)
            elif pid == "neptune": painter.setBrush(QColor(150, 215, 255, 120)); painter.drawEllipse(QPointF(fx, py + r * 0.18), r * 0.46, r * 0.15); painter.setBrush(QColor(18, 42, 128, 140)); painter.drawEllipse(QPointF(fx + r * 0.55, py - r * 0.18), r * 0.26, r * 0.16)

        if pid == "mars": painter.setBrush(QColor(255, 248, 242, 170)); painter.drawEllipse(QPointF(px, py - r * 0.86), r * 0.42, r * 0.22)
        elif pid == "jupiter":
            for by, bh, bc in ((-0.55, 0.20, QColor(198, 134, 88, 135)), (-0.18, 0.18, QColor(246, 224, 192, 115)), (0.18, 0.22, QColor(176, 98, 56, 145)), (0.54, 0.16, QColor(228, 192, 146, 115))):
                painter.setBrush(bc); painter.drawRect(QRectF(px - r, py + by * r, r * 2, bh * r))
        elif pid == "saturn":
            painter.setBrush(QColor(198, 164, 102, 110)); painter.drawRect(QRectF(px - r, py - r * 0.18, r * 2, r * 0.20)); painter.drawRect(QRectF(px - r, py + r * 0.24, r * 2, r * 0.16))

        dark_pt = QPointF(px - sun_ux * r * 0.55, py - sun_uy * r * 0.55)
        shadow = QRadialGradient(dark_pt, r * 1.15)
        shadow.setColorAt(0.0, QColor(4, 6, 18, 165)); shadow.setColorAt(0.55, QColor(4, 6, 18, 65)); shadow.setColorAt(1.0, QColor(4, 6, 18, 0))
        painter.setBrush(shadow); painter.drawEllipse(center, r, r)

        # Rotating impact craters (orange initially, smoldering nearly gone at 12s, gone at 18s)
        for sc in p["scars"]:
            cur_lon = (sc["lon0"] + spin * math.tau + math.pi) % math.tau - math.pi
            if abs(cur_lon) >= math.pi * 0.52: continue
            sx, sy = px + math.sin(cur_lon) * r * 0.88, py + sc["lat_y"] * r
            foreshorten, sr, t_rem = max(0.24, math.cos(cur_lon)), sc["r"] * r, sc["t"]
            if t_rem > 6.0:
                warm = (t_rem - 6.0) / 12.0; dark_a, orange_a = int(125 + 60 * warm), int(35 + 150 * (warm ** 1.3))
            else:
                smolder = t_rem / 6.0; dark_a, orange_a = int(95 * smolder), int(42 * (smolder ** 1.4))
            painter.save(); painter.translate(sx, sy); painter.scale(foreshorten, 1.0)
            cg = QRadialGradient(QPointF(0, 0), sr); cg.setColorAt(0.0, QColor(12, 6, 10, dark_a)); cg.setColorAt(0.55, QColor(28, 12, 10, int(dark_a * 0.72))); cg.setColorAt(1.0, QColor(28, 12, 10, 0))
            painter.setBrush(cg); painter.drawEllipse(QPointF(0, 0), sr, sr)
            if orange_a > 2:
                og = QRadialGradient(QPointF(0, 0), sr * 0.85); og.setColorAt(0.0, QColor(255, 138, 38, orange_a)); og.setColorAt(0.55, QColor(235, 72, 18, int(orange_a * 0.55))); og.setColorAt(1.0, QColor(200, 40, 0, 0))
                painter.setBrush(og); painter.drawEllipse(QPointF(0, 0), sr * 0.85, sr * 0.85)
            painter.restore()

        # Small white surface shockwave on meteorite impact
        for wv in p["waves"]:
            wp = wv["t"] / wv["max_t"]; wr = 2.0 + ease_out_cubic(wp) * (r * 1.15)
            wx, wy = px + wv["nx"] * r, py + wv["ny"] * r
            painter.setPen(QPen(QColor(245, 250, 255, int((1.0 - wp) * 205)), 1.5 * (1.0 - wp) + 0.5)); painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(wx, wy), wr, wr)

        painter.restore()

        if p.get("rings"): self._draw_saturn_rings(painter, center, r, now_sec, front=True)
        elif p.get("ice_ring"): self._draw_uranus_ring(painter, center, r, now_sec, front=True)
        self._draw_moons(painter, p, center, hv, sun_ux, sun_uy)

        if hv > 0.03:
            ret_r = r + 5.5 + (12.0 if p.get("rings") else 0.0); rc = QColor(p["glow"]); rc.setAlpha(int(hv * 210))
            painter.save(); painter.translate(center); painter.rotate(now_sec * 45.0); painter.setPen(QPen(rc, 1.5)); painter.setBrush(Qt.BrushStyle.NoBrush)
            for k in range(4): painter.drawArc(QRectF(-ret_r, -ret_r, ret_r * 2, ret_r * 2), k * 90 * 16, 44 * 16)
            painter.restore()

        painter.restore()

    def _draw_moons(self, painter: QPainter, p: dict, center: QPointF, hv: float, sun_ux: float, sun_uy: float):
        moons = p.get("moons", [])
        if not moons: return
        orbit_vis = 1.0 - ease_out_cubic(self.drag_vis) * 0.75
        for m in moons:
            mr = m["orbit"] * self.system_scale * (1.0 + hv * 0.22)
            rad = m["radius"] * self.system_scale * (1.0 + hv * 0.15)
            mx, my = center.x() + math.cos(m["angle"]) * mr + m["off_x"], center.y() + math.sin(m["angle"]) * mr + m["off_y"]
            m_pt = QPointF(mx, my)

            painter.setPen(QPen(QColor(200, 225, 255, int((24 + hv * 40) * orbit_vis)), 0.7)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawEllipse(center, mr, mr)

            if m["knock_t"] <= 0.05 and abs(m["off_x"]) < 2.0 and abs(m["off_y"]) < 2.0:
                wake_deg, steps = 38.0, 5; dir_sign = 1.0 if m["period"] > 0 else -1.0; ang_deg = -math.degrees(m["angle"])
                base_wake = QColor(m.get("glow", m["color1"]))
                for s in range(steps):
                    frac = 1.0 - s / steps; wc = QColor(base_wake); wc.setAlpha(int((105 + hv * 75) * frac * orbit_vis))
                    painter.setPen(QPen(wc, (1.25 + hv * 0.45) * frac))
                    painter.drawArc(QRectF(center.x() - mr, center.y() - mr, mr * 2, mr * 2), int((ang_deg + dir_sign * (s * wake_deg / steps)) * 16), int(dir_sign * (wake_deg / steps) * 16))

            if "glow" in m:
                mg = QRadialGradient(m_pt, rad * 2.1); gc = QColor(m["glow"]); gc.setAlpha(95); mg.setColorAt(0.0, gc); mg.setColorAt(1.0, QColor(0, 0, 0, 0))
                painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(mg); painter.drawEllipse(m_pt, rad * 2.1, rad * 2.1)

            lit = QPointF(mx + sun_ux * rad * 0.45, my + sun_uy * rad * 0.45)
            sg = QRadialGradient(lit, rad * 1.45); sg.setColorAt(0.0, m["color1"].lighter(120)); sg.setColorAt(0.6, m["color1"]); sg.setColorAt(1.0, m["color2"].darker(160))
            painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(sg); painter.drawEllipse(m_pt, rad, rad)
            if m.get("craters"):
                painter.setBrush(QColor(95, 102, 114, 115)); painter.drawEllipse(QPointF(mx - rad * 0.22, my - rad * 0.15), rad * 0.36, rad * 0.28); painter.drawEllipse(QPointF(mx + rad * 0.25, my + rad * 0.20), rad * 0.25, rad * 0.22)

    def _draw_saturn_rings(self, painter: QPainter, center: QPointF, r: float, now_sec: float, front: bool):
        painter.save(); painter.translate(center); painter.rotate(-22.0 + math.sin(now_sec * 0.45) * 3.5); start_deg = 0 if front else 180
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for rx, ry, w, col in ((r * 1.42, r * 0.42, 2.3, QColor(218, 192, 142, 165)), (r * 1.72, r * 0.52, 3.0, QColor(242, 220, 174, 195)), (r * 2.08, r * 0.64, 1.9, QColor(210, 188, 148, 130))):
            painter.setPen(QPen(col, w)); painter.drawArc(QRectF(-rx, -ry, rx * 2, ry * 2), start_deg * 16, 180 * 16)
        rot_rad = now_sec * 0.95; painter.setPen(Qt.PenStyle.NoPen)
        for rx, ry, ph, sz, col in ((r * 1.56, r * 0.47, 0.0, 1.5, QColor(255, 245, 220, 210)), (r * 1.88, r * 0.57, 1.25, 1.7, QColor(255, 232, 185, 200)),
                                    (r * 1.65, r * 0.50, 2.55, 1.3, QColor(235, 215, 175, 185)), (r * 1.98, r * 0.60, 3.75, 1.6, QColor(255, 242, 210, 210)),
                                    (r * 1.48, r * 0.44, 4.95, 1.2, QColor(240, 220, 180, 180))):
            ang = rot_rad + ph; sv = math.sin(ang)
            if (front and sv >= 0.0) or ((not front) and sv < 0.0): painter.setBrush(col); painter.drawEllipse(QPointF(rx * math.cos(ang), ry * sv), sz, sz * 0.72)
        painter.restore()

    def _draw_uranus_ring(self, painter: QPainter, center: QPointF, r: float, now_sec: float, front: bool):
        painter.save(); painter.translate(center); painter.rotate(72.0 + math.sin(now_sec * 0.4) * 3.0)
        start_deg, rx, ry = (0 if front else 180), r * 1.65, r * 0.44
        painter.setPen(QPen(QColor(165, 240, 250, 145), 1.3)); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawArc(QRectF(-rx, -ry, rx * 2, ry * 2), start_deg * 16, 180 * 16)
        rot_rad = -now_sec * 1.15; painter.setPen(Qt.PenStyle.NoPen)
        for ph in (0.3, 2.4, 4.5):
            ang = rot_rad + ph; sv = math.sin(ang)
            if (front and sv >= 0.0) or ((not front) and sv < 0.0): painter.setBrush(QColor(215, 252, 255, 210)); painter.drawEllipse(QPointF(rx * math.cos(ang), ry * sv), 1.25, 1.25)
        painter.restore()

    def _draw_hover_badge(self, painter: QPainter):
        l = self.lang()
        if self.hovered_target == "sun":
            title = tr(l, "sun_title")
            _, utc_s, cid = self.get_sun_datetime()
            if cid:
                sub = tr(l, "sun_hover_loc", loc=country_name(cid, l), utc=utc_s, cpu=self.sys_mon.cpu_percent, ram=self.sys_mon.ram_percent)
            else:
                sub = tr(l, "sun_hover_sub", cpu=self.sys_mon.cpu_percent, ram=self.sys_mon.ram_percent)
            accent = QColor(255, 190, 75)
            anchor = QPointF(self.CENTER, self.CENTER - self.SUN_RADIUS * self.system_scale - 14)
        else:
            idx, p = next((i, pl) for i, pl in enumerate(self.planets) if pl["id"] == self.hovered_target)
            px, py, vis = self._planet_screen_pos(p, idx)
            if vis < 0.2: return
            pid = p["id"]; title = tr(l, f"planet_{pid}")
            if pid in SINGLE_BUTTON_PLANETS:
                label = self.planet_action_label(pid)
                if pid == "earth" and self.cfg.get("earth_location"):
                    loc = self.cfg["earth_location"]; utc_s, loc_t = format_tz_info(loc["tz"], loc["offset"])
                    sub = tr(l, "hover_earth_loc", label=label, loc=country_name(loc.get("id", ""), l, loc.get("name", "")), utc=utc_s, t=loc_t)
                elif pid == "mars":
                    sub = tr(l, "hover_mars", label=label, cpu=self.sys_mon.cpu_percent)
                else:
                    sub = label
            else:
                sub = tr(l, f"desc_{pid}")
            accent, anchor = p["glow"], QPointF(px, py - p["radius"] * self.system_scale - 14)

        f_title, f_sub = QFont("Segoe UI", 9, QFont.Weight.Bold), QFont("Segoe UI", 8)
        box_w = max(QFontMetrics(f_title).horizontalAdvance(title), QFontMetrics(f_sub).horizontalAdvance(sub)) + 24
        box_h = 42; bx, by = anchor.x() - box_w / 2.0, anchor.y() - box_h
        min_x, max_x, min_y, max_y = 8.0, self.WINDOW_SIZE - box_w - 8.0, 8.0, self.WINDOW_SIZE - box_h - 8.0
        if self.dock_blend > 0.05 and self.docked_screen_rect is not None:
            min_x = max(min_x, self.docked_screen_rect.x() - self.x() + 8.0)
            max_x = min(max_x, self.docked_screen_rect.x() + self.docked_screen_rect.width() - self.x() - box_w - 8.0)
            min_y = max(min_y, self.docked_screen_rect.y() - self.y() + 8.0)
            max_y = min(max_y, self.docked_screen_rect.y() + self.docked_screen_rect.height() - self.y() - box_h - 8.0)
        rect = QRectF(clamp(bx, min_x, max_x), clamp(by, min_y, max_y), box_w, box_h)
        painter.save(); painter.setPen(QPen(QColor(accent.red(), accent.green(), accent.blue(), 190), 1.1)); painter.setBrush(QColor(10, 14, 28, 228)); painter.drawRoundedRect(rect, 10, 10)
        painter.setFont(f_title); painter.setPen(QColor(245, 248, 255)); painter.drawText(QRectF(rect.x() + 12, rect.y() + 4, rect.width() - 24, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)
        painter.setFont(f_sub); painter.setPen(accent.lighter(130)); painter.drawText(QRectF(rect.x() + 12, rect.y() + 21, rect.width() - 24, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, sub)
        painter.restore()


# ==============================================================================
#  Entry Point
# ==============================================================================

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    widget = SolarSystemWidget()
    widget.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()