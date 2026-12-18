from abc import ABC, abstractmethod


class BaseFlyer(ABC):
    @abstractmethod
    def fly(self) -> str:
        pass


class Airplane(BaseFlyer):  # ОБЯЗАНЫ наследовать BaseFlyer
    def fly(self) -> str:
        return "Самолет летит"


class BrokenPlane(BaseFlyer):
    pass  # Забыли написать fly()!


p1 = Airplane()     # Работает
p2 = BrokenPlane()  # ПРОГРАММА УПАДЕТ ЗДЕСЬ с ошибкой TypeError!
