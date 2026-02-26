"""
Практическая работа 16: Система оформления заказа кофе с использованием паттерна Builder

Модуль содержит классы CoffeeOrder (неизменяемый заказ) и CoffeeOrderBuilder (строитель заказа)
с полной валидацией и расчетом цены.
"""

from dataclasses import dataclass
from typing import Tuple, List, Optional, Dict, Final
from enum import Enum
import copy


# Константы и перечисления

class BaseType:
    """Типы кофейной основы."""
    ESPRESSO = "espresso"
    AMERICANO = "americano"
    LATTE = "latte"
    CAPPUCCINO = "cappuccino"
    
    @classmethod
    def all(cls) -> Tuple[str, ...]:
        return (cls.ESPRESSO, cls.AMERICANO, cls.LATTE, cls.CAPPUCCINO)


class SizeType:
    """Размеры напитка."""
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    
    @classmethod
    def all(cls) -> Tuple[str, ...]:
        return (cls.SMALL, cls.MEDIUM, cls.LARGE)


class MilkType:
    """Типы молока."""
    NONE = "none"
    WHOLE = "whole"
    SKIM = "skim"
    OAT = "oat"
    SOY = "soy"
    
    @classmethod
    def all(cls) -> Tuple[str, ...]:
        return (cls.NONE, cls.WHOLE, cls.SKIM, cls.OAT, cls.SOY)
    
    @classmethod
    def has_extra_charge(cls, milk: str) -> bool:
        """Проверяет, требует ли молоко доплаты."""
        return milk in (cls.WHOLE, cls.SKIM, cls.OAT, cls.SOY)


# Класс неизменяемого заказа

@dataclass(frozen=True)
class CoffeeOrder:
    """
    Неизменяемый класс заказа кофе (Value Object).
    
    Attributes:
        base: Тип кофейной основы
        size: Размер напитка
        milk: Тип молока
        syrups: Кортеж сиропов
        sugar: Количество чайных ложек сахара
        iced: Является ли напиток холодным
        price: Итоговая цена
        description: Человекочитаемое описание заказа
    """
    base: str
    size: str
    milk: str = "none"
    syrups: Tuple[str, ...] = ()
    sugar: int = 0
    iced: bool = False
    price: float = 0.0
    description: str = ""
    
    def __post_init__(self):
        """Валидация после создания объекта."""
        if self.base not in BaseType.all():
            raise ValueError(f"Недопустимый тип основы: {self.base}")
        
        if self.size not in SizeType.all():
            raise ValueError(f"Недопустимый размер: {self.size}")
        
        if self.milk not in MilkType.all():
            raise ValueError(f"Недопустимый тип молока: {self.milk}")
        
        if self.sugar < 0 or self.sugar > 5:
            raise ValueError(f"Количество сахара должно быть от 0 до 5, получено: {self.sugar}")
        
        if len(self.syrups) > 4:
            raise ValueError(f"Максимальное количество сиропов: 4, получено: {len(self.syrups)}")
    
    def __str__(self) -> str:
        """Возвращает описание заказа или краткую строку с ценой."""
        if self.description:
            return self.description
        return f"Заказ: {self.size} {self.base}, цена: {self.price:.2f} ₽"
    
    def __repr__(self) -> str:
        """Представление для отладки."""
        return f"CoffeeOrder(base='{self.base}', size='{self.size}', price={self.price:.2f})"


# Строитель заказа

class CoffeeOrderBuilder:
    """
    Строитель для создания заказов кофе с текучим интерфейсом.
    
    Позволяет пошагово настроить напиток с валидацией на каждом этапе.
    
    Ограничения:
    - Сахар: 0-5 чайных ложек
    - Сиропы: максимум 4, дубликаты игнорируются
    - Обязательные поля: base и size
    
    Цены:
    - Базовая цена зависит от типа кофе
    - Множитель зависит от размера
    - Доплата за молоко (кроме "none")
    - Доплата за каждый сироп
    - Фиксированная доплата за лед
    """
    
    # Константы цен и лимитов
    BASE_PRICES: Final[Dict[str, float]] = {
        BaseType.ESPRESSO: 200,
        BaseType.AMERICANO: 250,
        BaseType.LATTE: 300,
        BaseType.CAPPUCCINO: 320,
    }
    
    SIZE_MULTIPLIERS: Final[Dict[str, float]] = {
        SizeType.SMALL: 1.0,
        SizeType.MEDIUM: 1.2,
        SizeType.LARGE: 1.4,
    }
    
    MILK_PRICES: Final[Dict[str, float]] = {
        MilkType.NONE: 0.0,
        MilkType.WHOLE: 30,
        MilkType.SKIM: 30,
        MilkType.OAT: 60,
        MilkType.SOY: 50,
    }
    
    SYRUP_PRICE: Final[float] = 40.0
    ICE_PRICE: Final[float] = 0.2
    
    MAX_SYRUP_COUNT: Final[int] = 4
    MAX_SUGAR: Final[int] = 5
    
    def __init__(self):
        """Инициализация строителя с пустыми значениями."""
        self.reset()
    
    def reset(self) -> 'CoffeeOrderBuilder':
        """Сбрасывает состояние строителя к начальным значениям."""
        self._base: Optional[str] = None
        self._size: Optional[str] = None
        self._milk: str = MilkType.NONE
        self._syrups: List[str] = []
        self._sugar: int = 0
        self._iced: bool = False
        return self
    
    def set_base(self, base: str) -> 'CoffeeOrderBuilder':
        """
        Устанавливает основу напитка.
        
        Args:
            base: Тип основы (espresso, americano, latte, cappuccino)
            
        Returns:
            self для текучего интерфейса
            
        Raises:
            ValueError: Если передан недопустимый тип основы
        """
        if base not in BaseType.all():
            raise ValueError(f"Недопустимый тип основы. Допустимые: {BaseType.all()}")
        self._base = base
        return self
    
    def set_size(self, size: str) -> 'CoffeeOrderBuilder':
        """
        Устанавливает размер напитка.
        
        Args:
            size: Размер (small, medium, large)
            
        Returns:
            self для текучего интерфейса
            
        Raises:
            ValueError: Если передан недопустимый размер
        """
        if size not in SizeType.all():
            raise ValueError(f"Недопустимый размер. Допустимые: {SizeType.all()}")
        self._size = size
        return self
    
    def set_milk(self, milk: str) -> 'CoffeeOrderBuilder':
        """
        Устанавливает тип молока.
        
        Args:
            milk: Тип молока (none, whole, skim, oat, soy)
            
        Returns:
            self для текучего интерфейса
            
        Raises:
            ValueError: Если передан недопустимый тип молока
        """
        if milk not in MilkType.all():
            raise ValueError(f"Недопустимый тип молока. Допустимые: {MilkType.all()}")
        self._milk = milk
        return self
    
    def add_syrup(self, syrup: str) -> 'CoffeeOrderBuilder':
        """
        Добавляет сироп к напитку.
        
        Args:
            syrup: Название сиропа
            
        Returns:
            self для текучего интерфейса
            
        Raises:
            ValueError: Если превышен лимит сиропов
        """
        if len(self._syrups) >= self.MAX_SYRUP_COUNT:
            raise ValueError(f"Нельзя добавить больше {self.MAX_SYRUP_COUNT} сиропов")
        
        # Игнорируем дубликаты
        if syrup not in self._syrups:
            self._syrups.append(syrup)
        
        return self
    
    def set_sugar(self, teaspoons: int) -> 'CoffeeOrderBuilder':
        """
        Устанавливает количество сахара.
        
        Args:
            teaspoons: Количество чайных ложек сахара
            
        Returns:
            self для текучего интерфейса
            
        Raises:
            ValueError: Если количество сахара вне допустимого диапазона
        """
        if not isinstance(teaspoons, int):
            raise ValueError("Количество сахара должно быть целым числом")
        
        if teaspoons < 0 or teaspoons > self.MAX_SUGAR:
            raise ValueError(f"Количество сахара должно быть от 0 до {self.MAX_SUGAR}")
        
        self._sugar = teaspoons
        return self
    
    def set_iced(self, iced: bool = True) -> 'CoffeeOrderBuilder':
        """
        Устанавливает, должен ли напиток быть холодным.
        
        Args:
            iced: True для холодного напитка
            
        Returns:
            self для текучего интерфейса
        """
        self._iced = iced
        return self
    
    def clear_extras(self) -> 'CoffeeOrderBuilder':
        """
        Сбрасывает все добавки к значениям по умолчанию.
        
        Returns:
            self для текучего интерфейса
        """
        self._milk = MilkType.NONE
        self._syrups.clear()
        self._sugar = 0
        self._iced = False
        return self
    
    def _calculate_price(self) -> float:
        """
        Рассчитывает итоговую цену напитка на основе выбранных опций.
        
        Returns:
            Итоговая цена
        """
        if not self._base or not self._size:
            return 0.0
        
        # Базовая цена
        base_price = self.BASE_PRICES[self._base]
        
        # Множитель размера
        size_multiplier = self.SIZE_MULTIPLIERS[self._size]
        
        # Доплата за молоко
        milk_price = self.MILK_PRICES[self._milk]
        
        # Доплата за сиропы
        syrup_price = len(self._syrups) * self.SYRUP_PRICE
        
        # Доплата за лед
        ice_price = self.ICE_PRICE if self._iced else 0.0
        
        # Итоговая цена: (базовая цена * множитель размера) + все доплаты
        total = (base_price * size_multiplier) + milk_price + syrup_price + ice_price
        
        return round(total, 2)
    
    def _generate_description(self) -> str:
        """
        Генерирует человекочитаемое описание заказа.
        
        Returns:
            Строка с описанием
        """
        if not self._base or not self._size:
            return ""
        
        parts = [self._size, self._base]
        
        # Добавляем молоко, если не "none"
        if self._milk != MilkType.NONE:
            parts.append(f"with {self._milk} milk")
        
        # Добавляем сиропы
        if self._syrups:
            syrup_str = "+" + ", +".join(self._syrups)
            parts.append(syrup_str)
        
        # Добавляем лед
        if self._iced:
            parts.append("(iced)")
        
        # Добавляем сахар
        if self._sugar > 0:
            sugar_word = "tsp" if self._sugar == 1 else "tsp"
            parts.append(f"{self._sugar} {sugar_word} sugar")
        
        return " ".join(parts)
    
    def build(self) -> CoffeeOrder:
        """
        Создает объект CoffeeOrder на основе текущего состояния строителя.
        
        Returns:
            Новый объект CoffeeOrder
            
        Raises:
            ValueError: Если не указаны обязательные поля или нарушены лимиты
        """
        # Проверка обязательных полей
        if self._base is None:
            raise ValueError("Не указан тип основы (base)")
        
        if self._size is None:
            raise ValueError("Не указан размер (size)")
        
        # Проверка лимитов
        if len(self._syrups) > self.MAX_SYRUP_COUNT:
            raise ValueError(f"Превышен лимит сиропов: максимум {self.MAX_SYRUP_COUNT}")
        
        if self._sugar > self.MAX_SUGAR:
            raise ValueError(f"Превышен лимит сахара: максимум {self.MAX_SUGAR}")
        
        # Создаем копию списка сиропов для неизменяемости
        syrups_tuple = tuple(self._syrups)
        
        # Рассчитываем цену и генерируем описание
        price = self._calculate_price()
        description = self._generate_description()
        
        # Создаем и возвращаем новый заказ
        return CoffeeOrder(
            base=self._base,
            size=self._size,
            milk=self._milk,
            syrups=syrups_tuple,
            sugar=self._sugar,
            iced=self._iced,
            price=price,
            description=description
        )


# Тесты

def run_tests():
    """Запускает все тесты для проверки функциональности."""
    
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ СИСТЕМЫ ЗАКАЗА КОФЕ")
    print("=" * 60)
    
    # Тест 1: Базовый заказ
    print("\n1. ТЕСТ: Базовый заказ с опциями")
    print("-" * 40)
    
    builder = CoffeeOrderBuilder()
    order = (builder
        .set_base(BaseType.LATTE)
        .set_size(SizeType.MEDIUM)
        .set_milk(MilkType.OAT)
        .add_syrup("vanilla")
        .add_syrup("caramel")
        .set_sugar(2)
        .set_iced(True)
        .build()
    )
    
    print(f"Заказ: {order}")
    print(f"Описание: {order.description}")
    print(f"Цена: {order.price:.2f} ₽")
    print(f"Тип: {type(order)}")
    
    # Проверки
    assert isinstance(order, CoffeeOrder), "Объект должен быть CoffeeOrder"
    assert order.price > 0, "Цена должна быть положительной"
    assert order.base == BaseType.LATTE, "Неверный тип основы"
    assert order.size == SizeType.MEDIUM, "Неверный размер"
    assert order.milk == MilkType.OAT, "Неверный тип молока"
    assert "vanilla" in order.syrups, "Сироп vanilla должен быть в заказе"
    assert "caramel" in order.syrups, "Сироп caramel должен быть в заказе"
    assert order.sugar == 2, "Неверное количество сахара"
    assert order.iced, "Напиток должен быть холодным"
    
    print("✓ Тест 1 пройден")
    
    # Тест 2: Переиспользование билдера
    print("\n2. ТЕСТ: Переиспользование билдера")
    print("-" * 40)
    
    # Создаем первый заказ
    order1 = (builder
        .reset()
        .set_base(BaseType.ESPRESSO)
        .set_size(SizeType.SMALL)
        .build()
    )
    
    # Создаем второй заказ с изменениями
    order2 = (builder
        .set_size(SizeType.LARGE)
        .set_milk(MilkType.WHOLE)
        .add_syrup("hazelnut")
        .build()
    )
    
    print(f"Order1: {order1}")
    print(f"Order2: {order2}")
    
    # Проверяем, что order1 не изменился
    assert order1.base == BaseType.ESPRESSO, "Order1 base изменился"
    assert order1.size == SizeType.SMALL, "Order1 size изменился"
    assert order1.milk == MilkType.NONE, "Order1 milk изменился"
    assert len(order1.syrups) == 0, "Order1 syrups изменился"
    
    # Проверяем order2
    assert order2.base == BaseType.ESPRESSO, "Order2 base неверный"
    assert order2.size == SizeType.LARGE, "Order2 size неверный"
    assert order2.milk == MilkType.WHOLE, "Order2 milk неверный"
    assert "hazelnut" in order2.syrups, "Сироп hazelnut должен быть в order2"
    assert order2.price > order1.price, "Цена order2 должна быть больше order1"
    
    print("✓ Тест 2 пройден")
    
    # Тест 3: Дубликаты сиропов
    print("\n3. ТЕСТ: Игнорирование дубликатов сиропов")
    print("-" * 40)
    
    order = (builder
        .reset()
        .set_base(BaseType.CAPPUCCINO)
        .set_size(SizeType.MEDIUM)
        .add_syrup("vanilla")
        .add_syrup("vanilla")  # Дубликат
        .add_syrup("caramel")
        .build()
    )
    
    print(f"Заказ: {order}")
    print(f"Сиропы: {order.syrups}")
    
    assert len(order.syrups) == 2, f"Должно быть 2 сиропа, получено: {len(order.syrups)}"
    assert order.syrups.count("vanilla") == 1, "vanilla должен быть один"
    
    print("✓ Тест 3 пройден")
    
    # Тест 4: Валидация обязательных полей
    print("\n4. ТЕСТ: Валидация обязательных полей")
    print("-" * 40)
    
    try:
        order = builder.reset().set_size(SizeType.MEDIUM).build()
        assert False, "Должна быть ошибка: не указан base"
    except ValueError as e:
        print(f"Ожидаемая ошибка: {e}")
    
    try:
        order = builder.reset().set_base(BaseType.AMERICANO).build()
        assert False, "Должна быть ошибка: не указан size"
    except ValueError as e:
        print(f"Ожидаемая ошибка: {e}")
    
    print("✓ Тест 4 пройден")
    
    # Тест 5: Валидация лимитов
    print("\n5. ТЕСТ: Валидация лимитов")
    print("-" * 40)
    
    # Тест лимита сахара
    try:
        order = (builder
            .reset()
            .set_base(BaseType.LATTE)
            .set_size(SizeType.MEDIUM)
            .set_sugar(6)  # Превышение лимита
            .build()
        )
        assert False, "Должна быть ошибка: сахар > 5"
    except ValueError as e:
        print(f"Ожидаемая ошибка при сахаре > 5: {e}")
    
    # Тест лимита сиропов
    try:
        order = (builder
            .reset()
            .set_base(BaseType.LATTE)
            .set_size(SizeType.MEDIUM)
            .add_syrup("vanilla")
            .add_syrup("caramel")
            .add_syrup("hazelnut")
            .add_syrup("coconut")
            .add_syrup("chocolate")  # 5-й сироп
            .build()
        )
        assert False, "Должна быть ошибка: сиропов > 4"
    except ValueError as e:
        print(f"Ожидаемая ошибка при сиропах > 4: {e}")
    
    print("✓ Тест 5 пройден")
    
    # Тест 6: Проверка clear_extras
    print("\n6. ТЕСТ: Сброс добавок")
    print("-" * 40)
    
    order_with_extras = (builder
        .reset()
        .set_base(BaseType.LATTE)
        .set_size(SizeType.LARGE)
        .set_milk(MilkType.OAT)
        .add_syrup("vanilla")
        .add_syrup("caramel")
        .set_sugar(2)
        .set_iced(True)
        .build()
    )
    
    print(f"Заказ с добавками: {order_with_extras}")
    
    order_without_extras = (builder
        .clear_extras()
        .build()
    )
    
    print(f"Заказ без добавок: {order_without_extras}")
    
    assert order_without_extras.milk == MilkType.NONE, "Milk должен быть none"
    assert len(order_without_extras.syrups) == 0, "Сиропов не должно быть"
    assert order_without_extras.sugar == 0, "Сахара не должно быть"
    assert not order_without_extras.iced, "Не должно быть льда"
    assert order_with_extras.price > order_without_extras.price, "Цена с добавками должна быть выше"
    
    print("✓ Тест 6 пройден")
    
    # Тест 7: Проверка расчета цены
    print("\n7. ТЕСТ: Проверка расчета цены")
    print("-" * 40)
    
    # Эспрессо маленький, без добавок
    espresso = (builder
        .reset()
        .set_base(BaseType.ESPRESSO)
        .set_size(SizeType.SMALL)
        .build()
    )
    
    # Латте большой, с овсяным молоком, сиропом и льдом
    latte = (builder
        .reset()
        .set_base(BaseType.LATTE)
        .set_size(SizeType.LARGE)
        .set_milk(MilkType.OAT)
        .add_syrup("vanilla")
        .set_iced(True)
        .build()
    )
    
    print(f"Эспрессо (маленький): {espresso.price:.2f} ₽")
    print(f"Латте (большой, овсяное молоко, ваниль, лед): {latte.price:.2f} ₽")
    
    # Проверяем, что цена большого латте с добавками больше цены маленького эспрессо
    assert latte.price > espresso.price, "Цена латте должна быть выше цены эспрессо"
    
    # Проверяем конкретные значения цен
    expected_espresso_price = CoffeeOrderBuilder.BASE_PRICES[BaseType.ESPRESSO] * CoffeeOrderBuilder.SIZE_MULTIPLIERS[SizeType.SMALL]
    assert espresso.price == expected_espresso_price, f"Неверная цена эспрессо: {espresso.price} != {expected_espresso_price}"
    
    print("✓ Тест 7 пройден")
    
    # Тест 8: Проверка неизменяемости
    print("\n8. ТЕСТ: Проверка неизменяемости")
    print("-" * 40)
    
    order = (builder
        .reset()
        .set_base(BaseType.CAPPUCCINO)
        .set_size(SizeType.MEDIUM)
        .set_milk(MilkType.SOY)
        .add_syrup("hazelnut")
        .build()
    )
    
    # Пытаемся изменить заказ (должно быть невозможно из-за frozen=True)
    try:
        order.sugar = 3  # type: ignore
        assert False, "Должна быть ошибка при попытке изменить frozen dataclass"
    except Exception as e:
        print(f"Ожидаемая ошибка при изменении: {e}")
    
    print("✓ Тест 8 пройден")
    
    print("\n" + "=" * 60)
    print("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
    print("=" * 60)


# Демонстрация работы

def demonstrate_usage():
    """Демонстрирует примеры использования билдера."""
    
    print("\n" + "=" * 60)
    print("ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ")
    print("=" * 60)
    
    builder = CoffeeOrderBuilder()
    
    # Пример 1: Классический эспрессо
    order1 = (builder
        .reset()
        .set_base(BaseType.ESPRESSO)
        .set_size(SizeType.SMALL)
        .build()
    )
    print(f"\n1. Классический эспрессо:\n   {order1}")
    
    # Пример 2: Латте с овсяным молоком
    order2 = (builder
        .reset()
        .set_base(BaseType.LATTE)
        .set_size(SizeType.MEDIUM)
        .set_milk(MilkType.OAT)
        .add_syrup("vanilla")
        .set_sugar(1)
        .build()
    )
    print(f"\n2. Латте с овсяным молоком и ванилью:\n   {order2}")
    
    # Пример 3: Холодный американо с карамелью
    order3 = (builder
        .reset()
        .set_base(BaseType.AMERICANO)
        .set_size(SizeType.LARGE)
        .add_syrup("caramel")
        .set_iced(True)
        .build()
    )
    print(f"\n3. Холодный американо с карамелью:\n   {order3}")
    
    # Пример 4: Капучино с разными добавками
    order4 = (builder
        .reset()
        .set_base(BaseType.CAPPUCCINO)
        .set_size(SizeType.MEDIUM)
        .set_milk(MilkType.WHOLE)
        .add_syrup("chocolate")
        .add_syrup("hazelnut")
        .set_sugar(2)
        .set_iced(False)
        .build()
    )
    print(f"\n4. Капучино с шоколадом и фундуком:\n   {order4}")
    
    # Пример 5: Сложный заказ с максимальным количеством сиропов
    order5 = (builder
        .reset()
        .set_base(BaseType.LATTE)
        .set_size(SizeType.LARGE)
        .set_milk(MilkType.OAT)
        .add_syrup("vanilla")
        .add_syrup("caramel")
        .add_syrup("hazelnut")
        .add_syrup("coconut")
        .set_sugar(3)
        .set_iced(True)
        .build()
    )
    print(f"\n5. Сложный заказ (4 сиропа, холодный):\n   {order5}")
    
    # Сравнение цен
    print("\n" + "-" * 40)
    print("СРАВНЕНИЕ ЦЕН:")
    print(f"   Эспрессо: {order1.price:.2f} ₽")
    print(f"   Латте с овсяным молоком: {order2.price:.2f} ₽")
    print(f"   Холодный американо: {order3.price:.2f} ₽")
    print(f"   Капучино: {order4.price:.2f} ₽")
    print(f"   Сложный заказ: {order5.price:.2f} ₽")


if __name__ == "__main__":
    # Запуск демонстрации
    demonstrate_usage()
    
    # Запуск тестов
    run_tests()
    
    print("\n" + "=" * 60)
    print("Программа успешно завершена")
    print("=" * 60)