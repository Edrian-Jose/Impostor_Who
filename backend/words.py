"""Hardcoded word lists for Impostor Who? game."""

import random

# Each word has a list of helper clues for first-turn impostors
WORDS_WITH_HINTS = {
    # FOOD (50 words)
    "pizza": {
        "category": "Food",
        "hints": ["italian", "cheese", "round", "food", "restaurant"]
    },
    "burger": {
        "category": "Food",
        "hints": ["meat", "bun", "fast food", "grilled", "restaurant"]
    },
    "sushi": {
        "category": "Food",
        "hints": ["japanese", "fish", "rice", "food", "restaurant"]
    },
    "pasta": {
        "category": "Food",
        "hints": ["italian", "noodles", "sauce", "food", "restaurant"]
    },
    "taco": {
        "category": "Food",
        "hints": ["mexican", "shell", "meat", "food", "restaurant"]
    },
    "salad": {
        "category": "Food",
        "hints": ["vegetables", "healthy", "green", "food", "bowl"]
    },
    "steak": {
        "category": "Food",
        "hints": ["meat", "beef", "grilled", "food", "restaurant"]
    },
    "soup": {
        "category": "Food",
        "hints": ["hot", "liquid", "bowl", "food", "warm"]
    },
    "sandwich": {
        "category": "Food",
        "hints": ["bread", "lunch", "layered", "food", "handheld"]
    },
    "noodles": {
        "category": "Food",
        "hints": ["asian", "long", "bowl", "food", "pasta"]
    },
    "chocolate": {
        "category": "Food",
        "hints": ["sweet", "dessert", "brown", "treat", "candy"]
    },
    "ice cream": {
        "category": "Food",
        "hints": ["cold", "dessert", "sweet", "frozen", "creamy"]
    },
    "cake": {
        "category": "Food",
        "hints": ["dessert", "sweet", "frosting", "birthday", "baked"]
    },
    "cookie": {
        "category": "Food",
        "hints": ["sweet", "baked", "dessert", "crunchy", "snack"]
    },
    "donut": {
        "category": "Food",
        "hints": ["sweet", "fried", "round", "breakfast", "glazed"]
    },
    "waffle": {
        "category": "Food",
        "hints": ["breakfast", "syrup", "grid", "crispy", "sweet"]
    },
    "pancake": {
        "category": "Food",
        "hints": ["breakfast", "syrup", "flat", "fluffy", "stacked"]
    },
    "bacon": {
        "category": "Food",
        "hints": ["breakfast", "pork", "crispy", "strips", "salty"]
    },
    "eggs": {
        "category": "Food",
        "hints": ["breakfast", "protein", "scrambled", "fried", "chicken"]
    },
    "cheese": {
        "category": "Food",
        "hints": ["dairy", "yellow", "sliced", "melted", "milk"]
    },
    "bread": {
        "category": "Food",
        "hints": ["baked", "sliced", "wheat", "toast", "loaf"]
    },
    "rice": {
        "category": "Food",
        "hints": ["grain", "white", "asian", "cooked", "side dish"]
    },
    "chicken": {
        "category": "Food",
        "hints": ["meat", "poultry", "fried", "grilled", "wings"]
    },
    "french fries": {
        "category": "Food",
        "hints": ["potato", "fried", "fast food", "salty", "crispy"]
    },
    "hot dog": {
        "category": "Food",
        "hints": ["meat", "bun", "baseball", "grilled", "mustard"]
    },
    "burrito": {
        "category": "Food",
        "hints": ["mexican", "wrapped", "tortilla", "beans", "rice"]
    },
    "quesadilla": {
        "category": "Food",
        "hints": ["mexican", "cheese", "tortilla", "grilled", "folded"]
    },
    "nachos": {
        "category": "Food",
        "hints": ["mexican", "chips", "cheese", "crispy", "snack"]
    },
    "ramen": {
        "category": "Food",
        "hints": ["japanese", "noodles", "broth", "hot", "bowl"]
    },
    "curry": {
        "category": "Food",
        "hints": ["spicy", "sauce", "indian", "rice", "flavorful"]
    },
    "lasagna": {
        "category": "Food",
        "hints": ["italian", "layered", "cheese", "pasta", "baked"]
    },
    "ravioli": {
        "category": "Food",
        "hints": ["italian", "pasta", "stuffed", "square", "sauce"]
    },
    "spaghetti": {
        "category": "Food",
        "hints": ["italian", "noodles", "sauce", "long", "meatballs"]
    },
    "meatball": {
        "category": "Food",
        "hints": ["ground meat", "round", "sauce", "italian", "protein"]
    },
    "lobster": {
        "category": "Food",
        "hints": ["seafood", "ocean", "expensive", "red", "claws"]
    },
    "shrimp": {
        "category": "Food",
        "hints": ["seafood", "ocean", "small", "pink", "shellfish"]
    },
    "crab": {
        "category": "Food",
        "hints": ["seafood", "ocean", "claws", "shell", "shellfish"]
    },
    "salmon": {
        "category": "Food",
        "hints": ["fish", "pink", "seafood", "grilled", "ocean"]
    },
    "tuna": {
        "category": "Food",
        "hints": ["fish", "seafood", "canned", "ocean", "protein"]
    },
    "apple": {
        "category": "Food",
        "hints": ["fruit", "red", "crunchy", "sweet", "healthy"]
    },
    "banana": {
        "category": "Food",
        "hints": ["fruit", "yellow", "peeled", "sweet", "potassium"]
    },
    "orange": {
        "category": "Food",
        "hints": ["fruit", "citrus", "juice", "vitamin c", "round"]
    },
    "strawberry": {
        "category": "Food",
        "hints": ["fruit", "red", "seeds", "sweet", "berry"]
    },
    "grape": {
        "category": "Food",
        "hints": ["fruit", "purple", "bunch", "sweet", "wine"]
    },
    "watermelon": {
        "category": "Food",
        "hints": ["fruit", "summer", "red", "juicy", "seeds"]
    },
    "mango": {
        "category": "Food",
        "hints": ["fruit", "tropical", "sweet", "orange", "juicy"]
    },
    "pineapple": {
        "category": "Food",
        "hints": ["fruit", "tropical", "spiky", "sweet", "yellow"]
    },
    "avocado": {
        "category": "Food",
        "hints": ["fruit", "green", "creamy", "healthy", "toast"]
    },
    "potato": {
        "category": "Food",
        "hints": ["vegetable", "starch", "mashed", "baked", "fries"]
    },
    "carrot": {
        "category": "Food",
        "hints": ["vegetable", "orange", "crunchy", "healthy", "root"]
    },
    "broccoli": {
        "category": "Food",
        "hints": ["vegetable", "green", "healthy", "tree-like", "steamed"]
    },

    # ANIMALS (50 words)
    "dog": {
        "category": "Animals",
        "hints": ["pet", "furry", "mammal", "loyal", "animal"]
    },
    "cat": {
        "category": "Animals",
        "hints": ["pet", "furry", "mammal", "independent", "animal"]
    },
    "elephant": {
        "category": "Animals",
        "hints": ["large", "trunk", "mammal", "gray", "animal"]
    },
    "tiger": {
        "category": "Animals",
        "hints": ["striped", "cat", "mammal", "wild", "animal"]
    },
    "penguin": {
        "category": "Animals",
        "hints": ["bird", "cold", "waddle", "black and white", "animal"]
    },
    "dolphin": {
        "category": "Animals",
        "hints": ["ocean", "mammal", "smart", "water", "animal"]
    },
    "eagle": {
        "category": "Animals",
        "hints": ["bird", "flying", "predator", "sky", "animal"]
    },
    "snake": {
        "category": "Animals",
        "hints": ["reptile", "slither", "long", "scales", "animal"]
    },
    "rabbit": {
        "category": "Animals",
        "hints": ["furry", "mammal", "ears", "hopping", "animal"]
    },
    "bear": {
        "category": "Animals",
        "hints": ["large", "furry", "mammal", "wild", "animal"]
    },
    "lion": {
        "category": "Animals",
        "hints": ["big cat", "mane", "wild", "roar", "animal"]
    },
    "giraffe": {
        "category": "Animals",
        "hints": ["tall", "long neck", "mammal", "spots", "animal"]
    },
    "zebra": {
        "category": "Animals",
        "hints": ["striped", "horse", "mammal", "black and white", "animal"]
    },
    "monkey": {
        "category": "Animals",
        "hints": ["primate", "tree", "mammal", "swing", "animal"]
    },
    "gorilla": {
        "category": "Animals",
        "hints": ["primate", "large", "mammal", "strong", "animal"]
    },
    "chimpanzee": {
        "category": "Animals",
        "hints": ["primate", "smart", "mammal", "ape", "animal"]
    },
    "kangaroo": {
        "category": "Animals",
        "hints": ["pouch", "hop", "mammal", "australia", "animal"]
    },
    "koala": {
        "category": "Animals",
        "hints": ["tree", "mammal", "australia", "eucalyptus", "animal"]
    },
    "panda": {
        "category": "Animals",
        "hints": ["black and white", "bamboo", "mammal", "china", "animal"]
    },
    "wolf": {
        "category": "Animals",
        "hints": ["canine", "pack", "mammal", "wild", "animal"]
    },
    "fox": {
        "category": "Animals",
        "hints": ["canine", "red", "mammal", "wild", "animal"]
    },
    "deer": {
        "category": "Animals",
        "hints": ["antlers", "forest", "mammal", "graceful", "animal"]
    },
    "moose": {
        "category": "Animals",
        "hints": ["antlers", "large", "mammal", "forest", "animal"]
    },
    "horse": {
        "category": "Animals",
        "hints": ["ride", "mammal", "mane", "farm", "animal"]
    },
    "cow": {
        "category": "Animals",
        "hints": ["farm", "mammal", "milk", "moo", "animal"]
    },
    "pig": {
        "category": "Animals",
        "hints": ["farm", "mammal", "pink", "oink", "animal"]
    },
    "sheep": {
        "category": "Animals",
        "hints": ["farm", "wool", "mammal", "baa", "animal"]
    },
    "goat": {
        "category": "Animals",
        "hints": ["farm", "mammal", "horns", "climb", "animal"]
    },
    "chicken": {
        "category": "Animals",
        "hints": ["bird", "farm", "cluck", "eggs", "animal"]
    },
    "duck": {
        "category": "Animals",
        "hints": ["bird", "water", "quack", "waddle", "animal"]
    },
    "owl": {
        "category": "Animals",
        "hints": ["bird", "nocturnal", "hoot", "wise", "animal"]
    },
    "parrot": {
        "category": "Animals",
        "hints": ["bird", "colorful", "talk", "tropical", "animal"]
    },
    "flamingo": {
        "category": "Animals",
        "hints": ["bird", "pink", "long legs", "water", "animal"]
    },
    "peacock": {
        "category": "Animals",
        "hints": ["bird", "colorful", "feathers", "display", "animal"]
    },
    "whale": {
        "category": "Animals",
        "hints": ["ocean", "mammal", "huge", "water", "animal"]
    },
    "shark": {
        "category": "Animals",
        "hints": ["ocean", "fish", "predator", "teeth", "animal"]
    },
    "octopus": {
        "category": "Animals",
        "hints": ["ocean", "tentacles", "eight arms", "smart", "animal"]
    },
    "jellyfish": {
        "category": "Animals",
        "hints": ["ocean", "sting", "transparent", "float", "animal"]
    },
    "seahorse": {
        "category": "Animals",
        "hints": ["ocean", "small", "unique", "horse-like", "animal"]
    },
    "turtle": {
        "category": "Animals",
        "hints": ["shell", "slow", "reptile", "ocean", "animal"]
    },
    "frog": {
        "category": "Animals",
        "hints": ["amphibian", "green", "hop", "pond", "animal"]
    },
    "crocodile": {
        "category": "Animals",
        "hints": ["reptile", "water", "teeth", "predator", "animal"]
    },
    "alligator": {
        "category": "Animals",
        "hints": ["reptile", "water", "teeth", "swamp", "animal"]
    },
    "lizard": {
        "category": "Animals",
        "hints": ["reptile", "scales", "tail", "small", "animal"]
    },
    "butterfly": {
        "category": "Animals",
        "hints": ["insect", "colorful", "wings", "fly", "animal"]
    },
    "bee": {
        "category": "Animals",
        "hints": ["insect", "honey", "buzz", "sting", "animal"]
    },
    "ant": {
        "category": "Animals",
        "hints": ["insect", "small", "colony", "strong", "animal"]
    },
    "spider": {
        "category": "Animals",
        "hints": ["eight legs", "web", "arachnid", "small", "animal"]
    },
    "bat": {
        "category": "Animals",
        "hints": ["mammal", "nocturnal", "wings", "fly", "animal"]
    },
    "raccoon": {
        "category": "Animals",
        "hints": ["mammal", "mask", "nocturnal", "trash", "animal"]
    },

    # MOVIES (50 titles)
    "inception": {
        "category": "Movies",
        "hints": ["dreams", "thriller", "christopher nolan", "dicaprio", "mind-bending"]
    },
    "avatar": {
        "category": "Movies",
        "hints": ["blue aliens", "pandora", "sci-fi", "james cameron", "3d"]
    },
    "titanic": {
        "category": "Movies",
        "hints": ["ship", "romance", "iceberg", "dicaprio", "tragedy"]
    },
    "jaws": {
        "category": "Movies",
        "hints": ["shark", "ocean", "thriller", "spielberg", "beach"]
    },
    "frozen": {
        "category": "Movies",
        "hints": ["disney", "ice", "sisters", "musical", "let it go"]
    },
    "shrek": {
        "category": "Movies",
        "hints": ["ogre", "animated", "fairy tale", "donkey", "dreamworks"]
    },
    "gladiator": {
        "category": "Movies",
        "hints": ["rome", "arena", "warrior", "epic", "russell crowe"]
    },
    "rocky": {
        "category": "Movies",
        "hints": ["boxing", "underdog", "philadelphia", "stallone", "fighter"]
    },
    "alien": {
        "category": "Movies",
        "hints": ["space", "horror", "sci-fi", "creature", "sigourney weaver"]
    },
    "psycho": {
        "category": "Movies",
        "hints": ["thriller", "hitchcock", "shower", "motel", "classic"]
    },
    "matrix": {
        "category": "Movies",
        "hints": ["sci-fi", "virtual reality", "keanu reeves", "action", "red pill"]
    },
    "joker": {
        "category": "Movies",
        "hints": ["villain", "batman", "dark", "joaquin phoenix", "clown"]
    },
    "spider-man": {
        "category": "Movies",
        "hints": ["superhero", "web", "marvel", "peter parker", "mask"]
    },
    "batman": {
        "category": "Movies",
        "hints": ["superhero", "gotham", "dc comics", "dark knight", "cape"]
    },
    "iron man": {
        "category": "Movies",
        "hints": ["superhero", "marvel", "tony stark", "suit", "avengers"]
    },
    "avengers": {
        "category": "Movies",
        "hints": ["superhero", "marvel", "team", "thanos", "action"]
    },
    "star wars": {
        "category": "Movies",
        "hints": ["space", "jedi", "lightsaber", "force", "sci-fi"]
    },
    "star trek": {
        "category": "Movies",
        "hints": ["space", "enterprise", "sci-fi", "spock", "exploration"]
    },
    "jurassic park": {
        "category": "Movies",
        "hints": ["dinosaurs", "island", "sci-fi", "spielberg", "adventure"]
    },
    "harry potter": {
        "category": "Movies",
        "hints": ["wizard", "magic", "hogwarts", "fantasy", "wand"]
    },
    "lord of the rings": {
        "category": "Movies",
        "hints": ["fantasy", "middle earth", "ring", "hobbit", "epic"]
    },
    "toy story": {
        "category": "Movies",
        "hints": ["animated", "pixar", "toys", "woody", "buzz"]
    },
    "finding nemo": {
        "category": "Movies",
        "hints": ["animated", "pixar", "fish", "ocean", "clownfish"]
    },
    "lion king": {
        "category": "Movies",
        "hints": ["disney", "animated", "africa", "simba", "musical"]
    },
    "beauty and the beast": {
        "category": "Movies",
        "hints": ["disney", "animated", "fairy tale", "rose", "musical"]
    },
    "aladdin": {
        "category": "Movies",
        "hints": ["disney", "animated", "genie", "lamp", "musical"]
    },
    "moana": {
        "category": "Movies",
        "hints": ["disney", "animated", "ocean", "island", "musical"]
    },
    "coco": {
        "category": "Movies",
        "hints": ["pixar", "animated", "mexico", "music", "family"]
    },
    "up": {
        "category": "Movies",
        "hints": ["pixar", "animated", "balloons", "old man", "adventure"]
    },
    "inside out": {
        "category": "Movies",
        "hints": ["pixar", "animated", "emotions", "joy", "sadness"]
    },
    "forrest gump": {
        "category": "Movies",
        "hints": ["tom hanks", "running", "chocolate", "drama", "life story"]
    },
    "pulp fiction": {
        "category": "Movies",
        "hints": ["tarantino", "crime", "hitmen", "nonlinear", "violence"]
    },
    "fight club": {
        "category": "Movies",
        "hints": ["brad pitt", "rules", "violence", "thriller", "twist"]
    },
    "goodfellas": {
        "category": "Movies",
        "hints": ["mafia", "crime", "scorsese", "gangster", "violence"]
    },
    "godfather": {
        "category": "Movies",
        "hints": ["mafia", "family", "crime", "classic", "corleone"]
    },
    "casablanca": {
        "category": "Movies",
        "hints": ["classic", "romance", "war", "humphrey bogart", "black and white"]
    },
    "shawshank redemption": {
        "category": "Movies",
        "hints": ["prison", "escape", "hope", "drama", "friendship"]
    },
    "silence of the lambs": {
        "category": "Movies",
        "hints": ["thriller", "hannibal", "fbi", "serial killer", "suspense"]
    },
    "terminator": {
        "category": "Movies",
        "hints": ["robot", "arnold", "sci-fi", "time travel", "action"]
    },
    "back to the future": {
        "category": "Movies",
        "hints": ["time travel", "delorean", "sci-fi", "comedy", "eighties"]
    },
    "e.t.": {
        "category": "Movies",
        "hints": ["alien", "spielberg", "children", "bike", "sci-fi"]
    },
    "ghostbusters": {
        "category": "Movies",
        "hints": ["comedy", "ghosts", "proton pack", "paranormal", "eighties"]
    },
    "raiders of the lost ark": {
        "category": "Movies",
        "hints": ["indiana jones", "adventure", "archaeologist", "whip", "spielberg"]
    },
    "scarface": {
        "category": "Movies",
        "hints": ["crime", "drugs", "al pacino", "miami", "violence"]
    },
    "die hard": {
        "category": "Movies",
        "hints": ["action", "bruce willis", "christmas", "terrorist", "skyscraper"]
    },
    "top gun": {
        "category": "Movies",
        "hints": ["fighter jets", "tom cruise", "navy", "action", "eighties"]
    },
    "grease": {
        "category": "Movies",
        "hints": ["musical", "fifties", "high school", "travolta", "sandy"]
    },
    "dirty dancing": {
        "category": "Movies",
        "hints": ["romance", "dance", "summer", "eighties", "watermelon"]
    },
    "breakfast club": {
        "category": "Movies",
        "hints": ["high school", "detention", "eighties", "teenagers", "john hughes"]
    },
    "ferris bueller": {
        "category": "Movies",
        "hints": ["high school", "skip school", "eighties", "comedy", "chicago"]
    },

    # OBJECTS (50 items)
    "chair": {
        "category": "Objects",
        "hints": ["furniture", "sit", "wooden", "legs", "seat"]
    },
    "phone": {
        "category": "Objects",
        "hints": ["device", "call", "screen", "mobile", "electronic"]
    },
    "umbrella": {
        "category": "Objects",
        "hints": ["rain", "protect", "folding", "waterproof", "handheld"]
    },
    "clock": {
        "category": "Objects",
        "hints": ["time", "hands", "wall", "ticking", "device"]
    },
    "mirror": {
        "category": "Objects",
        "hints": ["reflection", "glass", "wall", "bathroom", "look"]
    },
    "lamp": {
        "category": "Objects",
        "hints": ["light", "bulb", "desk", "electric", "illuminate"]
    },
    "keyboard": {
        "category": "Objects",
        "hints": ["computer", "typing", "keys", "letters", "device"]
    },
    "bottle": {
        "category": "Objects",
        "hints": ["container", "liquid", "glass", "plastic", "drink"]
    },
    "scissors": {
        "category": "Objects",
        "hints": ["cutting", "blades", "sharp", "tool", "paper"]
    },
    "wallet": {
        "category": "Objects",
        "hints": ["money", "leather", "pocket", "cards", "folding"]
    },
    "book": {
        "category": "Objects",
        "hints": ["reading", "pages", "paper", "story", "library"]
    },
    "pen": {
        "category": "Objects",
        "hints": ["writing", "ink", "tool", "blue", "office"]
    },
    "pencil": {
        "category": "Objects",
        "hints": ["writing", "graphite", "eraser", "tool", "school"]
    },
    "paper": {
        "category": "Objects",
        "hints": ["white", "writing", "sheets", "office", "material"]
    },
    "backpack": {
        "category": "Objects",
        "hints": ["bag", "carry", "school", "straps", "storage"]
    },
    "computer": {
        "category": "Objects",
        "hints": ["electronic", "screen", "keyboard", "device", "technology"]
    },
    "television": {
        "category": "Objects",
        "hints": ["screen", "watch", "electronic", "remote", "device"]
    },
    "remote": {
        "category": "Objects",
        "hints": ["control", "buttons", "tv", "device", "wireless"]
    },
    "camera": {
        "category": "Objects",
        "hints": ["photo", "lens", "device", "picture", "electronic"]
    },
    "guitar": {
        "category": "Objects",
        "hints": ["musical", "strings", "play", "acoustic", "instrument"]
    },
    "piano": {
        "category": "Objects",
        "hints": ["musical", "keys", "black and white", "large", "instrument"]
    },
    "microphone": {
        "category": "Objects",
        "hints": ["sound", "singing", "device", "recording", "audio"]
    },
    "headphones": {
        "category": "Objects",
        "hints": ["audio", "ears", "music", "device", "listening"]
    },
    "speaker": {
        "category": "Objects",
        "hints": ["audio", "sound", "music", "device", "loud"]
    },
    "door": {
        "category": "Objects",
        "hints": ["entrance", "wooden", "knob", "open", "close"]
    },
    "window": {
        "category": "Objects",
        "hints": ["glass", "view", "wall", "open", "light"]
    },
    "table": {
        "category": "Objects",
        "hints": ["furniture", "flat surface", "legs", "dining", "wooden"]
    },
    "desk": {
        "category": "Objects",
        "hints": ["furniture", "work", "office", "wooden", "surface"]
    },
    "bed": {
        "category": "Objects",
        "hints": ["furniture", "sleep", "mattress", "bedroom", "pillow"]
    },
    "pillow": {
        "category": "Objects",
        "hints": ["soft", "sleep", "bed", "head", "cushion"]
    },
    "blanket": {
        "category": "Objects",
        "hints": ["warm", "soft", "bed", "cover", "fabric"]
    },
    "towel": {
        "category": "Objects",
        "hints": ["dry", "bathroom", "soft", "fabric", "water"]
    },
    "soap": {
        "category": "Objects",
        "hints": ["clean", "bathroom", "bubbles", "wash", "bar"]
    },
    "toothbrush": {
        "category": "Objects",
        "hints": ["clean", "teeth", "bathroom", "bristles", "hygiene"]
    },
    "fork": {
        "category": "Objects",
        "hints": ["eating", "utensil", "prongs", "metal", "dining"]
    },
    "knife": {
        "category": "Objects",
        "hints": ["cutting", "blade", "sharp", "utensil", "kitchen"]
    },
    "spoon": {
        "category": "Objects",
        "hints": ["eating", "utensil", "metal", "soup", "scoop"]
    },
    "plate": {
        "category": "Objects",
        "hints": ["dish", "eating", "round", "ceramic", "food"]
    },
    "cup": {
        "category": "Objects",
        "hints": ["drink", "container", "handle", "ceramic", "beverage"]
    },
    "bowl": {
        "category": "Objects",
        "hints": ["dish", "round", "deep", "soup", "container"]
    },
    "refrigerator": {
        "category": "Objects",
        "hints": ["appliance", "cold", "kitchen", "food", "large"]
    },
    "microwave": {
        "category": "Objects",
        "hints": ["appliance", "heat", "kitchen", "quick", "electronic"]
    },
    "oven": {
        "category": "Objects",
        "hints": ["appliance", "bake", "kitchen", "hot", "cooking"]
    },
    "stove": {
        "category": "Objects",
        "hints": ["appliance", "cook", "kitchen", "burner", "hot"]
    },
    "toaster": {
        "category": "Objects",
        "hints": ["appliance", "bread", "kitchen", "toast", "electric"]
    },
    "blender": {
        "category": "Objects",
        "hints": ["appliance", "mix", "kitchen", "smoothie", "blades"]
    },
    "vacuum": {
        "category": "Objects",
        "hints": ["appliance", "clean", "floor", "suction", "device"]
    },
    "broom": {
        "category": "Objects",
        "hints": ["cleaning", "sweep", "floor", "bristles", "tool"]
    },
    "mop": {
        "category": "Objects",
        "hints": ["cleaning", "wet", "floor", "bucket", "tool"]
    },
    "trash can": {
        "category": "Objects",
        "hints": ["container", "waste", "bin", "garbage", "disposal"]
    },

    # SPORTS (50 terms)
    "soccer": {
        "category": "Sports",
        "hints": ["ball", "field", "goal", "team", "kick"]
    },
    "tennis": {
        "category": "Sports",
        "hints": ["racket", "ball", "court", "net", "serve"]
    },
    "swimming": {
        "category": "Sports",
        "hints": ["water", "pool", "stroke", "olympic", "laps"]
    },
    "basketball": {
        "category": "Sports",
        "hints": ["ball", "hoop", "court", "team", "dribble"]
    },
    "hockey": {
        "category": "Sports",
        "hints": ["ice", "puck", "stick", "team", "skating"]
    },
    "golf": {
        "category": "Sports",
        "hints": ["ball", "club", "course", "hole", "green"]
    },
    "boxing": {
        "category": "Sports",
        "hints": ["fighting", "ring", "gloves", "punch", "combat"]
    },
    "running": {
        "category": "Sports",
        "hints": ["track", "race", "marathon", "jogging", "cardio"]
    },
    "skiing": {
        "category": "Sports",
        "hints": ["snow", "mountain", "winter", "slopes", "downhill"]
    },
    "cycling": {
        "category": "Sports",
        "hints": ["bike", "pedal", "race", "tour", "wheels"]
    },
    "baseball": {
        "category": "Sports",
        "hints": ["bat", "ball", "diamond", "team", "pitcher"]
    },
    "football": {
        "category": "Sports",
        "hints": ["tackle", "ball", "field", "team", "touchdown"]
    },
    "volleyball": {
        "category": "Sports",
        "hints": ["ball", "net", "court", "team", "spike"]
    },
    "cricket": {
        "category": "Sports",
        "hints": ["bat", "ball", "wicket", "team", "pitch"]
    },
    "rugby": {
        "category": "Sports",
        "hints": ["ball", "tackle", "field", "team", "scrum"]
    },
    "badminton": {
        "category": "Sports",
        "hints": ["racket", "shuttlecock", "court", "net", "rally"]
    },
    "table tennis": {
        "category": "Sports",
        "hints": ["paddle", "ball", "table", "net", "ping pong"]
    },
    "gymnastics": {
        "category": "Sports",
        "hints": ["floor", "balance", "vault", "olympic", "flexible"]
    },
    "wrestling": {
        "category": "Sports",
        "hints": ["mat", "grappling", "pin", "combat", "takedown"]
    },
    "martial arts": {
        "category": "Sports",
        "hints": ["fighting", "karate", "discipline", "combat", "belt"]
    },
    "surfing": {
        "category": "Sports",
        "hints": ["ocean", "board", "waves", "beach", "balance"]
    },
    "skateboarding": {
        "category": "Sports",
        "hints": ["board", "wheels", "tricks", "ramp", "street"]
    },
    "snowboarding": {
        "category": "Sports",
        "hints": ["snow", "board", "mountain", "winter", "downhill"]
    },
    "archery": {
        "category": "Sports",
        "hints": ["bow", "arrow", "target", "aim", "olympic"]
    },
    "fencing": {
        "category": "Sports",
        "hints": ["sword", "mask", "combat", "duel", "olympic"]
    },
    "rowing": {
        "category": "Sports",
        "hints": ["water", "oars", "boat", "team", "olympic"]
    },
    "kayaking": {
        "category": "Sports",
        "hints": ["water", "paddle", "boat", "river", "canoe"]
    },
    "sailing": {
        "category": "Sports",
        "hints": ["water", "boat", "wind", "ocean", "yacht"]
    },
    "diving": {
        "category": "Sports",
        "hints": ["water", "pool", "board", "flip", "olympic"]
    },
    "rock climbing": {
        "category": "Sports",
        "hints": ["wall", "rope", "grip", "vertical", "bouldering"]
    },
    "bowling": {
        "category": "Sports",
        "hints": ["ball", "pins", "alley", "strike", "lane"]
    },
    "darts": {
        "category": "Sports",
        "hints": ["board", "arrows", "throw", "bullseye", "pub"]
    },
    "billiards": {
        "category": "Sports",
        "hints": ["table", "cue", "balls", "pool", "pocket"]
    },
    "curling": {
        "category": "Sports",
        "hints": ["ice", "stone", "broom", "team", "winter"]
    },
    "figure skating": {
        "category": "Sports",
        "hints": ["ice", "artistic", "jumps", "olympic", "skating"]
    },
    "speed skating": {
        "category": "Sports",
        "hints": ["ice", "fast", "race", "olympic", "oval"]
    },
    "horseback riding": {
        "category": "Sports",
        "hints": ["horse", "saddle", "equestrian", "jump", "olympic"]
    },
    "polo": {
        "category": "Sports",
        "hints": ["horse", "mallet", "ball", "team", "field"]
    },
    "triathlon": {
        "category": "Sports",
        "hints": ["swim", "bike", "run", "endurance", "race"]
    },
    "marathon": {
        "category": "Sports",
        "hints": ["running", "long distance", "26 miles", "race", "endurance"]
    },
    "sprinting": {
        "category": "Sports",
        "hints": ["running", "fast", "short", "track", "100 meters"]
    },
    "javelin": {
        "category": "Sports",
        "hints": ["throw", "spear", "track", "olympic", "field"]
    },
    "shot put": {
        "category": "Sports",
        "hints": ["throw", "ball", "heavy", "track", "olympic"]
    },
    "discus": {
        "category": "Sports",
        "hints": ["throw", "disc", "spin", "track", "olympic"]
    },
    "hammer throw": {
        "category": "Sports",
        "hints": ["throw", "spin", "heavy", "track", "olympic"]
    },
    "pole vault": {
        "category": "Sports",
        "hints": ["jump", "pole", "high", "track", "olympic"]
    },
    "high jump": {
        "category": "Sports",
        "hints": ["jump", "bar", "vertical", "track", "olympic"]
    },
    "long jump": {
        "category": "Sports",
        "hints": ["jump", "sand", "horizontal", "track", "olympic"]
    },
    "hurdles": {
        "category": "Sports",
        "hints": ["running", "jump", "obstacles", "track", "race"]
    },
    "decathlon": {
        "category": "Sports",
        "hints": ["ten events", "track", "field", "olympic", "all-around"]
    },
}


def get_random_word(category: str = None, custom_words: list[str] = None) -> tuple[str, str]:
    """
    Get a random word based on category settings (Feature: 002-game-enhancements, US1).

    Args:
        category: Category to select from (Food, Animals, Movies, Objects, Sports, Custom)
                  If None, selects from all categories
        custom_words: List of custom words (used if category == "Custom")

    Returns:
        Tuple of (category_name, word)
    """
    # Handle custom words
    if category == "Custom" and custom_words and len(custom_words) > 0:
        word = random.choice(custom_words)
        return "Custom", word

    # Filter by category if specified
    if category and category != "Custom":
        category_words = {w: data for w, data in WORDS_WITH_HINTS.items() if data["category"] == category}
        if category_words:
            word = random.choice(list(category_words.keys()))
            return category, word

    # Default: random from all words
    word = random.choice(list(WORDS_WITH_HINTS.keys()))
    category = WORDS_WITH_HINTS[word]["category"]
    return category, word


def get_helper_clue(word: str) -> str:
    """
    Get a random helper clue for a word (for first-turn impostor).

    Returns:
        A hint word that's related but doesn't reveal the secret
    """
    if word not in WORDS_WITH_HINTS:
        return "something"

    hints = WORDS_WITH_HINTS[word]["hints"]
    return random.choice(hints)


def get_all_categories() -> list[str]:
    """Get list of all available categories."""
    categories = set(data["category"] for data in WORDS_WITH_HINTS.values())
    return list(categories)
