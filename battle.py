class Character:
    def __init__(self, name, strength, health):
        self.name = name
        self.strength = max(0, strength)
        self.__health = max(0, health)

    @property
    def health(self):
        return self.__health

    def is_alive(self):
        return self.health > 0

    def take_damage(self, damage):
        self.__health = max(0, self.__health - max(0, damage))

    def attack(self, target):
        move, damage = self.choose_move()
        target.take_damage(damage)
        return move

    def choose_move(self):
        return "обычный удар", self.strength


class Mage(Character):
    SPELL_COST = 5

    def __init__(self, name, strength, health, mana):
        super().__init__(name, strength, health)
        self.__mana = max(0, mana)

    @property
    def mana(self):
        return self.__mana

    def choose_move(self):
        if self.__mana >= self.SPELL_COST:
            self.__mana -= self.SPELL_COST
            return "огненный шар", self.strength * 2
        return super().choose_move()


def duel(first, second):
    attacker, defender = first, second
    moves = []
    while defender.is_alive():
        before = defender.health
        move = attacker.attack(defender)
        moves.append(f"{attacker.name} применяет {move}. Здоровье цели "
                     f"({defender.name}): {before} → {defender.health}.")
        if not defender.is_alive():
            return moves, attacker.name
        attacker, defender = defender, attacker
