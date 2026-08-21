from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import Image, ImageDraw, ImageFont
import psutil
import socket
import time
import os

# OLED I2C
serial = i2c(port=1, address=0x3C)
device = ssd1306(serial)

# Fuente
font = ImageFont.load_default()

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "Sin red"


def get_temperature():
    try:
        temp = psutil.sensors_temperatures()

        if "cpu_thermal" in temp:
            return temp["cpu_thermal"][0].current

        for sensor in temp.values():
            if sensor:
                return sensor[0].current

    except:
        pass

    return 0


def get_uptime():
    uptime = time.time() - psutil.boot_time()

    days = int(uptime // 86400)
    hours = int((uptime % 86400) // 3600)
    minutes = int((uptime % 3600) // 60)

    return f"{days}d {hours:02d}h {minutes:02d}m"


while True:

    image = Image.new("1", (device.width, device.height))
    draw = ImageDraw.Draw(image)

    ip = get_ip()
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory().percent
    temp = get_temperature()
    uptime = get_uptime()

    draw.text((0, 0), "Raspberry Pi 5", font=font, fill=255)
    draw.text((0, 12), f"IP: {ip}", font=font, fill=255)
    draw.text((0, 24), f"CPU: {cpu:.0f}%", font=font, fill=255)
    draw.text((65, 24), f"RAM: {ram:.0f}%", font=font, fill=255)
    draw.text((0, 36), f"TEMP: {temp:.1f} C", font=font, fill=255)
    draw.text((0, 48), f"UP: {uptime}", font=font, fill=255)

    device.display(image)

    time.sleep(2)
