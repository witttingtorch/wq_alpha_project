alpha = {
    "type": "REGULAR",
    "settings": {
        "instrumentType": "EQUITY",
        "region": "USA",
        "universe": "TOP3000",
        "delay": 1,
        "decay": 2,
        "neutralization": "INDUSTRY",
        "truncation": 0.1,
        "unitHandling": "VERIFY",
        "nanHandling": "ON",
        "language": "FASTEXPR",
        "visualization": False,
    },
    "regular": "-rank(ts_mean((high - low) / close, 5) / ts_mean((high - low) / close, 20))"
}
