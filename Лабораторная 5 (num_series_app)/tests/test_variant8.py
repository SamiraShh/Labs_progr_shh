"""Отдельные тесты индивидуального варианта 8."""

import random
import pytest
from num_series.generator import variant8_series


# Класс, в котором сгруппированы тесты одного назначения
class TestVariant8Series:
    """Проверки генератора ряда с шумом и двумя выбросами."""
    # Длина и типы
    def test_default_length_and_float_values(self):
        data = variant8_series(seed=42)

        assert len(data) == 1500
        assert all(isinstance(value, float) for value in data)
    # Пользовательская длина
    def test_custom_length(self):
        data = variant8_series(n=250, seed=42)

        assert len(data) == 250
    # Повторяемость
    def test_same_seed_produces_same_series(self):
        first = variant8_series(n=150, seed=123)
        second = variant8_series(n=150, seed=123)

        assert first == second
    # Разные seed
    def test_different_seeds_produce_different_series(self):
        first = variant8_series(n=150, seed=1)
        second = variant8_series(n=150, seed=2)

        assert first != second
    # Позиции выбросов
    def test_two_outliers_are_at_quarter_positions(self):
        n = 400
        data = variant8_series(
            n=n,
            noise_scale=1.0,
            outlier_factor=10.0,
            seed=10,
        )

        first_index = n // 4
        second_index = (3 * n) // 4

        assert first_index != second_index
        assert data[first_index] > 0
        assert data[second_index] < 0
        assert data[first_index] == pytest.approx(-data[second_index])
    # Проверки величины выбросов
    def test_outlier_magnitude_uses_original_noise_scale(self):
        n = 400
        noise_scale = 1.5
        outlier_factor = 8.0
        seed = 17

        # Восстанавливаем исходный шум до замены двух элементов выбросами
        rng = random.Random(seed)
        original_noise = [
            float(rng.gauss(0.0, noise_scale))
            for _ in range(n)
        ]
        typical = sum(abs(value) for value in original_noise) / n

        data = variant8_series(
            n=n,
            noise_scale=noise_scale,
            outlier_factor=outlier_factor,
            seed=seed,
        )

        first_index = n // 4
        second_index = (3 * n) // 4
        expected_outlier = outlier_factor * typical

        assert data[first_index] == pytest.approx(expected_outlier)
        assert data[second_index] == pytest.approx(-expected_outlier)
    # ряд = 1 - один положительный выброс
    def test_n_equal_one_creates_one_outlier(self):
        data = variant8_series(n=1, seed=5)

        assert len(data) == 1
        assert data[0] > 0
    # ряд = 2 - два противоположных выброса
    def test_n_equal_two_creates_two_opposite_outliers(self):
        data = variant8_series(n=2, seed=5)

        assert len(data) == 2
        assert data[0] > 0
        assert data[1] < 0
        assert data[0] == pytest.approx(-data[1])

    # Неправильные параметры
    @pytest.mark.parametrize("bad_n", [0, -1, 2.5, "10", None])
    def test_invalid_length_raises_value_error(self, bad_n):
        with pytest.raises(ValueError):
            variant8_series(n=bad_n, seed=42)

    @pytest.mark.parametrize("bad_scale", [0, -1, -0.5])
    def test_non_positive_noise_scale_raises_value_error(self, bad_scale):
        with pytest.raises(ValueError, match="noise_scale"):
            variant8_series(noise_scale=bad_scale, seed=42)

    @pytest.mark.parametrize("bad_factor", [1.0, 0.5, 0, -2])
    def test_outlier_factor_must_be_greater_than_one(self, bad_factor):
        with pytest.raises(ValueError, match="outlier_factor"):
            variant8_series(outlier_factor=bad_factor, seed=42)
