import sys
import requests
import threading

from PyQt5.QtCore import Qt, QTimer, QRect, QEasingCurve, QPropertyAnimation
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QComboBox, QMessageBox
)
from PyQt5.QtGui import QFont

class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()

        self.dark_mode = True
        self.search_history = []

        self.initUI()
        self.start_gradient_animation()

    def initUI(self):
        self.setWindowTitle("EA9 Weather App☠️")
        self.resize(500, 700)

        
        self.title = QLabel("EA9 Weather App☠️")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Segoe UI", 28, QFont.Bold))

        
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Enter a city name…")
        self.city_input.setAlignment(Qt.AlignCenter)
        self.city_input.setFixedHeight(48)
        self.make_input_modern()

        
        self.search_btn = QPushButton("Search Weather 🔍")
        self.search_btn.setFixedHeight(48)
        self.make_button_modern(self.search_btn)
        self.search_btn.clicked.connect(self.get_weather)

        self.auto_btn = QPushButton("📍 Auto Location")
        self.auto_btn.setFixedHeight(48)
        self.make_button_modern(self.auto_btn)
        self.auto_btn.clicked.connect(self.auto_location_weather)

        self.theme_btn = QPushButton("🌙 Toggle Theme")
        self.theme_btn.setFixedHeight(48)
        self.make_button_modern(self.theme_btn)
        self.theme_btn.clicked.connect(self.toggle_theme)

       
        self.history = QComboBox()
        self.history.setFixedHeight(45)
        self.history.addItem("Search History")
        self.make_dropdown_modern(self.history)
        self.history.currentIndexChanged.connect(self.history_select)

        
        self.temp_label = QLabel("")
        self.temp_label.setAlignment(Qt.AlignCenter)
        self.temp_label.setFont(QFont("Segoe UI", 70, QFont.Bold))

        self.emoji_label = QLabel("")
        self.emoji_label.setAlignment(Qt.AlignCenter)
        self.emoji_label.setFont(QFont("Segoe UI", 90))

        self.desc_label = QLabel("")
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setFont(QFont("Segoe UI", 24))

        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setFont(QFont("Segoe UI", 20))

        self.aqi_label = QLabel("")
        self.aqi_label.setAlignment(Qt.AlignCenter)
        self.aqi_label.setFont(QFont("Segoe UI", 18, QFont.Bold))

        
        row = QHBoxLayout()
        row.addWidget(self.city_input)
        
        v = QVBoxLayout()
        v.addWidget(self.title)
        v.addSpacing(10)
        v.addLayout(row)
        v.addWidget(self.search_btn)
        v.addWidget(self.auto_btn)
        v.addWidget(self.history)
        v.addWidget(self.theme_btn)
        v.addSpacing(20)
        v.addWidget(self.temp_label)
        v.addWidget(self.emoji_label)
        v.addWidget(self.desc_label)
        v.addWidget(self.info_label)
        v.addWidget(self.aqi_label)

        v.addStretch()
        self.setLayout(v)
        self.apply_theme()

        # Gradient Animation Timer
        self.gradient_shift = 0
        self.gradient_timer = QTimer()
        self.gradient_timer.timeout.connect(self.update_gradient)

    
    def make_button_modern(self, button):
        button.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,0.15);
                color: white;
                font-size: 20px;
                border-radius: 15px;
                border: 2px solid rgba(255,255,255,0.25);
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.3);
            }
        """)
    def make_button_light(self, button):
        button.setStyleSheet("""
            QPushButton {
                background-color: rgba(0,0,0,0.1);
                color: black;
                font-size: 20px;
                border-radius: 15px;
                border: 2px solid rgba(0,0,0,0.2);
            }
            QPushButton:hover {
                background-color: rgba(0,0,0,0.2);
            }
        """)
    def make_input_modern(self):
        self.city_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.15);
                border-radius: 15px;
                border: 2px solid rgba(255,255,255,0.25);
                color: white;
                padding-left: 10px;
                font-size: 20px;
            }
        """)
    def make_dropdown_modern(self, box):
        box.setStyleSheet("""
            QComboBox {
                background-color: rgba(255,255,255,0.15);
                color: white;
                border-radius: 12px;
                padding: 10px;
                font-size: 18px;
            }
            QComboBox QAbstractItemView {
                background-color: #222;
                color: white;
            }
        """)

    


    
    def auto_location_weather(self):
        try:
            ip = requests.get("https://ipinfo.io/json").json()
            city = ip["city"]
            self.city_input.setText(city)
            self.get_weather()
        except:
            QMessageBox.warning(self, "Error", "Could not get location")

   
    def get_weather(self):
        api = "49b03f1f8068e64fd3e93d03e212ff13"
        city = self.city_input.text().strip()
        if not city:
            QMessageBox.warning(self, "Input Error", "Please enter a city name")
            return

        if city not in self.search_history:
            self.search_history.append(city)
            self.history.addItem(city)

        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api}&units=metric"
        try:
            response = requests.get(url, timeout=5)
            
           
            if response.status_code == 401:
                QMessageBox.critical(self, "API Error", "Invalid API Key")
                return
            elif response.status_code == 404:
                QMessageBox.warning(self, "City Not Found", f"No city named '{city}' found")
                return
            elif response.status_code == 429:
                QMessageBox.warning(self, "Rate Limit Error", "Too many requests. Please try again later.")
                return
            elif response.status_code == 502:
                QMessageBox.warning(self, "Bad Gateway", "Server error (502). Please try again.")
                return
            elif response.status_code == 503:
                QMessageBox.warning(self, "Service Unavailable", "API service temporarily unavailable (503).")
                return
            elif response.status_code >= 500:
                QMessageBox.warning(self, "Server Error", f"Server error ({response.status_code}). Please try again.")
                return
            elif response.status_code >= 400:
                QMessageBox.warning(self, "Request Error", f"Error {response.status_code}. Invalid request.")
                return
            
            data = response.json()
            if data.get("cod") != 200:
                QMessageBox.warning(self, "Error", "City not found or API error")
                return
            
            self.update_weather(data)
            self.get_aqi(data["coord"]["lat"], data["coord"]["lon"], city)
            
        except requests.exceptions.Timeout:
            QMessageBox.warning(self, "Connection Error", "Request timed out. No internet connection?")
        except requests.exceptions.ConnectionError:
            QMessageBox.warning(self, "Connection Error", "No internet connection. Please check your network.")
        except requests.exceptions.RequestException as e:
            QMessageBox.warning(self, "Network Error", f"Network error: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Unexpected Error", f"An unexpected error occurred: {str(e)}")

    
    def update_weather(self, data):
        temp = data["main"]["temp"]
        wid = data["weather"][0]["id"]
        desc = data["weather"][0]["description"]
        humidity = data["main"]["humidity"]
        pressure = data["main"]["pressure"]
        wind = data["wind"]["speed"]
        feels_like = data["main"]["feels_like"]
        temp_min = data["main"]["temp_min"]
        temp_max = data["main"]["temp_max"]
        visibility = data.get("visibility", 0) / 1000  # Convert to km
        precipitation = data.get("rain", {}).get("1h", 0)  # Precipitation in last hour
        cloudiness = data.get("clouds", {}).get("all", 0)

       
        self.temp_label.setText(f"{temp:.0f}°C")
        self.desc_label.setText(f"{desc.capitalize()}")

        
        self.emoji_label.setText(self.get_emoji(wid))

        
        self.info_label.setText(
            f"🌡️ Feels: {feels_like:.0f}°C | Min: {temp_min:.0f}° Max: {temp_max:.0f}°\n"
            f"💧 Humidity: {humidity}% | 🌬 Wind: {wind} m/s | 🧭 Pressure: {pressure} hPa\n"
            f"👁️ Visibility: {visibility:.1f} km | 💦 Precipitation: {precipitation} mm | ☁️ Clouds: {cloudiness}%"
        )
        self.animate_weather()
        self.dynamic_background(wid)

    
    def get_aqi(self, lat, lon, city):
        api = "49b03f1f8068e64fd3e93d03e212ff13"
        url = f"https://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={api}"
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code == 401:
                self.aqi_label.setText("🔧 AQI: Invalid API Key")
                return
            elif response.status_code >= 400:
                self.aqi_label.setText("🔧 AQI: Unavailable")
                return
            
            data = response.json()
            components = data["list"][0]["components"]
            self.display_aqi(city, components)
        except requests.exceptions.ConnectionError:
            self.aqi_label.setText("🔧 AQI: No connection")
        except Exception:
            self.aqi_label.setText(f"🔧 AQI: Error")
            self.aqi_label.setText("🔧 AQI: No connection")
        except Exception as e:
            self.aqi_label.setText(f"🔧 AQI: Error")
    
    
    def display_aqi(self, city, components):
        pm25 = components.get("pm2_5", 0)
        pm10 = components.get("pm10", 0)
        o3 = components.get("o3", 0)
        no2 = components.get("no2", 0)
        so2 = components.get("so2", 0)
        co = components.get("co", 0)
        
        
        aqi_value = self.calculate_aqi_from_pm25(pm25)
        
        
        if aqi_value <= 50:
            color = "#2ecc71"
            status = "GOOD"
        elif aqi_value <= 100:
            color = "#f1c40f"
            status = "MODERATE"
        elif aqi_value <= 150:
            color = "#e67e22"
            status = "UNHEALTHY FOR SENSITIVE"
        elif aqi_value <= 200:
            color = "#e74c3c"
            status = "UNHEALTHY"
        elif aqi_value <= 300:
            color = "#c0392b"
            status = "VERY UNHEALTHY"
        else:
            color = "#8b0000"
            status = "HAZARDOUS"
        
        
        aqi_text = f"🌍 {city.upper()} - AIR QUALITY INDEX: {aqi_value:.0f} ({status})\n"
        aqi_text += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        aqi_text += f"PM2.5: {pm25:.1f} µg/m³ | PM10: {pm10:.1f} µg/m³\n"
        aqi_text += f"NO₂: {no2:.1f} µg/m³ | SO₂: {so2:.1f} µg/m³ | O₃: {o3:.1f} µg/m³\n"
        aqi_text += f"CO: {co:.1f} µg/m³"
        
        self.aqi_label.setText(aqi_text)
        self.aqi_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 13px; white-space: pre-wrap;")
    
   
    def calculate_aqi_from_pm25(self, pm25):
        if pm25 <= 12.0:
            aqi = (pm25 / 12.0) * 50
        elif pm25 <= 35.4:
            aqi = 50 + ((pm25 - 12.1) / (35.4 - 12.1)) * 50
        elif pm25 <= 55.4:
            aqi = 100 + ((pm25 - 35.5) / (55.4 - 35.5)) * 50
        elif pm25 <= 150.4:
            aqi = 150 + ((pm25 - 55.5) / (150.4 - 55.5)) * 50
        elif pm25 <= 250.4:
            aqi = 200 + ((pm25 - 150.5) / (250.4 - 150.5)) * 50
        else:
            aqi = 300 + ((pm25 - 250.5) / 500) * 100
        return aqi

    


   
    def get_emoji(self, wid):
        if 200 <= wid < 300: return "⛈️"
        if 300 <= wid < 400: return "🌦️"
        if 500 <= wid < 600: return "🌧️"
        if 600 <= wid < 700: return "❄️"
        if wid == 800: return "☀️"
        if 801 <= wid <= 804: return "☁️"
        return "🌈"

   
    def animate_weather(self):
        anim = QPropertyAnimation(self.temp_label, b"geometry")
        anim.setDuration(600)
        anim.setStartValue(QRect(120, 0, 250, 100))
        anim.setEndValue(QRect(120, 160, 250, 100))
        anim.setEasingCurve(QEasingCurve.OutBounce)
    def dynamic_background(self):
        pass
   
    def dynamic_background(self, wid):
        pass

    
    def start_gradient_animation(self):
        pass
    def update_gradient(self):
        pass

    
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()
    def apply_theme(self):
        if self.dark_mode:
            self.setStyleSheet("background-color: #000000; color: white;")
            self.make_input_modern()
            for btn in [self.search_btn, self.auto_btn, self.theme_btn]:
                self.make_button_modern(btn)
            self.history.setStyleSheet("""
                QComboBox { background-color: rgba(255,255,255,0.15); color:white; padding:10px; border-radius:12px; font-size:18px; }
            """)
        else:
            self.setStyleSheet("color: black; background-color:white;")
            self.city_input.setStyleSheet("""
                QLineEdit { background: rgba(0,0,0,0.1); border:2px solid rgba(0,0,0,0.2); border-radius:15px; color:black; font-size:20px; padding-left:10px;}
            """)
            for btn in [self.search_btn, self.auto_btn, self.theme_btn]:
                self.make_button_light(btn)
            self.history.setStyleSheet("""
                QComboBox { background-color: rgba(0,0,0,0.1); color:black; border-radius:12px; padding:10px; font-size:18px;}
            """)

    
    def history_select(self, idx):
        if idx > 0:
            self.city_input.setText(self.history.itemText(idx))
            self.get_weather()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = WeatherApp()
    win.show()
    sys.exit(app.exec_())