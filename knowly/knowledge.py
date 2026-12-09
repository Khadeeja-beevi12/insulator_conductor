"""Teaching content shown on the About page and in explanations."""

KNOWLEDGE = {
    "Insulator": {
        "emoji": "🛡️", "color": "#10b981",
        "tagline": "Blocks the flow of electric current",
        "what": "In an insulator almost all electrons are tightly bound to their atoms, so there are very few free charges to carry current.",
        "resistivity": "Above about 10⁸ Ω·m (glass ≈ 10¹⁰–10¹⁴, PTFE ≈ 10²³)",
        "band_gap": "Large (greater than about 3–4 eV; diamond ≈ 5.5 eV)",
        "carriers": "Almost none",
        "temperature": "Stays a poor conductor; at very high voltage or heat it can break down.",
        "uses": ["Coating on electric wires", "Plug and switch casings", "Insulators on power lines", "Safety gloves and boots"],
        "examples": ["Rubber", "Plastic", "Glass", "Wood", "Ceramic", "Mica"],
        "fun_fact": "Air is an insulator too. Lightning happens when the voltage gets so high that air breaks down for a split second!",
    },
    "Conductor": {
        "emoji": "⚡", "color": "#3b82f6",
        "tagline": "Lets electric current flow easily",
        "what": "Metals have a 'sea' of free electrons that can drift through the material when a voltage is applied.",
        "resistivity": "Below about 10⁻⁶ Ω·m (copper ≈ 1.7 × 10⁻⁸ Ω·m)",
        "band_gap": "None: the energy bands overlap",
        "carriers": "Very many free electrons",
        "temperature": "Resistance goes UP when the metal gets hotter.",
        "uses": ["Household wiring", "Cooking pans and heating elements", "Circuit-board tracks", "Lightning rods"],
        "examples": ["Copper", "Silver", "Aluminium", "Gold", "Iron", "Brass"],
        "fun_fact": "Silver is the best conductor of all metals, but copper is used for wires because it is much cheaper.",
    },
    "Semiconductor": {
        "emoji": "💻", "color": "#8b5cf6",
        "tagline": "Conductivity can be controlled",
        "what": "A semiconductor sits between the other two: pure it conducts poorly, but heat, light or adding tiny impurities (doping) can make it conduct well.",
        "resistivity": "Roughly 10⁻⁵ to 10⁶ Ω·m, and it can be tuned",
        "band_gap": "Small (about 0.1–3 eV; silicon = 1.12 eV, germanium = 0.67 eV)",
        "carriers": "Electrons and 'holes', and their number can be adjusted",
        "temperature": "Conductivity goes UP when it gets hotter (opposite to metals).",
        "uses": ["Computer chips and processors", "Solar cells", "LEDs and lasers", "Transistors and diodes"],
        "examples": ["Silicon", "Germanium", "Gallium Arsenide", "Silicon Carbide", "Zinc Oxide"],
        "fun_fact": "A modern phone chip holds billions of tiny transistors, all made on a slice of silicon.",
    },
}

DISPUTED_NOTE = ("Careful: scientists sometimes label this material differently depending on its purity, "
                 "crystal structure or temperature. We use the most common textbook classification.")


def explain(material: str, category: str) -> str:
    k = KNOWLEDGE[category]
    return (f"{material} is a {category.lower()}. {k['tagline']}. {k['what']} "
            f"{k['temperature']} Fun fact: {k['fun_fact']}")


def unsure_text(material: str) -> str:
    return (f"I could not confidently identify {material}. Check the spelling, or try a more common name, "
            f"and remember that real scientists measure a material's resistivity to be sure.")
