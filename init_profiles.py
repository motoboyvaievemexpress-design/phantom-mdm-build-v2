import json
from database import Database
from profile_manager import ProfileManager

def init():
    db = Database()
    pm = ProfileManager(db)
    
    with open('profiles/default_profiles.json', 'r') as f:
        profiles = json.load(f)
        
    for p in profiles:
        pm.save_profile(p['profile_name'], p)
    
    print("Perfis padrão inicializados com sucesso.")

if __name__ == "__main__":
    init()
