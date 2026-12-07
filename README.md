# AURA
### A Smart Desktop Dashboard Powered by Raspberry Pi Pico 2 W

AURA is a multifunctional smart desktop dashboard built using the **Raspberry Pi Pico 2 W**, MicroPython, and a 2.8-inch ILI9341 touchscreen.

It brings productivity, entertainment, network monitoring, and system information together in a compact embedded device with a custom touchscreen interface and browser-based remote dashboard.

---

## Features

### 🎵 Music Control
- Spotify integration.
- View currently playing track information.
- Play and pause music.
- Skip to the next or previous track.
- Control playback volume.

### 📡 Network Monitoring
- Wi-Fi network scanning.
- Wi-Fi connection and network roaming.
- Internet connectivity checks.
- Network speed testing.
- Ping monitoring.
- Built-in Wi-Fi hotspot functionality.

### 📋 Productivity
- Task management with persistent storage.
- Task due dates and recurring tasks.
- Pomodoro focus timer.
- Configurable focus and break durations.

### 🌤️ Weather
- Live weather information through the Open-Meteo API.
- Configurable location and coordinates.

### ⚙️ System Information
- Raspberry Pi Pico system temperature.
- Device uptime.
- System monitoring and diagnostics.

### 🌐 Web Dashboard
- Access AURA through a web browser.
- View dashboard information remotely.
- Manage tasks through the browser interface.
- Access the browser-based game controller.
- Open the dashboard using the device IP address or `aura.local` when supported by the network.

### 🎮 Games
AURA includes three built-in games:
- Snake
- Bricks
- Maze 3D

Games can be controlled through the touchscreen or the browser-based gamepad.

### ✈️ Sleep Mode
- Flight-map-inspired animated display.
- Simulated flight routes and flight time.
- Adjustable screen dimming.
- Touch interaction to wake the device.

---

## Hardware

| Component | Description |
|---|---|
| Microcontroller | Raspberry Pi Pico 2 W |
| Display | 2.8-inch ILI9341 TFT |
| Resolution | 320 × 240 |
| Touch Controller | XPT2046-compatible touchscreen interface |

## Pin Configuration

### TFT Display (SPI0)

| Display Pin | Pico GPIO |
|---|---|
| SCK | GP18 |
| MOSI | GP19 |
| MISO | GP20 |
| CS | GP21 |
| DC | GP22 |
| RST | GP26 |

### Touchscreen (SPI1)

| Touch Pin | Pico GPIO |
|---|---|
| SCK | GP10 |
| MOSI | GP11 |
| MISO | GP12 |
| CS | GP9 |
| IRQ | GP8 |

GP13–GP17 are left available for additional hardware.

---

## Software and Technologies

- MicroPython
- Raspberry Pi Pico 2 W
- SPI communication
- ILI9341 display driver
- Touchscreen input handling
- HTTP communication
- Spotify Web API
- Open-Meteo API
- JSON-based data storage
- Wi-Fi networking

---

## Project Structure

```text
AURA/
│
├── main.py
├── ili9341.py
├── jpeg565.py
├── README.md
└── .gitignore
```

`main.py` contains the primary dashboard application. The display driver and image decoding modules are required dependencies.

---

## Installation

### 1. Hardware Setup

Connect the ILI9341 display and touchscreen to the Raspberry Pi Pico 2 W using the pin configuration listed above.

### 2. Install MicroPython

Flash a compatible MicroPython firmware build for the Raspberry Pi Pico 2 W.

### 3. Upload Project Files

Upload the following files to the Pico:

- `main.py`
- `ili9341.py`
- `jpeg565.py`

### 4. Configure Credentials

Before enabling network and Spotify features, configure your own credentials in the local configuration section of `main.py`.

Configure:

- Wi-Fi network credentials.
- Spotify API credentials.
- Hotspot password.
- Location and weather coordinates.

**Important:** Keep your actual credentials private. Never commit passwords, client secrets, or refresh tokens to a public repository.

### 5. Run AURA

Save the main application as `main.py` on the Pico. Restart the board to launch AURA.

On the first boot, the touchscreen automatically starts a four-point calibration process if no calibration file exists.

---

## Browser Access

Once connected to a network, access the dashboard through:

```text
http://<PICO-IP>/
```

Or, where local hostname resolution is supported:

```text
http://aura.local/
```

The browser gamepad is available at:

```text
http://<PICO-IP>/pad
```

Replace `<PICO-IP>` with the actual IP address displayed by your device.

---

## Configuration

AURA includes configurable settings for:

- Wi-Fi scanning intervals.
- Wi-Fi roaming sensitivity.
- Weather location.
- Screen saver timeout.
- Focus and break durations.
- CPU frequency.
- Display backlight and buzzer pins.
- Sleep-mode flight duration.

Modify these settings in the configuration section of `main.py`.

---

## Security

AURA uses external services and network connectivity. Keep the following information private:

- Wi-Fi passwords.
- Spotify Client ID and Client Secret.
- Spotify Refresh Token.
- Hotspot password.

Use a local, untracked configuration file or environment-specific configuration when storing credentials. Do not upload real credentials to GitHub.

---

## Project Goal

AURA aims to explore how an affordable microcontroller can be transformed into a multifunctional desktop companion by combining embedded systems, touchscreen interaction, networking, APIs, productivity tools, and entertainment in one compact device.

---

**AURA | Built with MicroPython and Raspberry Pi Pico 2 W.**
