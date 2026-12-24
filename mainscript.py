from datetime import datetime
from dotenv import dotenv_values
from dotenv import set_key
from pathlib import Path
import pyotp
import questionary
import customtkinter

app = customtkinter.CTk()
app.title("Greeting")
app.geometry("550x720")
app.grid_columnconfigure(0, weight=1)

entry = customtkinter.CTkEntry(app, placeholder_text="Your name")
entry.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
button = customtkinter.CTkButton(app, text="Say hello", command=None)
button.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
label = customtkinter.CTkLabel(app, text="")
label.grid(row=2, column=0, padx=20, pady=(10, 20))


app.mainloop()


print("\033[0;37m▄\033[0;97m▄▄▄▄▄▄▄▄▄▄▄\033[0;37m  \033[0;90m▄\033[0;37m▄\033[0;97m▄▄▄▄▄▄\033[0;37m▄\033[0;90m▄\033[0;37m   \033[0;97m▄▄▄▄\033[0;37m  \033[0;97m▄▄▄▄▄\033[0;37m ▄\033[0;97m▄▄▄▄▄▄▄\033[0;37m     ▄\033[0;97m▄▄▄▄▄▄▄▄▄\033[0;37m    \033[0;97m▄▄▄▄▄▄▄▄▄▄▄▄▄▄\033[0;37m  \033[0;90m▄\033[0;37m▄\033[0;97m▄▄▄▄▄▄\033[0;37m▄\033[0;90m▄\033[0;37m  \033[0;97m▄▄▄▄▄▄▄▄▄▄▄▄▄▄\033[0;37m ▄\033[0;97m▄▄▄▄▄▄▄\033[0;37m    \033[0m")
print("\033[0;90m▐\033[0;37m███▌   \033[0;97m█▓██\033[0;37m \033[0;90m▐\033[0;37m█\033[0;37;47m \033[0;97;47m▒▀\033[0;90m▌▐\033[0;97;47m▀▒\033[0;37m██\033[0;90m▌\033[0;37m ██\033[0;37;47m \033[0;97;47m▒▀\033[0;37m  \033[0;97;47m▀▒\033[0;37m███ \033[0;90m▐\033[0;37m███▌\033[0;97m▀▀██▓▄\033[0;37m  \033[0;90m▐\033[0;37m███▌\033[0;97m▀▀▀██▓▄\033[0;37m  ▀\033[0;97m▀\033[0;97;47m▓\033[0;97m▀\033[0;90m▐\033[0;37m███▌▀\033[0;97m▀\033[0;97;47m▓\033[0;97m▀\033[0;37m  \033[0;90m▐\033[0;37m█\033[0;37;47m \033[0;97;47m▒▀\033[0;90m▌▐\033[0;97;47m▀▒\033[0;37m██\033[0;90m▌\033[0;37m ▀\033[0;97m▀\033[0;97;47m▓\033[0;97m▀\033[0;90m▐\033[0;37m███▌▀\033[0;97m▀\033[0;97;47m▓\033[0;97m▀\033[0;37m  \033[0;90m▐\033[0;37m███▌▀\033[0;97m▀██▓▄\033[0;37m \033[0m")
print("\033[0;37m ████▄  \033[0;97m▀▀\033[0;37m   ▓██\033[0;97;47m░\033[0;37m█  █\033[0;97;47m░\033[0;37m██▓ ▓██\033[0;97;47m░\033[0;37m█  █\033[0;97;47m░\033[0;37m██▓  ███▌  \033[0;97m▐███▌\033[0;37m  ███▓   \033[0;97m▐███▌\033[0;37m      ███▓      ▓██\033[0;97;47m░\033[0;37m█  █\033[0;97;47m░\033[0;37m██▓      ███▓       ███▌  \033[0;97m▐███▌\033[0m")
print("\033[0;37m  █▀▒\033[0;97;47m▀\033[0;97m▓███▄\033[0;37m  ░▓█▀▓  ▓▀█▓░ ░▓█▀▓  ▓▀█▓░  ▓█▀▒   \033[0;97m████\033[0;37m  ▓█▀░    \033[0;97m████\033[0;37m      ▓█▀░      ░▓█▀▓  ▓▀█▓░      ▓█▀░       ▓█▀▒\033[0;97m▄▄██▓▀\033[0;37m \033[0m")
print("\033[0;37m       ▀\033[0;97m███▌\033[0;37m  ░▀\033[0;97m░\033[0;37m░  ░\033[0;97m░\033[0;37m▀░   ░▀\033[0;97m░\033[0;37m░  ░\033[0;97m░\033[0;37m▀░   ░▀\033[0;97m░\033[0;37m    \033[0;97m████\033[0;37m  ░▀\033[0;97m░\033[0;37m     \033[0;97m████\033[0;37m      ░▀\033[0;97m░\033[0;37m        ░▀\033[0;97m░\033[0;37m░  ░\033[0;97m░\033[0;37m▀░       ░▀\033[0;97m░\033[0;37m        ░▀\033[0;97m░\033[0;37m \033[0;97m▀▀\033[0;37m     \033[0m")
print("\033[0;97m▐▄█▓░\033[0;37m   \033[0;97m████\033[0;37m \033[0;97m▐▄█▓░\033[0;37m  \033[0;97m░▓█▄▌\033[0;37m \033[0;97m▐▄█▓░\033[0;37m  \033[0;97m░▓█▄▌\033[0;37m \033[0;97m▐▄█▓░\033[0;37m   \033[0;97m████\033[0;37m \033[0;97m▐▄█▓░\033[0;37m   \033[0;97m▐███▌\033[0;37m     \033[0;97m▐▄█▓░\033[0;37m      \033[0;97m▐▄█▓░\033[0;37m  \033[0;97m░▓█▄▌\033[0;37m     \033[0;97m▐▄█▓░\033[0;37m      ▐\033[0;97m▄█▓░\033[0;37m       \033[0m")
print("\033[0;97m▐███▓\033[0;37m  \033[0;97m▄███▓\033[0;37m  \033[0;97m▀██▓\033[0;37m▄\033[0;97m▄▓█\033[0;97;47m▓\033[0;97m▀\033[0;37m   \033[0;97m▀██▓\033[0;37m▄\033[0;97m▄▓█\033[0;97;47m▓\033[0;97m▀\033[0;37m  \033[0;97m▐███▓\033[0;37m   \033[0;97m███▓\033[0;37m \033[0;97m▐███▓\033[0;37m▄\033[0;97m▄▄██▓▀\033[0;37m      \033[0;97m▐███▓\033[0;37m       \033[0;97m▀██▓\033[0;37m▄\033[0;97m▄▓█\033[0;97;47m▓\033[0;97m▀\033[0;37m      \033[0;97m▐███▓\033[0;37m      ▐\033[0;97m███▓\033[0;37m       \033[0m")
print("\033[0;97m▀▀▀▀▀▀▀▀▀▀▀░\033[0;37m     \033[0;97m▀▀▀▀\033[0;37m         \033[0;97m▀▀▀▀\033[0;37m     \033[0;97m▀▀▀▀▀\033[0;37m   \033[0;97m▀▀▀░\033[0;37m \033[0;97m▀▀▀▀▀▀▀▀▀\033[0;37m         \033[0;97m▀▀▀▀▀\033[0;37m          \033[0;97m▀▀▀▀\033[0;37m         \033[0;97m▀▀▀▀▀\033[0;37m      \033[0;97m▀▀▀▀▀\033[0;37m       \033[0m")

print("▄▄▄▄  ▄▄ ▄▄     ▄▄ ▄▄ ▄▄  ▄▄▄▄ ▄▄▄▄▄▄     ▄▄  ▄▄▄   ▄▄▄▄ ▄▄ ▄▄")
print("██▄██ ▀███▀     ██ ██ ██ ███▄▄   ██       ██ ██▀██ ██▀▀▀ ██▄█▀")
print("██▄█▀   █     ▄▄█▀ ▀███▀ ▄▄██▀   ██     ▄▄█▀ ██▀██ ▀████ ██ ██\n")

print("SOUND TOTP (Sound Time-Based One Time Password) by Just Jack\n")

THEME = questionary.Style([
    ("instruction", "fg:yellow"),   # Hints like '(Y/n)' or '(Use arrow keys)'
    ("pointer", "fg:blue bold"),      # Selection arrow '»' (select, checkbox)
    ("highlighted", "blink"),  # Currently hovered option (select, checkbox)
    ("selected", "fg:green"),        # Checked items (checkbox)
    ("text", "fg:white"),            # Default text / unselected items
])

def error(error: str):
    return questionary.print(error, style="fg:red")

def debug_log(func, *args, **kwargs):
    output = ''
    try:
        output = func(*args, **kwargs)
        questionary.print(f"\n{func.__name__} successful\n", style="fg:green")
    except Exception as e:
        print(error(f"{func.__name__} failed . . .\n    {type(e).__name__}: {e}\n"))
    return output

secret = "SECRET_KEY"

def generate_secret():
    return pyotp.random_base32(length = 32)

env_path = Path(".env")
if not env_path.exists():
    if (questionary.confirm("No .env file was detected. Would you like to generate one?", style=questionary.Style([("question", "fg:red")])).ask()):
        env_path.write_text(f"{secret}={debug_log(generate_secret)}\n{secret}_ROTATIONS=0\n{secret}_LAST_ROTATED={datetime.now().strftime('%b %d, %Y at %I:%M:%S %p')}\nDEBUG=True\n")
else:
    print(".env loaded . . .")

def get_secret():
    return dotenv_values(".env").get(secret)

def get_rotations():
    return dotenv_values(".env").get(f"{secret}_ROTATIONS")

def get_last_rotated():
    return dotenv_values(".env").get(f"{secret}_LAST_ROTATED")

def rotate_secret():
    set_key(env_path, secret, debug_log(generate_secret))
    set_key(env_path, f"{secret}_ROTATIONS", str(int(dotenv_values(".env").get(f"{secret}_ROTATIONS") or 0) + 1))
    set_key(env_path, f"{secret}_LAST_ROTATED", datetime.now().strftime("%b %d, %Y at %I:%M:%S %p"))

def tone_settings():
    print("Tone Settings")

def set_time_step(value: int):
    print(value)

def time_step_settings():
    output = questionary.select(
        "CHANGE TIME STEP",
        choices = [
            questionary.Choice("15 SECONDS", value=15),
            questionary.Choice("30 SECONDS", value=30),
            questionary.Choice("45 SECONDS", value=45),
            questionary.Choice("60 SECONDS", value=60)
            ],
        style=THEME
    ).ask()
    debug_log(set_time_step,output)

def settings_menu():
    while output := questionary.select(
        "SETTINGS MENU",
        choices=[
            questionary.Choice("Change Tones", value=tone_settings),
            questionary.Choice("Change Time Step", value=time_step_settings),
            questionary.Choice("Rotate secret_key", value=rotate_secret),
            questionary.Choice("Close", value=False),
        ],
        style=THEME,
    ).ask():
        if (output): output()

while output := questionary.select(
    "SOUNDTOTP MENU",
        choices = [
            questionary.Choice("Run Receiver", value=None),
            questionary.Choice("Send Code", value=None),
            questionary.Choice("Open Settings", value=settings_menu),
            questionary.Choice("Close Program", value=False),
            ],
        style=THEME
    ).ask():
        if (output): output()
