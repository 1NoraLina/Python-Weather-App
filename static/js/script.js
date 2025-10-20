// Enhanced weather app script with individual card support
window.onload = function() {
    console.log("js: Modern purple weather app loaded and ready for direct Python calls");

    // Initialize default display
    var tempElement = document.getElementById('temp-display');
    var descElement = document.getElementById('desc-display');
    var detailElement = document.getElementById('detail-display');

    if (tempElement) tempElement.innerText = "--°";
    if (descElement) descElement.innerText = "--";
    if (detailElement) detailElement.innerText = "";

    // Start with default interface and animation
    showDefaultInterface();
    updateWeatherAnimation('default-bg');

    console.log("js: Default display initialized with modern purple design");
};

// Function to update weather animations based on weather condition
function updateWeatherAnimation(weatherType) {
    const container = document.getElementById('animation-background');
    container.className = 'weather-container ' + weatherType;

    const particlesContainer = document.getElementById('particles-container');
    if (!particlesContainer) return;

    clearParticles();

    switch(weatherType) {
        case 'clear-sky':
            createSunAnimation();
            break;
        case 'clouds':
            createCloudAnimation();
            break;
        case 'rain':
            createRainAnimation();
            break;
        case 'snow':
            createSnowAnimation();
            break;
        default:
            // Default background, no particles
            break;
    }
}

// Enhanced animation creation functions
function createSunAnimation() {
    const sun = document.createElement('div');
    sun.className = 'sun';
    document.getElementById('particles-container').appendChild(sun);
}

function createCloudAnimation() {
    for (let i = 0; i < 4; i++) {
        const cloud = document.createElement('div');
        cloud.className = 'cloud';
        document.getElementById('particles-container').appendChild(cloud);
    }
}

function createRainAnimation() {
    // Create clouds first
    createCloudAnimation();

    // Create enhanced raindrops
    for (let i = 0; i < 60; i++) {
        const raindrop = document.createElement('div');
        raindrop.className = 'raindrop';
        raindrop.style.left = Math.random() * 100 + '%';
        raindrop.style.animationDelay = Math.random() * 2 + 's';
        raindrop.style.animationDuration = (Math.random() * 0.3 + 0.6) + 's';
        document.getElementById('particles-container').appendChild(raindrop);
    }
}

function createSnowAnimation() {
    for (let i = 0; i < 35; i++) {
        const snowflake = document.createElement('div');
        snowflake.className = 'snowflake';
        snowflake.innerHTML = ['❄', '❅', '❆'][Math.floor(Math.random() * 3)];
        snowflake.style.left = Math.random() * 100 + '%';
        snowflake.style.animationDelay = Math.random() * 10 + 's';
        snowflake.style.animationDuration = (Math.random() * 4 + 8) + 's';
        snowflake.style.fontSize = (Math.random() * 0.6 + 0.8) + 'rem';
        document.getElementById('particles-container').appendChild(snowflake);
    }
}

function clearParticles() {
    const container = document.getElementById('particles-container');
    if (container) {
        container.innerHTML = '';
    }
}

// Function to show weather interface
function showWeatherInterface() {
    const defaultMsg = document.getElementById('default-message');
    const weatherContent = document.getElementById('weather-content');

    if (defaultMsg) defaultMsg.classList.add('hidden');
    if (weatherContent) weatherContent.classList.remove('hidden');
}

// Function to show default interface
function showDefaultInterface() {
    const defaultMsg = document.getElementById('default-message');
    const weatherContent = document.getElementById('weather-content');

    if (defaultMsg) defaultMsg.classList.remove('hidden');
    if (weatherContent) weatherContent.classList.add('hidden');
}

// Main function to update all weather data at once
function updateWeatherDisplay(temp, condition, maxTemp, minTemp, humidity, windSpeed, pressure, feelsLike, sunrise, sunset) {
    // Show weather interface
    showWeatherInterface();

    // Update main display
    const tempDisplay = document.getElementById('temp-display');
    const conditionDisplay = document.getElementById('condition-display');

    if (tempDisplay) tempDisplay.textContent = temp + '°C';
    if (conditionDisplay) conditionDisplay.textContent = condition;

    // Update individual cards
    const elements = {
        'max-temp': maxTemp + '°',
        'min-temp': minTemp + '°',
        'humidity': humidity + '%',
        'wind-speed': windSpeed + ' m/s',
        'pressure': pressure + ' hPa',
        'feels-like': feelsLike + '°',
        'sun-times': sunrise + ' | ' + sunset
    };

    Object.keys(elements).forEach(id => {
        const element = document.getElementById(id);
        if (element) element.textContent = elements[id];
    });

    // Update animation based on weather condition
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

// Individual update functions for backward compatibility
function updateTemperature(temp) {
    const element = document.getElementById('temp-display');
    if (element) element.textContent = temp + '°C';
}

function updateCondition(condition) {
    const element = document.getElementById('condition-display');
    if (element) element.textContent = condition;
}

function updateMaxTemp(maxTemp) {
    const element = document.getElementById('max-temp');
    if (element) element.textContent = maxTemp + '°';
}

function updateMinTemp(minTemp) {
    const element = document.getElementById('min-temp');
    if (element) element.textContent = minTemp + '°';
}

function updateHumidity(humidity) {
    const element = document.getElementById('humidity');
    if (element) element.textContent = humidity + '%';
}

function updateWindSpeed(windSpeed) {
    const element = document.getElementById('wind-speed');
    if (element) element.textContent = windSpeed + ' m/s';
}

function updatePressure(pressure) {
    const element = document.getElementById('pressure');
    if (element) element.textContent = pressure + ' hPa';
}

function updateFeelsLike(feelsLike) {
    const element = document.getElementById('feels-like');
    if (element) element.textContent = feelsLike + '°';
}

function updateSunTimes(sunrise, sunset) {
    const element = document.getElementById('sun-times');
    if (element) element.textContent = sunrise + ' | ' + sunset;
}

// Legacy compatibility functions
function parseDetailedDescription(details) {
    console.log("Parsing details:", details);
    // This function is kept for compatibility
}
