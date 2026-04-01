alpha = {
    "type": "REGULAR",
    "settings": {
        "instrumentType": "EQUITY",
        "region": "USA",
        "universe": "TOP3000",
        "delay": 1,
        "decay": 5,
        "neutralization": "SUBINDUSTRY",
        "truncation": 0.1,
        "unitHandling": "VERIFY",
        "nanHandling": "ON",
        "language": "FASTEXPR",
        "visualization": False,
    },
    "regular": "rank(-ts_mean(volume * close, 5) / ts_mean(volume * close, 60))"
}
