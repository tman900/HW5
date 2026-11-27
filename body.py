class Body:
    def __init__(self, mass, specific_heat, temperature):
        self.mass = mass
        self.specific_heat = specific_heat
        self.temperature = temperature

    def add_heat(self, heat):
        temperature_change = heat / (self.mass * self.specific_heat)
        self.temperature += temperature_change
        return self.temperature


if __name__ == "__main__":
    body = Body(100, 0.15, 200)

    print(body.add_heat(20))
    print(body.add_heat(-40))