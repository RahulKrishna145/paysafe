MCC_CATEGORY_MAP = {
    "5814": "Food & Drinks",
    "5411": "Groceries",
    "5732": "Electronics",
    "4111": "Transport",
    "5999": "Misc Retail",
    "7995": "Gambling",
    "4829": "Money Transfer",
    "6051": "Quasi Cash",
}


def category_for_mcc(mcc: str) -> str:
    return MCC_CATEGORY_MAP.get(mcc, "Other")

