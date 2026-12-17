SolarSystemHUD
==============

[English](README.md) | [Español](README.es.md) | [Українська](README.uk.md) | [Русский](README.ru.md)

What the Project Does
=====================

SolarSystemHUD is a frameless, transparent desktop overlay application for Windows 11 written in Python using PyQt6 and the Win32 API. The application renders an interactive 60 FPS model of the Solar System directly over the desktop without a background window, allowing unobstructed interaction with underlying windows through transparent click-through regions.

Functional Capabilities

1. Central Star (Sun) as a Clock and Control Center: Displays current time, date, seconds, and the selected country name on hover. Supports dragging across multiple monitors (2 or more displays), edge docking (retaining half of the Sun along with Mercury and Venus orbiting behind the screen edge), and opening the system telemetry HUD (CPU, RAM, battery status, orbit pause, cosmic events toggle, autostart, and configuration).

2. Single-action Customizable Planetary Nodes (Mercury, Venus, Earth, Mars, Uranus): Launch Windows Terminal, the default web browser, File Explorer, Task Manager, Snipping Tool (ms-screenclip:), or user-defined applications, shortcuts (.lnk and .url), directories, and web URLs. Right-clicking opens a configuration menu to rename the node, select from 14 built-in presets or custom paths, detach the planet into a standalone draggable widget (displaying either a launch button or a real-time CPU or RAM graph), or reset parameters to default values.

3. Multi-action Planetary Nodes: Jupiter provides media playback and system volume controls, Saturn provides quick access to Windows 11 system utilities, and Neptune provides session and power controls (Show Desktop, Lock PC, Sleep Mode, Hide to Edge, Exit).

4. Interactive 3D Earth Globe: Accessible from the context menu of Earth, providing a rotatable 3D sphere with continents, country borders, hover highlighting, and country selection. Clicking a country places a flag pin with its live timezone and synchronizes the clock of the Sun to the local time of the selected country.

5. Physics and Cosmic Events: Includes inertial drag physics for planets and the 115-body asteroid belt, retracting motion trails when held stationary, and toggleable cosmic events (meteors, swarms, rare giant meteors nearly the size of Neptune, gravitational deflection near planets, asteroid belt corridor parting and destruction, moon orbit knockoffs, Sun impact sparks, rotating planet craters with an 18-second fade cycle, surface white shockwaves, and interactive meteor catching and throwing).

6. System Integration: Features live language switching (English, Español, Українська, Русский) via the system tray menu and native Windows Registry startup registration synchronized with the Startup tab of Task Manager.

Why the Project Is Useful
=========================

1. Unified Desktop Workspace Hub: Consolidates timekeeping, world timezone monitoring, hardware resource telemetry (CPU, RAM, and battery), media controls, and frequent application or directory shortcuts into a single non-intrusive desktop layer.

2. Multi-Monitor Efficiency: Full support for multi-display configurations, including seamless dragging across screens and strict geometric edge clipping during docking to prevent visual bleeding onto adjacent monitors.

3. Non-Blocking Desktop Interaction: Per-pixel alpha transparency and dynamic Win32 WS_EX_TRANSPARENT management ensure that empty areas and fading meteor trails do not block mouse input intended for other desktop applications.

4. Portability and Persistence: All actions, preferences, and positions persist in solar_config.json (stored in %APPDATA%\SolarSystemHUD when packaged as a standalone executable), and the application can be compiled into a single portable executable without auxiliary folders.

How Users Can Get Started
=========================

Prerequisites

1. Operating System: Windows 11 (64-bit)
2. Python: Version 3.10 or higher
3. Dependency: PyQt6 (and optionally tzdata for full IANA DST database support on Windows)

Installation and Execution from Source

1. Clone the repository and open the project directory:

    git clone <repository-url>
    cd <repository-directory>

2. Install the required dependency:

    pip install PyQt6

3. Run the application:

    python solar_system_widget.py

Building a Standalone Executable

To compile the application into a single executable file (SolarSystemHUD.exe) placed directly on the Desktop without auxiliary build folders, run the following command in PowerShell:

    pip install pyinstaller; pyinstaller --noconfirm --clean --onefile --windowed --name "SolarSystemHUD" --distpath "$env:USERPROFILE\Desktop" --workpath "$env:TEMP\solar_build" --specpath "$env:TEMP\solar_build" solar_system_widget.py; Remove-Item -Recurse -Force "$env:TEMP\solar_build"

Basic Controls

1. Drag Sun (Left Mouse Button): Move the Solar System across monitors; drag to a screen edge (or hold Shift near an internal monitor border) to dock. Double-click the Sun to toggle docking.
2. Click Sun: Open the Cosmic System HUD.
3. Click Planet (Left or Right Mouse Button): Launch the assigned action or open the planet configuration and utility menu.
4. System Tray Icon (Right Mouse Button): Access centering, docking, always-on-top mode, orbit pause, cosmic events toggle, Windows autostart, language selection, configuration file, and exit.
5. Meteors: Hover over a meteor and hold Left Mouse Button to catch and throw it.

Where Users Can Get Help
========================

1. Issue Tracker: Submit a detailed bug report or feature request via the GitHub Issues section of the repository, specifying the Windows 11 build, Python version, monitor configuration, and steps to reproduce the issue.

2. Discussions: Use GitHub Discussions for general usage questions, custom preset sharing, and configuration guidance.

3. Configuration Diagnostics: Inspect or reset solar_config.json (located next to solar_system_widget.py or in %APPDATA%\SolarSystemHUD\solar_config.json for compiled builds) through the system tray menu.

Maintainers and Contributors
============================

1. Project Maintainer: The repository owner and primary developer responsible for architecture, vector graphics rendering, physics simulation, and Windows 11 integration.

2. Contributions: External contributions are welcome. To contribute, fork the repository, create a dedicated feature or bugfix branch, follow PEP 8 formatting with English code comments, verify multi-monitor behavior on Windows 11, and submit a Pull Request describing the changes made.