SolarSystemHUD
==============

[English](README.md) | [Español](README.es.md) | [Українська](README.uk.md) | [Русский](README.ru.md)

Qué hace el proyecto
====================

SolarSystemHUD es una aplicación de escritorio transparente y sin bordes para Windows 11, desarrollada en Python mediante PyQt6 y la API Win32. El programa renderiza una representación interactiva del Sistema Solar a 60 FPS directamente sobre el escritorio, sin ventana de fondo, permitiendo trabajar libremente con las aplicaciones situadas debajo a través de las zonas transparentes.

Capacidades funcionales

1. Estrella central (Sol) como reloj y centro de control: Muestra la hora actual, la fecha, los segundos y el nombre del país seleccionado al pasar el cursor. Permite el arrastre entre múltiples monitores (2 o más pantallas), el acoplamiento a los bordes de la pantalla (manteniendo visible la mitad del Sol junto con Mercurio y Venus orbitando tras el borde) y la apertura del panel de telemetría del sistema (uso de CPU, RAM, estado de batería, pausa de órbitas, eventos cósmicos, inicio automático y configuración).

2. Nodos planetarios configurables de acción directa (Mercurio, Venus, Tierra, Marte, Urano): Ejecutan la Terminal de Windows, el navegador predeterminado, el Explorador de archivos, el Administrador de tareas, la herramienta de recorte (ms-screenclip:) o bien aplicaciones, accesos directos (.lnk y .url), carpetas y direcciones web personalizadas. El clic derecho abre un menú para cambiar el nombre, elegir entre 14 rutas predefinidas o personalizadas, abrir el planeta como un widget independiente arrastrable (con botón grande o gráfico en vivo de CPU o RAM) o restablecer los valores iniciales.

3. Nodos planetarios multifunción: Júpiter ofrece control multimedia y de volumen del sistema, Saturno proporciona acceso rápido a utilidades de Windows 11 y Neptuno gestiona la sesión y energía del equipo (Mostrar escritorio, Bloquear PC, Suspensión, Ocultar, Salir).

4. Globo terráqueo 3D interactivo: Accesible desde el menú contextual de la Tierra; presenta una esfera 3D giratoria con todos los continentes, fronteras nacionales, resaltado al pasar el cursor y selección de país. Al hacer clic sobre un país, se coloca una bandera con su zona horaria y el reloj del Sol adopta automáticamente la hora local correspondiente.

5. Física y eventos cósmicos: Incorpora física de inercia al arrastrar los planetas y el cinturón de 115 asteroides, estelas retráctiles al mantener el puntero inmóvil y eventos cósmicos activables (meteoritos individuales, enjambres, meteoritos gigantes poco frecuentes del tamaño de Neptuno, desviación gravitatoria cerca de los planetas, apertura de corredores y destrucción de asteroides, desvío temporal de satélites, chispas solares, cráteres giratorios con ciclo de desaparición de 18 segundos, onda expansiva blanca superficial y captura y lanzamiento manual de meteoritos).

6. Integración con el sistema: Cambio de idioma en tiempo real (English, Español, Українська, Русский) desde la bandeja del sistema y registro nativo en el inicio de Windows sincronizado con la pestaña Inicio del Administrador de tareas.

Por qué es útil el proyecto
==========================

1. Centro unificado de acceso y supervisión: Reúne en una interfaz no intrusiva la visualización horaria, zonas horarias mundiales, telemetría de recursos del sistema (CPU, RAM y batería), control multimedia y accesos directos a herramientas y rutas frecuentes.

2. Compatibilidad real con múltiples monitores: Admite configuraciones de dos o más pantallas, garantizando el desplazamiento fluido entre monitores y el recorte estricto en los bordes internos para evitar desbordamientos visuales.

3. Interacción sin bloqueo del escritorio: La transparencia alfa por píxel y la gestión dinámica de WS_EX_TRANSPARENT aseguran que los espacios vacíos y las estelas residuales no interfieran con los clics dirigidos a otras ventanas.

4. Portabilidad y persistencia: Toda la configuración se guarda automáticamente en solar_config.json (ubicado en %APPDATA%\SolarSystemHUD cuando se ejecuta como archivo .exe compilado) y el proyecto puede empaquetarse en un único ejecutable sin carpetas adicionales.

Cómo empezar a utilizar el proyecto
===================================

Requisitos previos

1. Sistema operativo: Windows 11 (64 bits)
2. Python: Versión 3.10 o superior
3. Dependencia: PyQt6 (y opcionalmente tzdata para la base completa de horario de verano IANA en Windows)

Instalación y ejecución desde el código fuente

1. Clone el repositorio y acceda al directorio del proyecto:

    git clone <url-del-repositorio>
    cd <directorio-del-repositorio>

2. Instale la biblioteca necesaria:

    pip install PyQt6

3. Ejecute el programa:

    python solar_system_widget.py

Compilación en un archivo ejecutable único

Para generar un único archivo ejecutable (SolarSystemHUD.exe) directamente en el Escritorio sin carpetas residuales, ejecute en PowerShell:

    pip install pyinstaller; pyinstaller --noconfirm --clean --onefile --windowed --name "SolarSystemHUD" --distpath "$env:USERPROFILE\Desktop" --workpath "$env:TEMP\solar_build" --specpath "$env:TEMP\solar_build" solar_system_widget.py; Remove-Item -Recurse -Force "$env:TEMP\solar_build"

Controles básicos

1. Arrastrar el Sol (botón izquierdo): Desplaza el sistema entre monitores; al acercarlo a un borde externo (o manteniendo Shift en un borde entre monitores), el sistema se acopla al borde. Un doble clic sobre el Sol alterna el acoplamiento.
2. Clic en el Sol: Abre el panel de telemetría y ajustes del sistema.
3. Clic en un planeta (izquierdo o derecho): Ejecuta la acción asignada o abre el menú de configuración o utilidades correspondiente.
4. Icono en la bandeja del sistema (clic derecho): Permite centrar el widget, acoplarlo, fijarlo siempre visible, pausar las órbitas, activar o desactivar los eventos cósmicos, gestionar el inicio con Windows, cambiar el idioma, abrir la configuración o salir.
5. Meteoritos: Sitúe el cursor sobre un meteorito y mantenga pulsado el botón izquierdo para capturarlo y lanzarlo.

Dónde obtener ayuda
===================

1. Registro de incidencias (GitHub Issues): Abra un informe detallando la compilación de Windows 11, la versión de Python, la disposición de monitores y los pasos para reproducir el problema.

2. Debates (GitHub Discussions): Utilice esta sección para consultas generales de uso, intercambio de rutas predefinidas o recomendaciones de configuración.

3. Revisión de la configuración: Puede editar o restablecer solar_config.json (ubicado junto al script o en %APPDATA%\SolarSystemHUD\solar_config.json en la versión .exe) directamente desde el menú de la bandeja del sistema.

Mantenimiento y contribuciones
==============================

1. Responsable del mantenimiento: El propietario y desarrollador principal del repositorio, encargado de la arquitectura, el renderizado gráfico, la simulación física y la integración con Windows 11.

2. Contribuciones: Se aceptan aportaciones de la comunidad. Para colaborar, realice un fork del repositorio, cree una rama dedicada para su mejora o corrección, mantenga el estilo PEP 8 y los comentarios en inglés, verifique el funcionamiento multimonitor en Windows 11 y envíe un Pull Request con la descripción técnica de los cambios.