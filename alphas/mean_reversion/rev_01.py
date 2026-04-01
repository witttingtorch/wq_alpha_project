alpha = {
    "type": "REGULAR",
    "settings": {
        "instrumentType": "EQUITY",
        "region": "USA",
        "universe": "TOP3000",
        "delay": 1,
        "decay": 2,
        "neutralization": "SUBINDUSTRY",
        "truncation": 0.1,
        "unitHandling": "VERIFY",
        "nanHandling": "ON",
        "language": "FASTEXPR",
        "visualization": False,
    },
    "regular": "-rank(close / ts_mean(close, 20) - 1)"
}
