"""Synthetic verification added during portfolio curation; no network required."""
import unittest
from src.ndvi_algorithms import (calcular_ndvi_pixel, algoritmo_1_baseline_sequencial,
    algoritmo_2_divide_conquer_sequencial, algoritmo_3_divide_conquer_paralelo_real)

class TestNDVI(unittest.TestCase):
    def test_zero_denominator(self):
        self.assertEqual(calcular_ndvi_pixel(0, 0), 0)

    def test_odd_rectangular_matrix(self):
        red = [[1, 3, 0], [2, 2, 3], [1, 4, 2], [0, 1, 1], [2, 2, 1]]
        nir = [[3, 1, 0], [2, 8, 3], [5, 4, 8], [3, 1, 3], [2, 2, 3]]
        expected = sum((n-r)/(n+r) >= .30 if n+r else False
                       for rr,nn in zip(red,nir) for r,n in zip(rr,nn))
        for result in (algoritmo_1_baseline_sequencial(red,nir),
                       algoritmo_2_divide_conquer_sequencial(red,nir,tamanho_minimo_bloco=1),
                       algoritmo_3_divide_conquer_paralelo_real(red,nir,tamanho_minimo_bloco=1,workers=2)):
            self.assertEqual(result.pixels_processados, 15)
            self.assertEqual(result.pixels_vegetacao, expected)
            self.assertEqual(result.area_vegetada_m2, 100*expected)

if __name__ == '__main__':
    unittest.main()
