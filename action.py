import datetime
import speak
import webbrowser
import weather
import os
import urllib.parse
import random
import psutil
import pyautogui
import subprocess
import ast
import operator
import re


# Store reminders during program execution
reminders = []


def Action(send):

    if not send or not send.strip():
        return None

    data_btn = send.lower().strip()

    # NAME
    if "what is your name" in data_btn:
        ans = "My name is Virtual Assistant"
        speak.speak(ans)
        return ans

    # GREETINGS
    elif any(word in data_btn for word in ["hello", "hye", "hay", "hi"]):
        ans = "Hey sir, how can I help you!"
        speak.speak(ans)
        return ans

    elif "how are you" in data_btn:
        ans = "I am doing great these days sir"
        speak.speak(ans)
        return ans

    elif "thanku" in data_btn or "thank" in data_btn:
        ans = "It's my pleasure sir to stay with you"
        speak.speak(ans)
        return ans

    elif "good morning" in data_btn:
        ans = "Good morning sir, I hope you have a great day"
        speak.speak(ans)
        return ans

    elif "good night" in data_btn:
        ans = "Good night sir, have a peaceful sleep"
        speak.speak(ans)
        return ans

    # TIME
    elif "time now" in data_btn or "what is the time" in data_btn:
        current_time = datetime.datetime.now()
        Time = current_time.strftime("%I:%M %p")
        speak.speak("The current time is " + Time)
        return Time

    # DATE
    elif "today's date" in data_btn or "what is today's date" in data_btn:
        today = datetime.datetime.now().strftime("%d %B %Y")
        speak.speak("Today's date is " + today)
        return today

    # DAY
    elif "what day is today" in data_btn or "today's day" in data_btn:
        day = datetime.datetime.now().strftime("%A")
        speak.speak("Today is " + day)
        return day

    # OPEN GOOGLE
    elif "open google" in data_btn:
        webbrowser.open("https://google.com/")
        speak.speak("Google opened")
        return "Google opened"

    # OPEN YOUTUBE
    elif "open youtube" in data_btn:
        webbrowser.open("https://youtube.com/")
        speak.speak("YouTube opened")
        return "YouTube opened"

    # OPEN GMAIL
    elif "open gmail" in data_btn:
        webbrowser.open("https://mail.google.com/")
        speak.speak("Opening Gmail")
        return "Opening Gmail"

    # OPEN LINKEDIN
    elif "open linkedin" in data_btn:
        webbrowser.open("https://linkedin.com/")
        speak.speak("Opening LinkedIn")
        return "Opening LinkedIn"

    # OPEN GITHUB
    elif "open github" in data_btn:
        webbrowser.open("https://github.com/")
        speak.speak("Opening GitHub")
        return "Opening GitHub"

    # OPEN CHATGPT
    elif "open chatgpt" in data_btn:
        webbrowser.open("https://chatgpt.com/")
        speak.speak("Opening ChatGPT")
        return "Opening ChatGPT"

    # OPEN INSTAGRAM
    elif "open instagram" in data_btn:
        webbrowser.open("https://instagram.com/")
        speak.speak("Opening Instagram")
        return "Opening Instagram"

    # OPEN MAPS
    elif "open maps" in data_btn or "open google maps" in data_btn:
        webbrowser.open("https://maps.google.com/")
        speak.speak("Opening Google Maps")
        return "Opening Google Maps"

    # OPEN CALCULATOR
    elif "open calculator" in data_btn:
        subprocess.Popen("calc.exe")
        speak.speak("Opening Calculator")
        return "Opening Calculator"

    # OPEN NOTEPAD
    elif "open notepad" in data_btn:
        subprocess.Popen("notepad.exe")
        speak.speak("Opening Notepad")
        return "Opening Notepad"

    # OPEN FILE EXPLORER
    elif "open file explorer" in data_btn or "open explorer" in data_btn:
        subprocess.Popen("explorer.exe")
        speak.speak("Opening File Explorer")
        return "Opening File Explorer"

    # OPEN DOWNLOADS
    elif "open downloads" in data_btn:
        os.startfile(os.path.expanduser("~/Downloads"))
        speak.speak("Opening Downloads folder")
        return "Opening Downloads folder"

    # OPEN DOCUMENTS
    elif "open documents" in data_btn:
        os.startfile(os.path.expanduser("~/Documents"))
        speak.speak("Opening Documents folder")
        return "Opening Documents folder"

    # SEARCH GOOGLE
    elif data_btn.startswith("search for "):
        query = send[11:].strip()

        if not query:
            return "Please tell me what to search"

        url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
        webbrowser.open(url)

        speak.speak("Here are the Google search results")
        return "Searching Google for " + query

    # SEARCH YOUTUBE
    elif data_btn.startswith("search youtube for "):
        query = send[len("search youtube for "):].strip()

        if not query:
            return "Please tell me what to search"

        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
        webbrowser.open(url)

        speak.speak("Searching YouTube")
        return "Searching YouTube for " + query

    # OPEN WEBSITE
    elif data_btn.startswith("open website "):
        website = send[len("open website "):].strip()

        if not website:
            return "Please tell me the website name"

        if not website.startswith(("http://", "https://")):
            website = "https://" + website

        webbrowser.open(website)
        speak.speak("Opening website")
        return "Opening " + website

    # MUSIC FROM LAPTOP
    elif "music from my laptop" in data_btn or "open song" in data_btn:
        music_folder = r"D:\music"

        if not os.path.isdir(music_folder):
            speak.speak("Music folder not found")
            return "Music folder not found"

        songs = [
            file for file in os.listdir(music_folder)
            if file.lower().endswith((".mp3", ".wav", ".m4a", ".flac"))
        ]

        if not songs:
            speak.speak("No songs found")
            return "No songs found"

        os.startfile(os.path.join(music_folder, songs[0]))
        speak.speak("Playing music")
        return "Playing music"

    # PLAY MUSIC ONLINE
    elif "play music" in data_btn or data_btn == "song":
        webbrowser.open("https://gaana.com/")
        speak.speak("Gaana is ready for you")
        return "Opening Gaana"

    # WEATHER
    elif "weather" in data_btn:
        ans = weather.Weather()
        speak.speak(ans)
        return ans

    # SCREENSHOT
    elif "take screenshot" in data_btn or "screenshot" in data_btn:
        filename = "screenshot_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"
        pyautogui.screenshot().save(filename)

        ans = "Screenshot saved as " + filename
        speak.speak("Screenshot taken successfully")
        return ans

    # SYSTEM INFORMATION
    elif "system information" in data_btn or "computer information" in data_btn:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent

        ans = f"CPU usage is {cpu} percent and RAM usage is {ram} percent"
        speak.speak(ans)
        return ans

    # BATTERY INFORMATION
    elif "battery" in data_btn:
        battery = psutil.sensors_battery()

        if battery is None:
            ans = "Battery information is not available"
        else:
            ans = f"Your battery is {battery.percent} percent"
            if battery.power_plugged:
                ans += " and your laptop is charging"

        speak.speak(ans)
        return ans

    # CALCULATE MATHEMATICAL EXPRESSION
    elif data_btn.startswith("calculate "):
        expression = send[len("calculate "):].strip()

        # Only allow basic mathematical operations
        allowed_operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos
        }

        def safe_calculate(node):
            if isinstance(node, ast.Expression):
                return safe_calculate(node.body)

            elif isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value

            elif isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
                left = safe_calculate(node.left)
                right = safe_calculate(node.right)

                if isinstance(node.op, ast.Pow) and abs(right) > 100:
                    raise ValueError("Exponent too large")

                result = allowed_operators[type(node.op)](left, right)

                if isinstance(result, (int, float)) and abs(result) > 1e100:
                    raise ValueError("Result too large")

                return result

            elif isinstance(node, ast.UnaryOp) and type(node.op) in allowed_operators:
                return allowed_operators[type(node.op)](safe_calculate(node.operand))

            raise ValueError("Invalid calculation")

        try:
            tree = ast.parse(expression, mode="eval")
            result = safe_calculate(tree)

            ans = "The answer is " + str(result)
            speak.speak(ans)
            return ans

        except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
            ans = "Sorry, I cannot calculate this expression"
            speak.speak(ans)
            return ans

    # JOKE
    elif "tell me a joke" in data_btn or "make me laugh" in data_btn:
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the computer go to the doctor? Because it had a virus!",
            "Why was the Java developer wearing glasses? Because he couldn't C sharp!"
        ]

        ans = random.choice(jokes)
        speak.speak(ans)
        return ans

    # MOTIVATION
    elif "motivate me" in data_btn or "motivation" in data_btn:
        quotes = [
            "Believe in yourself. Every expert was once a beginner.",
            "Dream big, work hard and stay consistent.",
            "Success comes from small efforts repeated every day.",
            "Never stop learning because life never stops teaching."
        ]

        ans = random.choice(quotes)
        speak.speak(ans)
        return ans

    # RANDOM FACT
    elif "random fact" in data_btn or "tell me a fact" in data_btn:
        facts = [
            "A day on Venus is longer than a year on Venus.",
            "Octopuses have three hearts.",
            "Honey can remain edible for thousands of years when properly stored.",
            "The human brain contains billions of neurons."
        ]

        ans = random.choice(facts)
        speak.speak(ans)
        return ans

    # ADD REMINDER
    elif data_btn.startswith("remind me to "):
        reminder = send[len("remind me to "):].strip()

        if not reminder:
            return "Please tell me what to remind you about"

        reminders.append(reminder)

        ans = "Reminder saved: " + reminder
        speak.speak(ans)
        return ans

    # SHOW REMINDERS
    elif "show my reminders" in data_btn or "my reminders" in data_btn:
        if not reminders:
            ans = "You have no saved reminders"
        else:
            ans = "Your reminders are: " + ", ".join(reminders)

        speak.speak(ans)
        return ans

    # CLEAR REMINDERS
    elif "clear reminders" in data_btn:
        reminders.clear()
        speak.speak("All reminders cleared")
        return "All reminders cleared"

    # LOCK COMPUTER
    elif "lock my computer" in data_btn or "lock computer" in data_btn:
        speak.speak("Locking your computer")
        subprocess.Popen(
            "rundll32.exe user32.dll,LockWorkStation",
            shell=True
        )
        return "Computer locked"

    # SHUTDOWN / QUIT
    elif data_btn in ["shutdown", "quit", "exit", "stop assistant"]:
        speak.speak("Okay sir, shutting down the assistant")
        return "exit"

    # UNKNOWN COMMAND
    else:
        ans = "I'm unable to understand. Will you please elaborate more?"
        speak.speak(ans)
        return ans
