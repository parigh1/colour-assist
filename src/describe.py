from . import config


def describe(named):
    totals = {}
    for name, share in named:
        totals[name] = totals.get(name, 0) + share
    ranked = sorted(totals.items(), key=lambda x: -x[1])

    first, share = ranked[0]
    if len(ranked) == 1 or share >= config.SOLID_MIN:
        return f"{first.capitalize()}."

    second, second_share = ranked[1]
    if share >= config.ACCENT_MAIN_MIN and config.ACCENT_MIN <= second_share <= config.ACCENT_MAX:
        return f"Mostly {first} with some {second}."
    if second_share >= config.SECOND_MIN:
        return f"{first.capitalize()} and {second}."
    return f"Several colours, mainly {first}."
