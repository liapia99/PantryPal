# PantryPal - AI Recipe Assistant with Voice Interface

PantryPal is an AI-powered cooking assistant that helps you create recipes based on available ingredients or desired dishes. It features voice interaction, LCD display with facial expressions, and step-by-step cooking guidance with timers.

## Features

- **Voice Interaction**: Speech-to-text and text-to-speech using USB microphone
- **LCD Display**: 2-inch LCD screen showing facial expressions and timer countdowns
- **AI Recipe Generation**: Creates recipes using OpenAI GPT-4o-mini
- **Cooking Timers**: Accurate timers displayed on LCD with countdown
- **Sound Effects**: Startup, timer completion, and recipe completion sounds
- **Step-by-Step Guidance**: Navigate through recipe steps with voice commands

## Hardware Requirements

### Required Components

1. **Raspberry Pi** (Raspberry Pi 4 Model B recommended)
2. **2-inch LCD Module** (Waveshare) - [Product Page](https://www.waveshare.com/wiki/2inch_LCD_Module)
3. **USB Mini Microphone** (for voice input)
4. **Mini Bluetooth Speaker** (for audio output - we used JBL Clip)
5. **8PIN Cable** (for LCD connection)
6. **Keyboard & Mouse** 

### LCD Module Specifications

- **Resolution**: 240 x 320 RGB
- **Display Size**: 30.60mm (H) x 40.80mm (V)
- **Interface**: SPI
- **Driver**: ST7789V
- **Operating Voltage**: 3.3V/5V

## Hardware Connections

### LCD Module to Raspberry Pi

Connect the LCD to your Raspberry Pi using the 8PIN cable according to wiki page for the LCD Display. 

### USB Microphone

Connect your USB microphone to any available USB port on the Raspberry Pi.

### Speaker/Audio

- Use Bluetooth speaker 

## Software Setup

### 1. Install System Dependencies

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install required packages
sudo apt-get install -y python3-pip python3-dev python3-pil python3-numpy
sudo apt-get install -y portaudio19-dev python3-pyaudio
sudo apt-get install -y pico2wave espeak-ng
sudo apt-get install -y alsa-utils pulseaudio
sudo apt-get install -y git
```

### 2. Install Python Packages

```bash
pip3 install openai python-dotenv speechrecognition pyaudio
```

### 3. Enable SPI Interface

The LCD module requires SPI to be enabled:

```bash
sudo raspi-config
```

Navigate to:
- **Interface Options** → **SPI** → **Enable**

Reboot after enabling:
```bash
sudo reboot
```

### 4. Set Up LCD Driver

1. Clone or download the LCD driver code:
```bash
cd ~
git clone https://github.com/waveshare/LCD_Module_code.git
# Or download from: https://www.waveshare.com/wiki/2inch_LCD_Module
```

2. Navigate to the Python directory:
```bash
cd LCD_Module_code/RaspberryPi/python
```

3. The LCD driver should be in the `lib` folder. Make sure the path in `pal.py` matches your installation:
```python
LCD_DRIVER_PATH = "/home/user/LCD_Module_RPI_code/RaspberryPi/python"
```

**Update this path** in `pal.py` to match your actual installation location.

### 5. Install Fonts (Optional)

Download and install the Gaegu-Bold font for better LCD display:

```bash
mkdir -p ~/.fonts
# Download Gaegu-Bold.ttf and place it in ~/.fonts/
# Or use any TrueType font you prefer
```

Update the font path in `pal.py` if using a different font or location.

### 6. Set Up Bluetooth Speaker (Optional)

For a Bluetooth speaker, follow the guide: [Raspberry Pi Wi-Fi Bluetooth Setup](https://www.digikey.com/en/maker/tutorials/2016/raspberry-pi-wi-fi-bluetooth-setup-how-to-configure-your-pi-4-model-b-3-model-b)

Basic steps:
```bash
# Install Bluetooth utilities
sudo apt-get install -y bluetooth bluez bluez-tools

# Pair your Bluetooth speaker
bluetoothctl
# Then follow the pairing process
```

## Configuration

### 1. Create OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to **API Keys** section
4. Click **Create new secret key**
5. **Important**: Copy the key immediately - you won't be able to see it again!
6. Save it in a text document (use Courier New font to distinguish between 0/O and I/l)

**Note**: You need to add payment information (minimum $5) to use the API outside of the playground.

### 2. Create .env File

Create a `.env` file in the same directory as `pal.py`:

```bash
cd ~/Downloads
nano .env
```

Add your OpenAI API key:
```
OPENAI_API_KEY=your_api_key_here
```

**Important**: 
- The file must be named exactly `.env` (not `nano.env` or anything else)
- Replace `your_api_key_here` with your actual API key
- Do not include quotes around the API key

### 3. Configure Sound Files

Download sound files from [MyInstants](https://www.myinstants.com/en/search/?name=MEME) or create your own:

Required sound files (place in the same directory as `pal.py`):
- `startup.wav` - Sound played when PantryPal starts
- `timer_done.wav` - Sound played when timer completes
- `recipe_done.wav` - Sound played when recipe is complete

**Note**: Ensure sound files are in WAV format and compatible with `aplay`/`paplay`.

### 4. Update File Paths

Edit `pal.py` and update these paths to match your system:

```python
# LCD Driver Path
LCD_DRIVER_PATH = "/home/user/LCD_Module_RPI_code/RaspberryPi/python"
# Update to your actual path

# Font Path
font = ImageFont.truetype("/home/user/.fonts/Gaegu-Bold.ttf", 80)
# Update to your font location
```

### 5. Set Up Auto-Start with Cron

Set up a cron job to run PantryPal automatically on boot:

```bash
# Open crontab editor
crontab -e
```

Add this line (update the path to match your `pal.py` location):

```
@reboot /usr/bin/python3 /home/user/Downloads/pal.py
```

**Important**: 
- Use absolute paths
- Ensure Python3 path is correct (check with `which python3`)
- Update the path to your actual `pal.py` location

To test the cron job path:
```bash
/usr/bin/python3 /home/user/Downloads/pal.py
```

## Usage

### Starting PantryPal

**Manual Start:**
```bash
cd ~/Downloads
python3 pal.py
```

**Auto-Start:**
PantryPal will automatically start on boot if cron job is configured.

### Voice Commands

- **"What ingredients do you have, or what would you like to make?"** - Provide ingredients or dish name
- **"How much time do you have?"** - Tell PantryPal your available time
- **"Yes"** - Confirm you want to cook the recipe
- **"No"** - Request a different recipe
- **"Next step"** - Move to the next recipe step
- **"Repeat step"** - Repeat the current step
- **"Start timer"** - Start the cooking timer for a step
- **"No more cooking"** - Exit PantryPal

### LCD Display

The LCD shows:
- **Facial Expressions**: 
  - `O-O` - Default/neutral face
  - `>-<` - Thinking/processing
  - `^-^` - Happy/success
- **Timer Countdown**: Shows remaining time in MM:SS format when a step has a timer
- **Step Information**: Currently only timers are displayed (step text is spoken only)

## Testing Steps

### 1. Test LCD Display

```bash
cd ~/Downloads
python3 -c "
from PIL import Image, ImageDraw, ImageFont
import sys
sys.path.append('/home/user/LCD_Module_RPI_code/RaspberryPi/python')
from lib import LCD_2inch
disp = LCD_2inch.LCD_2inch()
disp.Init()
disp.clear()
img = Image.new('RGB', (320, 240), 'black')
draw = ImageDraw.Draw(img)
draw.text((100, 100), 'TEST', fill='white')
disp.ShowImage(img)
print('LCD test complete')
"
```

### 2. Test Microphone

```bash
# Test if microphone is detected
arecord -l

# Record a test audio (speak for 3 seconds)
arecord -d 3 -f cd test.wav

# Play it back
aplay test.wav
```

### 3. Test TTS (Text-to-Speech)

```bash
# Test pico2wave
pico2wave -w test_tts.wav "Hello, this is a test"
paplay test_tts.wav
```

### 4. Test OpenAI Connection

Create a test script:

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Say hello"}]
)
print(response.choices[0].message.content)
```

Run it:
```bash
python3 test_openai.py
```

### 5. Test Full Application

```bash
cd ~/Downloads
python3 pal.py
```

**Test Flow:**
1. Say "I want to make scrambled eggs" or "I have eggs, butter, salt"
2. When asked for time, say "10 minutes"
3. Confirm the recipe with "yes"
4. Follow the steps, say "next step" to continue
5. If a step has a timer, say "start timer" when ready
6. Complete the recipe
7. Test exit by saying "no more cooking"

## Troubleshooting

### LCD Display Issues

**Problem**: LCD stays black
- **Solution**: 
  - Check if SPI is enabled: `lsmod | grep spi`
  - Verify all connections are secure
  - Check BL (backlight) pin - try disconnecting and reconnecting
  - Ensure power supply is adequate (3.3V or 5V)

### Audio Issues

**Problem**: No sound output
- **Solution**:
  - Check audio output: `aplay /usr/share/sounds/alsa/Front_Left.wav`
  - Verify speaker/headphones are connected
  - Check volume: `alsamixer`
  - For Bluetooth: Ensure speaker is paired and connected

**Problem**: Microphone not detected
- **Solution**:
  - List audio devices: `arecord -l`
  - Check USB connection
  - Verify microphone permissions
  - Test with: `arecord -d 3 test.wav`

### TTS Issues

**Problem**: pico2wave not working
- **Solution**:
  - Install: `sudo apt-get install libttspico-utils`
  - Test: `pico2wave -w test.wav "test" && paplay test.wav`

### OpenAI API Issues

**Problem**: API key errors
- **Solution**:
  - Verify `.env` file exists and is named correctly
  - Check API key is correct (no extra spaces)
  - Ensure payment method is added to OpenAI account
  - Check internet connection

### Cron Job Issues

**Problem**: Script doesn't start on boot
- **Solution**:
  - Check cron logs: `grep CRON /var/log/syslog`
  - Verify absolute paths in crontab
  - Test the command manually first
  - Ensure Python path is correct: `which python3`
  - Add logging to see errors:
    ```
    @reboot /usr/bin/python3 /path/to/pal.py >> /home/user/pal.log 2>&1
    ```

### General Issues

**Problem**: Import errors
- **Solution**: 
  - Install missing packages: `pip3 install <package_name>`
  - Check Python version: `python3 --version` (should be 3.7+)
  - Verify virtual environment if using one

**Problem**: Permission denied errors
- **Solution**:
  - Check file permissions: `chmod +x pal.py`
  - Ensure user has access to GPIO (may need to add to gpio group)

## File Structure

```
Downloads/
├── pal.py                 # Main application file
├── README.md            # This file
├── .env                 # Environment variables (API keys) - CREATE THIS
├── tts_cache/          # Cached TTS audio files (auto-created)
├── startup.wav         # Startup sound file
├── timer_done.wav      # Timer completion sound
└── recipe_done.wav      # Recipe completion sound
```

## Additional Resources

- [Waveshare 2inch LCD Module Wiki](https://www.waveshare.com/wiki/2inch_LCD_Module)
- [Raspberry Pi Bluetooth Setup](https://www.digikey.com/en/maker/tutorials/2016/raspberry-pi-wi-fi-bluetooth-setup-how-to-configure-your-pi-4-model-b-3-model-b)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [MyInstants - Sound Effects](https://www.myinstants.com/en/search/?name=MEME)

## Notes

- The Raspberry Pi can be slow when opening web browsers - use a separate computer for API key management
- When copying API keys, use Courier New font to distinguish between similar characters (0/O, I/l)
- Ensure consistent power supply voltage (3.3V or 5V) for LCD module
- The LCD driver path in `pal.py` must match your actual installation location
- Sound files should be in WAV format for compatibility

## Support

For issues with:
- **LCD Module**: Refer to [Waveshare Wiki](https://www.waveshare.com/wiki/2inch_LCD_Module)
- **Raspberry Pi**: Check [Raspberry Pi Documentation](https://www.raspberrypi.com/documentation/)
- **OpenAI API**: Check [OpenAI Support](https://help.openai.com/)

## License

This project is for educational/personal use.

