"""Algoritmos do relatório de PCA, extraídos da célula 9 para testes locais. """
from dataclasses import dataclass
from typing import Dict, List, Tuple
import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

Matriz = List[List[float]]

@dataclass
class ResultadoAlgoritmo:
    pixels_processados: int
    pixels_vegetacao: int
    area_vegetada_m2: float
    tempo_s: float
    chamadas_recursivas: int = 0
    blocos_finais: int = 0
    profundidade_maxima: int = 0
    tamanho_bloco: int = 0
    workers: int = 1
    tempo_paralelo_real_s: float = 0.0
    speedup_real: float = 1.0
    modo_execucao: str = "sequencial"

def calcular_ndvi_pixel(nir: float, red: float) -> float:
    """Calcula o NDVI de um único pixel em tempo constante O(1)."""
    denominador = nir + red
    if denominador == 0:
        return 0.0
    return (nir - red) / denominador

def algoritmo_1_baseline_sequencial(
    red: Matriz,
    nir: Matriz,
    limiar_ndvi: float = 0.30,
    resolucao_m: float = 10.0
) -> ResultadoAlgoritmo:
    """Percorre todos os pixels da imagem de forma sequencial."""
    inicio = time.perf_counter()

    linhas = len(red)
    colunas = len(red[0]) if linhas else 0

    pixels_processados = 0
    pixels_vegetacao = 0

    for i in range(linhas):
        for j in range(colunas):
            ndvi = calcular_ndvi_pixel(nir[i][j], red[i][j])
            pixels_processados += 1

            if ndvi >= limiar_ndvi:
                pixels_vegetacao += 1

    fim = time.perf_counter()

    return ResultadoAlgoritmo(
        pixels_processados=pixels_processados,
        pixels_vegetacao=pixels_vegetacao,
        area_vegetada_m2=pixels_vegetacao * resolucao_m * resolucao_m,
        tempo_s=fim - inicio,
        modo_execucao="sequencial"
    )

def processar_bloco_sequencial(
    red: Matriz,
    nir: Matriz,
    lin_ini: int,
    lin_fim: int,
    col_ini: int,
    col_fim: int,
    limiar_ndvi: float
) -> Tuple[int, int]:
    """Processa sequencialmente os pixels de um bloco."""
    pixels_processados = 0
    pixels_vegetacao = 0

    for i in range(lin_ini, lin_fim):
        for j in range(col_ini, col_fim):
            ndvi = calcular_ndvi_pixel(nir[i][j], red[i][j])
            pixels_processados += 1

            if ndvi >= limiar_ndvi:
                pixels_vegetacao += 1

    return pixels_processados, pixels_vegetacao

def dc_recursivo(
    red: Matriz,
    nir: Matriz,
    lin_ini: int,
    lin_fim: int,
    col_ini: int,
    col_fim: int,
    limiar_ndvi: float,
    tamanho_minimo_bloco: int,
    profundidade: int = 0
) -> Dict[str, int]:
    """Núcleo recursivo do algoritmo Divide & Conquer sequencial."""
    altura = lin_fim - lin_ini
    largura = col_fim - col_ini

    resultado = {
        "pixels_processados": 0,
        "pixels_vegetacao": 0,
        "chamadas_recursivas": 1,
        "blocos_finais": 0,
        "profundidade_maxima": profundidade
    }

    if altura <= 0 or largura <= 0:
        return resultado

    if altura <= tamanho_minimo_bloco or largura <= tamanho_minimo_bloco:
        pp, pv = processar_bloco_sequencial(
            red, nir, lin_ini, lin_fim, col_ini, col_fim, limiar_ndvi
        )
        resultado["pixels_processados"] += pp
        resultado["pixels_vegetacao"] += pv
        resultado["blocos_finais"] += 1
        return resultado

    lin_meio = lin_ini + altura // 2
    col_meio = col_ini + largura // 2

    quadrantes = [
        (lin_ini, lin_meio, col_ini, col_meio),
        (lin_ini, lin_meio, col_meio, col_fim),
        (lin_meio, lin_fim, col_ini, col_meio),
        (lin_meio, lin_fim, col_meio, col_fim),
    ]

    for qli, qlf, qci, qcf in quadrantes:
        parcial = dc_recursivo(
            red, nir, qli, qlf, qci, qcf,
            limiar_ndvi,
            tamanho_minimo_bloco,
            profundidade + 1
        )

        resultado["pixels_processados"] += parcial["pixels_processados"]
        resultado["pixels_vegetacao"] += parcial["pixels_vegetacao"]
        resultado["chamadas_recursivas"] += parcial["chamadas_recursivas"]
        resultado["blocos_finais"] += parcial["blocos_finais"]
        resultado["profundidade_maxima"] = max(
            resultado["profundidade_maxima"],
            parcial["profundidade_maxima"]
        )

    return resultado

def algoritmo_2_divide_conquer_sequencial(
    red: Matriz,
    nir: Matriz,
    limiar_ndvi: float = 0.30,
    resolucao_m: float = 10.0,
    tamanho_minimo_bloco: int = 64
) -> ResultadoAlgoritmo:
    """Executa Divide & Conquer de forma sequencial."""
    inicio = time.perf_counter()

    linhas = len(red)
    colunas = len(red[0]) if linhas else 0

    bruto = dc_recursivo(
        red, nir,
        0, linhas,
        0, colunas,
        limiar_ndvi,
        tamanho_minimo_bloco
    )

    fim = time.perf_counter()

    return ResultadoAlgoritmo(
        pixels_processados=bruto["pixels_processados"],
        pixels_vegetacao=bruto["pixels_vegetacao"],
        area_vegetada_m2=bruto["pixels_vegetacao"] * resolucao_m * resolucao_m,
        tempo_s=fim - inicio,
        chamadas_recursivas=bruto["chamadas_recursivas"],
        blocos_finais=bruto["blocos_finais"],
        profundidade_maxima=bruto["profundidade_maxima"],
        tamanho_bloco=tamanho_minimo_bloco,
        modo_execucao="divide_conquer_sequencial"
    )

def gerar_blocos_finais(
    linhas: int,
    colunas: int,
    tamanho_minimo_bloco: int
) -> Tuple[List[Tuple[int, int, int, int]], int, int]:
    """
    Gera a lista de blocos finais da árvore de decomposição.
    Retorna: blocos, quantidade de chamadas recursivas e profundidade máxima.
    """
    blocos = []
    chamadas_recursivas = 0
    profundidade_maxima = 0

    def rec(lin_ini: int, lin_fim: int, col_ini: int, col_fim: int, profundidade: int) -> None:
        nonlocal chamadas_recursivas, profundidade_maxima

        chamadas_recursivas += 1
        profundidade_maxima = max(profundidade_maxima, profundidade)

        altura = lin_fim - lin_ini
        largura = col_fim - col_ini

        if altura <= 0 or largura <= 0:
            return

        if altura <= tamanho_minimo_bloco or largura <= tamanho_minimo_bloco:
            blocos.append((lin_ini, lin_fim, col_ini, col_fim))
            return

        lin_meio = lin_ini + altura // 2
        col_meio = col_ini + largura // 2

        rec(lin_ini, lin_meio, col_ini, col_meio, profundidade + 1)
        rec(lin_ini, lin_meio, col_meio, col_fim, profundidade + 1)
        rec(lin_meio, lin_fim, col_ini, col_meio, profundidade + 1)
        rec(lin_meio, lin_fim, col_meio, col_fim, profundidade + 1)

    rec(0, linhas, 0, colunas, 0)

    return blocos, chamadas_recursivas, profundidade_maxima

def _extrair_submatriz(matriz: Matriz, lin_ini: int, lin_fim: int, col_ini: int, col_fim: int) -> Matriz:
    """Extrai uma submatriz para envio ao worker."""
    return [linha[col_ini:col_fim] for linha in matriz[lin_ini:lin_fim]]

def _processar_submatriz_worker(args: Tuple[Matriz, Matriz, float]) -> Tuple[int, int]:
    """
    Função executada por cada worker.
    Recebe um bloco RED e um bloco NIR e processa seus pixels localmente.
    """
    red_bloco, nir_bloco, limiar_ndvi = args

    pixels_processados = 0
    pixels_vegetacao = 0

    for i in range(len(red_bloco)):
        for j in range(len(red_bloco[0])):
            ndvi = calcular_ndvi_pixel(nir_bloco[i][j], red_bloco[i][j])
            pixels_processados += 1

            if ndvi >= limiar_ndvi:
                pixels_vegetacao += 1

    return pixels_processados, pixels_vegetacao

def algoritmo_3_divide_conquer_paralelo_real(
    red: Matriz,
    nir: Matriz,
    limiar_ndvi: float = 0.30,
    resolucao_m: float = 10.0,
    tamanho_minimo_bloco: int = 64,
    workers: int = 4
) -> ResultadoAlgoritmo:
    """
    Executa Divide & Conquer com paralelismo real nos blocos finais.

    A decomposição em blocos é feita recursivamente. Em seguida,
    cada bloco final é processado por um worker utilizando ProcessPoolExecutor.
    Caso o ambiente não permita múltiplos processos, há fallback para ThreadPoolExecutor.
    """
    inicio = time.perf_counter()

    linhas = len(red)
    colunas = len(red[0]) if linhas else 0

    blocos, chamadas_recursivas, profundidade_maxima = gerar_blocos_finais(
        linhas=linhas,
        colunas=colunas,
        tamanho_minimo_bloco=tamanho_minimo_bloco
    )

    tarefas = []

    for lin_ini, lin_fim, col_ini, col_fim in blocos:
        red_bloco = _extrair_submatriz(red, lin_ini, lin_fim, col_ini, col_fim)
        nir_bloco = _extrair_submatriz(nir, lin_ini, lin_fim, col_ini, col_fim)
        tarefas.append((red_bloco, nir_bloco, limiar_ndvi))

    modo_execucao = "ProcessPoolExecutor"

    try:
        # Em ambientes Linux/Colab, fork tende a funcionar melhor em notebooks.
        contexto = multiprocessing.get_context("fork")

        with ProcessPoolExecutor(
            max_workers=workers,
            mp_context=contexto
        ) as executor:
            resultados = list(executor.map(_processar_submatriz_worker, tarefas))

    except Exception as erro:
        # Fallback para garantir que o notebook continue executável em ambientes restritos.
        # O modo principal esperado no Colab/Linux é ProcessPoolExecutor.
        modo_execucao = f"ThreadPoolExecutor (fallback: {type(erro).__name__})"

        with ThreadPoolExecutor(max_workers=workers) as executor:
            resultados = list(executor.map(_processar_submatriz_worker, tarefas))

    pixels_processados = sum(r[0] for r in resultados)
    pixels_vegetacao = sum(r[1] for r in resultados)

    fim = time.perf_counter()

    tempo_total = fim - inicio

    return ResultadoAlgoritmo(
        pixels_processados=pixels_processados,
        pixels_vegetacao=pixels_vegetacao,
        area_vegetada_m2=pixels_vegetacao * resolucao_m * resolucao_m,
        tempo_s=tempo_total,
        chamadas_recursivas=chamadas_recursivas,
        blocos_finais=len(blocos),
        profundidade_maxima=profundidade_maxima,
        tamanho_bloco=tamanho_minimo_bloco,
        workers=workers,
        tempo_paralelo_real_s=tempo_total,
        speedup_real=1.0,
        modo_execucao=modo_execucao
    )
