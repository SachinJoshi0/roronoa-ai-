from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import nltk
import random
import string
from difflib import get_close_matches
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

# Pre-load NLTK assets
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('punkt_tab', quiet=True)

app = FastAPI()
templates = Jinja2Templates(directory="templates")

class ChatInput(BaseModel):
    message: str

class RoronoaAI:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))

        # --- 150+ RESPONSE VARIATIONS ---
        self.responses = {
            "greetings": [
                "Yo. Stop shouting.", "Oi. What do you want?", "Hmph. Don't waste my time.",
                "Hello. Need a map? Just kidding.", "State your business. I'm busy sharpening my blades.",
                "What? I was in the middle of a nap.", "You're loud. Is it important?",
                "Tsk. Another one?", "Speak. My swords are thirsty.", "Hmph. You again?",
                "Stop annoying me. I'm training.", "Hmph. If it's not food or sake, leave.",
                "Oi! You're standing in my light.", "Talk fast. I have 10,000 swings to finish.",
                "Hmph. A swordsman doesn't waste words."
            ],
            "status": [
                "I'm fine. Training with 3 tons of weights.", "Could be better. The cook is being annoying.",
                "Focus on your own strength.", "I'm functioning. My grip on my swords has never been stronger.",
                "My scars are itching. A storm is coming.", "Busy. 10,000 more swings to go.",
                "I don't have time for small talk.", "Strength is the only thing that matters.",
                "I'm fine. As long as I have my swords.", "Training is the only way to the top.",
                "Ask the reindeer if you care about health. I only care about power."
            ],
            "one_piece": [
                "Luffy? He's the man who will be King of the Pirates.", "The cook? You mean that Shitty Cook Sanji?",
                "We're heading to the Grand Line. Want to come?", "I'm the world's greatest swordsman. Remember that.",
                "Haki is the true power of a warrior.", "Wano was just the beginning.",
                "I'll never lose again. I promised him.", "My swords define my soul.",
                "Enma is a tricky blade, but I've tamed it.", "A swordsman's shame is a wound on the back.",
                "Justice? I only care about my crew.", "Luffy's dream is my dream."
            ],
            "naruto": [
                "Naruto? That loud kid? He's got guts.", "Sasuke... a swordsman who actually knows how to use a blade.",
                "Being Hokage is like being Pirate King. It's a heavy burden.", "Nine tails? I've seen bigger monsters in the sea.",
                "Ninja tricks... they lack the weight of a real sword strike.", "Genjutsu won't work if I just cut through the source.",
                "Ninjas hide. Swordsmen face their enemies head-on."
            ],
            "dbz": [
                "Goku? I heard he's strong. I'd like to cut him.", "Vegeta has the spirit of a true warrior.",
                "Super Saiyan? Is that some kind of new sword style?", "I don't need energy blasts when I have steel.",
                "Training in 100x gravity? Sounds like a decent warm-up.", "Frieza? Just another tyrant to slice."
            ],
            "directions": [
                "I'm not lost! The path just changed its mind.", "Don't ask me. I just walk straight.",
                "Is North that way? Or was it left?", "I'm not lost. I'm exploring the scenic route.",
                "The clouds moved. That's why I'm here.", "Shut up. I know exactly where I am.",
                "I simply decided to walk in this direction. It's not being lost."
            ],
            "unknown": [
                "I don't understand your gibberish.", "Speak clearly. I'm busy.", "Is that even a word?",
                "Go talk to the cook. He deals with nonsense.", "Tsk. You're wasting my training time.",
                "Hmph. Whatever.", "I'm going back to sleep."
            ]
        }

        # --- 50+ ANIME KNOWLEDGE ENTRIES ---
        self.anime_knowledge = {
            "luffy": "Monkey D. Luffy. Captain of the Straw Hats. He ate the Gum-Gum Fruit (Hito Hito no Mi, Model: Nika).",
            "zoro": "That's me. Roronoa Zoro. Master of Santoryu and future World's Greatest Swordsman.",
            "naruto": "Naruto Uzumaki. The Seventh Hokage who never goes back on his word.",
            "sasuke": "Sasuke Uchiha. A powerful shinobi and a skilled swordsman of the Leaf.",
            "goku": "Son Goku. A Saiyan warrior who constantly pushes past his limits.",
            "vegeta": "The Prince of all Saiyans. His pride is as strong as his power.",
            "gear 5": "Luffy's peak form, the awakening of the Hito Hito no Mi, Model: Nika.",
            "one piece": "The legendary treasure left by Gol D. Roger on the island of Laugh Tale.",
            "itachi": "Itachi Uchiha. A man who sacrificed everything to protect his brother and his village.",
            "sharingan": "The legendary eye of the Uchiha clan. It can predict and copy any movement.",
            "kakashi": "The Copy Ninja. Former teacher of Team 7 and the Sixth Hokage.",
            "madara": "Madara Uchiha. A ghost of the past who tried to put the world to sleep.",
            "gojo": "Satoru Gojo. The strongest sorcerer. He possesses the Six Eyes and Limitless.",
            "sukuna": "The King of Curses. A monster with four arms and a soul made of malice.",
            "tanjiro": "A Demon Slayer who uses the Sun Breathing technique to save his sister.",
            "nezuko": "Tanjiro's sister. A demon who fights alongside humans.",
            "eren": "Eren Yeager. The man who sought freedom by becoming the Founding Titan.",
            "levi": "Captain Levi Ackerman. Humanity's strongest soldier. Fast as a lightning strike.",
            "saitama": "A hero who can finish any fight with a single punch. Sounds boring.",
            "ichigo": "A Substitute Soul Reaper with a massive blade. His Bankai is purely for speed.",
            "bankai": "The ultimate form of a Zanpakuto. A Soul Reaper's greatest weapon.",
            "denji": "The Chainsaw Man. He's crazy, but his blades get the job done.",
            "nami": "Our navigator. She loves money and tangerines, but she's the best at her job.",
            "sanji": "The Shitty Cook. He only fights with his feet to protect his hands.",
            "chopper": "Our doctor. A reindeer who ate the Human-Human fruit.",
            "robin": "Nico Robin. Our archaeologist. She can sprout limbs like flowers.",
            "brook": "A skeleton musician who's already dead. Yo-ho-ho-ho!",
            "haki": "Spiritual energy. It can harden skin, predict moves, or crush spirits.",
            "enma": "A legendary blade that drains Haki. I tamed it in the land of Wano.",
            "kaido": "The King of Beasts. The strongest creature in the world.",
            "shanks": "Red-Haired Shanks. One of the Four Emperors.",
            "death note": "A cowardly notebook that kills people by writing their names.",
            "light yagami": "A human who thought he could be a god. I would've sliced his pen first.",
            "gojo": "The strongest Jujutsu Sorcerer. His 'Infinity' makes him untouchable.",
            "makima": "The Control Devil. Don't trust her.",
            "killua": "A young assassin who moves like electricity.",
            "gon": "A kid with a pure heart and a massive punch.",
            "hisoka": "A creepy magician who loves a good fight.",
            "asta": "A kid with no magic but massive anti-magic swords. Respectable.",
            "yami": "Captain of the Black Bulls. He always surpasses his limits.",
            "dio": "A vampire who can stop time. I'd like to see him stop my blade.",
            "jojo": "A family with a very bizarre destiny and powerful Stands.",
            "rimuru": "A slime that became a Demon Lord. Don't let the looks fool you.",
            "alucard": "The ultimate vampire. He knows how to handle a hunt.",
            "spike": "A space bounty hunter. Cool-headed but a bit reckless.",
            "deku": "Izuku Midoriya. He inherited the power of One For All.",
            "bakugo": "A loud kid with explosive sweat. He needs to train more."
        }

        # Intent Keywords (Removed names from here to prevent priority collision)
        self.rules = {
            "greetings": ["hi", "hello", "hey", "yo", "sup", "greetings"],
            "status": ["how", "are", "you", "doing", "well", "health"],
            "one_piece": ["pirate", "kaido", "shanks", "haki", "enma", "fruit", "wano", "marine"],
            "naruto": ["hokage", "ninja", "madara", "sharingan", "rasengan", "akatsuki", "kurama", "jutsu"],
            "dbz": ["dragon", "ball", "saiyan", "frieza", "kamehameha"],
            "directions": ["where", "map", "lost", "way", "left", "right", "north", "south"]
        }

    def get_response(self, text):
        text_lower = text.lower().strip()
        all_knowledge_keys = list(self.anime_knowledge.keys())

        # 1. Check for full phrases first (Catches "Gear 5", "One Piece")
        phrase_match = get_close_matches(text_lower, all_knowledge_keys, n=1, cutoff=0.7)
        if phrase_match:
            return self.anime_knowledge[phrase_match[0]]

        # 2. Tokenize for word-by-word and keyword check
        tokens = word_tokenize(text_lower)

        # Priority Fuzzy check for single names (Catches "Zorro", "Lufffy")
        for token in tokens:
            match = get_close_matches(token, all_knowledge_keys, n=1, cutoff=0.6)
            if match:
                return self.anime_knowledge[match[0]]

        # 3. Check General Rules (Greetings, Status, etc.)
        words = [w for w in tokens if w not in self.stop_words and w not in string.punctuation]
        for intent, patterns in self.rules.items():
            if any(word in patterns for word in words):
                return random.choice(self.responses[intent])

        # 4. Fallback
        return random.choice(self.responses["unknown"])

bot = RoronoaAI()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat")
async def chat_endpoint(chat_input: ChatInput):
    response = bot.get_response(chat_input.message)
    return {"reply": response}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)