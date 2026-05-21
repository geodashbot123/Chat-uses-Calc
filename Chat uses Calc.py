import os
import subprocess
import time
import tkinter as tk
import pyautogui
import pydirectinput
import pytchat

# Ensure your correct YouTube video ID is set
VIDEO_ID = "W3rQ_LcoBl4"

# Emergency Stop: Move your mouse to any corner of the screen to kill the script
pyautogui.FAILSAFE = True


class ResizableStreamChatStatusApp:
    def __init__(self):
        # 1. Setup Window Framework
        self.root = tk.Tk()
        self.root.title("OBS_Chat_Status_Log")
        self.root.geometry("300x240+50+50")  
        self.root.configure(bg="#1f1f1f")    
        self.root.attributes("-topmost", True)  

        # OBS Friendly Tool Window Flag Mapping
        self.root.attributes("-toolwindow", True)
        self.root.config(borderwidth=0, highlightthickness=0)
        self.root.geometry("300x240")

        # 2. Setup Text Log Dashboard Area
        self.log_box = tk.Text(
            self.root, 
            font=("Segoe UI", 11, "bold"), 
            bg="#1f1f1f", 
            fg="#e0e0e0", 
            relief="flat", 
            padx=12, 
            pady=12,
            state="disabled"
        )
        self.log_box.pack(fill="both", expand=True)

        self.log_box.bind("<Button-1>", self.start_drag)
        self.log_box.bind("<B1-Motion>", self.on_drag)

        # 3. Setup Corner Resizer Handle
        self.resizer = tk.Frame(self.root, bg="#1f1f1f", cursor="size_nw_se", width=15, height=15)
        self.resizer.place(relx=1.0, rely=1.0, anchor="se")
        
        self.resizer.bind("<Button-1>", self.start_resize)
        self.resizer.bind("<B1-Motion>", self.on_resize)

        self.append_log("System Ready", "🟢 Listening to Live Feed...")

        # --- VOTING TRACKING ATTRIBUTES ---
        self.restart_votes = set()  # Tracks unique usernames who voted
        self.votes_needed = 2

        # Allowed command structures dictionary configuration
        self.command_map = {
            "!0": "0", "!1": "1", "!2": "2", "!3": "3", "!4": "4",
            "!5": "5", "!6": "6", "!7": "7", "!8": "8", "!9": "9",
            "!sub": "-", "!mul": "*", "!div": "/",
            "!clear": "esc", "!back": "backspace", "!equals": "enter"
        }

        # 4. Connect to YouTube
        try:
            self.chat = pytchat.create(video_id=VIDEO_ID)
            print("🟢 Active Connection Initialized. Ready for OBS Capture.")
            self.poll_youtube_chat()
        except Exception as e:
            self.append_log("System Error", f"🔴 Connection Error: {e}", False)

    # Window Dragging Mechanics
    def start_drag(self, event):
        self.drag_x = event.x
        self.drag_y = event.y

    def on_drag(self, event):
        deltax = event.x - self.drag_x
        deltay = event.y - self.drag_y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")

    # Window Resizing Mechanics
    def start_resize(self, event):
        self.resize_start_x = event.x_root
        self.resize_start_y = event.y_root
        self.start_width = self.root.winfo_width()
        self.start_height = self.root.winfo_height()

    def on_resize(self, event):
        delta_w = event.x_root - self.resize_start_x
        delta_h = event.y_root - self.resize_start_y
        new_width = max(180, self.start_width + delta_w)
        new_height = max(100, self.start_height + delta_h)
        self.root.geometry(f"{new_width}x{new_height}")

    def append_log(self, username, status_text, status_type="info"):
        log_line = f"[{username}]: {status_text}\n"
        self.log_box.config(state="normal")
        
        try:
            total_lines = int(float(self.log_box.index('end-1c')))
            if total_lines > 12:
                self.log_box.delete("1.0", "2.0")
        except Exception:
            pass
            
        self.log_box.insert(tk.END, log_line, status_type)
        
        self.log_box.tag_config("success", foreground="#2ecc71") # Bright Green
        self.log_box.tag_config("failed", foreground="#e74c3c")  # Alert Red
        self.log_box.tag_config("info", foreground="#8a9199")    # Charcoal Grey
        self.log_box.tag_config("vote", foreground="#60cdff")    # Electric Blue Vote Accent
        
        self.log_box.see(tk.END)  
        self.log_box.config(state="disabled")

    def execute_macro_on_calculator(self, command):
        """Forces focus onto the physical Windows Calculator and presses the mapped key."""
        try:
            calc_windows = pyautogui.getWindowsWithTitle("Calculator")
            if not calc_windows:
                return

            # --- FIXED CRITICAL ERROR: GRAB FIRST WINDOW OBJECT IN LIST ---
            calc_win = calc_windows[0]
            if not calc_win.isActive:
                try:
                    calc_win.activate()
                except Exception:
                    calc_win.restore()
                    calc_win.activate()

            if command == "!add":
                pydirectinput.keyDown("shift")   
                time.sleep(0.01)
                pydirectinput.press("=")         
                time.sleep(0.01)
                pydirectinput.keyUp("shift")     
            elif command in self.command_map:
                pydirectinput.press(self.command_map[command])
        except Exception as e:
            print(f"Macro error: {e}")

    def trigger_calculator_restart(self):
        """Forces Windows shell to terminate open Calculator app and launch a fresh blank instance."""
        try:
            self.append_log("SYSTEM", "⚙️ Resetting Calculator app...", "vote")
            
            # Close any open calculator windows completely
            subprocess.run("taskkill /F /IM CalculatorApp.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run("taskkill /F /IM Calculator.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(0.4)
            
            # Opens raw system calculator file directly
            subprocess.Popen("calc.exe", shell=True)
            time.sleep(1.2)  
            
            self.restart_votes.clear()
            self.append_log("SYSTEM", "✨ Calculator Reset Complete!", "success")
        except Exception as e:
            print(f"Calculator system process swap error: {e}")

    def poll_youtube_chat(self):
        try:
            if self.chat.is_alive():
                for c in self.chat.get().sync_items():
                    raw_text = c.message.strip().lower()
                    
                    # RESTART VOTE PROCESSOR
                    if raw_text == "!restart":
                        if c.author.name in self.restart_votes:
                            self.append_log(c.author.name, "⚠️ Duplicate Vote Ignored", "info")
                            continue
                        
                        self.restart_votes.add(c.author.name)
                        vote_count = len(self.restart_votes)
                        
                        vote_display_log = f"Voted to Restart Calculator ({vote_count}/{self.votes_needed})"
                        self.append_log(c.author.name, vote_display_log, "vote")
                        
                        if vote_count >= self.votes_needed:
                            # Run on main thread loop safely
                            self.root.after(10, self.trigger_calculator_restart)
                        continue

                    # Standard Calculator Combo Command Threading Flow
                    words = raw_text.split()
                    valid_combo = []
                    for w in words:
                        cleaned_word = w.strip()
                        if cleaned_word.startswith("!"):
                            valid_combo.append(cleaned_word)
                        elif "!" + cleaned_word in self.command_map or "!" + cleaned_word == "!add":
                            valid_combo.append("!" + cleaned_word)

                    if not valid_combo:
                        self.append_log(c.author.name, f"⚠️ Ignored: '{raw_text[:12]}...'", "info")
                        continue

                    is_perfect = True
                    broken_cmd = ""
                    for command in valid_combo:
                        if command not in self.command_map and command != "!add":
                            is_perfect = False
                            broken_cmd = command
                            break

                    if is_perfect:
                        display_text = " ".join(valid_combo) + " -> 🟢 SUCCESS"
                        self.append_log(c.author.name, display_text, "success")
                        for command in valid_combo:
                            self.execute_macro_on_calculator(command)
                            time.sleep(0.08)
                    else:
                        display_text = f"🔴 FAILED (Bad Command: {broken_cmd})"
                        self.append_log(c.author.name, display_text, "failed")

        except Exception as e:
            print(f"Live buffer read glitch: {e}")

        self.root.after(100, self.poll_youtube_chat)


def main():
    app = ResizableStreamChatStatusApp()
    app.root.mainloop()


if __name__ == "__main__":
    main()
