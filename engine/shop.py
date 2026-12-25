"""The shop: coins buy new colours for Snek. They change looks only."""

# name: (price in coins, palette code that takes the place of Snek's green, description)
SKINS = {
    "moss": (0, "9", "the green Snek came with"),
    "cyan": (30, "6", "coolant blue"),
    "violet": (50, "e", "night shift violet"),
    "gold": (80, "a", "employee of the month"),
}
DEFAULT_SKIN = "moss"


def shop_text(state):
    """Return the list of skins with their prices."""
    lines = [f"SHOP · you have {state.coins} coins", ""]
    for name, (price, _, description) in SKINS.items():
        if name == state.skin:
            status = "wearing"
        elif name == DEFAULT_SKIN or name in state.owned:
            status = "yours"
        else:
            status = f"{price} coins"
        lines.append(f"  {name:<8} {status:<10} {description}")
    lines.extend(["", "Type buy <name> to buy a colour, wear <name> to put it on."])
    return "\n".join(lines)


def do_shop(state, arguments):
    """shop - show what coins can buy."""
    if arguments:
        return "shop does not take anything after it. Type just: shop"
    return shop_text(state)


def do_buy(state, arguments):
    """buy <name> - spend coins on a colour and put it on."""
    if len(arguments) != 1 or arguments[0].lower() not in SKINS:
        return "Type buy and a name from the shop, for example: buy cyan"
    name = arguments[0].lower()
    if name == DEFAULT_SKIN or name in state.owned:
        return f"You already have {name}. Type: wear {name}"
    price = SKINS[name][0]
    if state.coins < price:
        return f"{name} costs {price} coins and you have {state.coins}."
    state.coins = state.coins - price
    state.owned.append(name)
    state.skin = name
    return f"Snek now wears {name}. You have {state.coins} coins left."


def do_wear(state, arguments):
    """wear <name> - put on a colour you own."""
    if len(arguments) != 1:
        return "Type wear and a name, for example: wear moss"
    name = arguments[0].lower()
    if name != DEFAULT_SKIN and name not in state.owned:
        return f"You do not have {name}. Type shop to see what is for sale."
    state.skin = name
    return f"Snek now wears {name}."
