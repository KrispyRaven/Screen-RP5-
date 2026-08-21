from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import Image, ImageDraw, ImageFont
import psutil
import socket
import time
import signal
import sys


# ============================================================
# OLED I2C
# ============================================================

serial = i2c(port=1, address=0x3C)
device = ssd1306(serial)

font = ImageFont.load_default()


# ============================================================
# FUNCIONES DE INFORMACIÓN
# ============================================================

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "Sin red"


def get_temperature():
    try:
        temp = psutil.sensors_temperatures()

        if "cpu_thermal" in temp:
            return temp["cpu_thermal"][0].current

        for sensor in temp.values():
            if sensor:
                return sensor[0].current

    except Exception:
        pass

    return 0


def get_uptime():
    uptime = time.time() - psutil.boot_time()

    days = int(uptime // 86400)
    hours = int((uptime % 86400) // 3600)
    minutes = int((uptime % 3600) // 60)

    return f"{days}d {hours:02d}h {minutes:02d}m"


# ============================================================
# MOSTRAR TEXTO CENTRADO
# ============================================================

def centered_text(draw, text, y):
    bbox = draw.textbbox((0, 0), text, font=font)
    width = bbox[2] - bbox[0]

    x = (device.width - width) // 2

    draw.text(
        (x, y),
        text,
        font=font,
        fill=255
    )


# ============================================================
# ANIMACIÓN DE INICIO
# ============================================================

def startup_animation():

    # Pantalla negra
    device.clear()

    # -------------------------
    # Frame 1
    # -------------------------

    image = Image.new("1", (device.width, device.height))
    draw = ImageDraw.Draw(image)

    centered_text(draw, "RASPBERRY PI 5", 10)
    centered_text(draw, "Iniciando...", 30)

    device.display(image)

    time.sleep(0.5)


    # -------------------------
    # Barra de progreso
    # -------------------------

    for progress in range(0, device.width + 1, 8):

        image = Image.new("1", (device.width, device.height))
        draw = ImageDraw.Draw(image)

        centered_text(draw, "Iniciando...", 20)

        # Marco de la barra
        draw.rectangle(
            (5, 40, device.width - 5, 50),
            outline=255
        )

        # Progreso
        if progress > 0:
            draw.rectangle(
                (7, 42, min(7 + progress, device.width - 7), 48),
                fill=255
            )

        device.display(image)

        time.sleep(0.08)


    # -------------------------
    # Final de inicio
    # -------------------------

    image = Image.new("1", (device.width, device.height))
    draw = ImageDraw.Draw(image)

    centered_text(draw, "RASPBERRY PI 5", 12)
    centered_text(draw, "LISTO", 32)

    device.display(image)

    time.sleep(1)


# ============================================================
# ANIMACIÓN DE APAGADO
# ============================================================

def shutdown_animation():

    # Mostrar mensaje
    image = Image.new("1", (device.width, device.height))
    draw = ImageDraw.Draw(image)

    centered_text(draw, "RASPBERRY PI 5", 10)
    centered_text(draw, "Apagando...", 30)

    device.display(image)

    time.sleep(0.5)


    # -------------------------
    # Barra que se vacía
    # -------------------------

    for progress in range(device.width - 10, 0, -8):

        image = Image.new("1", (device.width, device.height))
        draw = ImageDraw.Draw(image)

        centered_text(draw, "Apagando...", 20)

        # Marco
        draw.rectangle(
            (5, 40, device.width - 5, 50),
            outline=255
        )

        # Barra
        if progress > 0:
            draw.rectangle(
                (7, 42, 7 + progress, 48),
                fill=255
            )

        device.display(image)

        time.sleep(0.08)


    # -------------------------
    # Apagar OLED
    # -------------------------

    device.clear()
    device.hide()


# ============================================================
# MANEJADOR DE APAGADO
# ============================================================

def shutdown_handler(signum, frame):

    try:
        shutdown_animation()
    except Exception:
        pass

    sys.exit(0)


# Capturar SIGTERM enviado por systemd
signal.signal(signal.SIGTERM, shutdown_handler)


# ============================================================
# INICIO
# ============================================================

startup_animation()


# ============================================================
# BUCLE PRINCIPAL
# ============================================================

while True:

    image = Image.new(
        "1",
        (device.width, device.height)
    )

    draw = ImageDraw.Draw(image)

    # Información
    ip = get_ip()

    cpu = psutil.cpu_percent(
        interval=0.5
    )

    ram = psutil.virtual_memory().percent

    temp = get_temperature()

    uptime = get_uptime()


    # -------------------------
    # Dibujar información
    # -------------------------

    draw.text(
        (0, 0),
        "Raspberry Pi 5",
        font=font,
        fill=255
    )

    draw.text(
        (0, 12),
        f"IP: {ip}",
        font=font,
        fill=255
    )

    draw.text(
        (0, 24),
        f"CPU: {cpu:.0f}%",
        font=font,
        fill=255
    )

    draw.text(
        (65, 24),
        f"RAM: {ram:.0f}%",
        font=font,
        fill=255
    )

    draw.text(
        (0, 36),
        f"TEMP: {temp:.1f} C",
        font=font,
        fill=255
    )

    draw.text(
        (0, 48),
        f"UP: {uptime}",
        font=font,
        fill=255
    )


    # Mostrar
    device.display(image)

    # Esperar
    time.sleep(2)

