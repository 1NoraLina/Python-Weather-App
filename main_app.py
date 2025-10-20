import requests
import time
import os
import json
import traceback
import sys

print("Starting Weather App debug...")
print(f"Python version: {sys.version}")
print(f"Current working directory: {os.getcwd()}")

try:
    from PyQt5.QtWidgets import (QApplication, QWidget, QLineEdit, QPushButton, QVBoxLayout, QLabel)
    from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings
    from PyQt5.QtWebChannel import QWebChannel
    from PyQt5.QtCore import Qt, QObject, pyqtSignal, QUrl, QTimer

    print("✓ PyQt5 modules imported successfully")
except ImportError as e:
    print(f"✗ Error importing PyQt5: {e}")
    print("Please install PyQt5 with: pip install PyQt5 PyQtWebEngine")
    input("Press Enter to exit...")
    sys.exit(1)


class WeatherCommunicator(QObject):
    weatherDataUpdated = pyqtSignal('QVariant')

    def __init__(self, parent=None):
        super().__init__(parent)
        print("✓ WeatherCommunicator initialized")


class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        print("Initializing WeatherApp...")

        try:
            self.setWindowTitle("Animated Weather App")
            self.setGeometry(100, 100, 500, 700)
            print("✓ Window properties set")

            # IMPORTANT: Replace with your actual API key
            self.api_key = "7ce6f4e84be0e7c2f60f218f1ca00a3f"
            print("✓ API key set")

            self.weather_communicator = WeatherCommunicator()
            self.page_loaded = False
            print("✓ Weather communicator created")

            # Check if HTML file exists before initializing UI
            script_dir = os.path.dirname(os.path.abspath(__file__))
            self.html_path = os.path.join(script_dir, 'weather_app.html')

            print(f"Script directory: {script_dir}")
            print(f"Looking for HTML file at: {self.html_path}")

            if not os.path.exists(self.html_path):
                print(f"WARNING: HTML file not found at: {self.html_path}")
                print("Creating HTML file...")
                self.create_html_file()
            else:
                print("✓ HTML file found")

            print("Initializing UI...")
            self.init_ui()
            print("✓ WeatherApp initialized successfully")

        except Exception as e:
            print(f"✗ Error in WeatherApp.__init__: {e}")
            traceback.print_exc()
            raise

    def create_html_file(self):
        """Create the HTML file with the complete weather app interface"""
        html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Animated Weather App</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            overflow: hidden;
            height: 100vh;
            position: relative;
        }

        .weather-container {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100vh;
            transition: background 1s ease-in-out;
        }

        .default-bg {
            background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%);
        }

        .clear-sky {
            background: linear-gradient(135deg, #87CEEB 0%, #B0E0E6 100%);
        }

        .clouds {
            background: linear-gradient(135deg, #BDC3C7 0%, #95A5A6 100%);
        }

        .rain {
            background: linear-gradient(135deg, #5D6D7E 0%, #4A586A 100%);
        }

        .snow {
            background: linear-gradient(135deg, #B0C4DE 0%, #A9B8C9 100%);
        }

        #particles-container {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 1;
        }

        .sun {
            position: absolute;
            top: 15%;
            right: 15%;
            width: 100px;
            height: 100px;
            background: radial-gradient(circle, #ffeb3b 0%, #ff9800 100%);
            border-radius: 50%;
            box-shadow: 0 0 60px #ffeb3b;
            animation: sunGlow 3s ease-in-out infinite alternate;
        }

        @keyframes sunGlow {
            0% { transform: scale(1); box-shadow: 0 0 60px #ffeb3b; }
            100% { transform: scale(1.1); box-shadow: 0 0 80px #ffeb3b; }
        }

        .cloud {
            position: absolute;
            background: rgba(255, 255, 255, 0.9);
            border-radius: 50px;
            animation: cloudMove 20s linear infinite;
        }

        @keyframes cloudMove {
            0% { transform: translateX(0); }
            100% { transform: translateX(calc(100vw + 200px)); }
        }

        .raindrop {
            position: absolute;
            width: 2px;
            height: 20px;
            background: linear-gradient(to bottom, rgba(174, 194, 224, 0.6), rgba(174, 194, 224, 0.2));
            animation: rainFall 0.8s linear infinite;
        }

        @keyframes rainFall {
            0% { transform: translateY(-20px); opacity: 1; }
            100% { transform: translateY(100vh); opacity: 0; }
        }

        .snowflake {
            position: absolute;
            color: white;
            user-select: none;
            pointer-events: none;
            animation: snowFall 8s linear infinite;
        }

        @keyframes snowFall {
            0% { transform: translateY(-20px) rotate(0deg); opacity: 1; }
            100% { transform: translateY(100vh) rotate(360deg); opacity: 0; }
        }

        .content-container {
            position: relative;
            z-index: 2;
            height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .default-message {
            text-align: center;
            color: white;
            font-size: 24px;
            font-weight: normal;
            margin: 0;
            opacity: 0.8;
        }

        .hidden {
            display: none !important;
        }

        .weather-content {
            display: flex;
            flex-direction: column;
            align-items: center;
            width: 100%;
            max-width: 800px;
        }

        .main-display {
            text-align: center;
            margin-bottom: 30px;
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(20px);
            border-radius: 25px;
            padding: 40px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            width: 100%;
            max-width: 600px;
        }

        .temp-display {
            font-size: 6rem;
            font-weight: bold;
            color: white;
            margin-bottom: 15px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }

        .condition-display {
            font-size: 2rem;
            color: rgba(255, 255, 255, 0.9);
            text-transform: capitalize;
            letter-spacing: 1px;
            margin-bottom: 30px;
        }

        .details-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            width: 100%;
            max-width: 600px;
        }

        .detail-box {
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(20px);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            transition: all 0.3s ease;
            aspect-ratio: 1;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }

        .detail-box:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
        }

        .detail-label {
            font-size: 0.8rem;
            color: rgba(255, 255, 255, 0.7);
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .detail-value {
            font-size: 1.2rem;
            font-weight: bold;
            color: white;
            text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
        }

        @media (max-width: 768px) {
            .details-grid {
                grid-template-columns: repeat(2, 1fr);
                gap: 12px;
            }
            .temp-display {
                font-size: 4rem;
            }
        }
    </style>
</head>
<body>
    <div id="animation-background" class="weather-container default-bg">
        <div id="particles-container"></div>

        <div class="content-container">
            <div id="default-message" class="default-message">
                Click 'Get Weather' to get weather information
            </div>

            <div id="weather-content" class="weather-content hidden">
                <div class="main-display">
                    <div id="temp-display" class="temp-display">--°</div>
                    <div id="condition-display" class="condition-display">--</div>
                    <div class="details-grid">
                        <div class="detail-box">
                            <div class="detail-label">Max Temp</div>
                            <div id="max-temp" class="detail-value">--°C</div>
                        </div>
                        <div class="detail-box">
                            <div class="detail-label">Min Temp</div>
                            <div id="min-temp" class="detail-value">--°C</div>
                        </div>
                        <div class="detail-box">
                            <div class="detail-label">Pressure</div>
                            <div id="pressure" class="detail-value">-- hPa</div>
                        </div>
                        <div class="detail-box">
                            <div class="detail-label">Humidity</div>
                            <div id="humidity" class="detail-value">--%</div>
                        </div>
                        <div class="detail-box">
                            <div class="detail-label">Wind Speed</div>
                            <div id="wind-speed" class="detail-value">-- m/s</div>
                        </div>
                        <div class="detail-box">
                            <div class="detail-label">Sun Times</div>
                            <div id="sun-times" class="detail-value">-- | --</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        window.onload = function() {
            console.log("Weather app loaded and ready");
            showDefaultInterface();
            updateWeatherAnimation('default-bg');
        };

        function showWeatherInterface() {
            const defaultMsg = document.getElementById('default-message');
            const weatherContent = document.getElementById('weather-content');
            if (defaultMsg) defaultMsg.classList.add('hidden');
            if (weatherContent) weatherContent.classList.remove('hidden');
        }

        function showDefaultInterface() {
            const defaultMsg = document.getElementById('default-message');
            const weatherContent = document.getElementById('weather-content');
            if (defaultMsg) defaultMsg.classList.remove('hidden');
            if (weatherContent) weatherContent.classList.add('hidden');
        }

        function updateWeatherAnimation(weatherType) {
            const container = document.getElementById('animation-background');
            if (container) {
                container.className = 'weather-container ' + weatherType;
            }
            clearParticles();
            switch(weatherType) {
                case 'clear-sky': createSunAnimation(); break;
                case 'clouds': createCloudAnimation(); break;
                case 'rain': createRainAnimation(); break;
                case 'snow': createSnowAnimation(); break;
            }
        }

        function createSunAnimation() {
            const sun = document.createElement('div');
            sun.className = 'sun';
            document.getElementById('particles-container').appendChild(sun);
        }

        function createCloudAnimation() {
            for (let i = 0; i < 3; i++) {
                const cloud = document.createElement('div');
                cloud.className = 'cloud';
                cloud.style.width = (80 + Math.random() * 40) + 'px';
                cloud.style.height = (30 + Math.random() * 20) + 'px';
                cloud.style.top = (20 + Math.random() * 60) + '%';
                cloud.style.left = '-150px';
                cloud.style.animationDuration = (20 + Math.random() * 10) + 's';
                cloud.style.animationDelay = (Math.random() * 10) + 's';
                document.getElementById('particles-container').appendChild(cloud);
            }
        }

        function createRainAnimation() {
            createCloudAnimation();
            for (let i = 0; i < 50; i++) {
                const raindrop = document.createElement('div');
                raindrop.className = 'raindrop';
                raindrop.style.left = Math.random() * 100 + '%';
                raindrop.style.animationDelay = Math.random() * 2 + 's';
                raindrop.style.animationDuration = (Math.random() * 0.3 + 0.5) + 's';
                document.getElementById('particles-container').appendChild(raindrop);
            }
        }

        function createSnowAnimation() {
            for (let i = 0; i < 30; i++) {
                const snowflake = document.createElement('div');
                snowflake.className = 'snowflake';
                snowflake.innerHTML = ['❄', '❅', '❆'][Math.floor(Math.random() * 3)];
                snowflake.style.left = Math.random() * 100 + '%';
                snowflake.style.animationDelay = Math.random() * 8 + 's';
                snowflake.style.animationDuration = (Math.random() * 3 + 5) + 's';
                snowflake.style.fontSize = (Math.random() * 0.5 + 0.8) + 'rem';
                document.getElementById('particles-container').appendChild(snowflake);
            }
        }

        function clearParticles() {
            const container = document.getElementById('particles-container');
            if (container) container.innerHTML = '';
        }

        function updateWeatherDisplay(temp, condition, maxTemp, minTemp, humidity, windSpeed, pressure, feelsLike, sunrise, sunset) {
            showWeatherInterface();
            const tempDisplay = document.getElementById('temp-display');
            const conditionDisplay = document.getElementById('condition-display');
            if (tempDisplay) tempDisplay.textContent = temp + '°C';
            if (conditionDisplay) conditionDisplay.textContent = condition;

            const elements = {
                'max-temp': maxTemp + '°',
                'min-temp': minTemp + '°',
                'humidity': humidity + '%',
                'wind-speed': windSpeed + ' m/s',
                'pressure': pressure + ' hPa',
                'sun-times': sunrise + ' | ' + sunset
            };

            Object.keys(elements).forEach(id => {
                const element = document.getElementById(id);
                if (element) element.textContent = elements[id];
            });

            const conditionLower = condition.toLowerCase();
            if (conditionLower.includes('clear') || conditionLower.includes('sunny')) {
                updateWeatherAnimation('clear-sky');
            } else if (conditionLower.includes('rain') || conditionLower.includes('drizzle')) {
                updateWeatherAnimation('rain');
            } else if (conditionLower.includes('cloud')) {
                updateWeatherAnimation('clouds');
            } else if (conditionLower.includes('snow')) {
                updateWeatherAnimation('snow');
            } else {
                updateWeatherAnimation('default-bg');
            }
        }
    </script>
</body>
</html>'''

        try:
            with open(self.html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"✓ Created HTML file at: {self.html_path}")
        except Exception as e:
            print(f"✗ Error creating HTML file: {e}")

    def init_ui(self):
        print("Initializing UI components...")
        try:
            main_layout = QVBoxLayout()
            main_layout.setContentsMargins(20, 20, 20, 20)
            main_layout.setSpacing(15)

            # City Input Field
            self.city_input = QLineEdit(self)
            self.city_input.setObjectName('city_input')
            self.city_input.setPlaceholderText("Enter City")
            self.city_input.setAlignment(Qt.AlignCenter)
            self.city_input.returnPressed.connect(self.getWeather)
            main_layout.addWidget(self.city_input)

            # Get Weather Button
            self.get_weather_button = QPushButton("GET WEATHER")
            self.get_weather_button.setObjectName('get_weather_button')
            self.get_weather_button.clicked.connect(self.getWeather)
            main_layout.addWidget(self.get_weather_button)

            # QWebEngineView
            try:
                self.web_view = QWebEngineView(self)
                self.web_view.setObjectName('weather_web_view')
                self.web_view.setFixedSize(460, 520)

                self.web_view.page().settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
                self.web_view.page().settings().setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)

                main_layout.addWidget(self.web_view)
                self.setup_web_channel()

                self.web_view.setUrl(QUrl.fromLocalFile(self.html_path))
                self.web_view.page().loadFinished.connect(self.on_load_finished)

            except Exception as e:
                print(f"✗ Error creating WebView: {e}")
                error_label = QLabel(f"WebView Error: {str(e)}")
                error_label.setWordWrap(True)
                main_layout.addWidget(error_label)

            self.setLayout(main_layout)

            # Apply styling
            self.setStyleSheet("""
                QWidget {
                    background-color: #2C3E50;
                    font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    color: #FFFFFF;
                }
                QLineEdit#city_input {
                    background-color: rgba(255, 255, 255, 0.95);
                    border: none;
                    border-radius: 20px;
                    padding: 12px 20px;
                    font-size: 16px;
                    font-weight: 500;
                    color: #2C3E50;
                }
                QLineEdit#city_input:focus {
                    background-color: white;
                    outline: none;
                }
                QPushButton#get_weather_button {
                    padding: 15px;
                    font-size: 18px;
                    font-weight: 700;
                    color: white;
                    background-color: #3498DB;
                    border: none;
                    border-radius: 20px;
                    margin-top: 5px;
                }
                QPushButton#get_weather_button:hover {
                    background-color: #2980B9;
                }
                QPushButton#get_weather_button:pressed {
                    background-color: #1F618D;
                }
                QWebEngineView#weather_web_view {
                    border: none;
                    border-radius: 15px;
                    background-color: transparent;
                }
            """)

        except Exception as e:
            print(f"✗ Error in init_ui: {e}")
            traceback.print_exc()
            raise

    def setup_web_channel(self):
        try:
            self.channel = QWebChannel(self.web_view.page())
            self.channel.registerObject("weatherCommunicator", self.weather_communicator)
            self.web_view.page().setWebChannel(self.channel)
        except Exception as e:
            print(f"✗ Error setting up web channel: {e}")

    def on_load_finished(self, success):
        if success:
            print("✓ Web page loaded successfully")
            self.page_loaded = True
        else:
            print("✗ Web page failed to load")

    def update_weather_display(self, weather_data):
        print(f"Updating weather display: {weather_data}")

        if not self.page_loaded:
            print("Page not loaded yet, waiting...")
            QTimer.singleShot(1000, lambda: self.update_weather_display(weather_data))
            return

        if weather_data.get('error'):
            temp = weather_data.get('temperature', 'Error')
            condition = weather_data.get('condition', 'Error')

            js_code = f"""
            console.log('Displaying error message');
            if (typeof showWeatherInterface === 'function') showWeatherInterface();

            var tempElement = document.getElementById('temp-display');
            var conditionElement = document.getElementById('condition-display');
            if (tempElement) tempElement.textContent = '{temp}';
            if (conditionElement) conditionElement.textContent = '{condition}';

            ['max-temp', 'min-temp', 'humidity', 'wind-speed', 'pressure', 'sun-times'].forEach(function(id) {{
                var element = document.getElementById(id);
                if (element) element.textContent = '--';
            }});

            if (typeof updateWeatherAnimation === 'function') updateWeatherAnimation('default-bg');
            """
        else:
            temp_str = weather_data.get('temperature', '--°C').replace('°C', '')
            condition = weather_data.get('condition', '--').replace("'", "\\'")

            details = weather_data.get('detailedDescription', '')
            max_temp = min_temp = humidity = wind_speed = pressure = '--'
            sunrise = sunset = '--'

            if details:
                lines = details.split('\\n')
                for line in lines:
                    if 'Max Temp:' in line:
                        max_temp = line.split(':')[1].strip().replace('°C', '')
                    elif 'Min Temp:' in line:
                        min_temp = line.split(':')[1].strip().replace('°C', '')
                    elif 'Humidity:' in line:
                        humidity = line.split(':')[1].strip().replace('%', '')
                    elif 'Wind Speed:' in line:
                        wind_speed = line.split(':')[1].strip().replace(' m/s', '')
                    elif 'Pressure:' in line:
                        pressure = line.split(':')[1].strip().replace(' hPa', '')
                    elif 'Sunrise:' in line:
                        sunrise = line.split(':', 1)[1].strip()
                    elif 'Sunset:' in line:
                        sunset = line.split(':', 1)[1].strip()

            js_code = f"""
            console.log('Updating weather display with all data');
            if (typeof updateWeatherDisplay === 'function') {{
                updateWeatherDisplay('{temp_str}', '{condition}', '{max_temp}', '{min_temp}', 
                                   '{humidity}', '{wind_speed}', '{pressure}', '{temp_str}', 
                                   '{sunrise}', '{sunset}');
            }}
            """

        self.web_view.page().runJavaScript(js_code)

    def getWeather(self):
        city = self.city_input.text().strip()
        print(f"Getting weather for: '{city}'")

        if not city:
            self.update_weather_display({
                'temperature': "Enter city!",
                'condition': "Please type a city name.",
                'detailedDescription': "",
                'weatherType': 'default-bg',
                'error': True
            })
            return

        self.update_weather_display({
            'temperature': "Loading...",
            'condition': "Getting weather data...",
            'detailedDescription': "",
            'weatherType': 'default-bg',
            'error': False
        })

        api_url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.api_key}"

        try:
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()
            json_data = response.json()

            condition = json_data['weather'][0]["main"]
            temperature_celsius = int(json_data['main']['temp'] - 273.15)
            min_temperature = int(json_data['main']['temp_min'] - 273.15)
            max_temperature = int(json_data['main']['temp_max'] - 273.15)
            pressure = json_data['main']['pressure']
            humidity = json_data['main']['humidity']
            wind_speed = json_data['wind'].get('speed', 0) if 'wind' in json_data else 0
            sunrise_timestamp = json_data['sys']['sunrise']
            sunset_timestamp = json_data['sys']['sunset']

            sunrise = time.strftime("%I:%M %p", time.gmtime(sunrise_timestamp))
            sunset = time.strftime("%I:%M %p", time.gmtime(sunset_timestamp))

            detailed_description = (
                f"Max Temp: {max_temperature}°C\\n"
                f"Min Temp: {min_temperature}°C\\n"
                f"Pressure: {pressure} hPa\\n"
                f"Humidity: {humidity}%\\n"
                f"Wind Speed: {wind_speed} m/s\\n"
                f"Sunrise: {sunrise}\\n"
                f"Sunset: {sunset}"
            )

            weather_type = self.get_weather_animation_type(condition)

            weather_data = {
                'temperature': f"{temperature_celsius}°C",
                'condition': condition,
                'detailedDescription': detailed_description,
                'weatherType': weather_type,
                'error': False
            }

            self.update_weather_display(weather_data)

        except Exception as e:
            print(f"✗ Error getting weather: {e}")
            self.update_weather_display({
                'temperature': "Error!",
                'condition': str(e),
                'detailedDescription': "",
                'weatherType': 'default-bg',
                'error': True
            })

    def get_weather_animation_type(self, condition):
        condition_lower = condition.lower()
        if condition_lower in ['clear']:
            return 'clear-sky'
        elif condition_lower in ['clouds']:
            return 'clouds'
        elif condition_lower in ['rain', 'drizzle', 'thunderstorm']:
            return 'rain'
        elif condition_lower in ['snow']:
            return 'snow'
        else:
            return 'default-bg'


def main():
    print("=== Starting Weather App ===")
    try:
        app = QApplication(sys.argv)
        weather_app = WeatherApp()
        weather_app.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(f"✗ Error in main: {e}")
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)


if __name__ == '__main__':
    main()