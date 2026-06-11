class UntappdBanException(Exception):
    """Wywala się jak dostaniemy status 429 od Untappda"""
    pass

class Beer:
    def __init__(self, name, price):
        self.name = name
        self.price = price
        self.rating = 0.0
        self.match_info = ""

    def to_dict(self):
        # przygotowanie pod zrzut do JSONa
        return {
            "name": self.name,
            "price": self.price,
            "rating": self.rating,
            "match_info": self.match_info
        }

    def __str__(self):
        return f"{self.name} | {self.price:.2f} zł | Ocena: {self.rating}/5.00 {self.match_info}"