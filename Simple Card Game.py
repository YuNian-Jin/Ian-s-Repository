import tkinter as tk # Import GUI libraries to create game windows
from tkinter import messagebox, simpledialog # Import interactive components
import random # Import random library

class TripleWorldDungeon:
   
    def __init__(self, root):
        """
        Initialize the game world state and retrieve player information
        """
        self.root = root # Binding window
        self.root.title("Simple Card Game") # title
        self.root.geometry("550x850") # Screen size
        self.root.configure(bg="#1a1a2e") # background

        #Player custom name function area
        """
        The program retrieves player input and performs a non-empty validation.
        If the player closes the window directly or enters a space, the program will assign a default title.
        """
        self.player_name = simpledialog.askstring("Role Registration", "Please enter your hero's name:") # 弹出输入框
        if not self.player_name or self.player_name.strip() == "": # Check if it is empty
            self.player_name = "Non" # Default name setting
        messagebox.showinfo("welcome", f"Due to the call of cause and effect,{self.player_name} descended！")

        #Game Core Data Structure
        self.difficulty = self.select_difficulty() # Call the selection function
        self.limit_map = {"Journey": 5, "Normal": 10, "Impossible": 15} # Difficulty and maximum level mapping
        self.max_level = self.limit_map.get(self.difficulty, 5) # Boundary determination reference
        
        self.current_level = 1 # Current level
        self.hero = {"hp": 100, "max_hp": 100, "energy": 12, "max_energy": 25} # Player Status
        self.skills = [] # Dynamic Skill List

        # Nested Dictionary Lists
        self.monster_atlas = {
            "level_1": ["Street thugs", "Goblin", "Tavern Rogue", "outlaws"], # 1st level
            "level_2": ["King of Slime", "Goblin Priest", "Mid-tier Skeleton Soldiers", "World Eater"], # 2nd level
            "level_3": ["Cerberus", "Medusa", "Minotaur", "Thor", "Typhon"] # 3rd level
        }

        self.setup_ui() # Initialize interface
        self.start_new_level() # start

    def select_difficulty(self):
        """
        Difficulty Selection
        """
        while True:
            c = simpledialog.askstring("Difficulty Selection", "Input: Journey  / Normal  / Impossible ")
            
            #Handling situations where the window is closed or the user clicks "Cancel"
            if c is None: 
                self.root.destroy() # Close the main window
                exit() # Completely exit the program
            # ---------------------------------------

            if c in ["Journey", "Normal", "Impossible"]: 
                return c
            messagebox.showwarning("Warning", "You have to choose...")
    def get_world_info(self):
        """
        The current level is determined based on the current stage
        Levels 1-5: Thug Layer; Levels 6-10: Monster Layer; Levels 11-15: Myth Layer.
        """
        if self.current_level <= 5:
            return 1, "[Thug Layer]", self.monster_atlas["level_1"]
        elif self.current_level <= 10:
            return 2, "[Monster Layer]", self.monster_atlas["level_2"]
        else:
            return 3, "[Myth Layer]", self.monster_atlas["level_3"]

    #Differentiated reward mechanism
    def trigger_bonus_round(self):
        """
        A multi-tiered reward system: different levels offer completely different types of bonuses.
        """
        world_idx, world_name, _ = self.get_world_info() # Get current level information
        self.log(f"Win!Trigger the exclusive buff for {world_name}!")

        if world_idx == 1:
            # First-tier reward: A random number of points are awarded directly.
            heal = random.randint(10, 20)
            energy = random.randint(3, 8)
            self.hero["hp"] = min(self.hero["max_hp"], self.hero["hp"] + heal)
            self.hero["energy"] = min(self.hero["max_energy"], self.hero["energy"] + energy)
            self.log(f"You found the supplies on the thugs.：HP+{heal}, energy+{energy}")

        elif world_idx == 2:
            # Second-tier reward: Increases the maximum stats
            up_hp = random.randint(15, 30)
            up_energy = random.randint(5, 10)
            self.hero["max_hp"] += up_hp
            self.hero["max_energy"] += up_energy
            self.log(f"Absorbed monster core: Maximum HP increased{up_hp}, Energy limit increased{up_energy}")

        else:
            # Third-tier reward: Unlock skills
            new_skill = random.choice([
                {"name": "Lightning strike", "dmg": 80, "cost": 15},
                {"name": "Holy Grenade", "dmg": 100, "cost": 20},
                {"name": "Life Crystal", "dmg": -80, "cost": 10}
            ])
            if not any(s['name'] == new_skill['name'] for s in self.skills):
                self.skills.append(new_skill)
                messagebox.showinfo("Divine Revelation", f"{self.player_name} mastered the ultimate skill:{new_skill['name']}！")
            else:
                self.log(f"The player's divine power resonates, and the current skill's power is enhanced!")

        self.update_display() # Refresh Status

    #Combat Logic
    def start_new_level(self):
        """
        The corresponding monsters and values ​​are generated based on the level.
        """
        self.level_is_unbeatable = self.current_level > self.max_level # Determine if the difficulty limit has been reached.
        world_idx, world_name, monster_list = self.get_world_info() # Get the current level data

        if self.level_is_unbeatable:
            self.monster_hp = 99999 # Inevitable death status
            self.monster_name = "[Force majeure]" # Monster Name
        else:
            # Increase monster health in a tiered, step-by-step manner.
            self.monster_hp = 40 + (world_idx * 50) + (self.current_level * 10)
            self.monster_name = random.choice(monster_list) # Randomly draw monsters from the corresponding level.

        self.level_label.config(text=f"{world_name} Level {self.current_level} ") # Title Update
        self.log(f"--- {self.player_name} Encountered the Guardian:{self.monster_name} ---") # Log displays custom name
        self.refresh_buttons() # Refresh Skills
        self.update_display() # Refresh values

    def execute_move(self, move):
        """
        Execute the player's action logic
        """
        if self.hero["energy"] < move["cost"]: # Energy determination
            self.log("Warning：Insufficient energy, unable to perform!")
            return

        self.hero["energy"] -= move["cost"] # Energy deduction
        if move["dmg"] > 0: # Damage Logic
            self.monster_hp -= move["dmg"]
            self.log(f"attack:{self.player_name} launch[{move['name']}], Cause {move['dmg']} damage!")
        elif move["dmg"] < 0: # Healing Logic
            self.hero["hp"] = min(self.hero["max_hp"], self.hero["hp"] - move["dmg"])
            self.log(f"cure:{self.player_name} used the healing method")
        else: # Meditation Logic
            self.hero["energy"] = min(self.hero["max_energy"], self.hero["energy"] + 10)
            self.log(f"meditation:{self.player_name} is regenerating energy")

        # Victory or defeat determination
        if self.monster_hp <= 0:
            messagebox.showinfo("Victory", f"{self.player_name} overcame the obstacle of {self.monster_name}")
            self.trigger_bonus_round() # Triggering tiered rewards
            self.current_level += 1
            self.start_new_level()
        else:
            self.monster_turn() # Monster Turn
        self.update_display()

    def monster_turn(self):
        """
        Monster attack logic
        """
        dmg = 9999 if self.level_is_unbeatable else random.randint(5, 15) + (self.current_level * 2) # Calculate damage
        self.hero["hp"] -= dmg # Blood loss
        self.hero["energy"] = min(self.hero["max_energy"], self.hero["energy"] + 4) # Energy regeneration per round
        self.log(f"Counterattack:{self.monster_name} Launch an attack.{self.player_name} takes {dmg} points of damage")
        
        if self.hero["hp"] <= 0: # Death determination
            messagebox.showerror("End", f"{self.player_name} collapses from exhaustion at level  {self.current_level} ")
            self.root.destroy()

    #UI
    def setup_ui(self):
        """Building a graphical interface"""
        self.level_label = tk.Label(self.root, font=("Arial", 14, "bold"), bg="#1a1a2e", fg="#e94560")
        self.level_label.pack(pady=15)
        # Display custom name in status bar
        self.stats_label = tk.Label(self.root, font=("Consolas", 12), bg="#16213e", fg="#ffffff", padx=10, pady=10)
        self.stats_label.pack(fill="x", padx=20)
        
        self.log_text = tk.Text(self.root, height=12, width=60, state='disabled', bg="#0f3460", fg="#ffffff")
        self.log_text.pack(pady=15)
        self.btn_frame = tk.Frame(self.root, bg="#1a1a2e")
        self.btn_frame.pack(pady=10)

    def refresh_buttons(self):
        """Dynamically generate move buttons"""
        for w in self.btn_frame.winfo_children(): w.destroy()
        
        base_moves = [
            {"name": "Heavy blow", "dmg": 25, "cost": 2},
            {"name": "Good medicine tastes bitter but is good for the disease.", "dmg": -30, "cost": 4},
            {"name": "meditation", "dmg": 0, "cost": 0}
        ]
        
        for m in base_moves:
            tk.Button(self.btn_frame, text=f"{m['name']}\n(power:{m['dmg']} cost:{m['cost']})", 
                      width=20, bg="#ecf0f1", command=lambda x=m: self.execute_move(x)).pack(pady=4)

        if self.skills:
            tk.Label(self.btn_frame, text="--- Reward Skills ---", fg="#f1c40f", bg="#1a1a2e").pack(pady=5)
            for s in self.skills:
                tk.Button(self.btn_frame, text=f"{s['name']}\n(power:{s['dmg']} cost:{s['cost']})", 
                          width=20, bg="#e94560", fg="white", command=lambda x=s: self.execute_move(x)).pack(pady=4)

    def update_display(self):
        """Refresh the health and energy display to include the player's name."""
        status = f"[Hero:{self.player_name}] HP: {self.hero['hp']}/{self.hero['max_hp']} | 神力: {self.hero['energy']}/{self.hero['max_energy']}\n[enemy] Current Life: {self.monster_hp}"
        self.stats_label.config(text=status)

    def log(self, msg, color="#ffffff"):
        """Insert battle log and automatically pin it to the bottom."""
        self.log_text.config(state='normal')
        self.log_text.insert('end', f"> {msg}\n")
        self.log_text.see('end')
        self.log_text.config(state='disabled')

#Run entry
if __name__ == "__main__":
    root = tk.Tk()
    app = TripleWorldDungeon(root)
    root.mainloop()